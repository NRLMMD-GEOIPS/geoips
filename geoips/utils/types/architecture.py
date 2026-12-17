# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Detect the CPU architecture set and software environment of golden tokens.

Floating point results, and so step output tokens, can differ between CPU
architectures, so golden token manifests are stored per architecture set
(``arm`` or ``x86_64``). AMD and Intel share the ``x86_64`` set: where their
tokens differ, the cause is the math library and SIMD dispatch, not the vendor,
so a vendor split would not isolate it. An unrecognized machine has no set: its
tokens are never compared, and the full output checks run instead.
"""

from __future__ import annotations

import importlib.metadata
import logging
import platform
import subprocess
import sys

LOG = logging.getLogger(__name__)

# Golden token architecture set of each lowercased ``platform.machine()``
ARCH_SETS = {"arm64": "arm", "aarch64": "arm", "x86_64": "x86_64", "amd64": "x86_64"}
_VENDORS = ("AuthenticAMD", "GenuineIntel")
_ENV_PACKAGES = ("geoips", "numpy", "dask", "xarray")


def _sysctl(name: str) -> str | None:
    try:
        out = subprocess.run(
            ["sysctl", "-n", name], capture_output=True, text=True, timeout=5
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() or None


def _cpu_vendor_and_model() -> tuple[str | None, str | None]:
    """Return this CPU's ``(vendor, model)``, ``None`` where unknown."""
    if sys.platform.startswith("linux"):
        info: dict[str, str] = {}
        try:
            with open("/proc/cpuinfo") as fobj:
                for line in fobj:
                    key, _, value = line.partition(":")
                    info.setdefault(key.strip(), value.strip())
        except OSError:
            pass
        return info.get("vendor_id"), info.get("model name")
    if sys.platform == "darwin":
        return _sysctl("machdep.cpu.vendor"), _sysctl("machdep.cpu.brand_string")
    # Windows, e.g. "Intel64 Family 6 Model 158 Stepping 10, GenuineIntel"
    processor = platform.processor()
    vendor = next((name for name in _VENDORS if name in processor), None)
    return vendor, processor or None


def detect_arch_set() -> tuple[str | None, dict]:
    """Return this machine's golden token architecture set and CPU details.

    Returns
    -------
    tuple of (str or None, dict)
        ``"arm"``, ``"x86_64"`` or ``None`` for any other machine,
        and a dict with the ``machine``, CPU ``vendor`` and ``cpu`` model.
    """
    machine = platform.machine().lower()
    vendor, cpu = _cpu_vendor_and_model()
    arch_set = ARCH_SETS.get(machine)
    if arch_set is None:
        LOG.warning(
            "No golden token set for CPU architecture %r (vendor %r): tokens are "
            "not compared, so the full output checks run.",
            machine,
            vendor,
        )
    return arch_set, {"machine": machine, "vendor": vendor, "cpu": cpu}


def _blas_info() -> dict | None:
    """Return the BLAS library ``name``, ``version`` and ``threads``."""
    try:
        from threadpoolctl import threadpool_info
    except ImportError:
        pass
    else:
        for lib in threadpool_info():
            if lib.get("user_api") == "blas":
                return {
                    "name": lib.get("internal_api"),
                    "version": lib.get("version"),
                    "threads": lib.get("num_threads"),
                }
    import numpy as np

    try:
        blas = np.show_config(mode="dicts")["Build Dependencies"]["blas"]
    except (TypeError, KeyError):
        return None
    # The thread count is only known through threadpoolctl
    return {"name": blas.get("name"), "version": blas.get("version"), "threads": None}


def _version(distribution: str) -> str | None:
    try:
        return importlib.metadata.version(distribution)
    except importlib.metadata.PackageNotFoundError:
        return None


def capture_env() -> dict:
    """Return the software environment that step output tokens depend on.

    Returns
    -------
    dict
        Installed ``geoips``, ``numpy``, ``dask`` and ``xarray`` versions, the
        ``python`` version, ``blas`` library details, ``platform`` and
        ``byteorder``.
    """
    env = {name: _version(name) for name in _ENV_PACKAGES}
    env.update(
        python=platform.python_version(),
        blas=_blas_info(),
        platform=sys.platform,
        byteorder=sys.byteorder,
    )
    return env
