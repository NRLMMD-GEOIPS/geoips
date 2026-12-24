"""Unit test module for dynamic sector plugins.

Tests their base plugin class, interface, and their pydantic arguments model used
inside workflow plugins.
"""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from geoips.interfaces.yaml_based.dynamic_sectors import (
    dynamic_sectors,
)
from geoips.pydantic_models.v1.dynamic_sectors import DynamicSectorArgumentsModel

#############################################
# START Test Dynamic Sector Arguments Model #
#############################################

good_arguments_model = {
    "sector_metadata_generator": "bdeck_parser",
    "trackfiles": [__file__],
    "closest_available": False,
}

# Not testing closest available as it can be omitted, and if supplied, pydantic does
# type checking.
bad_trackfiles = {
    "sector_metadata_generator": "bdeck_parser",
    "trackfiles": dynamic_sectors,
    "closest_available": False,
}

bad_smg = {
    "sector_metadata_generator": "hoopla",
    "trackfiles": [__file__],
    "closest_available": False,
}


def gen_id_args_model(args):
    """Generate IDs for argument model tests."""
    return "-".join([str(val) for val in list(args.values())])


@pytest.mark.parametrize(
    "arguments", [args for args in [bad_trackfiles, bad_smg]], ids=gen_id_args_model
)
def test_bad_arguments(arguments):
    """Assert that the input arguments model fails."""
    with pytest.raises((ValueError, FileNotFoundError)):
        DynamicSectorArgumentsModel(**arguments)


@pytest.mark.parametrize("arguments", [good_arguments_model], ids=gen_id_args_model)
def test_good_arguments(arguments):
    """Assert that the input arguments model passes."""
    assert DynamicSectorArgumentsModel(**arguments)


###########################################
# END Test Dynamic Sector Arguments Model #
###########################################

######################################
# START Test DynamicSectorPluginBase #
######################################


@pytest.fixture
def plugin():
    """Return a minimally initialized DynamicSectorPluginBase instance."""
    instance = dynamic_sectors.get_plugin("tc_web")
    instance.trackfiles = ["trackfile1.dat", "trackfile2.dat"]
    instance.smg = "test_smg"
    instance.closest_available = False
    return instance


@pytest.fixture
def area_definition():
    """Return a mock area definition."""
    return SimpleNamespace(
        area_id="test_area",
        area_extent=(-100, -50, 100, 50),
        shape=(100, 200),
        width=200,
        height=100,
        proj_dict={"proj": "longlat"},
        sector_info={},
    )


@pytest.fixture
def reader_data():
    """Return mock reader data with start and end datetimes."""
    return SimpleNamespace(
        start_datetime="2024-01-01T00:00:00",
        end_datetime="2024-01-01T01:00:00",
    )


