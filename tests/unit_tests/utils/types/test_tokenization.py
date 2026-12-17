# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Tests for dask-based step output tokenization."""

from datetime import datetime, timezone
from unittest.mock import patch

import dask.array as da
import matplotlib
import numpy as np
import pytest
import xarray as xr
from PIL import Image
from pyresample.geometry import AreaDefinition

from geoips.pydantic_models.v1.workflows import WorkflowTestTokensModel
from geoips.utils.types.tokenization import (
    DEFAULT_TOKEN_PRECISION,
    compute_token,
    compute_arguments_hash,
    compute_step_output_token,
    token_precision,
)

# Fixed result of compute_step_output_token(*_golden_case()). It must be the same
# on every machine and Python process; update it only on purpose.
GOLDEN_TOKEN = "dask:24f47c7539e2ffed68133e7f66d34bd0"


def _golden_case():
    x = np.linspace(0.0, 1.0, 7)
    tb = np.outer(x, x) * 300.0
    tb[0, 0] = np.nan
    times = np.datetime64("2020-09-18T19:50") + np.arange(7) * np.timedelta64(1, "m")
    ds = xr.Dataset(
        {
            "tb": (("y", "x"), tb, {"units": "K"}),
            "flag": (("y", "x"), (np.outer(x, x) > 0.5).astype("u1")),
        },
        coords={"time": ("y", times)},
        attrs={
            "platform_name": "goes-16",
            "channels": {"B13", "B14", "B15"},  # set order varies by process
            "start_datetime": datetime(2020, 9, 18, 19, 50),
            "start_time": "runtime value, excluded",
        },
    )
    tree = xr.DataTree(name="algo")
    tree["read"] = xr.DataTree(ds)
    return tree, "golden", "algorithm", {"a": 1.5, "b": [1, 2]}, {"read": "dask:0"}


class TestComputeToken:
    """Stability tests for the low-level token helper."""

    def test_same_objects_produce_same_token(self):
        """Identical inputs produce identical tokens."""
        t1 = compute_token("hello", 42)
        t2 = compute_token("hello", 42)
        assert t1 == t2
        assert t1.startswith("dask:")

    def test_different_objects_produce_different_token(self):
        """Distinct inputs produce distinct tokens."""
        t1 = compute_token("hello", 42)
        t2 = compute_token("hello", 43)
        assert t1 != t2


class TestComputeArgumentsHash:
    """Tests for argument-dict tokenization."""

    def test_identical_dicts_hash_identically(self):
        """Two dicts with the same content but different insertion orders."""
        args1 = {"a": 1, "b": 2}
        args2 = {"b": 2, "a": 1}
        assert compute_arguments_hash(args1) == compute_arguments_hash(args2)

    def test_different_values_produce_different_hash(self):
        """A different argument value changes the hash."""
        h1 = compute_arguments_hash({"variables": ["B14BT"]})
        h2 = compute_arguments_hash({"variables": ["B08BT"]})
        assert h1 != h2


