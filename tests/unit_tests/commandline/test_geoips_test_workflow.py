# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Unit test for GeoIPS CLI `test workflow` command.

See geoips/commandline/ancillary_info/cmd_instructions.yaml for more information.
"""

import sys
from types import SimpleNamespace

import numpy as np
import pytest
import xarray as xr

from geoips.commandline import geoips_test
from geoips.commandline.commandline_interface import GeoipsCLI
from geoips.commandline.geoips_test import failed_output_checks, run_workflow_test
from geoips.interfaces import workflows
from geoips.interfaces.class_based.workflow import Workflow
from geoips.pydantic_models.v1 import tokens
from geoips.pydantic_models.v1.tokens import TokenManifestModel
from geoips.utils.types import tokenization
from geoips.utils.types.tokenization import DEFAULT_TOKEN_PRECISION
from tests.unit_tests.commandline.cli_top_level_tester import BaseCliTest


class TestGeoipsTestWorkflow(BaseCliTest):
    """Unit Testing Class for Expand Command."""

    @property
    def command_combinations(self):
        """A list of call signatures for the TestGeoipsTestWorkflow command.

        This includes failing cases as well.
        """
        if not hasattr(self, "_cmd_list"):
            base_args = ["geoips", "test", "workflow"]
            self._cmd_list = []
            missing_test_workflow = {
                "apiVersion": "geoips/v1",
                "interface": "workflows",
                "family": "order_based",
                "name": "missing_test_section_workflow",
                "docstring": "Workflow missing test section.",
                "description": "Workflow missing test section.",
                "spec": {
                    "steps": {
                        "sector": {
                            "kind": "sector",
                            "name": "test_goes16_eqc_3km_day_20200918T1950Z",
                            "depends_on": [],
                        },
                    },
                },
            }
            self._cmd_list.append(base_args + ["test_product"])
            self._cmd_list.append(base_args + ["test_workflow"])
            self._cmd_list.append(base_args + [str(missing_test_workflow)])
            self._cmd_list.append(base_args + ["-h"])
            # Add argument list with non existent workflow
            self._cmd_list.append(base_args + ["non_existent_workflow"])
        return self._cmd_list

    def check_error(self, args, error):
        """Ensure that the 'geoips test workflow ...' error output is correct.

        Parameters
        ----------
        args: 2D list of str
            - The arguments used to call the CLI (expected to fail)
        error: str
            - Multiline str representing the error output of the CLI call
        """
        # This can occur for the 'test_product' unit test if the data is missing on your
        # device
        if "could not be associated with one or more existing file paths." in error:
            assert "1 validation error for" in error
            return

        if "No valid files found" in error:
            return

        assert "To use, type `geoips test workflow <workflow_type>" in error

        if "non_existent" in args[-1]:
            assert "Error: could not load workflow plugin under name" in error
            return

        if "missing_test_section_workflow" in args[-1]:
            assert "cannot test" in error and "missing a ``test`` section." in error
            return

        wf = workflows.get_plugin(args[-1])

        if wf.get("test") is None:
            assert "cannot test" in error and "missing a ``test`` section." in error
        else:
            assert (
                "Error: ``test`` parameters differ from the set of allowable parameters"
                " that the Order Based Procflow can operate on."
            ) in error

    def check_output(self, args, output):
        """Ensure that the 'geoips test workflow ...' successful output is correct.

        Parameters
        ----------
        args: 2D list of str
            - The arguments used to call the CLI
        output: str
            - Multiline str representing the output of the CLI call
        """
        # The args provided are valid, so test that the output is actually correct
        if "-h" in args:
            assert "To use, type `geoips test workflow <workflow_type>" in output
        else:
            assert "has finished processing." in output


test_sub_cmd = TestGeoipsTestWorkflow()


@pytest.mark.parametrize(
    "args",
    test_sub_cmd.command_combinations,
    ids=test_sub_cmd.generate_id,
)
def test_command_combinations(monkeypatch, caplog, args):
    """Test all 'geoips test workflow ...' commands.

    This test covers valid combinations of commands for the 'geoips test workflow'
    command. We also test invalid commands, to ensure that the proper help documentation
    is provided for those using the command incorrectly.

    Parameters
    ----------
    args: 2D array of str
        - List of arguments to call the CLI with (ie. ['geoips', 'test', 'workflow'])
    """
    if args == ["geoips", "test", "workflow"]:
        pytest.skip("Deferred until PR #1380 addresses OBP interpolator handling.")
    test_sub_cmd.test_command_combinations(monkeypatch, args=args, caplog=caplog)


def test_failed_output_checks():
    """Only output checker steps with a nonzero result are reported."""
    tree = xr.DataTree.from_dict(
        {
            "/good": xr.Dataset(attrs={"plugin_kind": "output_checker", "value": 0}),
            "/sub/bad": xr.Dataset(
                attrs={"plugin_kind": "output_checker", "value": 17}
            ),
            "/algo": xr.Dataset(attrs={"plugin_kind": "algorithm", "value": 3}),
        }
    )
    assert failed_output_checks(tree) == ["/sub/bad"]


TOKEN_WORKFLOW = """\
apiVersion: geoips/v1
interface: workflows
family: order_based
name: token_dump_test
docstring: In-memory workflow for token dump tests.
package: geoips
spec:
  steps:
    reader:
      kind: reader
      name: abi_netcdf
    split:
      kind: split
      arguments:
        scopes: [a, b]
      depends_on: [reader]
      spec:
        steps:
          algorithm:
            kind: algorithm
            name: single_channel
            depends_on: [_input]
    join:
      kind: join
      depends_on: [split]
