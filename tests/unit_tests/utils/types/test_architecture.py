# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Unit tests for geoips.utils.types.architecture."""

import io
import logging

import pytest

from geoips.pydantic_models.v1.tokens import EnvModel
from geoips.utils.types import architecture


@pytest.mark.parametrize(
    "machine,vendor,expected",
    [
        ("arm64", None, "arm"),
        ("aarch64", None, "arm"),
        ("x86_64", "AuthenticAMD", "x86_64"),
        ("x86_64", "GenuineIntel", "x86_64"),
        ("AMD64", "GenuineIntel", "x86_64"),  # Windows
        ("x86_64", "HygonGenuine", "x86_64"),
        ("x86_64", None, "x86_64"),
        ("riscv64", None, None),
    ],
)
def test_detect_arch_set(monkeypatch, caplog, machine, vendor, expected):
    """Machine type selects the architecture set; the vendor is only recorded."""
    monkeypatch.setattr(architecture.platform, "machine", lambda: machine)
    monkeypatch.setattr(
        architecture, "_cpu_vendor_and_model", lambda: (vendor, "Some CPU")
    )
    with caplog.at_level(logging.WARNING, logger=architecture.__name__):
        arch_set, info = architecture.detect_arch_set()
    assert arch_set == expected
    assert info == {"machine": machine.lower(), "vendor": vendor, "cpu": "Some CPU"}
    # An unsupported machine never blocks a run; it only logs the fallback
    assert ("full output checks" in caplog.text) == (expected is None)


def test_linux_cpuinfo(monkeypatch):
    """Vendor and model come from the first processor in /proc/cpuinfo."""
    cpuinfo = (
        "processor\t: 0\nvendor_id\t: AuthenticAMD\n"
        "model name\t: AMD EPYC 7413 24-Core Processor\n\n"
        "processor\t: 1\nvendor_id\t: AuthenticAMD\nmodel name\t: other\n"
    )
    monkeypatch.setattr(architecture.sys, "platform", "linux")
    monkeypatch.setattr(
        architecture, "open", lambda path: io.StringIO(cpuinfo), raising=False
    )
    assert architecture._cpu_vendor_and_model() == (
        "AuthenticAMD",
        "AMD EPYC 7413 24-Core Processor",
    )


def test_capture_env():
    """The captured environment fits the manifest's env block."""
    env = architecture.capture_env()
    EnvModel.model_validate(env)
    assert env["numpy"] and env["dask"] and env["xarray"]
