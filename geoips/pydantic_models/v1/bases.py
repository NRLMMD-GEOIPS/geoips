# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Pydantic base models for GeoIPS.

Intended for use by other base models.

``PluginModel`` should be used as the parent class of all other plugin models.

Other models defined here validate field types within child plugin models.
"""

from __future__ import annotations

# Python Standard Libraries
from glob import glob
import keyword
import logging
import os
from pathlib import Path
from typing import Any, ClassVar, Dict, List, Union, Tuple, Type
from typing_extensions import deprecated
import warnings

# Third-Party Libraries
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)
from pydantic_core import PydanticCustomError
from pydantic.functional_validators import AfterValidator
from typing_extensions import Annotated
from pydantic._internal._model_construction import (
    ModelMetaclass,
)  # internal API, but safe to use

# GeoIPS imports
from geoips import interfaces, deprecation
from geoips.constants import MAX_LENGTH_PRIMARY_LABEL
from geoips.utils.packages import get_interface_module

LOG = logging.getLogger(__name__)

ColorTuple = Union[Tuple[float, float, float], Tuple[float, float, float, float]]
ColorType = Union[ColorTuple, str]


def _generate_filenames_from_value(value: Any) -> List[Path] | None:  # NOQA
    """Generate a list of filenames (filepaths) from an input value.

    This method handles the input for fnames as follows:
    - asserts that fnames is one or more valid, existing filepaths
    - converts them to pathlib.Path objects

    Parameters
    ----------
    value: Any[PathLike]
        Input values for 'fnames'. Should be either a list of one or more strings /
        valid instances of pathlib.Path objects. Strings may contain wildcard
        characters that can be used with glob to generate a list of file paths.

    Returns
    -------
    list[PosixPath]
        A valid list of pathlib.Path objects.

    Raises
    ------
    ValueError
        If the input type is other than a list of pathlib.Path objects.
    """
    try:
        os.fspath(value)
        items = [value]
    except TypeError:
        items = value

    fnames = []
    uniterable_or_bad_type = False
    try:
        for item in items:
            path = Path(item)

            matches = glob(str(path))
            if matches:
                fnames.extend([Path(fname) for fname in matches])
            else:
                fnames.append(path)
    except TypeError:
        # occurs when items is not iterable or an item can't be cast as a path,
        # raise a value error now
        uniterable_or_bad_type = True

    error_str = (
        f"Error: input argument for {fnames} could not be associated with one "
        "or more existing file paths. Please ensure this data exists before "
        "continuing."
    )

    if not fnames or uniterable_or_bad_type:
        raise ValueError(error_str)

    if not any([fname.exists() for fname in fnames]):
        raise ValueError(error_str)

    return fnames


class CoreBaseModel(BaseModel):
    """CoreBaseModel for GeoIPS Order-Based Procflow data model validation.

    This model provides a standardized Pydantic base class with custom configuration
    and validation logic for all GeoIPS models built using Pydantic library. It
    consolidates useful configurations, custom validators, and utility methods.

    Features
    --------
    - Pretty-printing:
        Make Pydantic models pretty-print by default. Overrides the default string
        representation of Pydantic models to generate a user-friendly, JSON-formatted
        output with two-space indentation.

    - Configured Options:
        Includes a customized ``ConfigDict`` with the following options set:

        - `str_strip_whitespace=True` to trim whitespace around input.
        - `validate_by_alias=True` to populate data using aliased field names.
        - `validate_by_name=True` to populate an aliased using its model-defined name.
        - `loc_by_alias=False` to disallow usage of alias field name in error locations.
        - `validate_assignment=False` Disables model revalidation when data is changed.
        - `arbitrary_types_allowed=True` to allow custom data types as field types.
        - `strict=False` to disallow coercion of values to declared type when possible.
        - `allow_inf_nan=False` to disallow +/-infinity and NaN values in float and
                                decimal fields.

    - `check_restricted_fields`:
        - Model-level validator that disallows user input for restricted fields.
        - Allows defining a list of restricted fields globally or at the class level.
        - Raises a validation error if a restricted field is provided by the user.

    - `model_name`:
        - Prints the model name along with the data.
        - Useful for debugging and logging purposes(for dev).
        - This method would be further enhanced in future PR

    - `issue_deprecation_warning_on_validation`
        - By default, Pydantic only issues a DeprecationWarning *on access*, rather
          that *on creation*; we want the latter.
        - Also, Pydantic (as of v2.12, at least), does not respect the `category`
          argument in PEP 702 `deprecated`; this allows us to use the GeoIPS-specific
          warning instead.
    """

    restricted_fields: ClassVar[Tuple[str, ...]] = ()
    model_config = ConfigDict(
        # If True, trim white space around input
        str_strip_whitespace=True,
        # If True, populate data using aliased field names
        validate_by_alias=True,
        # If True, aliased field can be populated by its name as defined in the model
        validate_by_name=True,
        # If True, error locations use the alias field name when provided in input
        loc_by_alias=False,
        # If True, revalidates the model when data is modified
        # No use case in OBP-v1; planned for future releases
        validate_assignment=False,
        # If True, allow arbitrary / custom data types as field types
        # Example: PythonIdentifier
        arbitrary_types_allowed=True,
        # If True, values are not coerced; if False, values are coerced to declared
        # type when possible
        # use Field(strict=True) to enforce strict type validation on a field
        strict=False,
        # If True, allow +/-infinity and NaN values in float and decimal fields
        # use Field(allow_inf_nan=True) to allow +/-infinity and NaN values.
        # Do not enable this configuration at model level. Restrict your usage to
        # field level if required
        allow_inf_nan=False,
        # serialize enum fields using their underlying values instead of enum instances
        use_enum_values=True,
    )

    def __str__(self) -> str:
        """Return a pretty-print string representation of a Pydantic model.

        The returned string will be formatted as JSON with two-space indentation.

        Returns
        -------
        str
            A JSON-formatted string representation of the Pydantic model.
        """
        # Check if exclude unset removes all None attributes or just those which weren't
        # set. I.e. field = None, vs field defaults to None, and hasn't been supplied
        return self.model_dump_json(indent=2, exclude_unset=True)

    @property
    def model_name(self):
        """Return the model name for logging and end-user interactions."""
        return self.__class__.__name__

    @classmethod
    def _has_key_nested(cls, obj, key):
        """
        Recursively searches if a restricted field exists in the nested structures.

        Parameters
        ----------
        obj : dict
            Input dictionary to search.
        key : str
            The restricted field to look for.

        Returns
        -------
        bool
            True if the restricted field exists, False otherwise.
        """
        if isinstance(obj, dict):
            if key in obj:
                return True
            return any(cls._has_key_nested(v, key) for v in obj.values())
        elif isinstance(obj, list):
            return any(cls._has_key_nested(item, key) for item in obj)
        return False

    @model_validator(mode="before")
    def check_restricted_fields(cls, values):
        """
        Validate restricted fields and warn if the user tries to set them.

        Parameters
        ----------
        values: dict
            dictionary containing step details.

        Returns
        -------
        dict
            dictionary containing step details.

        Raises
        ------
        ValueError
            If a restricted field is found in the input.

        Notes
        -----
            This function was initially implemented to handle a restricted field called
            `plugin_type`, which was removed as part of of architectural changes.
            Although it is currently unused, we anticipate a strong use case moving
            forward.
        """
        for field in cls.restricted_fields:
            # if field in values and values[field] is not None:
            if cls._has_key_nested(values, field):
                raise ValueError(f"{field} can't be user-defined; set internally")
        return values

    @model_validator(mode="after")
    def issue_deprecation_warning_on_validation(self):
        """Issue deprecation warnings on validation, not just access."""
        for field_name in self.model_fields_set:
            field_info = type(self).model_fields.get(field_name, None)
            if field_info and field_info.deprecated:
                deprecation.deprecation_warning(
                    (
                        field_info.deprecated.message
                        if isinstance(field_info.deprecated, deprecated)
                        else field_info.deprecated
                    ),
                    stacklevel=2,
                )
        return self


class FrozenModel(CoreBaseModel):
    """
    Inherits all of the configuration from `CoreBaseModel`.

    The following overrides are applied:
    - extra="forbid": Forbids additional fields beyond those defined in the model.
    - frozen=True: Disallows modification of field values after object instantiation.

    This model is intended for cases where additional fields are not permitted and the
    object data must remain immutable after initialization.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)


