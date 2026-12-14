# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Pydantic model of a golden step token manifest.

A manifest records the output token of every step of one workflow test, for
one CPU architecture set, at ``<token dir>/<workflow>/<arch set>.json``. The
``arch`` and ``env`` blocks describe where the tokens were made; they never
enter a token.
"""

from __future__ import annotations

import json
import logging
import os
import re
from importlib import resources
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field

from geoips.config import config
from geoips.geoips_utils import is_editable
from geoips.pydantic_models.v1.bases import FrozenModel
from geoips.utils.types.architecture import capture_env, detect_arch_set

SCHEMA_VERSION = 1
TOKEN_PATTERN = r"^dask:[0-9a-f]+$"
CONTAINER_KINDS = ("split", "join", "workflow")
# Packages whose version can change a token; geoips itself is what tests test.
TOKEN_ENV_FIELDS = ("python", "numpy", "dask", "xarray")

LOG = logging.getLogger(__name__)


class ArchModel(FrozenModel):
    """CPU architecture the tokens were made on."""

    set: Literal["arm", "amd", "intel"] = Field(
        description="Architecture set; goldens are stored and compared per set."
    )
    machine: str = Field(description="Machine type, e.g. 'x86_64' or 'arm64'.")
    vendor: str | None = Field(None, description="CPU vendor, e.g. 'GenuineIntel'.")
    cpu: str | None = Field(None, description="CPU model name.")


class BlasModel(FrozenModel):
    """BLAS library numpy uses."""

    name: str | None = Field(None, description="BLAS implementation name.")
    version: str | None = Field(None, description="BLAS library version.")
    threads: int | None = Field(None, description="BLAS thread count, if known.")


class EnvModel(FrozenModel):
    """Software environment the tokens were made in."""

    geoips: str | None = Field(description="Installed geoips version.")
    python: str = Field(description="Python version.")
    numpy: str | None = Field(description="Installed numpy version.")
    dask: str | None = Field(description="Installed dask version; tokens use it.")
    xarray: str | None = Field(description="Installed xarray version.")
    blas: BlasModel | None = Field(None, description="BLAS library details.")
    platform: str = Field(description="sys.platform, e.g. 'linux'.")
    byteorder: Literal["little", "big"] = Field(description="sys.byteorder.")


class StepTokenModel(FrozenModel):
    """Output token of one workflow step."""

    kind: str = Field(description="Step kind, e.g. 'reader' or 'algorithm'.")
    plugin: str = Field(description="Plugin name (or step id for operators).")
    token: str = Field(pattern=TOKEN_PATTERN, description="Step output token.")
    parents: list[str] = Field(
        default_factory=list, description="Step ids this step depends on."
    )


class ContainerTokenModel(StepTokenModel):
    """Output token of a split, join or nested workflow step."""

    scopes: list[str] = Field(
        default_factory=list, description="Branch scopes of a split or join."
    )


class TokenManifestModel(FrozenModel):
    """Golden output tokens of one workflow test on one architecture set.

    Steps are keyed by their path in the workflow DataTree, so a step inside a
    split branch is ``<split>/<scope>/<step>`` and one inside a nested workflow
    is ``<workflow step>/<step>``.
    """

    schema_version: Literal[1] = Field(
        SCHEMA_VERSION, description="Manifest format version."
    )
    workflow: str = Field(description="Workflow plugin name.")
    arch: ArchModel = Field(description="CPU architecture.")
    env: EnvModel = Field(description="Software environment.")
    precision: Annotated[int, Field(ge=1, le=15)] | None = Field(
        description="Significant digits of hashed floats; null hashes them exactly."
    )
    steps: dict[str, StepTokenModel] = Field(description="Plugin step tokens.")
    containers: dict[str, ContainerTokenModel] = Field(
        default_factory=dict, description="Split, join and nested workflow tokens."
    )

    @classmethod
    def from_tree(
        cls, tree, *, workflow: str, precision: int | None
    ) -> TokenManifestModel:
        """Build the manifest of a finished workflow run on this machine.

        Parameters
        ----------
        tree : xarray.DataTree
            Workflow tree returned by the order-based procflow.
        workflow : str
            Workflow plugin name.
        precision : int or None
            Token precision the workflow ran with.

        Returns
        -------
        TokenManifestModel

        Raises
        ------
        ValueError
            If a step's token is empty or untokenizable, or this machine has no
            architecture set.
        """
        entries = collect_step_tokens(tree)
        bad = [
            f"{path} ({entry['token']!r})"
            for path, entry in entries.items()
            if not re.fullmatch(TOKEN_PATTERN, entry["token"])
        ]
        if bad:
            raise ValueError(f"Steps without a usable token: {', '.join(bad)}")
        arch_set, arch = detect_arch_set()
        if arch_set is None:
            raise ValueError(f"No golden token set for this CPU architecture: {arch}")
        return cls(
            workflow=workflow,
            arch={"set": arch_set, **arch},
            env=capture_env(),
            precision=precision,
            steps={
                p: e for p, e in entries.items() if e["kind"] not in CONTAINER_KINDS
            },
            containers={
                p: e for p, e in entries.items() if e["kind"] in CONTAINER_KINDS
            },
        )

    def to_json(self) -> str:
        """Return the manifest as stable JSON: sorted keys, trailing newline."""
        return json.dumps(self.model_dump(mode="json"), indent=2, sort_keys=True) + "\n"

    @classmethod
    def load(cls, path: str | os.PathLike) -> TokenManifestModel:
        """Read and validate the manifest at *path*."""
        return cls.model_validate_json(Path(path).read_text())

    def save(self, path: str | os.PathLike) -> None:
        """Write the manifest to *path*, replacing any existing file atomically."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
        try:
            tmp.write_text(self.to_json())
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def collect_step_tokens(tree) -> dict[str, dict]:
    """Return the token entry of every step in a workflow DataTree.

    Parameters
    ----------
    tree : xarray.DataTree
        Workflow tree returned by the order-based procflow.

    Returns
    -------
    dict
        ``{path: {"kind", "plugin", "token", "parents"}}`` in execution order;
        splits and joins also have ``"scopes"``. Steps inside a split branch or
        nested workflow are included under their path. A join's branches repeat
        its split's, so they are not. Output checker steps are test scaffolding
        whose arguments hold a machine-specific ``compare_path``, so neither.
    """
    entries: dict[str, dict] = {}

    def visit(node, prefix):
        for name, child in node.children.items():
            attrs = child.attrs
            kind = attrs.get("plugin_kind")
            if kind is None or kind == "output_checker":
                continue  # not a step node, or test scaffolding
            path = prefix + name
            entry = entries[path] = {
                "kind": kind,
                "plugin": attrs.get("plugin_name", ""),
                "token": str(attrs.get("output_token", "")),
                "parents": list(attrs.get("depends_on", ())),
            }
            if kind == "split":
                entry["scopes"] = list(attrs.get("split_scopes", ()))
                for scope in entry["scopes"]:
                    visit(child[scope], f"{path}/{scope}/")
            elif kind == "join":
                entry["scopes"] = list(attrs.get("joined_scopes", ()))
            elif kind == "workflow":
                visit(child, f"{path}/")

    visit(tree, "")
    return entries


