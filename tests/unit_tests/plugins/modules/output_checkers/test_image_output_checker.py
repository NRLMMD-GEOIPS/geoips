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

SIZE = 300  # 90000 pixels
THRESHOLD = 0.05
# At THRESHOLD, up to 4 clustered (90000 * 0.05 / 1000) and 45 isolated
# (90000 * 0.05 / 100) mismatched pixels are allowed.
SPACED_PIXELS = [(row, col) for row in range(5, SIZE, 10) for col in range(5, SIZE, 10)]


@pytest.fixture
def image_checker():
    """Return the image output checker plugin."""
    return output_checkers.get_plugin("image")


def _write_pair(tmp_path, changed_pixels):
    """Write a reference image and a copy with ``changed_pixels`` inverted."""
    rng = np.random.default_rng(0)
    ref = rng.integers(0, 256, size=(SIZE, SIZE), dtype=np.uint8)
    out = ref.copy()
    for row, col in changed_pixels:
        out[row, col] = 255 - out[row, col] if abs(int(out[row, col]) - 128) > 64 else 0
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
    diff[2, 2] = red  # isolated
    diff[10, 10] = red  # isolated
    diff[5, 5] = red  # diagonal pair: clustered
    diff[6, 6] = red
    diff[15, 3:6] = red  # row of three: clustered
    diff[0, 19] = (200, 200, 200)  # faded background pixel, not a mismatch
    assert image_checker.count_isolated_mismatches(Image.fromarray(diff)) == 2
