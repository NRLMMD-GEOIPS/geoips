# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Unit tests for the golden token manifest model."""

from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace

import pytest
import xarray as xr
from pydantic import ValidationError

from geoips.pydantic_models.v1 import tokens
from geoips.pydantic_models.v1.tokens import (
    TokenManifestModel,
    compare_tokens,
    golden_token_path,
    token_diff,
    update_golden,
)

TOKEN = "dask:" + "0123456789abcdef" * 2
MANIFEST = {
    "schema_version": 1,
    "workflow": "abi_infrared",
    "arch": {"set": "x86_64", "machine": "x86_64", "vendor": "GenuineIntel"},
    "env": {
        "geoips": "2.0.0",
        "python": "3.12.1",
        "numpy": "2.4.6",
        "dask": "2026.11.0",
        "xarray": "2026.9.0",
        "blas": {"name": "openblas", "version": "0.3.30", "threads": 8},
        "platform": "linux",
        "byteorder": "little",
    },
    "precision": 6,
    "steps": {
        "reader": {"kind": "reader", "plugin": "abi_netcdf", "token": TOKEN},
        "split/goes_east/algorithm": {
            "kind": "algorithm",
            "plugin": "single_channel",
            "token": TOKEN,
            "parents": ["reader"],
        },
    },
    "containers": {
        "split": {
            "kind": "split",
            "plugin": "split",
            "token": TOKEN,
            "parents": ["reader"],
            "scopes": ["goes_east"],
        }
    },
}


def _with(path, value):
    """Return a copy of MANIFEST with the dotted *path* set to *value*."""
    data = deepcopy(MANIFEST)
    *parents, last = path.split(".")
    node = data
    for key in parents:
        node = node[key]
    node[last] = value
    return data


def test_round_trip_is_byte_identical(tmp_path):
    """Save, load and save again writes the same bytes, keys sorted."""
    first = tmp_path / "abi_infrared" / "intel.json"
    TokenManifestModel.model_validate(MANIFEST).save(first)
    second = tmp_path / "again.json"
    TokenManifestModel.load(first).save(second)
    text = first.read_text()
    assert text == second.read_text()
    assert text.endswith("}\n")
    assert text.index('"arch"') < text.index('"env"') < text.index('"steps"')
    assert TokenManifestModel.load(first).steps["reader"].parents == []
    assert list(tmp_path.rglob(".*.tmp")) == []


def test_save_replaces_existing(tmp_path):
    """Saving over an existing golden replaces it."""
    path = tmp_path / "intel.json"
    path.write_text("old")
    TokenManifestModel.model_validate(MANIFEST).save(path)
    assert TokenManifestModel.load(path).workflow == "abi_infrared"


@pytest.mark.parametrize(
    "path,value",
    [
        ("arch.set", "sparc"),
        ("schema_version", 2),
        ("precision", 0),
        ("precision", 16),
        ("steps.reader.token", "untokenizable:TokenizationError"),
        ("steps.reader.token", ""),
        ("steps.reader.extra", "field"),
        ("generated_at", "2026-11-01T00:00:00Z"),
    ],
)
def test_rejects_invalid(path, value):
    """Unknown arch sets, schema versions, bad tokens and extra keys fail."""
    with pytest.raises(ValidationError):
        TokenManifestModel.model_validate(_with(path, value))


def test_precision_none_hashes_exactly():
    """A null precision (bit-for-bit floats) is valid."""
    assert TokenManifestModel.model_validate(_with("precision", None)).precision is None


def test_golden_path_token_dir(monkeypatch, tmp_path):
    """GEOIPS_TOKEN_DIR overrides the repository default."""
    monkeypatch.setattr(
        tokens, "config", SimpleNamespace(test=SimpleNamespace(token_dir=tmp_path))
    )
    assert golden_token_path("wf", "arm") == tmp_path / "wf" / "arm.json"


def test_golden_path_default(monkeypatch):
    """By default goldens live in the package repository's tests/tokens."""
    monkeypatch.setattr(
        tokens, "config", SimpleNamespace(test=SimpleNamespace(token_dir=None))
    )
    monkeypatch.setattr(tokens, "is_editable", lambda package: True)
    repo = Path(tokens.__file__).parents[3]
    assert golden_token_path("wf", "x86_64") == repo / "tests/tokens/wf/x86_64.json"


def test_golden_path_needs_editable_install(monkeypatch):
    """A non-editable install has no repository to hold goldens."""
    monkeypatch.setattr(
        tokens, "config", SimpleNamespace(test=SimpleNamespace(token_dir=None))
    )
    monkeypatch.setattr(tokens, "is_editable", lambda package: False)
    with pytest.raises(ValueError, match="GEOIPS_TOKEN_DIR"):
        golden_token_path("wf", "x86_64")


def _step(kind, token):
    attrs = {"plugin_kind": kind, "plugin_name": kind, "output_token": token}
    return xr.Dataset(attrs=attrs)


@pytest.mark.parametrize("bad", ["", "untokenizable:TypeError"])
def test_from_tree_names_steps_without_token(bad):
    """from_tree refuses steps whose token is empty or untokenizable."""
    tree = xr.DataTree.from_dict(
        {"/reader": _step("reader", TOKEN), "/algorithm": _step("algorithm", bad)}
    )
    with pytest.raises(ValueError, match="algorithm") as err:
        TokenManifestModel.from_tree(tree, workflow="wf", precision=6)
    assert "reader" not in str(err.value)