class PermissiveFrozenModel(CoreBaseModel):
    """
    Inherits all of the configuration from `CoreBaseModel`.

    The following overrides are applied:
    - extra="allow": Allows additional fields beyond those defined in the model.
    - frozen=True: Disallows modification of field values after object instantiation.

    This model is intended for cases where additional fields are permitted and the
    object data must remain immutable after initialization.
    """

    model_config = ConfigDict(extra="allow", frozen=True)


class DynamicModel(CoreBaseModel):
    """
    Inherits all of the configuration from `CoreBaseModel`.

    The following overrides are applied:
    - extra="forbid": Forbids additional fields beyond those defined in the model.
    - frozen=False: Allows modification of field values after object instantiation.

    This model is intended for cases where additional fields are not permitted and the
    object data remains mutable after initialization.
    """

    model_config = ConfigDict(extra="forbid", frozen=False)


class PermissiveDynamicModel(CoreBaseModel):
    """
    Inherits all of the configuration from `CoreBaseModel`.

    The following overrides are applied:
    - extra="allow": Allows additional fields beyond those defined in the model.
    - frozen=False: Allows modification of field values after object instantiation.

    This model is intended for cases where additional fields are permitted and the
    object data remains immutable after initialization.
    """

    model_config = ConfigDict(extra="allow", frozen=False)


