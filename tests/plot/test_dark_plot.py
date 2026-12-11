import colorsys

import numpy as np
from PIL import Image
import pytest

from own_package.plot.image_reverse import dark_plot


def test_neutral_inversion_and_color_lift(tmp_path):
    """Text/background/gray curves flip; dark blue remains blue and becomes lighter."""
    arr = np.array([[[255, 255, 255], [0, 0, 0], [80, 80, 80], [0, 0, 120]]], dtype=np.uint8)
    path = tmp_path / "plot.png"
    Image.fromarray(arr).save(path)
    out = np.array(dark_plot(path))
    np.testing.assert_array_equal(out[0, :3], [[0, 0, 0], [255, 255, 255], [175, 175, 175]])
    assert out[0, 3, 2] > arr[0, 3, 2]
    assert out[0, 3, 0] == out[0, 3, 1] < out[0, 3, 2]
    assert colorsys.rgb_to_hsv(*out[0, 3])[0] == pytest.approx(2 / 3)
    np.testing.assert_array_equal(np.array(Image.open(path)), arr)
    exact = np.array(dark_plot(path, lighten=0))
    np.testing.assert_array_equal(exact[0, 3], arr[0, 3])


def test_color_map_and_alpha(tmp_path):
    """Explicit target colors take precedence; matching uses original pixels, not cascades."""
    arr = np.array([[[200, 20, 20, 128], [201, 21, 20, 255], [0, 255, 0, 0]]], dtype=np.uint8)
    path = tmp_path / "colors.png"
    Image.fromarray(arr).save(path)
    out = np.array(dark_plot(path, color_map={"#c81414": "lime", "lime": "blue"}, color_tol=2))
    np.testing.assert_array_equal(out[0, :2, :3], [[0, 255, 0], [0, 255, 0]])
    np.testing.assert_array_equal(out[0, 2, :3], [0, 0, 255])
    np.testing.assert_array_equal(out[:, :, 3], arr[:, :, 3])


def test_jpeg_and_grayscale(tmp_path):
    """External JPEG and grayscale PNG load directly and produce saveable RGB images."""
    for suffix, mode in ((".jpg", "RGB"), (".png", "L")):
        path = tmp_path / ("source" + suffix)
        Image.new(mode, (12, 8), "white").save(path)
        out = dark_plot(path)
        assert out.mode == "RGB" and out.size == (12, 8)
        np.testing.assert_array_equal(np.array(out), 0)
        out.save(tmp_path / ("dark" + suffix))


def test_bad_dark_options(tmp_path):
    path = tmp_path / "source.png"
    Image.new("RGB", (2, 2), "white").save(path)
    for kwargs in ({"lighten": -1}, {"lighten": np.nan}, {"neutral_tol": -1},
                   {"color_tol": 300}, {"color_map": {"red": (999, 0, 0)}}):
        with pytest.raises(ValueError):
            dark_plot(path, **kwargs)