test:
  filenames: []
"""


class _FakePlugin:
    """Stands in for every plugin: readers make a dataset, the rest pass it on."""

    data_tree = True

    def __call__(self, data=None, **kwargs):
        if data is None:
            return xr.DataTree(xr.Dataset({"v": ("x", np.linspace(0.0, 1.0, 5))}))
        return data


@pytest.fixture
def token_workflow(tmp_path, monkeypatch):
    """Path of a workflow that runs without test data, on the 'arm' set."""
    monkeypatch.setattr(
        Workflow, "_resolve_plugin", staticmethod(lambda kind, name: _FakePlugin())
    )
    monkeypatch.setattr(
        tokens, "detect_arch_set", lambda: ("arm", {"machine": "arm64"})
    )
    path = tmp_path / "token_dump_test.yaml"
    path.write_text(TOKEN_WORKFLOW)
    return path


def _test_workflow(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["geoips", "test", "workflow", *map(str, args)])
    GeoipsCLI().execute_command()


def test_token_file_is_byte_identical(token_workflow, tmp_path, monkeypatch):
    """--token-file writes a valid manifest, identical on a second run."""
    out = tmp_path / "tokens.json"
    _test_workflow(monkeypatch, token_workflow, "--token-file", out)
    first = out.read_bytes()
    manifest = TokenManifestModel.load(out)
    assert manifest.workflow == "token_dump_test"
    assert manifest.precision == 6
    assert list(manifest.steps) == ["reader", "split/a/algorithm", "split/b/algorithm"]
    assert manifest.steps["split/a/algorithm"].parents == []
    assert manifest.containers["split"].scopes == ["a", "b"]
    assert manifest.containers["join"].parents == ["split"]

    _test_workflow(monkeypatch, token_workflow, "--token-file", out)
    assert out.read_bytes() == first


def test_write_tokens_default_path(token_workflow, tmp_path, monkeypatch):
    """--write-tokens writes <token dir>/<workflow>/<arch set>.json."""
    monkeypatch.setattr(
        tokens, "config", SimpleNamespace(test=SimpleNamespace(token_dir=tmp_path))
    )
    _test_workflow(monkeypatch, token_workflow, "--write-tokens")
    assert TokenManifestModel.load(tmp_path / "token_dump_test" / "arm.json")


def test_stdout_and_list_tokens(token_workflow, tmp_path, monkeypatch, capsys):
    """--stdout prints the written manifest; --list-tokens prints a table."""
    out = tmp_path / "tokens.json"
    _test_workflow(
        monkeypatch, token_workflow, "--stdout", "--list-tokens", "--token-file", out
    )
    printed = capsys.readouterr().out
    assert out.read_text() in printed
    token = TokenManifestModel.load(out).steps["split/b/algorithm"].token
    row = next(
        line.split()
        for line in printed.splitlines()
        if line.startswith("split/b/algorithm")
    )
    assert row == ["split/b/algorithm", "algorithm", "single_channel", token]


def test_failed_checks_write_nothing(token_workflow, tmp_path, monkeypatch):
    """A run whose output checks fail never writes tokens."""
    monkeypatch.setattr(geoips_test, "failed_output_checks", lambda tree: ["/check"])
    out = tmp_path / "tokens.json"
    with pytest.raises(SystemExit, match="failed output checks"):
        _test_workflow(monkeypatch, token_workflow, "--token-file", out)
    assert not out.exists()


@pytest.mark.parametrize(
    "flag, tokens, expected",
    [
        (3, {"precision": 9}, 3),
        (None, {"precision": 9}, 9),
        (None, {"precision": None}, None),
        (None, {}, DEFAULT_TOKEN_PRECISION),
    ],
)
def test_run_workflow_test_precision(monkeypatch, flag, tokens, expected):
    """Step tokens use the CLI flag, else test.tokens.precision, else the default."""
    seen = []

    def fake_obp(workflow_spec, filenames):
        seen.append(tokenization._STEP_PRECISION.get())
        return xr.DataTree()

    monkeypatch.setattr(workflows, "_override_expanded_workflow", lambda wf: wf)
    monkeypatch.setattr(geoips_test.procflows, "get_plugin", lambda name: fake_obp)
    run_workflow_test({"name": "wf", "test": {"tokens": tokens}}, precision=flag)
    assert seen == [expected]