class TestComputeStepOutputToken:
    """Tests for per-step output_token computation."""

    def test_same_output_produces_same_token(self):
        """Repeated calls with identical state produce identical tokens."""
        ds = xr.Dataset({"var": ("x", [1.0, 2.0, 3.0])})
        t1 = compute_step_output_token(
            ds,
            plugin_name="test",
            plugin_kind="reader",
            arguments={"chans": [1, 2]},
        )
        t2 = compute_step_output_token(
            ds,
            plugin_name="test",
            plugin_kind="reader",
            arguments={"chans": [1, 2]},
        )
        assert t1 == t2
        assert t1.startswith("dask:")

    def test_different_plugin_name_changes_token(self):
        """A different plugin name changes the token."""
        ds = xr.Dataset({"var": ("x", [1.0, 2.0])})
        t1 = compute_step_output_token(
            ds, plugin_name="reader_a", plugin_kind="reader", arguments={}
        )
        t2 = compute_step_output_token(
            ds, plugin_name="reader_b", plugin_kind="reader", arguments={}
        )
        assert t1 != t2

    def test_different_arguments_change_token(self):
        """A different arguments dict changes the token."""
        ds = xr.Dataset({"var": ("x", [1.0, 2.0])})
        t1 = compute_step_output_token(
            ds,
            plugin_name="alg",
            plugin_kind="algorithm",
            arguments={"radius_km": 300},
        )
        t2 = compute_step_output_token(
            ds,
            plugin_name="alg",
            plugin_kind="algorithm",
            arguments={"radius_km": 500},
        )
        assert t1 != t2

    def test_different_upstream_tokens_change_token(self):
        """Different upstream tokens propagate into the output token."""
        ds = xr.Dataset({"var": ("x", [1.0])})
        t1 = compute_step_output_token(
            ds,
            plugin_name="alg",
            plugin_kind="algorithm",
            arguments={},
            upstream_tokens={"reader": "dask:aaa"},
        )
        t2 = compute_step_output_token(
            ds,
            plugin_name="alg",
            plugin_kind="algorithm",
            arguments={},
            upstream_tokens={"reader": "dask:bbb"},
        )
        assert t1 != t2

    def test_numpy_array_tokenization(self):
        """Numpy arrays tokenize consistently."""
        arr = np.array([[1.0, 2.0], [3.0, 4.0]])
        t1 = compute_step_output_token(
            arr, plugin_name="np_plug", plugin_kind="algorithm", arguments={}
        )
        t2 = compute_step_output_token(
            arr, plugin_name="np_plug", plugin_kind="algorithm", arguments={}
        )
        assert t1 == t2

    def test_untokenizable_fallback(self):
        """Untokenizable types produce a sentinel string."""
        with patch(
            "geoips.utils.types.tokenization.compute_token",
            side_effect=TypeError("cannot tokenize"),
        ):
            token = compute_step_output_token(
                object(),
                plugin_name="p",
                plugin_kind="reader",
                arguments={},
            )
            assert token.startswith("untokenizable:")

    def test_unpicklable_object_is_untokenizable(self):
        """Objects without a tokenizer get a sentinel, never a random token."""
        token = compute_step_output_token(
            object(), plugin_name="p", plugin_kind="reader", arguments={}
        )
        assert token == "untokenizable:TokenizationError"


def _ds(values, **attrs):
    return xr.Dataset({"v": ("x", np.asarray(values, dtype=float))}, attrs=attrs)