class TestDynamicSectorPluginBase:
    """Tests for DynamicSectorPluginBase."""

    def test_get_area_definition(
        self, plugin, area_definition, reader_data, monkeypatch
    ):
        """Test retrieving an area definition from trackfiles."""
        mock_get_area_defs = Mock(return_value=[area_definition])

        monkeypatch.setattr(
            "geoips.sector_utils.utils.get_trackfile_area_defs",
            mock_get_area_defs,
        )

        result = plugin.get_area_definition(reader_data)

        assert result is area_definition

        mock_get_area_defs.assert_called_once_with(
            trackfiles=plugin.trackfiles,
            trackfile_parser=plugin.smg,
            tc_spec_template=plugin.name,
            start_datetime=reader_data.start_datetime,
            end_datetime=reader_data.end_datetime,
            closest_available=plugin.closest_available,
        )

    def test_get_area_definition_caches_result(
        self, plugin, area_definition, reader_data, monkeypatch
    ):
        """Test that the area definition is only retrieved once."""
        mock_get_area_defs = Mock(return_value=[area_definition])

        monkeypatch.setattr(
            "geoips.sector_utils.utils.get_trackfile_area_defs",
            mock_get_area_defs,
        )

        first_result = plugin.get_area_definition(reader_data)
        second_result = plugin.get_area_definition(reader_data)

        assert first_result is area_definition
        assert second_result is area_definition
        mock_get_area_defs.assert_called_once()

    def test_call(self, plugin, area_definition, reader_data):
        """Test generating a DataTree from an area definition."""
        data = SimpleNamespace(reader=reader_data)

        plugin.get_area_definition = Mock(return_value=area_definition)
        plugin.get = Mock(return_value={})

        result = plugin.call(
            data=data,
            sector_metadata_generator="test_smg",
            trackfiles=["test_trackfile.dat"],
        )

        assert result.name == plugin.name

        attrs = result.ds.attrs

        assert attrs["area_id"] == area_definition.area_id
        assert attrs["area_extent"] == area_definition.area_extent
        assert attrs["shape"] == area_definition.shape
        assert attrs["width"] == area_definition.width
        assert attrs["height"] == area_definition.height
        assert attrs["proj_dict"] == str(area_definition.proj_dict)
        assert attrs["area_definition"] is area_definition
        assert attrs["plugin_kind"] == "dynamic_sector"
        assert attrs["output_key"] == "area_def"

        assert plugin.smg == "test_smg"
        assert plugin.trackfiles == ["test_trackfile.dat"]
        assert plugin.closest_available is False

        plugin.get_area_definition.assert_called_once_with(reader_data)

    def test_call_with_closest_available(self, plugin, area_definition, reader_data):
        """Test call with closest_available enabled."""
        data = SimpleNamespace(reader=reader_data)

        plugin.get_area_definition = Mock(return_value=area_definition)
        plugin.get = Mock(return_value={})

        plugin.call(
            data=data,
            sector_metadata_generator="test_smg",
            trackfiles=["test_trackfile.dat"],
            closest_available=True,
        )

        assert plugin.closest_available is True

    def test_call_with_region_metadata(self, plugin, area_definition, reader_data):
        """Test that region metadata is copied to the area definition."""
        data = SimpleNamespace(reader=reader_data)

        region = {
            "region_name": "test_region",
            "description": "Test region",
        }

        plugin.get_area_definition = Mock(return_value=area_definition)
        plugin.get = Mock(return_value={"region": region})

        plugin.call(
            data=data,
            sector_metadata_generator="test_smg",
            trackfiles=["test_trackfile.dat"],
        )

        assert area_definition.sector_info == region

    def test_call_without_region_metadata(self, plugin, area_definition, reader_data):
        """Test that missing region metadata does not modify sector_info."""
        original_sector_info = {"existing": "metadata"}
        area_definition.sector_info = original_sector_info.copy()

        data = SimpleNamespace(reader=reader_data)

        plugin.get_area_definition = Mock(return_value=area_definition)
        plugin.get = Mock(return_value={})

        plugin.call(
            data=data,
            sector_metadata_generator="test_smg",
            trackfiles=["test_trackfile.dat"],
        )

        assert area_definition.sector_info == original_sector_info

    def test_call_with_missing_area_attributes(self, plugin, reader_data):
        """Test default values when optional area attributes are missing."""
        area_definition = SimpleNamespace()
        data = SimpleNamespace(reader=reader_data)

        plugin.get_area_definition = Mock(return_value=area_definition)
        plugin.get = Mock(return_value={})

        result = plugin.call(
            data=data,
            sector_metadata_generator="test_smg",
            trackfiles=["test_trackfile.dat"],
        )

        attrs = result.ds.attrs

        assert attrs["area_id"] == plugin.name
        assert attrs["area_extent"] is None
        assert attrs["shape"] is None
        assert attrs["width"] is None
        assert attrs["height"] is None
        assert attrs["proj_dict"] == "{}"

    def test_call_delegates_to_call(self, plugin):
        """Test that __call__ delegates to call with the correct arguments."""
        expected_result = Mock()
        plugin.call = Mock(return_value=expected_result)

        data = Mock()
        trackfiles = ["trackfile1.dat"]

        result = plugin(
            data=data,
            sector_metadata_generator="test_smg",
            trackfiles=trackfiles,
            closest_available=True,
            additional_arg="test",
        )

        assert result is expected_result

        plugin.call.assert_called_once_with(
            data=data,
            sector_metadata_generator="test_smg",
            trackfiles=trackfiles,
            closest_available=True,
            additional_arg="test",
        )


####################################
# END Test DynamicSectorPluginBase #
####################################
