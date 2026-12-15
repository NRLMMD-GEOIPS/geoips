<!--
# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.
-->

(token-integration-tests)=

# Integration Tests

Order-based processing (OBP) workflows are tested by comparing per-step
content tokens with committed golden manifests. When a run's tokens match the
golden for the current CPU architecture set, output checkers that wait for a
token mismatch are skipped. When the tokens differ or cannot be compared, the
full output checkers run. A token mismatch alone never fails a test.

Related: issue [#409](https://github.com/NRLMMD-GEOIPS/geoips/issues/409) and
the normative token rules in
{ref}`DataTree specification §7.6 Token semantics <datatree-token-semantics>`.

## At a glance

| Stage | Behavior |
| --- | --- |
| Step runs | The workflow runner computes `output_token` and stamps it in the step node's `attrs`. |
| Golden lookup | Load `<token dir>/<workflow>/<arch set>.json` for the detected architecture set, at the run's precision and `schema_version`. |
| Compare | Compare the manifest `steps` and `containers` entries, and each step's `token`, by path. |
| Match | Skip output checkers whose `full_test_policy` is `on_token_mismatch`. Checkers set to `always` still run. |
| Mismatch or no usable golden | Run every output checker. A token mismatch is reported, then the output checkers decide pass or fail. |
| No golden and no output checker | Nothing can verify the outputs: the test fails (CLI exit code 2). |

## How tokens work

Tokens are computed in `geoips/utils/types/tokenization.py` and stamped on step
nodes by `geoips/interfaces/class_based/workflow.py`. `compute_token` wraps
`dask.base.tokenize` with GeoIPS normalizers active only for the duration of
that call. Tokens have the form `dask:<hex>` (`TOKEN_PATTERN` in
`geoips/pydantic_models/v1/tokens.py`).

A step's `output_token` is computed from:

- the plugin name and plugin kind;
- `arguments_hash`, the token of the step's arguments dictionary with sorted
  keys;
- upstream tokens: `{dependency step id: output_token}` for every real
  `depends_on` reference (not `_input`), sorted by key;
- the step output content (DataTree, Dataset, DataArray, numpy array, dict,
  and so on);
- for `output_formatter` steps, every file listed in
  `step_output.attrs["output_products"]`: images hash their pixels, netCDF
  files hash their dataset, and other files hash their bytes (text files have
  output roots rebased before hashing).

If a step output cannot be tokenized, `compute_step_output_token` returns
`untokenizable:<ExceptionType>` and logs `Could not tokenize output from <kind>/<plugin>: ...`.
If only the arguments dict fails, `compute_arguments_hash` logs
`Could not tokenize arguments: ...` and returns `untokenizable:<ExceptionType>`
as the embedded arguments hash. Untokenizable step tokens are never usable
manifest entries.

### Object handling

- xarray objects hash variables, coordinates, dimensions and sorted children.
  Lazy arrays (dask or backend-backed) are loaded and hashed by value.
- Floats are quantized to the run's precision relative to the largest finite
  magnitude of each array. NaN and +/-inf are hashed through a separate
  marker digest, `-0.0` is canonicalized to `0.0`, and values under a mask are
  ignored.
- Dictionaries hash keys in sorted order; sets are sorted.
- Strings, paths, and text output files have absolute paths under
  `GEOIPS_OUTDIRS`, `GEOIPS_TESTDATA_DIR` and `GEOIPS_PACKAGES_DIR` replaced
  with `$KEY/`. Other absolute paths are not rebased.
- `AreaDefinition` hashes PROJ parameters, extent, dimensions and sector
  extras; `SwathDefinition` hashes lons/lats; matplotlib colormaps and norms
  have explicit tokenizers; timezone-aware datetimes are normalized to naive
  UTC.
- Any other object needs a `__dask_tokenize__` method or tokenization raises
  `TokenizationError`.

### Excluded from tokens

`TOKEN_EXCLUDED_ATTRS` in `geoips/utils/types/tokenization.py` are skipped
when hashing xarray attrs:

`start_time`, `end_time`, `output_token`, `arguments_hash`, `gc_status`,
`depends_on`, `plugin_name`, `plugin_kind`, `step_id`, `workflow_name`,
`retention_policy`, `execution_mode`, `geoips_version`, `api_version`.

Wall-clock timestamps, `geoips_version`, and provenance copied from parent
nodes therefore do not change a token. Plugin name, plugin kind and
`depends_on` still enter the token explicitly through the fields listed
above, not through the attrs dict. A DataTree node's own name is cosmetic
(the workflow renames it to the step id). A child node that already carries an
`output_token` is represented by that token instead of its content, so
container tokens do not depend on retention (GC) state.

### Container tokens

`split`, `join` and nested `workflow` step nodes carry their own
`output_token`. Their content is tokenized from the container's attrs
(including `split_scopes` or `joined_scopes`), its arguments, its upstream
tokens, and its child nodes keyed by name (sorted child tokens). Child
timestamps and `geoips_version` do not contribute. In a manifest these entries
are stored under `containers` with their `scopes` list; all other steps are
under `steps`.

## Precision

Precision is the number of significant digits kept when hashing floats,
relative to each array's largest finite magnitude.

| Source | Value | Notes |
| --- | --- | --- |
| `geoips test workflow --token-precision N` | integer 1-15 | Overrides the workflow's value. |
| Workflow YAML `test.tokens.precision` | integer 1-15 or `null` | Default 6; `null` hashes floats bit for bit. |
| Default | 6 | `DEFAULT_TOKEN_PRECISION`. |

Rules:

- Values outside 1-15 (or `null` where allowed) are rejected.
- `compute_arguments_hash` calls `compute_token` with its default precision 6,
  so float values inside step arguments are always quantized at 6 digits;
  the run precision applies to the step output content.
- The manifest records `"precision"` at the top level. `load_golden` only
  compares a run with a golden whose precision is identical. A mismatch
  returns a reason (`golden tokens <path> have precision X, this run Y`) and
  falls back to the full output checks.
- Goldens are therefore precision-scoped: a golden made at precision 6 is not
  valid for a precision 3 or `null` run. To change precision, set
  `test.tokens.precision` in the workflow (or pass `--token-precision` on
  every run) and refresh the golden at the new precision.

Choose 6 for normal tests. Lower precision tolerates more floating-point
noise; higher precision or `null` catches smaller numerical changes. A token
change caused only by compiler/BLAS noise is a reason to lower precision or
refresh the golden, not to compare across precisions.

## Architecture sets

Floating-point results can differ between CPU architectures, so golden
manifests are stored per architecture set.

| `platform.machine()` | Arch set |
| --- | --- |
| `arm64`, `aarch64` | `arm` |
| `x86_64`, `amd64` | `x86_64` (AMD and Intel share this set) |
| anything else | none |

AMD and Intel share `x86_64` because where their tokens differ the cause is
the math library and SIMD dispatch, not the CPU vendor. Unknown machines have
no set: a warning is logged (`No golden token set for CPU architecture ...`)
and tokens are not compared, so the full output checks run. Writing a golden
on an unknown machine fails and writes nothing.

`detect_arch_set()` in `geoips/utils/types/architecture.py` returns the set
plus `machine`, `vendor` and `cpu` details. A manifest records:

- `arch`: `set`, `machine`, `vendor`, `cpu`;
- `env`: `geoips`, `python`, `numpy`, `dask`, `xarray`, `platform`,
  `byteorder`, and `blas` (`name`, `version`, `threads`).

The golden path is `<token dir>/<workflow>/<arch set>.json`. The token dir is
`$GEOIPS_TOKEN_DIR` (config `test.token_dir`) if set, otherwise the workflow
package repository's `tests/tokens/` directory. The default requires an
editable install of the package; otherwise set `GEOIPS_TOKEN_DIR`.

A machine only reads or writes its own detected set. To add or refresh the
other architecture's golden, run the same command on a machine of that
architecture. A manifest's `arch` and `env` blocks never enter tokens.
When `python`, `numpy`, `dask` or `xarray` in the golden differs from the
current environment, loading logs a warning that a token mismatch may come
from the environment.

## Workflow `test:` section reference

The workflow YAML `test` block defines the test inputs and output checks.
`WorkflowTestModel` in `geoips/pydantic_models/v1/workflows.py` validates it.
The `test` block is optional on a workflow, but only workflows with a `test`
section are collected by the OBP token tests and `geoips test workflow`.

| Field | Required | Behavior |
| --- | --- | --- |
| `fnames` (alias `filenames`) | yes | One path/glob or list of them; globs are expanded and sorted at validation. |
| `outputs.<step_id>.compare_path` | for a checker | Reference output path for an output checker. The target step must be `output_formatter`. Without `compare_path`, no checker is inserted and a warning is logged. |
| `outputs.<step_id>.output_checker_name` (alias `name`) | no | Checker plugin name. If omitted, the checker is derived from `compare_path`. |
| `outputs.<step_id>.full_test_policy` | no | `on_token_mismatch` (default), `always`, or `never` (deprecated alias of `on_token_mismatch`). |
| `outputs.<step_id>.threshold` | no | Image comparison threshold passed to the checker (alias `output_checker_threshold`). |
| `tokens.precision` | no | Float precision for step output content, 1-15 or `null`; default 6. |
| `steps`, `kinds`, `globals` | no | Step, kind and global overrides (see {ref}`workflows`). |

`full_test_policy` semantics:

- `on_token_mismatch` (default): the checker is skipped when all tokens match
  a usable golden. It runs when there is no usable golden (missing manifest,
  unknown architecture, schema or precision mismatch) or when any step token
  differs, is untokenizable, is missing, or is extra.
- `always`: the checker runs on every run, even when tokens match.
- `never`: deprecated; warns and behaves as `on_token_mismatch`.

A checker that another step depends on is never skipped. A token mismatch
reports the first diverging step and, when the first pass skipped any checker,
runs the workflow again with every output checker. Output checker steps are
not recorded in token manifests because their `compare_path` is machine-specific.

## Writing and refreshing goldens

Example workflow: `abi_infrared_test` (`geoips/plugins/yaml/workflows/abi_infrared_test.yaml`)
with its committed golden `tests/tokens/abi_infrared_test/x86_64.json`.
Run from the geoips repository root with test data configured.

1. Inspect the current tokens and checks:

   ```bash
   geoips test workflow abi_infrared_test --list-tokens
   ```

   `--list-tokens` prints a table of step path, kind, plugin and token. To
   inspect the comparison as JSON:

   ```bash
   geoips test workflow abi_infrared_test --token-report /tmp/abi-report.json
   ```

2. Refresh the golden for this architecture set:

   ```bash
   geoips test workflow abi_infrared_test --update-tokens
   ```

   `--update-tokens` is an alias of `--write-tokens`. It runs every output
   check, refuses to write if any check fails, and writes
   `tests/tokens/abi_infrared_test/<arch set>.json` (for example `x86_64.json`
   or `arm.json`). Changed steps are printed as a table of `step`, `old`,
   `new`, `parents`. If the tokens and precision are unchanged, the manifest
   is left untouched, including its `env` block.

   `GEOIPS_UPDATE_TOKENS=1` does the same:

   ```bash
   GEOIPS_UPDATE_TOKENS=1 geoips test workflow abi_infrared_test
   ```

   Or use the in-process pytest runner:

   ```bash
   pytest -m token -k abi_infrared_test --update-tokens
   ```

3. Inspect and commit the manifest diff:

   ```bash
   git diff tests/tokens/abi_infrared_test/x86_64.json
   ```

   The manifest is stable JSON: sorted keys, two-space indent, trailing
   newline. Do not hand-edit tokens; refresh them on a machine of each
   architecture set.

4. To write somewhere else without touching the golden (for example in CI):

   ```bash
   geoips test workflow abi_infrared_test --token-file /tmp/abi_tokens.json
   ```

   `--token-file` implies writing and is the only write allowed when `$CI` is
   set. Golden updates at the default path are refused in CI with an error
   saying goldens are never updated in CI.

Other token flags:

| Flag | Effect |
| --- | --- |
| `--write-tokens` / `--update-tokens` | Write this run's manifest to the golden path for the detected arch set. |
| `--token-file PATH` | Write to PATH instead; implies `--write-tokens`; allowed in CI. |
| `--force` | Write even if an output check fails; the command still exits 1. |
| `--stdout` | Print the manifest as JSON (add `-log error` for JSON only). |
| `--list-tokens` | Print a table of step, kind, plugin and token. |
| `--full-test-policy POLICY` | Override every output checker's policy. |
| `--token-report PATH` | Write comparison and output check results as JSON. |
| `--token-precision N` | Override `test.tokens.precision` for this run. |

`geoips test workflow` exit codes: 0 when outputs are verified, 1 when an
output check fails (or a write is refused), 2 when nothing can verify the
outputs (no usable golden and no output check) and tokens are not being
written.

### Reviewer checklist for a manifest diff

- The PR description states why the golden changed. There is no reason or
  issue field in the manifest.
- The changed steps match the intended code or test change. `parents` shows
  which upstream steps also changed; an unexplained change mid-pipeline needs
  investigation.
- `precision` and `schema_version` are unchanged unless the PR intends to
  change them. `arch.set` matches the filename and the machine that generated
  the manifest.
- `env` changes only as expected for Python, numpy, dask, xarray or BLAS.
  Environment drift is what the warning at comparison time reports.
- New or removed steps correspond to workflow changes. `output_checker`
  steps are absent by design.
- The manifest was generated by running the commands above, not hand-edited,
  and CI output was not used to write it. If output references changed, the
  corresponding `compare_path` outputs are updated in the same PR.

## Running

The in-process OBP test runner is
`tests/integration_tests/test_obp_token_workflows.py`. It collects every
workflow with a `test` section and runs each through `run_workflow_test`.

```bash
# Run all OBP workflow token tests
pytest -m token

# Run one workflow
pytest -m token -k abi_infrared_test

# Run in parallel with pytest-xdist
pytest -m token -n auto

# Refresh goldens for the tests that pass every output check
pytest -m token --update-tokens
```

- `pytest -m token` selects tests marked `token`: these workflow tests, also
  marked `full` and `integration`, and the
  [synthetic tests](#synthetic-token-tests), also marked `base` and
  `integration`.
- Under pytest-xdist, each worker writes under
  `$GEOIPS_OUTDIRS/xdist/<worker>` when `GEOIPS_OUTDIRS` is set, so parallel
  workers do not share output directories. Plugin registries load once per
  worker process.
- `--update-tokens` (or `GEOIPS_UPDATE_TOKENS=1`) runs every output check and
  writes the golden for each passing workflow's detected architecture set.
  Failed workflows are not written. `$CI` still blocks golden updates.
- Missing test data fails the test unless `--no-fail-on-missing-data` is
  given, in which case the test xfails.
- `GEOIPS_TOKEN_DIR` points golden reads and writes at another directory.
- `--full-test-policy always` runs every output check even when tokens match,
  as in `geoips test workflow`; `on_token_mismatch` overrides `always` in the
  workflow YAML.

## Continuous integration

`.github/workflows/integ_test.yaml` runs the integration suites in the GeoIPS
Docker image through `reusable-ci.yaml` in
[geoips_ci](https://github.com/NRLMMD-GEOIPS/geoips_ci).

| Job | Runner | Runs |
| --- | --- | --- |
| `integ-test (editable=true)` | `self-hosted`, arch set `x86_64` | Ready pull requests, manual runs, nightly at 07:00 UTC. |
| `integ-test (arm)` | Repository variable `ARM_RUNNER`, arch set `arm` | The same events, only while `ARM_RUNNER` is set. |

- Pull request runs keep each workflow's `full_test_policy`, so output checks
  run only where step tokens differ from the goldens. The nightly run passes
  `--full-test-policy always`, so every output check runs on each architecture
  set at least once a day.
- The nightly run also checks determinism: it runs `pytest -m token` 5 more
  times (`token_determinism_runs`), each with fresh outputs and
  `GEOIPS_UPDATE_TOKENS=1` writing manifests to its own `GEOIPS_TOKEN_DIR`, and
  fails if any run's manifests differ from the first run's.
- The smoke test fails when `detect_arch_set()` in the image does not return
  the job's arch set, so a job never compares against another set's goldens.
- CI never writes goldens: `$CI` is set in the test containers, so
  `--update-tokens` is refused. The determinism runs unset it only to write
  into their scratch token directories.
- Each integration suite writes a JUnit report and prints its 20 slowest
  tests. The job summary lists each suite's test count, failures and wall
  time, and the 10 slowest tests. The reports are in the
  `integration-reports` artifact; jobs on any runner other than `self-hosted`
  add `-<runner>` to their artifact names.

### Adding an architecture set

1. If the set is new, map its `platform.machine()` names to it in
   `detect_arch_set()` and add it to `ARCH_SETS`
   (`geoips/utils/types/architecture.py`).
2. On a developer machine of that set, write its goldens with
   `pytest -m token --update-tokens` and commit
   `tests/tokens/<workflow>/<arch set>.json`.
3. Register a self-hosted runner of that architecture with Docker and the
   test data, and give it a label. The base image (`geoips_image` input of
   `reusable-ci.yaml`) must have a build for that architecture.
4. For `arm`, set the repository variable `ARM_RUNNER` to the runner's label.
   For another set, copy the `integ-test-arm` job with its own `runner` and
   `arch_set`.
5. To require the job on pull requests, add its check (for example
   `integ-test (arm) / ci`) to the branch protection rules.

## Adding a workflow or plugin case

1. Add the workflow YAML with a `test` section containing `fnames` and at
   least one `outputs.<step>.compare_path` so a token mismatch has an output
   checker to fall back to. Set `tokens.precision` only if the default 6 is
   not right.
2. Run the workflow normally and confirm its output checks pass.
3. Generate the golden for each supported architecture set on a machine of
   that set:

   ```bash
   geoips test workflow <workflow> --update-tokens
   ```

   Commit `tests/tokens/<workflow>/x86_64.json` and/or
   `tests/tokens/<workflow>/arm.json`. Never generate or hand-edit the other
   architecture's file.
4. If the workflow is not ready to pass, add its name to `KNOWN_FAILURES` in
   `tests/integration_tests/test_obp_token_workflows.py` with a short reason
   and issue reference. Entries are strict xfails: a workflow that starts
   passing fails until its entry is removed, and the module asserts every key
   is an existing test workflow. Remove the entry in the PR that fixes it.
5. Check plugin determinism: do not write runtime timestamps under other attr
   keys or other non-excluded provenance into data attrs, or outputs will not
   tokenize stably. Any custom object in a step output needs a
   `__dask_tokenize__` method; otherwise it produces
   `untokenizable:<Exception>`.
6. Run `pytest -m token -k <workflow>` and `geoips test workflow <workflow>`.

## Synthetic token tests

`tests/integration_tests/test_token_synthetic.py` runs every algorithm,
colormapper, interpolator and coverage checker plugin of the geoips package as
a one-step OBP workflow on a small in-memory input. It needs no test data, runs
in the base install and takes a few seconds. Each case's step token is compared
with `tests/tokens/synthetic/<kind>/<plugin>/<arch set>.json`, in the same
manifest format as the workflow goldens.

```bash
# Run the synthetic tests
pytest -m "token and synthetic"

# Refresh their goldens for this machine's architecture set
pytest -m "token and synthetic" --update-tokens
```

- Cases are collected from `geoips.interfaces`, so a new geoips plugin of
  these kinds is tested automatically, and fails until its golden is written.
  A kind with no plugins fails `test_every_kind_has_cases`.
- The step arguments and variables come from the first product (or else
  product default) that uses the plugin. Each variable is a 4×5 `y`, `x` grid
  of values in its physical range (matched by name in `RANGES`, else 0–1) with
  one NaN. Colormappers get no input and their default arguments.
- Each output also gets a quick numeric check: colors from a colormapper,
  coverage within 0–100 from a coverage checker, finite values otherwise. On an
  unknown architecture only that check runs, with a warning.
- The run ends with a table of test outcomes per plugin kind and the
  architecture set.
- They are also marked `base` and `integration`, so the base integration suite
  runs them in CI.

### Adding a synthetic plugin case

A new plugin needs no test code when a product uses it and its input is a plain
`y`, `x` grid of that product's variables. Otherwise, add an entry keyed by
`(kind, plugin name)` to `INPUTS` in `test_token_synthetic.py`:

| Key | Use |
| --- | --- |
| `variables` | Input variables the product spec does not name. |
| `lead` | Names of extra leading dimensions, each of length 2, e.g. `("time",)`. An algorithm with a `time_key` argument gets one automatically. |
| `layers` | Length of a trailing `layer` dimension, e.g. `4` for RGBA. |
| `args` | Step arguments the product spec does not give. |

Then write its golden on a machine of each architecture set with
`pytest -m "token and synthetic" -k <plugin> --update-tokens`.

Step-output cache flags (#1549) are planned and not implemented yet.

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| Log warning: `Step tokens of '<workflow>' diverge from its <arch> golden at step '<path>' (<kind> '<plugin>'): expected <token>, got <token>; differing parents: ... (N changed, N untokenizable, N extra, N missing step(s))` | The golden differs from this run. Output checkers have now run. | If the change is intended, refresh the golden and review the manifest diff. If not, inspect the first diverging step. |
| Warning: `No golden token set for CPU architecture '<machine>' ... tokens are not compared, so the full output checks run.` or error on write naming an architecture | The machine is not `arm`/`x86_64` (`arm64`/`aarch64` or `x86_64`/`amd64`). | Nothing to update; the full output checks are the verification on this machine. Refresh goldens on a supported machine. |
| `no <arch> golden tokens at <path>; create them with 'geoips test workflow <workflow> --write-tokens'` | No manifest for this architecture set. | Create the golden on a machine of that arch, or keep using the output check fallback. |
| `golden tokens <path> have precision <X>, this run <Y>` | Run precision and manifest precision differ. | Pass the matching `--token-precision`, or set `test.tokens.precision` and refresh the golden. |
| `unusable golden tokens <path>: ...` | Manifest fails validation, e.g. another `schema_version`, unknown arch set, empty/untokenizable token, extra key. | Regenerate the manifest for this code version on the matching arch; do not patch the JSON. |
| `untokenizable:<ExceptionType>` in comparison or `Steps without a usable token: ...` | A step output or argument has an object with no deterministic tokenizer, or tokenization raised (`Could not tokenize output from ...` or `Could not tokenize arguments: ...`). | Implement `__dask_tokenize__` (or convert to a supported type), remove non-deterministic attrs, or see the logged warning for the exception. |
| Token mismatch on a run whose outputs pass | Expected change, environment/float drift, or stale golden. | Re-run with `--full-test-policy always` to confirm the output checkers pass. If intended, refresh goldens. Check the environment-drift warning and the first diverging step with `--token-report`. |
| `workflow '<name>' has no output check (test.outputs compare_path) to verify its outputs` (exit 2) | Tokens did not match and the workflow has no output checker. | Add an `outputs.<step>.compare_path` checker or a usable golden. |
| Golden write refused: `golden tokens are never updated in CI; refresh them on a developer machine of each architecture set` | `$CI` is set. | Refresh locally on a machine of each arch set. `--token-file PATH` is allowed in CI when writing elsewhere. |
| `--force` wrote tokens but the command exited 1 | `--force` writes even when an output check failed; it does not make the test pass. | Investigate the failed output check; do not commit goldens from a failed run unless the failure is intended. |
