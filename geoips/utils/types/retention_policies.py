# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Manging data retention policies on processing DataTrees, particularly scripting."""

from enum import StrEnum


class RetentionPolicy(StrEnum):
    """Retention policies for OBP-style scripted plugin calls.

    Use these values when initializing a script DataTree or overriding
    retention behavior for a single scripted plugin call. Each enum member is
    string-like, so it can be compared with or serialized as its string value,
    but it also carries a short interactive description.

    Examples
    --------
    >>> from geoips.scripting import RetentionPolicy, create_script_tree
    >>> st = create_script_tree(
    ...     "abi_infrared_test",
    ...     retention_policy=RetentionPolicy.metadata_only,
    ... )
    >>> st.geoips.invoke(
    ...     reader_plugin,
    ...     filenames=fnames,
    ...     step_id="read_data",
    ... )

    String values such as ``"metadata_only"`` are also accepted for
    configuration-driven scripts.
    """

    def __new__(cls, value, description):
        """Create a string-like retention policy with a description."""
        obj = str.__new__(cls, value)
        obj._value_ = value
        obj.description = description
        return obj

    @property
    def __doc__(self):
        """Return the policy description for interactive help."""
        return self.description

    keep_all = (
        "keep_all",
        "Keep every plugin result intact. Useful for debugging, exploratory "
        "scripts, notebooks, and tests where intermediate data should remain "
        "available for inspection.",
    )
    metadata_only = (
        "metadata_only",
        "Keep the current plugin result intact, but reduce older results to "
        "attrs only. Useful for preserving provenance while reducing memory "
        "used by previous datasets.",
    )
    current_only = (
        "current_only",
        "Keep only the current plugin result and discard older step nodes. "
        "Useful for memory-sensitive processing where only the latest data "
        "product is needed.",
    )


RETENTION_POLICIES = tuple(RetentionPolicy)


def normalize_retention_policy(retention_policy):
    """Return a canonical retention policy from a string or RetentionPolicy.

    This internal helper lets user-facing functions accept either
    ``RetentionPolicy.metadata_only`` style values or equivalent string values
    such as ``"metadata_only"``.
    """
    try:
        return RetentionPolicy(retention_policy)
    except ValueError as resp:
        valid_policies = ", ".join(policy.value for policy in RETENTION_POLICIES)
        raise ValueError(
            f"Invalid retention policy {retention_policy!r}. "
            f"Expected one of: {valid_policies}."
        ) from resp


def validate_retention_policy(retention_policy):
    """Validate a script DataTree retention policy."""
    normalize_retention_policy(retention_policy)
