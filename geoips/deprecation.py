# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""GeoIPS deprecation helpers."""

import functools
from typing import Annotated, Any, Callable, Literal, Self
import warnings

import deprecate as pydeprecate
from deprecate import TargetMode  # Imported separately to expose under geoips namespace
from pydantic import (
    AliasChoices,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    HttpUrl,
    ValidationError,
)
from pydantic_core.core_schema import FieldValidationInfo
from pydantic_extra_types.semantic_version import SemanticVersion
import geoips_yaml_utils as yaml

from geoips.constants import (
    MAX_LENGTH_COMPONENT_NAME,
    MAX_LENGTH_PRIMARY_LABEL,
    MAX_LENGTH_REPLACEMENT_MESSAGE,
)


class GeoipsDeprecationMessage(BaseModel):
    """Validation model for standard GeoIPS deprecation string.

    Notes
    -----
    This intentionally relies directly upon Pydantic's ``BaseModel`` rather than
    GeoIPS's ``CoreBaseModel`` to let ``CoreBaseModel`` rely upon this and its
    accompanying deprecation tooling.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        frozen=True,
    )

    name: str | None = Field(
        default=None,
        validation_alias=AliasChoices("Entity/Behavior", "Entity", "Behavior"),
        max_length=MAX_LENGTH_PRIMARY_LABEL,
        description=(
            "A short, user-facing title or description of the entity or behavior being"
            "deprecated, as displayed in docs and warning messages. (Most useful when"
            "deprecating some functionality whose name in the Python API may be "
            "private or otherwise unhelpful to the user or developer encountering the "
            "deprecation.)"
        ),
    )
    component: Annotated[
        str,
        Field(
            alias="Component",
            max_length=MAX_LENGTH_COMPONENT_NAME,
            description=(
                "The GeoIPS component containing the deprecated entity or behavior."
            ),
        ),
    ]
    reference_issue: Annotated[
        HttpUrl,
        Field(
            alias="Reference Issue",
            description=(
                "URL of the canonical issue tracking this deprecation on GitHub (or "
                "other development platform), providing additional information and "
                "ensuring traceability."
            ),
        ),
    ]
    deprecated_in: Annotated[
        SemanticVersion,
        Field(
            alias="Deprecated In",
            description=(
                "The version in which this functionality is officially deprecated and "
                "begins emitting a deprecation warning."
            ),
        ),
    ]
    remove_in: SemanticVersion | Literal["Conditional (see issue)"] | None = Field(
        default=None,
        alias="Removal In",
        description=(
            "The version in which this deprecated funtionality is scheduled for "
            "removal and to raise an error instead of emitting a warning."
        ),
    )
    replacement: str | None = Field(
        default=None,
        alias="Replacement",
        max_length=MAX_LENGTH_REPLACEMENT_MESSAGE,
        description=(
            "A short description of the recommended alternative to the deprecated "
            "functionality. This may reference a migration guide located at a given "
            "URL if necessary."
        ),
    )

    @field_validator("remove_in")
    def verify_removal_in_after_deprecated_in(
        cls,
        removal_in: SemanticVersion | Literal["Conditional (see issue)"] | None,
        info: FieldValidationInfo,
    ):
        """Ensure Removal In, if set to a version, is later than Deprecated In."""
        if (
            isinstance(removal_in, SemanticVersion)
            and removal_in <= info.data["deprecated_in"]
        ):
            raise ValueError(
                "Removal In version cannot be before or equal to Deprecated In version."
            )
        return removal_in

    @classmethod
    def parse_message(cls, message: str) -> Self:
        """Parse YAML-formatted text string into the data model.

        Parameters
        ----------
        message : str
            The YAML-formatted deprecation message string

        Returns
        -------
        GeoipsDeprecationMessage
            The validated deprecation message model

        """
        return cls.model_validate(yaml.safe_load(message))

    def to_string(self, for_pydeprecate: bool = False) -> str:
        """Reassemble message contents into a sentence-style single-line string.

        Parameters
        ----------
        for_pydeprecate : bool, optional
            Use ``%(argument)s``-style format statements, as used by PyDeprecate, where
            appropriate to include deprecation arguments. Defaults to False.

        Returns
        -------
        str
            The reformatted single-line deprecation message string
        """
        # Start with the name (name field, if present, otherwise pydeprecate's template,
        # and finally, in absense of a name, a generic reference).
        if isinstance(self.name, str):
            message = self.name
        elif for_pydeprecate:
            message = "`%(source_name)s`"
        else:
            message = "This"
        # Always include Component reference and "is deprecated"
        message += f" (Component: {self.component}) is deprecated as of "
        message += "v%(deprecated_in)s" if for_pydeprecate else f"v{self.deprecated_in}"
        if not self.remove_in or str(self.remove_in).startswith("Conditional"):
            message += ". "
        elif for_pydeprecate:
            message += ", and will be removed in v%(remove_in)s. "
        else:
            message += f", and will be removed in v{self.remove_in}. "
        if self.replacement:
            # If we have a replacement field, include it, prefaced.
            message += f"Replacement/Migration Instructions: {self.replacement}. "
        if "existing" not in str(self.reference_issue).lower():
            # Note that this portion is only omitted in the case of no proper
            # deprecation issue existing yet, which we denote as a filler URL containing
            # the substring "existing", which no real issue ought to have.
            message += f"See {self.reference_issue} for more information."
        return message.strip()


def _maybe_reformat_standard_message(message: str) -> str:
    """Attempt to reformat a standard deprecation message, with graceful fallbacks."""
    if "\n" not in message:
        # If no newlines, leave unchanged
        return message
    try:
        # Attempt to parse using our model
        return GeoipsDeprecationMessage.parse_message(message).to_string()
    except ValidationError:
        # If it doesn't meet our model, then just collapse whitespace and newlines
        return " ".join(line.strip() for line in message.splitlines() if line.strip())


class GeoipsDeprecationWarning(DeprecationWarning):
    """GeoIPS-specific DeprecationWarning.

    For performance and implementation complexity reasons, we do not inspect a full
    stack trace here to inject additional run-time information—we instead rely upon
    Python's default output behavior around warnings (file name, line number, etc.), and
    if template-substition is needed, we parse through our wrappers of PyDeprecation
    prior to hitting this warning subclass.
    """

    def __init__(self, message: str) -> None:
        """We expect multiline formatted messages; parse them or fall through."""
        super().__init__(_maybe_reformat_standard_message(message))


class GeoipsPendingDeprecationWarning(PendingDeprecationWarning):
    """GeoIPS-specific PendingDeprecationWarning.

    For performance and implementation complexity reasons, we do not inspect a full
    stack trace here to inject additional run-time information—we instead rely upon
    Python's default output behavior around warnings (file name, line number, etc.), and
    if template-substition is needed, we parse through our wrappers of PyDeprecation
    prior to hitting this warning subclass.
    """

    def __init__(self, message: str) -> None:
        """We expect multiline formatted messages; parse them or fall through."""
        super().__init__(_maybe_reformat_standard_message(message))


# Define our callable streams for pydeprecate
deprecation_warning = functools.partial(
    warnings.warn, category=GeoipsDeprecationWarning
)
pending_deprecation_warning = functools.partial(
    warnings.warn, category=GeoipsPendingDeprecationWarning
)


def _parse_for_pydeprecate(
    message: str, include_docstring_args: bool = True, **kwargs
) -> dict[str, Any]:
    """Update PyDeprecate kwargs from a standard GeoIPS deprecation message."""
    # Grab message contents
    contents = GeoipsDeprecationMessage.parse_message(message)

    # Set deprecation lifecycle arguments
    for parsed_kwarg in ("deprecated_in", "remove_in"):
        if getattr(contents, parsed_kwarg, None):
            kwargs[parsed_kwarg] = str(getattr(contents, parsed_kwarg))

    # Set custom message
    if "message_template" in kwargs:
        warnings.warn(
            (
                "GeoIPS deprecation utils overwrite the PyDeprecate "
                "`message_template`; all relevant information should be included in "
                "the standard warning message YAML-formatted string."
            ),
            UserWarning,
        )
    kwargs["message_template"] = contents.to_string(for_pydeprecate=True)

    # Set geoips defaults, if not overwritten
    if "stream" not in kwargs:
        kwargs["stream"] = deprecation_warning
    if include_docstring_args:
        if "update_docstring" not in kwargs:
            kwargs["update_docstring"] = True
        if "docstring_style" not in kwargs:
            kwargs["docstring_style"] = "rst"

    return kwargs


def deprecate_module(message: str, name: str | None = None, **kwargs) -> None:
    r"""Deprecate the specified module.

    This is a wrapper of PyDeprecate's ``deprecated_module``, parsing the standard
    GeoIPS deprecation message string and setting GeoIPS defaults.

    Parameters
    ----------
    message : str
        The YAML-formatted message string
    name : str, optional
        The module name, typically as given by ``__name__``
    \*\*kwargs
        Keyword arguments passed on to PyDeprecate.
    """
    kwargs = _parse_for_pydeprecate(message, include_docstring_args=False, **kwargs)
    return pydeprecate.deprecated_module(name, **kwargs)


def deprecate_callable(message: str | None = None, **kwargs) -> Callable:
    r"""Deprecate the decorated callable.

    This is a wrapper of PyDeprecate's ``deprecated``, parsing the standard GeoIPS
    deprecation message string and setting GeoIPS defaults. This should be placed
    *after* the PEP 702 `@deprecated` decorator, if used (be sure to set
    ``category=None`` in that decorator, to not issue duplicate warnings).

    Parameters
    ----------
    message : str, optional
        The YAML-formatted message string. This is usually left empty, and parsed
        instead from the ``__deprecated__`` attribute, as attached by the PEP 702
        ``@deprecated`` decorator.
    \*\*kwargs
        Keyword arguments passed on to PyDeprecate.

    Notes
    -----
    TODO: Consider removing the ``message`` argument and instead requiring the
    preferred pattern of following after the PEP 702 deprecation.
    """  # noqa: D202

    # Annotating as "Any", since PyDeprecate annotates with a private type
    def decorator(func: Callable) -> Any:
        nonlocal message, kwargs
        if not message and getattr(func, "__deprecated__", None):
            message = func.__deprecated__
        kwargs = _parse_for_pydeprecate(message, **kwargs)
        return pydeprecate.deprecated(**kwargs)(func)

    return decorator


def deprecate_argument(message: str, **kwargs) -> Callable:
    r"""Deprecate a particular argument name on the decorated callable.

    This is a wrapper of PyDeprecate's ``deprecated``, parsing the standard GeoIPS
    deprecation message string and setting GeoIPS defaults.

    Parameters
    ----------
    message : str
        The YAML-formatted message string.
    \*\*kwargs
        Keyword arguments passed on to PyDeprecate. ``args_mapping`` must be included.

    Notes
    -----
    ``args_mapping`` is set as ``{"old": "new"}`` for renames, ``{"old": None}`` to
    drop.
    TODO: Consider validating here that ``args_mapping`` is provided as a keyword
    argument, rather than letting it raise from PyDeprecate.
    """
    kwargs = _parse_for_pydeprecate(message, **kwargs)
    return pydeprecate.deprecated(target=TargetMode.ARGS_REMAP, **kwargs)


def deprecate_instance(obj: Any, message: str, **kwargs) -> Any:
    r"""Deprecate the specified instance of an object.

    This is a wrapper of PyDeprecate's ``deprecated_instance``, parsing the standard
    GeoIPS deprecation message string and setting GeoIPS defaults.

    Parameters
    ----------
    obj
        The particular Python object whose usage is to be deprecated
    message : str
        The YAML-formatted message string
    \*\*kwargs
        Keyword arguments passed on to PyDeprecate.
    """
    kwargs = _parse_for_pydeprecate(message, include_docstring_args=False, **kwargs)
    return pydeprecate.deprecated_instance(obj, **kwargs)


def deprecate_class(message: str | None = None, **kwargs) -> Callable:
    r"""Deprecate the decorated class.

    This is a wrapper of PyDeprecate's ``deprecated_class``, parsing the standard
    GeoIPS deprecation message string and setting GeoIPS defaults. This should be
    placed *after* the PEP 702 ``@deprecated`` decorator, if used (be sure to set
    ``category=None`` in that decorator, to not issue duplicate warnings).

    Parameters
    ----------
    message : str, optional
        The YAML-formatted message string. This is usually left empty, and parsed
        instead from the ``__deprecated__`` attribute, as attached by the PEP 702
        ``@deprecated`` decorator.
    \*\*kwargs
        Keyword arguments passed on to PyDeprecate.

    Notes
    -----
    TODO: Consider removing the ``message`` argument and instead requiring the preferred
    pattern of following after the PEP 702 deprecation.
    """  # noqa: D202

    # Annotating as "Any", since PyDeprecate annotates with a private type
    def decorator(cls: Any) -> Any:
        nonlocal message, kwargs
        if not message and getattr(cls, "__deprecated__", None):
            message = cls.__deprecated__
        kwargs = _parse_for_pydeprecate(message, **kwargs)
        return pydeprecate.deprecated_class(**kwargs)(cls)

    return decorator