class TestDeterministicTokens:
    """Tokens depend on content only, so they can be stored as goldens."""

    def test_golden_token(self):
        """The token of a fixed DataTree matches the stored value."""
        assert compute_step_output_token(*_golden_case()) == GOLDEN_TOKEN

    def test_runtime_attrs_and_attr_order_ignored(self):
        """Copied provenance attrs and attr order do not change the token."""
        upstream = _ds([1, 2], source_name="abi", start_time="t0", output_token="a")
        copied = _ds([1, 2], start_time="t1", gc_status="kept", source_name="abi")
        assert compute_token(upstream) == compute_token(copied)
        assert compute_token(upstream) != compute_token(_ds([1, 2], source_name="x"))

    def test_float_precision(self):
        """Noise below the precision is ignored; real changes are not."""
        base = np.linspace(-1.0, 1.0, 101)
        noisy = base * (1 + 1e-12)
        assert compute_token(base) == compute_token(noisy)
        assert compute_token(1.0) == compute_token(1.0 + 1e-12)
        assert compute_token(base) != compute_token(base * 1.001)
        assert compute_token(base, precision=None) != compute_token(
            noisy, precision=None
        )
        with pytest.raises(ValueError):
            compute_token(base, precision=16)

    def test_token_precision_sets_step_tokens(self):
        """token_precision() sets step output token precision inside its block."""
        base = np.array([1.0, 0.5, 0.25])

        def step(values):
            return compute_step_output_token(values, "alg", "algorithm", {})

        assert step(base) != step(base + 1e-5)
        with token_precision(3):
            assert step(base) == step(base + 1e-5)
        assert step(base) != step(base + 1e-5)
        with pytest.raises(ValueError), token_precision(0):
            pass

    def test_workflow_test_tokens_model(self):
        """test.tokens.precision defaults, allows null, and is bounded."""
        assert WorkflowTestTokensModel().precision == DEFAULT_TOKEN_PRECISION
        assert WorkflowTestTokensModel(precision=None).precision is None
        with pytest.raises(ValueError):
            WorkflowTestTokensModel(precision=16)

    def test_special_and_masked_values(self):
        """-0.0 equals 0.0, NaN differs from inf, masked values are ignored."""
        assert compute_token(np.array([0.0, np.nan])) == compute_token(
            np.array([-0.0, np.nan])
        )
        assert compute_token(np.array([np.nan])) != compute_token(np.array([np.inf]))
        hidden_a = np.ma.masked_array([1.0, 2.0], mask=[False, True])
        hidden_b = np.ma.masked_array([1.0, 9.0], mask=[False, True])
        assert compute_token(hidden_a) == compute_token(hidden_b)

    def test_lazy_values_hashed(self):
        """Chunked xarray data hashes by value, and stays loaded for later steps."""
        ds = _ds(np.arange(100.0))
        lazy = ds.chunk(10)
        assert compute_token(lazy) == compute_token(ds)
        assert not any(var.chunks for var in lazy.variables.values())

    def test_dask_graph_names_unaffected(self):
        """Outside compute_token, dask keeps its own exact tokenization."""
        base = np.linspace(0.0, 1.0, 10)
        assert da.from_array(base).name != da.from_array(base * (1 + 1e-12)).name

    def test_container_uses_child_tokens(self):
        """A tokenized child stands in for its data, so retention is irrelevant."""
        kept = xr.DataTree(_ds([1, 2], output_token="dask:child"))
        dropped = xr.DataTree(xr.Dataset(attrs={"output_token": "dask:child"}))
        other = xr.DataTree(xr.Dataset(attrs={"output_token": "dask:other"}))

        def split(child):
            node = xr.DataTree(xr.Dataset(attrs={"split_scopes": ["a"]}))
            node["a"] = child
            return compute_token(node)

        assert split(kept) == split(dropped)
        assert split(kept) != split(other)

    def test_container_ignores_output_checkers(self):
        """A nested workflow's token is the same whether its checkers ran or not."""
        algorithm = _ds([1, 2], output_token="dask:child")
        checker = xr.Dataset(attrs={"plugin_kind": "output_checker"})
        ran = xr.DataTree.from_dict({"/algorithm": algorithm, "/checker": checker})
        skipped = xr.DataTree.from_dict({"/algorithm": algorithm})
        assert compute_token(ran) == compute_token(skipped)

    def test_output_formatter_paths_and_content(self, tmp_path, monkeypatch):
        """Formatter tokens hash file content relative to the output root."""

        def formatter_token(root, pixel):
            monkeypatch.setenv("GEOIPS_OUTDIRS", str(root))
            png = root / "out" / "image.png"
            png.parent.mkdir(parents=True, exist_ok=True)
            Image.new("RGB", (4, 4), pixel).save(png)
            out = xr.DataTree(
                xr.Dataset(
                    {"output_path": ("path", [str(png)])},
                    attrs={"output_products": [str(png)]},
                )
            )
            return compute_step_output_token(
                out, "imagery", "output_formatter", {"dir": str(root / "out")}
            )

        black = formatter_token(tmp_path / "a", (0, 0, 0))
        # a longer root widens the raw path array's dtype
        assert black == formatter_token(tmp_path / "longer", (0, 0, 0))
        assert black != formatter_token(tmp_path / "c", (1, 0, 0))

    def test_geo_and_plot_objects(self):
        """Areas, colormaps and timezones have explicit tokenizers."""

        def area(extent):
            return AreaDefinition("t", "d", "p", {"proj": "eqc"}, 3, 3, extent)

        extent = (-1.0, -1.0, 1.0, 1.0)
        assert compute_token(area(extent)) == compute_token(area(extent))
        assert compute_token(area(extent)) != compute_token(area((-2.0, -1, 1, 1)))
        viridis = matplotlib.colormaps["viridis"]
        assert compute_token(viridis) == compute_token(viridis.copy())
        assert compute_token(viridis) != compute_token(matplotlib.colormaps["magma"])
        utc = datetime(2020, 1, 1, 12, tzinfo=timezone.utc)
        assert compute_token(utc) == compute_token(utc.astimezone())
