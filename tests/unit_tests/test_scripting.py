# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Unit tests for the public GeoIPS scripting helpers.

TODO: This will require substantial updating with the upcoming
accessor/scripting/invocation refactor.
"""

import geoips.utils.scripting._shared as scripting


def test_initialize_script_tree_public_helper():
    """Test the public scripting initializer creates a script DataTree."""
    tree = scripting.initialize_script_tree("test_script", retention_policy="keep_all")

    assert tree.name == "test_script"
    assert tree.attrs["execution_mode"] == "script"
    assert tree.attrs["retention_policy"] == "keep_all"


def test_initialize_script_tree_docstring_describes_plugin_calls():
    """Test public initializer docstring describes plugin-call usage."""
    assert "data" in scripting.initialize_script_tree.__doc__
    assert "execution_mode" in scripting.initialize_script_tree.__doc__
    assert "step_id" in scripting.initialize_script_tree.__doc__


def test_retention_policies_public_constant():
    """Test supported retention policies are available from scripting API."""
    import geoips.scripting

    assert geoips.scripting.RETENTION_POLICIES == (
        scripting.RetentionPolicy.keep_all,
        scripting.RetentionPolicy.metadata_only,
        scripting.RetentionPolicy.current_only,
    )


def test_retention_policy_enum_public():
    """Test retention policy enum is available from scripting API."""
    assert scripting.RetentionPolicy.metadata_only == "metadata_only"
    assert "attrs only" in scripting.RetentionPolicy.metadata_only.__doc__


def test_internal_validation_helper_not_public():
    """Test low-level validation helper is not part of public scripting API."""
    assert not hasattr(scripting, "validate_retention_policy")


def test_current_data_helpers_public():
    """Test current data helpers are available from scripting API."""
    assert hasattr(scripting, "get_current_data")
    assert hasattr(scripting, "get_output_products")
    assert hasattr(scripting, "add_data_step")
    assert hasattr(scripting, "attach_plugin_result")