def compare_tokens(golden: TokenManifestModel, entries: dict[str, dict]) -> dict:
    """Compare a run's step tokens with its golden manifest.

    Parameters
    ----------
    golden : TokenManifestModel
        Golden manifest of the workflow on this architecture set.
    entries : dict
        The run's step tokens, from :func:`collect_step_tokens`.

    Returns
    -------
    dict
        ``match``; the ``changed``, ``untokenizable``, ``extra`` (not in the
        golden) and ``missing`` (not in the run) step paths, in run order; and
        ``first_divergence``, ``None`` on a match. That is the first diverging
        plugin step in execution order (a container only diverges with one of
        its steps, unless it changed alone), else the first missing step, with
        its ``kind``, ``plugin``, ``expected`` and ``actual`` token and the
        ``parents`` whose tokens also differ.
    """
    expected = {
        p: e.model_dump() for p, e in {**golden.steps, **golden.containers}.items()
    }
    expected_tokens = {p: e["token"] for p, e in expected.items()}
    actual_tokens = {p: e["token"] for p, e in entries.items()}
    diverged = [p for p, t in actual_tokens.items() if expected_tokens.get(p) != t]
    untokenizable = [
        p for p in diverged if not re.fullmatch(TOKEN_PATTERN, actual_tokens[p])
    ]
    extra = [p for p in diverged if p not in expected and p not in untokenizable]
    changed = [p for p in diverged if p not in extra and p not in untokenizable]
    missing = [p for p in expected if p not in entries]

    first = next(
        (p for p in diverged if entries[p]["kind"] not in CONTAINER_KINDS),
        diverged[0] if diverged else (missing[0] if missing else None),
    )
    divergence = None
    if first is not None:
        entry = entries.get(first) or expected[first]
        prefix = first.rpartition("/")[0]
        parents = {}
        for dep in entry["parents"]:
            path = f"{prefix}/{dep.replace('.', '/')}".lstrip("/")
            if path not in expected and path not in entries:
                path = dep.replace(".", "/")  # a reference to a top-level step
            if expected_tokens.get(path) != actual_tokens.get(path):
                parents[path] = {
                    "expected": expected_tokens.get(path),
                    "actual": actual_tokens.get(path),
                }
        divergence = {
            "step": first,
            "kind": entry["kind"],
            "plugin": entry["plugin"],
            "expected": expected_tokens.get(first),
            "actual": actual_tokens.get(first),
            "parents": parents,
        }
    return {
        "match": first is None,
        "first_divergence": divergence,
        "changed": changed,
        "untokenizable": untokenizable,
        "extra": extra,
        "missing": missing,
    }


