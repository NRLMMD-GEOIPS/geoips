# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""GeoIPS CLI "test" command.

Runs the appropriate tests based on the arguments provided.
"""

from dataclasses import asdict, dataclass
from importlib import resources
import json
import logging
from os import makedirs
from os.path import exists, join
from pathlib import Path
import sys

from subprocess import call

from tabulate import tabulate

from geoips.commandline.geoips_command import (
    GeoipsCommand,
    GeoipsExecutableCommand,
    GeoipsWorkflowCommand,
)
from geoips.config import config
from geoips.errors import PluginError
from geoips.filenames.base_paths import PATHS
from geoips.geoips_utils import is_editable
from geoips.interfaces import procflows, sectors, workflows
from geoips.pydantic_models.v1.tokens import (
    TOKEN_ENV_FIELDS,
    TokenManifestModel,
    collect_step_tokens,
    compare_tokens,
    load_golden,
    update_golden,
)
from geoips.utils.types.architecture import capture_env
from geoips.utils.types.tokenization import DEFAULT_TOKEN_PRECISION, token_precision

LOG = logging.getLogger(__name__)


class GeoipsTestSector(GeoipsExecutableCommand):
    """Test Command for creating a sector image based on the provided sector name.

    This used to be ran via 'create_sector_image', however we are trying to consolidate
    all independent console scripts to be used via the CLI. When this command is called
    an image of the provided sector will be created so we can view whether or not it
    matches the region of the globe we'd like to study.
    """

    name = "sector"
    command_classes = []

    def add_arguments(self):
        """Instantiate the arguments that are supported for the test sector command.

        Currently the "geoips test sector" command supports this format:
            - geoips test sector <sector_name> --outdir <output_directory_path>
        Where:
            - <sector_name> is the name of any GeoIPS Sector Plugin that has an entry in
              any package's plugin registry.
            - --outdir is the full path to the directory in which you'd like to create
              the sector image.
        """
        self.parser.add_argument(
            "sector_name",
            type=str,
            help="Name of the sector plugin to create an image from.",
        )
        self.parser.add_argument(
            "--outdir",
            "-o",
            type=str,
            default=PATHS["GEOIPS_OUTDIRS"],
            help="The output directory to create your sector image in.",
        )
        self.parser.add_argument(
            "--overlay",
            default=False,
            action="store_true",
            help=(
                "Overlay this sector on the global_cylindrical grid. Useful for testing"
                "small sectors, where their domain might be difficult to interpret in "
                "a geospatial context."
            ),
        )
        self.parser.add_argument(
            "--gridlines",
            "-g",
            default=False,
            action="store_true",
            help="Add a latitude / longitude gridline overlay to your sector.",
        )
        self.parser.add_argument(
            "--labels",
            "-l",
            default=["left", "bottom"],
            choices=["left", "right", "top", "bottom"],
            nargs="*",
            help=(
                "A list of strings which set where gridline labels will be set on the "
                "sector. Specify no values to disable labels."
            ),
        )

    def __call__(self, args):
        """Create the provided sector image based off the arguments provided.

        This will retrieve the selected sector plugin from any GeoIPS Plugin package,
        then create an image of that sector. This is a good way to quickly test whether
        or not your sector plugin covers the area you expected with the correct
        resolution.

        Parameters
        ----------
        args: Argparse Namespace()
            - The list argument namespace to parse through
        """
        sector_name = args.sector_name
        outdir = args.outdir
        overlay = args.overlay
        gridlines = args.gridlines
        labels = args.labels
        noborder = False if len(labels) else True

        # If the path to outdir doesn't already exist, make that path
        if not exists(outdir):
            makedirs(outdir)
        # Create an image for the requested sector, including just the map and white
        # background.
        fname = join(outdir, f"{sector_name}.png")
        try:
            if "non_existent" in sector_name:
                # This occurs for a unit test that we are just checking the error output
                # for. No need to rebuild the plugin registry, which can be specified by
                # using rebuild_registries=False
                rebuild_registries = False
            else:
                # Otherwise, assume this is a new sector that is being developed, and
                # automate plugin registry creation if it does not already exist as an
                # entry in the registry.
                rebuild_registries = True
            sect = sectors.get_plugin(
                sector_name, rebuild_registries=rebuild_registries
            )
        except PluginError:
            raise self.parser.error(
                f"Sector '{sector_name}' is not a valid plugin.\nPlease use a plugin "
                "found under 'geoips list interface sectors' or create a new plugin "
                f"named '{sector_name}' and run 'pluginify create'."
            )
        print(f"Creating {fname}.")
        sect.create_test_plot(
            fname,
            overlay=overlay,
            gridlines=gridlines,
            gridline_labels=labels,
            noborder=noborder,
        )


class GeoipsTestLinting(GeoipsExecutableCommand):
    """Test Command for running GeoIPS Linting Services."""

    name = "linting"
    command_classes = []

    def add_arguments(self):
        """Add arguments to the test-subparser for the Test Linting Command."""
        self.parser.add_argument(
            "--package-name",
            "-p",
            type=str,
            default="geoips",
            choices=self.plugin_package_names,
            help="GeoIPS Package that we want to run linting tests on.",
        )

    def __call__(self, args):
        """Run all GeoIPS Linting Tests on the provided package."""
        package_name = args.package_name
        if not is_editable(package_name):
            # Package is installed in non-editable mode and we will not be able to
            # access unit tests. Raise a runtime error reporting this.
            print(
                f"Error: Package '{package_name}' is installed in non-editable mode and"
                " we are not able to access it's unit tests. For this command to "
                f"work, please install '{package_name}' in editable mode via: "
                f"'pip install -e <path_to_{package_name}>'",
                file=sys.stderr,
            )
            # We use a print to sys.stderr so monkeypatch unit tests can catch this
            # output
            raise RuntimeError(
                f"Package '{package_name}' isn't installed in editable mode."
            )
        lint_path = str(resources.files("geoips") / "../tests/utils/check_code.sh")
        package_path = str(resources.files(package_name) / "../.")
        for linter in ["bandit", "black", "flake8"]:
            call(["bash", lint_path, linter, package_path], shell=False)


class GeoipsTestWorkflow(GeoipsWorkflowCommand):
    """Command class for testing a workflow plugin.

    If a workflow plugin has a ``test`` section at the same level as ``spec``, then this
    command can be ran to test the output of a workflow plugin. The ``test`` section
    should include all parameters needed to produce a replicable output which can be
    created by executing all the steps listed in the given workflow.
    """

    name = "workflow"
    command_classes = []

    def add_arguments(self):
        """Add arguments to the describe-subparser for the describe Interface cmd."""
        self.parser.add_argument(
            "workflow",
            type=self.workflow_type,
            help=(
                "Workflow instance. Can be the name of a registered workflow plugin, "
                "a .json or .yaml path to an unregistered workflow plugin, or a "
                "dictionary that will be literally evaluated as a workflow."
            ),
        )
        self.parser.add_argument(
            "--token-precision",
            type=int,
            default=None,
            help=(
                "Significant digits (1-15) kept when hashing step output floats. "
                "Overrides the workflow's test.tokens.precision."
            ),
        )
        self.parser.add_argument(
            "--write-tokens",
            "--update-tokens",
            action="store_true",
            help=(
                "Write the step tokens of this run to the workflow's golden token "
                "manifest for this CPU architecture set, and print the tokens that "
                "changed. Runs every output check; nothing is written if one fails "
                "or a step has no usable token. Refused in CI. GEOIPS_UPDATE_TOKENS=1 "
                "does the same."
            ),
        )
        self.parser.add_argument(
            "--token-file",
            default=None,
            help="Write the token manifest here instead. Implies --write-tokens.",
        )
        self.parser.add_argument(
            "--force",
            action="store_true",
            help="Write the token manifest even if an output check fails.",
        )
        self.parser.add_argument(
            "--stdout",
            action="store_true",
            help="Print the token manifest as JSON. Add '-log error' for JSON only.",
        )
        self.parser.add_argument(
            "--list-tokens",
            action="store_true",
            help="Print a table of every step's token.",
        )
        self.parser.add_argument(
            "--full-test-policy",
            choices=FULL_TEST_POLICIES,
            default=None,
            help=(
                "Overrides the full_test_policy of every output check. "
                "'on_token_mismatch' runs output checks only when step tokens differ "
                "from the golden manifest or there is none; 'always' on every run. "
                "'never' is deprecated and acts as 'on_token_mismatch'."
            ),
        )
        self.parser.add_argument(
            "--token-report",
            default=None,
            help="Write the token comparison and output check result here as JSON.",
        )

    def __call__(self, args):
        """CLI 'geoips test workflow <workflow_type>' command.

        This occurs when a user attempts to test the output of a select workflow plugin.

        This command will not proceed if the workflow plugin is missing a ``test``
        section specifying the parameters needed to properly test the given workflow.

        Printed to Terminal
        -------------------
        test output: str
            - The captured print and log statements from executing a given workflow.

        Parameters
        ----------
        args: Argparse Namespace()
            - The list argument namespace to parse through
        """
        workflow = args.workflow

        try:
            test_section = workflow["test"]
        except KeyError:
            test_section = None

        if test_section is None:
            self.parser.error(
                f"Error: cannot test '{workflow['name']}' workflow plugin as it is "
                "missing a ``test`` section. Please create this content before "
                "attempting to test this plugin again."
            )

        name = workflow["name"]
        precision = resolve_token_precision(workflow, args.token_precision)
        write = args.write_tokens or args.token_file or config.test.update_tokens
        # Goldens are written only after every output check has passed.
        result = run_workflow_test(
            workflow,
            precision=precision,
            policy="always" if write else args.full_test_policy,
        )
        tree = result.tree
        if args.list_tokens:
            entries = collect_step_tokens(tree)
            print(
                tabulate(
                    [
                        (p, e["kind"], e["plugin"], e["token"])
                        for p, e in entries.items()
                    ],
                    headers=["step", "kind", "plugin", "token"],
                )
            )
        if args.token_report:
            Path(args.token_report).write_text(
                json.dumps(result.report(), indent=2, sort_keys=True) + "\n"
            )
        if write or args.stdout:
            try:
                manifest = TokenManifestModel.from_tree(
                    tree, workflow=name, precision=precision
                )
            except ValueError as err:
                raise SystemExit(f"No token manifest for {name!r}: {err}")
            if args.stdout:
                print(manifest.to_json(), end="")
        if result.failed and not (write and args.force):
            raise SystemExit(f"Workflow {name!r} failed output checks: {result.failed}")
        if result.error:
            if not write:
                self.parser.exit(2, f"Error: {result.error}\n")
            # No output check to fail: these tokens become the only check.
            LOG.warning(result.error)
        if write:
            try:
                path, diff = update_golden(manifest, args.token_file)
            except RuntimeError as err:
                raise SystemExit(f"Error: {err}")
            if diff is None:
                LOG.interactive("Step tokens of %r unchanged in %s", name, path)
            else:
                table = tabulate(diff, headers=["step", "old", "new", "parents"])
                if not args.stdout:  # keep --stdout output pure JSON
                    print(table)
                LOG.info("Changed step tokens of %r:\n%s", name, table)
                LOG.interactive("Wrote step tokens of %r to %s", name, path)
        if result.failed:
            raise SystemExit(
                f"Workflow {name!r} failed output checks: {result.failed} "
                "(tokens written anyway: --force)"
            )


def resolve_token_precision(workflow, precision=None):
    """Return *precision*, else the workflow's ``test.tokens.precision``.

    Parameters
    ----------
    workflow : dict
        Workflow plugin with a ``test`` section.
    precision : int, optional
        Precision given on the command line.

    Returns
    -------
    int or None
        Significant digits kept when hashing floats; ``None`` hashes them bit for
        bit. Falls back to ``DEFAULT_TOKEN_PRECISION``.
    """
    if precision is None:
        tokens = workflow["test"].get("tokens") or {}
        precision = tokens.get("precision", DEFAULT_TOKEN_PRECISION)
    return precision


FULL_TEST_POLICIES = ("on_token_mismatch", "always", "never")


@dataclass
class WorkflowTestResult:
    """Outcome of :func:`run_workflow_test`.

    Attributes
    ----------
    workflow : str
        Workflow plugin name.
    tree : xarray.DataTree
        Tree of the last run.
    arch_set : str or None
        Architecture set of the golden manifest compared with, if any.
    comparison : dict or None
        :func:`~geoips.pydantic_models.v1.tokens.compare_tokens` result, or
        ``None`` when there was no usable golden manifest.
    full_check : str or None
        Why every output check ran, or ``None`` if only ``always`` ones did.
    failed : list of str
        Output checker steps that reported a mismatch.
    error : str or None
        Why the outputs could not be verified at all.
    """

    workflow: str
    tree: object
    arch_set: str | None
    comparison: dict | None
    full_check: str | None
    failed: list
    error: str | None = None

    @property
    def exit_code(self):
        """0 when the outputs are verified, 1 when checks failed, 2 on an error."""
        return 2 if self.error else 1 if self.failed else 0

    def report(self):
        """Return the result as a JSON-serializable dict."""
        report = asdict(self)
        del report["tree"]
        report["exit_code"] = self.exit_code
        return report


def run_workflow_test(workflow, precision=None, policy=None):
    """Test *workflow*: compare its step tokens with its golden manifest.

    Shared by ``geoips test workflow`` and the in-process integration tests.
    Output checker steps run according to their ``full_test_policy``, or
    *policy* when given. ``always`` checkers run on every run. The others
    (``on_token_mismatch``, and ``never``, a deprecated alias of it) run only
    when the tokens cannot vouch for the outputs: when there is no usable golden
    manifest, the workflow runs once with every checker; when a step token
    differs from the golden or is untokenizable, it runs again with every
    checker. A token mismatch alone never fails a test.

    Parameters
    ----------
    workflow : dict
        Expanded workflow plugin with a ``test`` section.
    precision : int, optional
        Significant digits kept when hashing step output floats. Defaults to
        the workflow's ``test.tokens.precision``, then
        ``DEFAULT_TOKEN_PRECISION``.
    policy : {"on_token_mismatch", "always", "never"}, optional
        Overrides every output checker's ``full_test_policy``.

    Returns
    -------
    WorkflowTestResult
    """
    name = workflow["name"]
    precision = resolve_token_precision(workflow, precision)
    golden, reason = load_golden(name, precision)
    workflow = workflows._override_expanded_workflow(workflow)
    steps = workflow["spec"]["steps"]
    policies = _checker_policies(steps, policy)
    if "never" in policies:
        LOG.warning(
            "full_test_policy 'never' is deprecated and treated as "
            "'on_token_mismatch': output checks still run when tokens do not match."
        )
    run_steps = steps if golden is None else _skip_checkers(steps, policy)
    tree = _run(workflow, run_steps, precision)
    result = WorkflowTestResult(
        name, tree, golden and golden.arch.set, None, reason, []
    )
    if golden is not None:
        result.comparison = compare_tokens(golden, collect_step_tokens(tree))
        if result.comparison["match"]:
            LOG.interactive(
                "Step tokens of %r match its %s golden.", name, golden.arch.set
            )
            result.failed = failed_output_checks(tree)
            return result
        result.full_check = _divergence_message(name, golden, result.comparison)
        LOG.warning(result.full_check)
    if not policies:
        result.error = (
            f"{result.full_check}; and workflow {name!r} has no output check "
            "(test.outputs compare_path) to verify its outputs"
        )
        return result
    if run_steps != steps:
        LOG.interactive("Running every output check of %r.", name)
        result.tree = _run(workflow, steps, precision)
    result.failed = failed_output_checks(result.tree)
    return result


def _run(workflow, steps, precision):
    """Run the test-overridden *workflow*, with *steps*, on its test files."""
    test_section = workflow["test"]
    fnames = test_section.get("filenames", test_section.get("fnames", []))
    LOG.info(
        "Testing workflow %r with %d input file(s).",
        workflow["name"],
        len(fnames),
    )
    LOG.debug("Workflow test input files: %s", fnames)
    obp = procflows.get_plugin("order_based")
    with token_precision(precision):
        return obp(
            workflow_spec={**workflow, "spec": {**workflow["spec"], "steps": steps}},
            filenames=fnames,
        )


def _policy(step, policy=None):
    """Return the effective ``full_test_policy`` of an output checker step."""
    return policy or step.get("full_test_policy") or "on_token_mismatch"


def _substeps(step):
    """Return the steps of a split or nested workflow step, else ``{}``."""
    return (step.get("spec") or {}).get("steps") or {}


def _checker_policies(steps, policy=None):
    """Return the effective policy of every output checker step in *steps*."""
    found = []
    for step in steps.values():
        if step.get("kind") == "output_checker":
            found.append(_policy(step, policy))
        found += _checker_policies(_substeps(step), policy)
    return found


def _skip_checkers(steps, policy=None):
    """Return *steps* without the output checkers that wait for a token mismatch.

    Checkers run last and nothing reads their result, so dropping them leaves
    every other step's inputs and token unchanged. One that a step depends on
    is kept anyway.
    """
    needed = {dep for step in steps.values() for dep in step.get("depends_on") or ()}
    kept = {}
    for sid, step in steps.items():
        if step.get("kind") == "output_checker" and sid not in needed:
            if _policy(step, policy) != "always":
                continue
        if _substeps(step):
            step = {
                **step,
                "spec": {
                    **step["spec"],
                    "steps": _skip_checkers(step["spec"]["steps"], policy),
                },
            }
        kept[sid] = step
    return kept


def _divergence_message(name, golden, comparison):
    """Describe the first step whose token differs from the golden.

    Ends with the token-relevant packages whose version changed since the golden
    was made, which may explain the mismatch.
    """
    first = comparison["first_divergence"]
    counts = ", ".join(
        f"{len(comparison[key])} {key}"
        for key in ("changed", "untokenizable", "extra", "missing")
    )
    env = capture_env()
    drift = ", ".join(
        f"{field} {getattr(golden.env, field)} (now {env[field]})"
        for field in TOKEN_ENV_FIELDS
        if getattr(golden.env, field) != env[field]
    )
    return (
        f"Step tokens of {name!r} diverge from its {golden.arch.set} golden at step "
        f"{first['step']!r} ({first['kind']} {first['plugin']!r}): expected "
        f"{first['expected']}, got {first['actual']}; differing parents: "
        f"{', '.join(first['parents']) or 'none'} ({counts} step(s))"
        + (f"; golden made with {drift}" if drift else "")
    )


def failed_output_checks(tree):
    """Return paths of output checker steps in *tree* that reported a mismatch.

    Output checkers return a nonzero bitmask on any bad, missing or extra
    product; the workflow stores it in the step node's ``value`` attr.
    """
    return [
        node.path
        for node in tree.subtree
        if node.attrs.get("plugin_kind") == "output_checker" and node.attrs.get("value")
    ]


class GeoipsTest(GeoipsCommand):
    """Top-Level test command for testing GeoIPS and its corresponding packages."""

    name = "test"

    command_classes = [
        GeoipsTestLinting,
        GeoipsTestSector,
        GeoipsTestWorkflow,
    ]
