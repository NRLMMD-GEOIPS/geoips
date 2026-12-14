# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Tests for BaseClassPlugin DataTree wrapping via the public ``plugin()`` call.

Calling ``plugin(...)`` routes through ``__call__`` -> ``_invoke``, so these
tests exercise the ``_invoke`` wrapping/conversion behavior through the public
interface rather than calling ``_invoke`` directly.
"""

import numpy as np
import xarray as xr

from geoips.interfaces.class_based_plugin import BaseClassPlugin
from geoips.interfaces.class_based.readers import BaseReaderPlugin
from geoips.scripting import RetentionPolicy, initialize_script_tree
from geoips.utils.types.script_datatree import attach_plugin_result


class _FakeLegacyPlugin(BaseClassPlugin):
    """Simulates a legacy plugin with ``data_tree=False``."""

    interface = "algorithms"
    family = "test"
    name = "fake_legacy"
    data_tree = False

    def call(self, data=None, **kwargs):
        return data


class _FakeNativePlugin(BaseClassPlugin):
    """Simulates a DataTree-native plugin with ``data_tree=True``."""

    interface = "algorithms"
    family = "test"
    name = "fake_dt"
    data_tree = True

    def call(self, data=None, **kwargs):
        return data


class TestInvokeWrapping:
    """Tests for DataTree conversion when calling ``plugin()``."""

    def test_reader_path_no_wrapping(self):
        """Verify data=None path calls call with just args."""
        plugin = _FakeLegacyPlugin()
        result = plugin(data=None)
        assert result is None

    def test_legacy_unwraps_datatree_to_dataset(self):
        """Verify ``data_tree=False`` unwraps DataTree input to native object."""
        ds = xr.Dataset({"var": ("x", [1, 2, 3])})
        dt = xr.DataTree.from_dict({"/": ds})

        plugin = _FakeLegacyPlugin()
        result = plugin(data=dt, _obp_initiated=True)
        assert isinstance(result, xr.DataTree)
        assert result.ds is not None
        assert "var" in result.ds
        assert (result.ds["var"].values == [1, 2, 3]).all()

    def test_legacy_rewraps_output(self):
        """Verify ``data_tree=False`` rewraps non-DataTree output."""

        class _ProducesDataset(_FakeLegacyPlugin):
            def call(self, data, **kwargs):
                return xr.Dataset({"out": ("x", [10, 20])})

        plugin = _ProducesDataset()
        result = plugin(data=xr.DataTree(), _obp_initiated=True)
        assert isinstance(result, xr.DataTree)
        assert result.ds is not None
        assert "out" in result.ds
        assert (result.ds["out"].values == [10, 20]).all()

    def test_datatree_native_skips_conversion(self):
        """Verify ``data_tree=True`` DataTree passes through unchanged."""
        from geoips.utils.types.datatree_ditto import DataTreeDitto

        ds = xr.Dataset({"var": ("x", [1, 2])})
        dt = DataTreeDitto(ds)

        plugin = _FakeNativePlugin()
        result = plugin(data=dt)
        assert isinstance(result, xr.DataTree)
        assert result.ds is not None
        assert "var" in result.ds
        assert (result.ds["var"].values == [1, 2]).all()

    def test_datatree_ditto_roundtrip(self):
        """Verify DataTreeDitto round-trips numpy through legacy plugin."""
        from geoips.utils.types.datatree_ditto import DataTreeDitto

        arr = np.array([[1.0, 2.0], [3.0, 4.0]])
        dt = DataTreeDitto(arr)

        class _NumpyAlgPlugin(_FakeLegacyPlugin):
            def call(self, data, **kwargs):
                assert isinstance(data, np.ndarray)
                return data * 2

        plugin = _NumpyAlgPlugin()
        result = plugin(data=dt, _obp_initiated=True)
        assert isinstance(result, xr.DataTree)
        assert result.ds is not None
        assert (result.ds["data"].values == np.array([[2.0, 4.0], [6.0, 8.0]])).all()

    def test_numpy_family_output_keeps_latitude_longitude(self):
        """Verify lat/lon survive ``numpy_to_dataset`` output conversion."""
        from geoips.interfaces import algorithms
        from geoips.utils.types.datatree_ditto import DataTreeDitto

        lat = np.array([[10.0, 10.0], [20.0, 20.0]])
        lon = np.array([[1.0, 2.0], [1.0, 2.0]])
        ds = xr.Dataset(
            {"B14BT": (("y", "x"), np.array([[250.0, 260.0], [270.0, 280.0]]))},
            coords={"latitude": (("y", "x"), lat), "longitude": (("y", "x"), lon)},
        )

        plugin = algorithms.get_plugin("single_channel", rebuild_registries=False)
        result = plugin(data=DataTreeDitto(ds), _obp_initiated=True).ds

        assert set(result.data_vars) == {"data"}
        np.testing.assert_array_equal(result["latitude"].values, lat)
        np.testing.assert_array_equal(result["longitude"].values, lon)
        assert result["latitude"].dims == result["data"].dims


class TestPositionalDataRouting:
    """`_invoke` only drops positional data when it collides with a kwarg."""

    def test_leading_non_data_positional_still_receives_data(self):
        """A plugin whose first param is not ``data`` still gets it positionally."""

        class _XarrayObjPlugin(_FakeLegacyPlugin):
            def call(self, xarray_obj, **kwargs):
                # No ``xarray_obj`` kwarg is supplied, so the injected data must
                # arrive here positionally.
                return xarray_obj

        ds = xr.Dataset({"var": ("x", [1, 2, 3])})
        dt = xr.DataTree.from_dict({"/": ds})
        result = _XarrayObjPlugin()(data=dt, _obp_initiated=True)
        assert isinstance(result, xr.DataTree)
        assert "var" in result.ds

    def test_leading_positional_collision_drops_data(self):
        """When the first param is already a kwarg, positional data is dropped."""

        class _RangePlugin(_FakeNativePlugin):
            def call(self, data_range=None, **kwargs):
                return xr.Dataset(attrs={"data_range": list(data_range)})

        dt = xr.DataTree(name="multi_input")
        # No "multiple values for argument 'data_range'" error, and the kwarg
        # (not the positional tree) supplies the value. ``data_tree=True`` so the
        # raw Dataset passes through _post_call unchanged.
        result = _RangePlugin()(data=dt, data_range=[0, 100], _obp_initiated=True)
        assert result.attrs["data_range"] == [0, 100]

    def test_keyword_only_leading_signature_drops_data(self):
        """A keyword-only-leading ``call`` never receives positional data."""

        class _KwOnlyPlugin(_FakeNativePlugin):
            def call(self, *, fnames=None, **kwargs):
                return xr.Dataset(attrs={"fnames": list(fnames or [])})

        dt = xr.DataTree(name="multi_input")
        # Would raise "takes 0 positional arguments" if data were passed
        # positionally; instead it is dropped and fnames arrives by keyword.
        result = _KwOnlyPlugin()(data=dt, fnames=["a.nc"], _obp_initiated=True)
        assert result.attrs["fnames"] == ["a.nc"]


class TestConduitKwargExtraction:
    """Tests for extracting conduit kwargs from upstream DataTree children."""

    @staticmethod
    def _filename_formatter_node(output_filenames):
        """Return a filename formatter node for conduit extraction tests."""
        return xr.DataTree(
            xr.Dataset(
                attrs={
                    "plugin_kind": "filename_formatter",
                    "output_filenames": output_filenames,
                }
            )
        )

    def test_later_conduit_value_replaces_earlier_value(self):
        """Later upstream conduit values replace earlier conduit values."""
        data = xr.DataTree(name="multi_input")
        data["first_formatter"] = self._filename_formatter_node(["first.png"])
        data["second_formatter"] = self._filename_formatter_node(["second.png"])

        kwargs = BaseClassPlugin._extract_child_kwargs(data, {})

        assert kwargs["output_filenames"] == ["second.png"]

    def test_explicit_kwarg_wins_over_conduit_values(self):
        """Explicit kwargs are not replaced by conduit-extracted values."""
        data = xr.DataTree(name="multi_input")
        data["first_formatter"] = self._filename_formatter_node(["first.png"])
        data["second_formatter"] = self._filename_formatter_node(["second.png"])

        kwargs = BaseClassPlugin._extract_child_kwargs(
            data, {"output_filenames": ["explicit.png"]}
        )

        assert kwargs["output_filenames"] == ["explicit.png"]

    def test_manual_step_feeds_xarray_obj(self):
        """Manual data steps can feed downstream xarray_obj inputs."""
        data = xr.DataTree(name="multi_input")
        data["read_data"] = xr.DataTree(
            xr.Dataset(
                {"data": ("x", [1, 2, 3])},
                attrs={"plugin_kind": "reader"},
            )
        )
        data["calculate_difference"] = xr.DataTree(
            xr.Dataset(
                {"data": ("x", [10, 20, 30])},
                attrs={"plugin_kind": "manual"},
            )
        )

        kwargs = BaseClassPlugin._extract_child_kwargs(data, {})

        assert kwargs["xarray_obj"]["data"].values.tolist() == [10, 20, 30]


class TestScriptModeInvocation:
    """Tests for direct plugin calls using initialized script DataTrees."""

    def test_script_tree_infers_obp_mode_and_attaches_result(self):
        """A script tree activates OBP behavior without `_obp_initiated=True`."""

        class _ScriptAlgorithm(_FakeLegacyPlugin):
            name = "script_algorithm"

            def call(self, xarray_obj=None, **kwargs):
                assert "step_id" not in kwargs
                return xarray_obj.assign(result=xarray_obj["input"] + 1)

        tree = initialize_script_tree("test_script", RetentionPolicy.keep_all)
        attach_plugin_result(
            tree,
            xr.Dataset({"input": ("x", [1, 2, 3])}),
            step_id="read_data",
            plugin_kind="reader",
            plugin_name="fake_reader",
        )

        result = _ScriptAlgorithm()(data=tree, step_id="apply_algorithm")

        assert result is tree
        assert "apply_algorithm" in tree.children
        assert tree["apply_algorithm"].attrs["plugin_kind"] == "algorithm"
        assert tree["apply_algorithm"].attrs["plugin_name"] == "script_algorithm"
        assert tree["apply_algorithm"].ds["result"].values.tolist() == [2, 3, 4]

    def test_script_tree_uses_plugin_name_when_step_id_is_omitted(self):
        """Script calls fall back to plugin name when no step id is supplied."""

        class _NamedScriptAlgorithm(_FakeLegacyPlugin):
            name = "named_script_algorithm"

            def call(self, xarray_obj=None, **kwargs):
                return xarray_obj

        tree = initialize_script_tree("test_script", RetentionPolicy.keep_all)
        attach_plugin_result(
            tree,
            xr.Dataset({"input": ("x", [1, 2, 3])}),
            step_id="read_data",
            plugin_kind="reader",
            plugin_name="fake_reader",
        )

        _NamedScriptAlgorithm()(data=tree)

        assert "named_script_algorithm" in tree.children


class _FakeLegacyReader(BaseReaderPlugin):
    """A legacy (``data_tree=False``) reader whose ``call`` rejects ``data``."""

    interface = "readers"
    family = "test"
    name = "fake_legacy_reader"
    data_tree = False

    def call(self, fnames=None, **kwargs):
        # Legacy readers read solely from fnames; the injected tree must have
        # been stripped in _pre_call so it never arrives as `data`.
        assert "data" not in kwargs
        return {
            "METADATA": xr.Dataset(attrs={"source_name": "test"}),
            "DATA": xr.Dataset({"var": ("x", [1, 2, 3])}),
        }


class _FakeNativeReader(BaseReaderPlugin):
    """A DataTree-native (``data_tree=True``) reader that keeps injected data."""

    interface = "readers"
    family = "test"
    name = "fake_native_reader"
    data_tree = True

    def call(self, data=None, fnames=None, **kwargs):
        return data


class TestReaderDataStripping:
    """OBP reader input handling based on the ``data_tree`` capability flag."""

    def test_legacy_reader_script_mode_attaches_result(self):
        """A legacy reader script call attaches its result to the script tree."""
        plugin = _FakeLegacyReader()
        tree = initialize_script_tree("test_script", RetentionPolicy.keep_all)

        result = plugin(data=tree, fnames=["a.nc"], step_id="read_data")

        assert result is tree
        assert "read_data" in tree.children
        assert tree["read_data"].attrs["plugin_kind"] == "reader"
        assert tree["read_data"].attrs["plugin_name"] == "fake_legacy_reader"
        assert "DATA" in tree["read_data"].children
        assert tree["read_data"]["DATA"].ds["var"].values.tolist() == [1, 2, 3]

    def test_legacy_reader_strips_injected_tree(self):
        """A ``data_tree=False`` reader drops the injected tree and reads fnames."""
        plugin = _FakeLegacyReader()
        injected = xr.DataTree(xr.Dataset({"up": ("x", [9, 9, 9])}), name="multi_input")
        result = plugin(data=injected, fnames=["a.nc"], _obp_initiated=True)
        assert isinstance(result, xr.DataTree)
        data_node = result["DATA"]
        assert "var" in data_node.ds
        assert (data_node.ds["var"].values == [1, 2, 3]).all()

    def test_legacy_reader_strips_empty_tree(self):
        """A top-level entry reader handed an empty DataTree still runs cleanly."""
        plugin = _FakeLegacyReader()
        empty = xr.DataTree(name="multi_input")
        result = plugin(data=empty, fnames=["a.nc"], _obp_initiated=True)
        assert isinstance(result, xr.DataTree)
        data_node = result["DATA"]
        assert "var" in data_node.ds

    def test_native_reader_keeps_injected_tree(self):
        """A ``data_tree=True`` reader receives the injected tree as data."""
        plugin = _FakeNativeReader()
        injected = xr.DataTree(xr.Dataset({"up": ("x", [9, 9, 9])}), name="multi_input")
        result = plugin(data=injected, fnames=["a.nc"], _obp_initiated=True)
        assert isinstance(result, xr.DataTree)
        assert "up" in result.ds
        assert (result.ds["up"].values == [9, 9, 9]).all()
