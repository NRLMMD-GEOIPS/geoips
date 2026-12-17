# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Unit tests for the image output checker's mismatch tolerance."""

import numpy as np
import pytest
from PIL import Image

from geoips.commandline import log_setup
from geoips.interfaces import output_checkers

pytest.importorskip("pixelmatch")

log_setup.setup_logging()

SIZE = 300
THRESHOLD = 0.05
SPACED_PIXELS = [(row, col) for row in range(5, SIZE, 10) for col in range(5, SIZE, 10)]


@pytest.fixture
def image_checker():
    """Return the image output checker plugin."""
    return output_checkers.get_plugin("image")


def _write_pair(tmp_path, changed_pixels):
    """Write a reference image and a copy with ``changed_pixels`` shifted by 128."""
    rng = np.random.default_rng(0)
    ref = rng.integers(0, 256, size=(SIZE, SIZE), dtype=np.uint8)
    out = ref.copy()
    for row, col in changed_pixels:
        out[row, col] ^= 128
    compare_dir = tmp_path / "compare"
    compare_dir.mkdir()
    ref_path = compare_dir / "image.png"
    out_path = tmp_path / "image.png"
    Image.fromarray(ref).save(ref_path)
    Image.fromarray(out).save(out_path)
    return str(out_path), str(ref_path)


def test_isolated_pixels_within_tolerance_match(tmp_path, image_checker):
    """Scattered single-pixel differences, as from resampling jitter, pass."""
    out_path, ref_path = _write_pair(tmp_path, SPACED_PIXELS[:30])
    assert image_checker.outputs_match(out_path, ref_path, threshold=THRESHOLD)


def test_same_number_of_clustered_pixels_do_not_match(tmp_path, image_checker):
    """The same number of differing pixels in one block fails."""
    block = [(row, col) for row in range(100, 105) for col in range(100, 106)]
    out_path, ref_path = _write_pair(tmp_path, block)
    assert not image_checker.outputs_match(out_path, ref_path, threshold=THRESHOLD)


def test_too_many_isolated_pixels_do_not_match(tmp_path, image_checker):
    """Isolated differences beyond their own allowance still fail."""
    out_path, ref_path = _write_pair(tmp_path, SPACED_PIXELS[:60])
    assert not image_checker.outputs_match(out_path, ref_path, threshold=THRESHOLD)


def test_zero_threshold_allows_no_isolated_pixels(tmp_path, image_checker):
    """A strict comparison fails on a single differing pixel."""
    out_path, ref_path = _write_pair(tmp_path, SPACED_PIXELS[:1])
    assert not image_checker.outputs_match(out_path, ref_path, threshold=0.0)


def test_count_isolated_mismatches(image_checker):
    """Only mismatches with no mismatched 8-neighbour count as isolated."""
    diff = np.zeros((20, 20, 3), dtype=np.uint8)
    red = image_checker.DIFF_COLOR
    diff[2, 2] = red
    diff[10, 10] = red
    diff[5, 5] = red
    diff[6, 6] = red
    diff[15, 3:6] = red
    diff[0, 19] = (200, 200, 200)
    assert image_checker.count_isolated_mismatches(Image.fromarray(diff)) == 2


@pytest.mark.parametrize("threshold, matches", [(THRESHOLD, True), (0.0, False)])
def test_call_passes_threshold(tmp_path, image_checker, threshold, matches):
    """Calling the plugin compares against ``compare_path`` with the threshold."""
    out_path, ref_path = _write_pair(tmp_path, SPACED_PIXELS[:30])
    retval = image_checker(
        compare_path=str(tmp_path / "compare"),
        output_products=[out_path],
        threshold=threshold,
    )
    assert (retval == 0) == matches


def test_compare_outputs_without_kwargs(tmp_path, image_checker):
    """compare_outputs works without output_checker_kwargs or checker_override."""
    out_path, ref_path = _write_pair(tmp_path, [])
    retval = image_checker.compare_outputs(str(tmp_path / "compare"), [out_path])
    assert retval == 0


def test_obp_kwargs_fill_product_placeholder(image_checker):
    """Under OBP, ``<product>`` in compare_path is filled from product_name."""
    kwargs = {"compare_path": "out/abi.<product>.clean", "product_name": "Infrared"}
    assert image_checker._normalize_obp_kwargs(kwargs)["compare_path"] == (
        "out/abi.Infrared.clean"
    )
    no_name = {"compare_path": "out/abi.<product>.clean"}
    assert image_checker._normalize_obp_kwargs(no_name)["compare_path"] == (
        "out/abi.<product>.clean"
    )
