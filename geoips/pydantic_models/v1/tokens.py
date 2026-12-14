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
        its split's, so they are not.
    """
    entries: dict[str, dict] = {}

    def visit(node, prefix):
        for name, child in node.children.items():
            attrs = child.attrs
            kind = attrs.get("plugin_kind")
            if kind is None:
                continue  # not a step node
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