def golden_token_path(workflow: str, arch_set: str, package: str = "geoips") -> Path:
    """Return the golden token manifest path of *workflow* on *arch_set*.

    Parameters
    ----------
    workflow : str
        Workflow plugin name.
    arch_set : str
        Architecture set, see :func:`geoips.utils.types.architecture.detect_arch_set`.
    package : str, optional
        Plugin package that provides the workflow.

    Returns
    -------
    pathlib.Path
        ``$GEOIPS_TOKEN_DIR/<workflow>/<arch_set>.json`` when ``GEOIPS_TOKEN_DIR``
        is set, else the same under the package repository's ``tests/tokens``.
    """
    token_dir = config.test.token_dir
    if not token_dir:
        if not is_editable(package):
            raise ValueError(
                f"Package {package!r} is not installed in editable mode, so it has "
                "no tests/tokens directory. Set GEOIPS_TOKEN_DIR."
            )
        token_dir = Path(str(resources.files(package))).parent / "tests" / "tokens"
    return Path(token_dir) / workflow / f"{arch_set}.json"


def load_golden(
    workflow: str, precision: int | None
) -> tuple[TokenManifestModel | None, str | None]:
    """Load the golden manifest of *workflow* for this machine's architecture set.

    Parameters
    ----------
    workflow : str
        Workflow plugin name.
    precision : int or None
        Token precision of the run the golden will be compared with.

    Returns
    -------
    tuple
        ``(manifest, None)``, or ``(None, reason)`` when there is no usable
        golden: unknown architecture, no manifest for this set, one that does not
        validate (e.g. another ``schema_version``), or one made at another
        precision.
    """
    arch_set, arch = detect_arch_set()
    if arch_set is None:
        return None, f"no golden token set for this CPU architecture: {arch}"
    try:
        path = golden_token_path(workflow, arch_set)
    except ValueError as err:
        return None, str(err)
    if not path.exists():
        return None, (
            f"no {arch_set} golden tokens at {path}; create them with "
            f"'geoips test workflow {workflow} --write-tokens'"
        )
    try:
        golden = TokenManifestModel.load(path)
    except ValueError as err:  # pydantic's ValidationError is a ValueError
        return None, f"unusable golden tokens {path}: {err}"
    if golden.precision != precision:
        return None, (
            f"golden tokens {path} have precision {golden.precision}, this run "
            f"{precision}"
        )
    drift = [
        f"{field} {getattr(golden.env, field)} (now {now})"
        for field, now in capture_env().items()
        if field in TOKEN_ENV_FIELDS and getattr(golden.env, field) != now
    ]
    if drift:
        LOG.warning(
            "Golden tokens %s were made with %s; a token mismatch may come from "
            "the environment.",
            path,
            ", ".join(drift),
        )
    return golden, None


def token_diff(
    old: TokenManifestModel | None, new: TokenManifestModel
) -> list[tuple[str, str | None, str | None, str]]:
    """Return ``(step, old token, new token, parents)`` of every changed step.

    Steps follow *new*'s order, then the removed ones; a token is ``None``
    where its manifest lacks the step.
    """
    before = {**old.steps, **old.containers} if old else {}
    after = {**new.steps, **new.containers}
    rows = []
    for path in dict.fromkeys([*after, *before]):
        was, now = before.get(path), after.get(path)
        if (was and was.token) != (now and now.token):
            parents = ", ".join((now or was).parents)
            rows.append((path, was and was.token, now and now.token, parents))
    return rows


def update_golden(
    manifest: TokenManifestModel, path: str | os.PathLike | None = None
) -> tuple[Path, list[tuple] | None]:
    """Save *manifest* as the golden of its workflow on its architecture set.

    The set is the one detected on this machine (see ``from_tree``), so a
    machine never writes another architecture's goldens. Goldens are never
    written in CI (``$CI`` set). An existing manifest with the same tokens and
    precision is left untouched, so unchanged workflows keep their ``env``.

    Parameters
    ----------
    manifest : TokenManifestModel
        Manifest of a run whose output checks passed.
    path : str or os.PathLike, optional
        Write here instead of the golden manifest path; allowed in CI.

    Returns
    -------
    tuple
        The path, and the :func:`token_diff` rows against its previous
        manifest, or ``None`` when it was left untouched.

    Raises
    ------
    RuntimeError
        When asked to write a golden in CI.
    """
    if path is None:
        if os.environ.get("CI"):
            raise RuntimeError(
                "golden tokens are never updated in CI; refresh them on a "
                "developer machine of each architecture set"
            )
        path = golden_token_path(manifest.workflow, manifest.arch.set)
    path = Path(path)
    old = None
    if path.exists():
        try:
            old = TokenManifestModel.load(path)
        except ValueError as err:
            LOG.warning("Replacing unusable golden tokens %s: %s", path, err)
    fields = ("steps", "containers", "precision")
    if old and all(getattr(old, f) == getattr(manifest, f) for f in fields):
        return path, None
    diff = token_diff(old, manifest)
    manifest.save(path)
    return path, diff
