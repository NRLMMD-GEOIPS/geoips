# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Unit test for GeoIPS CLI `test workflow` command.

See geoips/commandline/ancillary_info/cmd_instructions.yaml for more information.
"""

import json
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
    monkeypatch.delenv("CI", raising=False)  # goldens are never written in CI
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


def test_failed_checks_write_nothing(checked, tmp_path):
    """A run whose output checks fail never writes tokens."""
    state, run = checked
    state.check = 3
    _, code = run("on_token_mismatch", "--write-tokens")
    assert code == 1
    assert state.calls == 1
    assert not (tmp_path / "tokens").exists()


CHECKED_WORKFLOW = """\
apiVersion: geoips/v1
interface: workflows
family: order_based
name: token_check_test
docstring: In-memory workflow with one output check, for token comparison tests.
package: geoips
spec:
  steps:
    reader:
      kind: reader
      name: abi_netcdf
    output_formatter:
      kind: output_formatter
      name: netcdf_geoips
test:
  filenames: []
  outputs:
    output_formatter:
      full_test_policy: {policy}
      compare_path: /nowhere
      output_checker_name: netcdf
"""


@pytest.fixture
def checked(tmp_path, monkeypatch):
    """Run a workflow with one output check on the 'arm' set, goldens in tmp_path.

    Returns ``(state, run)``. ``state.offset`` shifts the reader's data and
    ``state.check`` is the checker's result; ``state.calls`` counts checker
    calls in the last run. ``run(policy, *args)`` returns the ``--token-report``
    and the exit code.
    """
    monkeypatch.delenv("CI", raising=False)  # goldens are never written in CI
    state = SimpleNamespace(offset=0.0, check=0, calls=0)

    class Plugin:
        data_tree = True

        def __init__(self, kind):
            self.kind = kind

        def __call__(self, data=None, **kwargs):
            if self.kind == "reader":
                values = np.linspace(0.0, 1.0, 5) + state.offset
                return xr.DataTree(xr.Dataset({"v": ("x", values)}))
            if self.kind == "output_checker":
                state.calls += 1
                return xr.DataTree(xr.Dataset(attrs={"value": state.check}))
            return data

    monkeypatch.setattr(
        Workflow, "_resolve_plugin", staticmethod(lambda kind, name: Plugin(kind))
    )
    monkeypatch.setattr(
        tokens, "detect_arch_set", lambda: ("arm", {"machine": "arm64"})
    )
    monkeypatch.setattr(
        tokens,
        "config",
        SimpleNamespace(test=SimpleNamespace(token_dir=tmp_path / "tokens")),
    )

    def run(policy="on_token_mismatch", *args):
        path = tmp_path / policy / "token_check_test.yaml"
        path.parent.mkdir(exist_ok=True)
        path.write_text(CHECKED_WORKFLOW.format(policy=policy))
        report = tmp_path / "report.json"
        state.calls = 0
        code = 0
        try:
            _test_workflow(monkeypatch, path, "--token-report", report, *args)
        except SystemExit as exc:
            code = exc.code if isinstance(exc.code, int) else 1
        return json.loads(report.read_text()), code

    return state, run


def test_no_golden_runs_every_check(checked):
    """Without a golden manifest every output check runs."""
    state, run = checked
    report, code = run()
    assert code == 0
    assert state.calls == 1
    assert report["comparison"] is None
    assert "no arm golden tokens" in report["full_check"]


@pytest.mark.parametrize(
    "policy, tokens_match, calls",
    [
        ("on_token_mismatch", True, 0),
        ("never", True, 0),
        ("always", True, 1),
        ("on_token_mismatch", False, 1),
        ("never", False, 1),
        ("always", False, 1),
    ],
)
def test_full_test_policy(checked, caplog, monkeypatch, policy, tokens_match, calls):
    """Matching tokens skip on_token_mismatch checks; a mismatch runs them all."""
    state, run = checked
    run("always", "--write-tokens")
    env = geoips_test.capture_env()
    monkeypatch.setattr(geoips_test, "capture_env", lambda: {**env, "numpy": "0.0"})
    state.offset = 0.0 if tokens_match else 1.0
    report, code = run(policy)
    assert code == 0
    assert state.calls == calls
    assert report["arch_set"] == "arm"
    assert report["comparison"]["match"] is tokens_match
    if tokens_match:
        assert report["full_check"] is None
    else:
        assert report["comparison"]["first_divergence"]["step"] == "reader"
        assert "at step 'reader'" in report["full_check"]
    assert ("deprecated" in caplog.text) is (policy == "never")
    # Environment drift is only worth mentioning when it may explain a mismatch
    assert (f"numpy {env['numpy']} (now 0.0)" in caplog.text) is not tokens_match


def test_cli_policy_overrides_workflow(checked):
    """--full-test-policy overrides the policy in the workflow."""
    state, run = checked
    run("always", "--write-tokens")
    run("always", "--full-test-policy", "on_token_mismatch")
    assert state.calls == 0


def test_mismatch_with_failed_check_exits_1(checked):
    """A token mismatch whose output check fails fails the test."""
    state, run = checked
    run("always", "--write-tokens")
    state.offset, state.check = 1.0, 3
    report, code = run()
    assert code == 1
    assert report["failed"] == ["/output_checker1"]


def test_precision_mismatch_runs_every_check(checked):
    """A golden made at another precision is not compared."""
    state, run = checked
    run("always", "--write-tokens")
    report, code = run("on_token_mismatch", "--token-precision", "3")
    assert code == 0
    assert state.calls == 1
    assert report["comparison"] is None
    assert "precision 6, this run 3" in report["full_check"]


def test_unverifiable_run_exits_2(token_workflow, tmp_path, monkeypatch):
    """No golden and no output check: nothing verifies the outputs."""
    monkeypatch.setattr(
        tokens, "config", SimpleNamespace(test=SimpleNamespace(token_dir=tmp_path))
    )
    with pytest.raises(SystemExit) as exc:
        _test_workflow(monkeypatch, token_workflow)
    assert exc.value.code == 2


GOLDEN = ("tokens", "token_check_test", "arm.json")


def test_update_tokens_prints_changed_steps(checked, tmp_path, capsys):
    """--update-tokens prints changed tokens and leaves an unchanged golden alone."""
    state, run = checked
    golden = tmp_path.joinpath(*GOLDEN)
    assert run("on_token_mismatch", "--update-tokens")[1] == 0
    first = golden.read_bytes()
    old = TokenManifestModel.load(golden).steps["reader"].token
    capsys.readouterr()

    assert run("on_token_mismatch", "--update-tokens")[1] == 0
    assert golden.read_bytes() == first
    lines = capsys.readouterr().out.splitlines()
    assert not any(line.startswith("reader") for line in lines)

    state.offset = 1.0
    assert run("on_token_mismatch", "--update-tokens")[1] == 0
    new = TokenManifestModel.load(golden).steps["reader"].token
    lines = capsys.readouterr().out.splitlines()
    assert next(ln.split() for ln in lines if ln.startswith("reader")) == [
        "reader",
        old,
        new,
    ]


def test_force_writes_despite_failed_check(checked, tmp_path):
    """--force writes the tokens of a failed run, which still exits 1."""
    state, run = checked
    state.check = 3
    assert run("on_token_mismatch", "--update-tokens", "--force")[1] == 1
    assert TokenManifestModel.load(tmp_path.joinpath(*GOLDEN))


def test_update_tokens_refused_in_ci(checked, tmp_path, monkeypatch):
    """CI never writes goldens, even when every output check passes."""
    _, run = checked
    monkeypatch.setenv("CI", "true")
    assert run("on_token_mismatch", "--update-tokens")[1] == 1
    assert not (tmp_path / "tokens").exists()


def test_unknown_arch_writes_nothing(checked, tmp_path, monkeypatch):
    """Without a detected architecture set no golden is written."""
    _, run = checked
    monkeypatch.setattr(tokens, "detect_arch_set", lambda: (None, {"machine": "z"}))
    assert run("on_token_mismatch", "--update-tokens")[1] == 1
    assert not (tmp_path / "tokens").exists()


def test_update_tokens_from_config(checked, tmp_path, monkeypatch):
    """GEOIPS_UPDATE_TOKENS (config test.update_tokens) acts as --update-tokens."""
    _, run = checked
    monkeypatch.setattr(
        geoips_test, "config", SimpleNamespace(test=SimpleNamespace(update_tokens=True))
    )
    assert run()[1] == 0
    assert tmp_path.joinpath(*GOLDEN).exists()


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
    workflow = {"name": "wf", "spec": {"steps": {}}, "test": {"tokens": tokens}}
    run_workflow_test(workflow, precision=flag)
    assert seen == [expected]
