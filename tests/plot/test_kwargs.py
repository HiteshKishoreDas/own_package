import inspect
import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pytest

from own_package.plot.plot_2d_line import plot_multiline
from own_package.plot.plot_histogram import calc_histogram_1d


def test_compact_signatures():
    """Only data are required; native style/statistics controls are forwarded."""
    assert "linewidth" not in inspect.signature(plot_multiline).parameters
    assert "density" not in inspect.signature(calc_histogram_1d).parameters


def test_plot_option_dictionary():
    """Direct options override reusable defaults, including aliases, without mutation."""
    defaults = {"linewidth": 3, "color": "red", "alpha": 0.4, "linestyle": "--"}
    fig, ax = plt.subplots()
    try:
        out = plot_multiline([[0, 1, 2]], [[1, 3, 2]], kwargs=defaults,
                             lw=2, marker="*", label="curve", new_fig=False, fig=fig, ax=ax)
        line, = ax.lines
        assert out == {"fig": fig, "ax": ax}
        assert line.get_linewidth() == 2 and line.get_color() == "red"
        assert line.get_alpha() == 0.4 and line.get_linestyle() == "--"
        assert line.get_marker() == "*" and line.get_label() == "curve"
        assert defaults == {"linewidth": 3, "color": "red", "alpha": 0.4, "linestyle": "--"}
        fig.savefig(io.BytesIO(), format="png")
    finally:
        plt.close(fig)


def test_legacy_multiline_positions():
    """The former optional positional order still resolves to the same settings."""
    fig, ax = plt.subplots()
    try:
        out = plot_multiline([[0, 1]], [[2, 4]], ["blue"], None, None, ["old"],
                             "dashed", 2, False, 10, False, 5, "plasma", False, fig, ax, 1)
        assert out["ax"] is ax
        assert ax.lines[0].get_color() == "blue"
        assert ax.lines[0].get_label() == "old"
        with pytest.raises(TypeError):
            plot_multiline([[0, 1]], [[2, 4]], ["blue"], color_list=["red"])
    finally:
        plt.close(fig)


def test_numpy_keyword_forwarding():
    """Both existing dictionaries and direct NumPy options retain their semantics."""
    arr = np.array([0.0, 0.2, 0.8, 1.0])
    weights = np.array([1.0, 2.0, 3.0, 4.0])
    defaults = {"density": False, "weights": weights, "range": (0, 1)}
    out = calc_histogram_1d(arr, bins=2, kwargs=defaults, density=True)
    ref = np.histogram(arr, bins=2, density=True, weights=weights, range=(0, 1))
    np.testing.assert_allclose(out[0], ref[0])
    np.testing.assert_array_equal(out[1], ref[1])
    assert defaults["density"] is False
    old = calc_histogram_1d(arr, 2, False, 1.0, {"weights": weights})
    np.testing.assert_allclose(old[0], [3, 7])
    with pytest.raises(TypeError):
        calc_histogram_1d(arr, 2, bins=3)