def test_from_tree_needs_arch_set(monkeypatch):
    """An unknown architecture has no golden set, so no manifest."""
    monkeypatch.setattr(tokens, "detect_arch_set", lambda: (None, {"machine": "z"}))
    tree = xr.DataTree.from_dict({"/reader": _step("reader", TOKEN)})
    with pytest.raises(ValueError, match="architecture"):
        TokenManifestModel.from_tree(tree, workflow="wf", precision=6)


OTHER = "dask:" + "f" * 32
RUN_ORDER = ["reader", "split", "split/goes_east/algorithm"]


def _run(**changes):
    """Return MANIFEST as collected run entries, in run order, with *changes*.

    Each change maps a step (``__`` for ``/``) to a token or an entry update.
    """
    golden = TokenManifestModel.model_validate(MANIFEST)
    steps = {**golden.steps, **golden.containers}
    entries = {p: steps[p].model_dump() for p in RUN_ORDER}
    for key, change in changes.items():
        path = key.replace("__", "/")
        update = {"token": change} if isinstance(change, str) else change
        entries[path] = {**entries.get(path, {}), **update}
    return TokenManifestModel.model_validate(MANIFEST), entries


def test_compare_match():
    """Identical tokens match, with nothing to report."""
    assert compare_tokens(*_run()) == {
        "match": True,
        "first_divergence": None,
        "changed": [],
        "untokenizable": [],
        "extra": [],
        "missing": [],
    }


def test_compare_first_divergence_is_first_plugin_step():
    """A changed reader changes everything after it; the reader is reported."""
    result = compare_tokens(
        *_run(reader=OTHER, split=OTHER, split__goes_east__algorithm=OTHER)
    )
    assert not result["match"]
    assert result["changed"] == RUN_ORDER
    assert result["first_divergence"] == {
        "step": "reader",
        "kind": "reader",
        "plugin": "abi_netcdf",
        "expected": TOKEN,
        "actual": OTHER,
        "parents": {},
    }


def test_compare_skips_containers_and_reports_differing_parents():
    """A container diverges only with its steps; differing parents are listed."""
    result = compare_tokens(
        *_run(
            split=OTHER,
            split__goes_east__algorithm={"token": OTHER, "parents": ["split"]},
        )
    )
    first = result["first_divergence"]
    assert first["step"] == "split/goes_east/algorithm"
    assert first["parents"] == {"split": {"expected": TOKEN, "actual": OTHER}}
    # Only the container changed: it is the divergence.
    assert compare_tokens(*_run(split=OTHER))["first_divergence"]["step"] == "split"


def test_compare_untokenizable_extra_and_missing():
    """Untokenizable, new and vanished steps never match."""
    golden, entries = _run(
        split__goes_east__algorithm="untokenizable:TypeError",
        split__goes_east__new={"kind": "algorithm", "plugin": "x", "token": TOKEN},
    )
    result = compare_tokens(golden, entries)
    assert result["untokenizable"] == ["split/goes_east/algorithm"]
    assert result["extra"] == ["split/goes_east/new"]
    assert result["changed"] == []
    assert result["first_divergence"]["step"] == "split/goes_east/algorithm"

    del entries["split/goes_east/algorithm"], entries["split/goes_east/new"]
    result = compare_tokens(golden, entries)
    assert result["missing"] == ["split/goes_east/algorithm"]
    assert result["first_divergence"]["actual"] is None
    assert not result["match"]


def test_token_diff_reports_only_changed_steps():
    """Only the changed step is listed, with its old and new token and parents."""
    old = TokenManifestModel.model_validate(MANIFEST)
    new = TokenManifestModel.model_validate(
        _with("steps.split/goes_east/algorithm.token", OTHER)
    )
    assert token_diff(old, new) == [
        ("split/goes_east/algorithm", TOKEN, OTHER, "reader")
    ]
    assert token_diff(old, old) == []
    assert [row[0] for row in token_diff(None, old)] == [*old.steps, *old.containers]


def test_update_golden_keeps_unchanged_manifest(monkeypatch, tmp_path):
    """Same tokens and precision: the golden, env included, stays untouched."""
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.setattr(
        tokens, "config", SimpleNamespace(test=SimpleNamespace(token_dir=tmp_path))
    )
    path, diff = update_golden(TokenManifestModel.model_validate(MANIFEST))
    assert path == tmp_path / "abi_infrared" / "x86_64.json"
    assert len(diff) == 3
    before = path.read_bytes()
    newer = TokenManifestModel.model_validate(_with("env.numpy", "2.5.0"))
    assert update_golden(newer) == (path, None)
    assert path.read_bytes() == before


def test_update_golden_refused_in_ci(monkeypatch, tmp_path):
    """CI never writes a golden; an explicit path is still allowed."""
    monkeypatch.setenv("CI", "true")
    monkeypatch.setattr(
        tokens, "config", SimpleNamespace(test=SimpleNamespace(token_dir=tmp_path))
    )
    manifest = TokenManifestModel.model_validate(MANIFEST)
    with pytest.raises(RuntimeError, match="CI"):
        update_golden(manifest)
    assert list(tmp_path.iterdir()) == []
    out = tmp_path / "out.json"
    assert update_golden(manifest, out) == (out, token_diff(None, manifest))