def python_identifier(val: str) -> str:
    """Validate if a string is a valid Python identifier.

    Validate if a string is a valid Python identifier and not a reserved Python keyword.
    `See <https://docs.python.org/3/reference/lexical_analysis.html#identifiers>`_ for
    more information on Python identifiers and reserved keywords.

    Validation is performed by calling `str.isidentifier` and `keyword.iskeyword`.

    Parameters
    ----------
    val : str
        The input string to validate.

    Returns
    -------
    str
        The input string if it is a valid Python identifier.

    Raises
    ------
    ValueError
        If the input string is invalid as a Python identifier or a reserved keyword.
    """
    error_messages = []
    if not val.isidentifier():
        error_messages.append(f"'{val}' is not a valid Python identifier.")
    if keyword.iskeyword(val):
        error_messages.append(f"'{val}' is a reserved Python keyword.")

    if error_messages:
        error_message = " ".join(error_messages) + " Please update it."
        LOG.interactive(error_message, exc_info=True)
        raise ValueError(error_message)

    return val


# Create the PythonIdentifier type
PythonIdentifier = Annotated[str, AfterValidator(python_identifier)]


def step_reference(val: str) -> str:
    """Validate a workflow step reference, optionally into a sub-workflow.

    A step reference is one or more Python identifiers joined by ``.`` (dots).
    A single segment (e.g. ``"reader"``) refers to a top-level step. A dotted
    reference (e.g. ``"subwf.algo"`` or ``"split.scope.algo"``) refers to a
    step nested inside a ``workflow`` or ``split`` container step; each segment
    must itself be a valid Python identifier.

    Parameters
    ----------
    val : str
        The input string to validate.

    Returns
    -------
    str
        The input string if every dot-separated segment is a valid Python
        identifier.

    Raises
    ------
    ValueError
        If *val* is empty or any segment is not a valid Python identifier.
    """
    if not val:
        raise ValueError("Step reference must be a non-empty string.")
    segments = val.split(".")
    for segment in segments:
        # Reuse python_identifier so keyword/identifier rules stay consistent.
        try:
            python_identifier(segment)
        except ValueError as e:
            LOG.warning(e)
    return val


# Create the StepReference type: a dot-separated path of Python identifiers,
# used by ``depends_on`` to reference top-level steps or steps nested inside
# ``workflow``/``split`` container steps.
StepReference = Annotated[str, AfterValidator(step_reference)]


def get_interfaces(namespace) -> set[str]:
    """Return a set of distinct interfaces.

    This function returns all available plugin interfaces. The results are cached for
    runtime memory optimization.

    Returns
    -------
    set of str
        set of interfaces
    """
    if namespace == "geoips.plugin_packages":
        return {
            available_interfaces
            for ifs in interfaces.list_available_interfaces().values()
            for available_interfaces in ifs
        }
    else:
        mod = get_interface_module(namespace)
        return set(mod.__all__)


class PluginModelMetadata(ModelMetaclass):
    """API version and namespace metadata for the corresponding plugin model.

    This is used to derive 'apiVersion' and 'namespace' for any given PluginModel.
    PluginModel can be instantiated directly or a child class of PluginModel can be
    instantiated and the functionality will for the same.

    Initially attempted to use __init_subclass__ in the PluginModel class itself, but
    that only supported child classes of PluginModel (i.e. WorkflowPluginModel, ...),
    but not instantiation of PluginModel itself.

    NOTE: Need to inherit from ModelMetaclass, otherwise we'll wind up with this error:

    E TypeError: metaclass conflict: the metaclass of a derived class must be a
    (non-strict) subclass of the metaclasses of all its bases
    """

    def __new__(
        mcs: Type[PluginModelMetadata],
        name: str,
        bases: Tuple[type, ...],
        namespace: Dict[str, Any],
        **kwargs: Any,
    ) -> type:
        """Instantiate a new PluginModelMetadata class."""
        cls = super().__new__(mcs, name, bases, namespace)
        # Set apiVersion if not already set
        if not hasattr(cls, "apiVersion") or cls.apiVersion is None:
            cls.apiVersion = "geoips/v1"
        cls._namespace = f"{cls.apiVersion.split('/')[0]}.plugin_packages"

        return cls


class PluginModel(FrozenModel, metaclass=PluginModelMetadata):
    """Base Plugin model for all GeoIPS plugins.

    This should be used as the base class for all top-level
    PluginModels. It adds standard plugin attributes for inheritance.
    It validates YAML plugins for the order based procflow.

    See the YAML plugin documentation `here
    <https://github.com/NRLMMD-GEOIPS/geoips/blob/main/docs/source/tutorials/plugin_development/product_default.rst>`_
    for more information about how this is used.
    """

    # apiVersion: ClassVar[str | None] = None
    apiVersion: str = Field("geoips/v1", description="apiVersion")
    _namespace: ClassVar[str | None] = None
    # Exclude the variable below from model serialization as it is only used for logic
    # used in before validators. I.e. this will not be included in
    # PluginModel.model_dump()
    is_registered: bool = Field(
        True, exclude=True, description="Whether or not this plugin is registered."
    )

    interface: PythonIdentifier = Field(
        ...,
        description=(
            "Name of the plugin's interface. "
            "Run geoips list interfaces to see available options."
        ),
    )
    family: PythonIdentifier = Field(..., description="Family of the plugin.")
    name: str = Field(..., description="Plugin name.")
    docstring: str = Field(..., description="Docstring for the plugin in numpy format.")
    description: str = Field(
        None,
        description=("A short description or defaults to first line from docstring."),
    )
    package: PythonIdentifier = (
        Field(..., description="Package that contains this plugin."),
    )
    relpath: str = Field(
        None, description="Path to the plugin file relative to its parent package."
    )
    abspath: str = Field(None, description="Absolute path to the plugin file.")

    @model_validator(mode="before")
    def _derive_package_name(
        cls: type[PluginModel], values: dict[str, str | int | float | None]
    ):
        """
        'package' value is derived by calling ``get_plugin_metadata()``.

        Parameters
        ----------
        values : dict
            Dictionary of field values before validation.

        Returns
        -------
        dict
            Updated dictionary with the `package` field set based on the
            metadata retrieved from ``get_plugin_metadata()``.
        """
        # name is guaranteed to exist due to Pydantic validation.
        # No need to raise an error for 'name'.
        interface_name = values.get("interface")
        if cls._namespace == "geoips.plugin_packages":
            ints = interfaces
        else:
            ints = get_interface_module(cls._namespace)
        try:
            if (
                interface_name == "products"
                or interface_name is None
                or "source_names" in values
            ):
                # need different logic for products as they use get_plugin_metadata via
                # 'source_name', 'plugin_name'
                if values.get("family") == "list":
                    # product list
                    if not isinstance(
                        values.get("spec", {}), dict
                    ) or "products" not in values.get("spec", {}):
                        # Missing 'products' field, raise appropriate error.
                        raise ValueError(
                            "Error: Product list plugin is missing the 'products' field"
                            " in its 'spec' entry."
                        )

                    first_product_name = values.get("spec", {}).get("products")[0][
                        "name"
                    ]
                    metadata = getattr(ints, interface_name).get_plugin_metadata(
                        values.get("name"), first_product_name
                    )
                else:
                    # singular product
                    source_names = values.get("source_names")
                    if source_names is None:
                        raise ValueError(
                            "Error: product plugin is missing the 'source_names' field."
                        )
                    metadata = getattr(ints, "products").get_plugin_metadata(
                        source_names[0], values.get("name")
                    )
            else:
                is_registered = values.get("is_registered", True)
                if is_registered:
                    metadata = getattr(ints, interface_name).get_plugin_metadata(
                        values.get("name")
                    )
                else:
                    metadata = {"package": "unregistered"}
        except AttributeError as e:
            raise ValueError(
                f"Invalid interface: '{interface_name}'."
                f"Must be one of {get_interfaces(cls._namespace)}"
            ) from e
        # the above exception handling would be further improved by checking the
        # existence of plugin registry in the future issue #906
        if "package" not in metadata:
            err_msg = (
                "Metadata for '%s' workflow plugin must contain 'package' key."
                % values.get("name")
            )
            LOG.critical(err_msg)
            raise ValueError(err_msg)
        values["package"] = metadata.get("package")
        return values

    @field_validator("interface", mode="before")
    @classmethod
    def _validate_interface(cls, value: PythonIdentifier) -> PythonIdentifier:
        """
        Validate the input for the 'interface' field.

        Ensures that the input value is one of the valid interfaces. Raises a ValueError
        if the input is not valid.

        Parameters
        ----------
        value :
            Value of the 'interface' field to validate.

        Returns
        -------
        PythonIdentifier
            Validated value if it is valid.

        Raises
        ------
        ValueError
            If the 'interface' field value is not in the list of valid interfaces.
        """
        valid_interfaces = get_interfaces(cls._namespace)
        if value not in valid_interfaces:
            err_msg = f"Invalid interface:'{value}'. Must be one of {valid_interfaces}"
            LOG.critical(err_msg, exc_info=True)
            raise ValueError(err_msg)
        return value

    @model_validator(mode="before")
    def _set_description(
        cls: type[PluginModel], values: dict[str, str | int | float | None]
    ):
        """
        Set ``description`` to first line of ``docstring`` field if not provided.

        Parameters
        ----------
        values : dict
            Dictionary of field values before validation.

        Returns
        -------
        dict
            Updated dictionary of field values, setting ``description`` if it was not
            provided.

        """
        if "description" not in values or values.get("description") is None:
            temp_string = values.get("docstring")
            if temp_string:
                values["description"] = temp_string.strip().split("\n", 1)[0].strip()
        return values

    @field_validator("description", mode="after")
    @classmethod
    def _validate_one_line_description(cls: type[PluginModel], value: str) -> str:
        """
        Validate that the description adheres to required single line standards.

        The description string must meet the following requirements:
        - Must be a single line.
        - First letter must be be alphanumeric.
        - Must end with a period.
        - Must not exceed 72 characters.

        Parameters
        ----------
        value : str
            ``description`` string to validate.

        Returns
        -------
        str
            Validated ``description`` string.

        Warns
        -----
        FutureWarning
            If the ``description`` field violates any of the validation rules.
            This will raise a ValidationError in a future release.

        """
        error_messages = {
            "single_line": "Description must be a single line.",
            "format_error": (
                "Description must start with a letter / number and end" "with a period."
            ),
            "length_error": "Description cannot be more than 72 characters, reduce by:",
        }
        try:

            def _log_and_raise_custom_pydantic_errors(
                error_type: str, error_message: str, value: str
            ):
                warnings.warn(
                    f"'error': {error_message} 'input_provided': {value}",
                    FutureWarning,
                    stacklevel=3,
                )
                raise PydanticCustomError(error_type, error_message)

            if "\n" in value:
                _log_and_raise_custom_pydantic_errors(
                    "single_line", error_messages["single_line"], value
                )
            elif not value or not value[0].isalnum() or not value.endswith("."):
                _log_and_raise_custom_pydantic_errors(
                    "format_error", error_messages["format_error"], value
                )
            elif len(value) > MAX_LENGTH_PRIMARY_LABEL:
                excess_length = len(value) - MAX_LENGTH_PRIMARY_LABEL
                err_msg = f"{error_messages['length_error']} {excess_length} characters"
                _log_and_raise_custom_pydantic_errors("length_error", err_msg, value)

        except PydanticCustomError as e:
            warnings.warn(
                f"Future ValidationError encountered. This current warning will become "
                f"an error in a future release. {e}",
                FutureWarning,
                stacklevel=2,
            )

        return value

    @field_validator("apiVersion", mode="before")
    @classmethod
    def _validate_apiVersion(cls, value: str) -> str:
        """Validate input for the 'apiVersion' field.

        Ensure GeoIPS-prefixed API versions contain a '/' separator between
        the package name and version (e.g. 'geoips/v1').

        Parameters
        ----------
        value : str
            The input string representing the API version.

        Returns
        -------
        str
            The validated API version string.

        Raises
        ------
        ValueError
            If the value does not contain '/v' to indicate a version.
        """
        if "/v" not in value:
            raise ValueError(
                f"'{value}' must contain package name, separator /, and version name"
            )
        return value
