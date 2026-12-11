import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patheffects import Stroke, Normal
import numpy as np
import pytest

from own_package.plot import plot_2d_line as p2l


def test_line_outline():
    """Outlining an existing native line leaves its data/color unchanged."""
    fig, ax = plt.subplots()
    try:
        line, = ax.plot([0, 1], [2, 3], color="red", linewidth=2)
        assert p2l.line_outline(line, border_width=1, color="black") is line
        stroke, normal = line.get_path_effects()
        assert isinstance(stroke, Stroke) and isinstance(normal, Normal)
        assert stroke._gc["linewidth"] == 3
        np.testing.assert_array_equal(line.get_ydata(), [2, 3])
        assert line.get_color() == "red"
        fig.savefig(io.BytesIO(), format="png")
    finally:
        plt.close(fig)


def test_single_line_helper():
    """Smoothing, normalization, native options and outlines compose on caller axes."""
    fig, ax = plt.subplots()
    try:
        x = np.arange(7)
        line = p2l.plot_line(x, x**2, ax=ax, normalise=(2, 4), smooth_window=3,
                            color="blue", linewidth=2, marker="o", label="curve")
        np.testing.assert_allclose(line.get_xdata(), np.arange(1, 6) / 2)
        np.testing.assert_allclose(line.get_ydata(), np.array([5, 14, 29, 50, 77]) / 12)
        assert line.axes is ax and line.get_label() == "curve"
        assert line.get_marker() == "o" and len(line.get_path_effects()) == 2
    finally:
        plt.close(fig)


def test_multiline_delegates(monkeypatch):
    """The legacy entry point delegates curves and does not mutate plot settings."""
    calls = []
    plot_line = p2l.plot_line

    def record(*args, **kwargs):
        calls.append(1)
        return plot_line(*args, **kwargs)

    monkeypatch.setattr(p2l, "plot_line", record)
    norm = {"x_norm": 2.0, "y_norm": 4.0}
    x = np.arange(1, 8)
    fig, ax = plt.subplots()
    try:
        out = p2l.plot_multiline([x, x], [x**2, x], color_list=["red", "blue"],
                                normalise_list=norm, label_list=["a", "b"],
                                linewidth=2, mark_flag=True, new_fig=False, fig=fig, ax=ax)
        assert out == {"fig": fig, "ax": ax} and len(calls) == 2
        assert norm == {"x_norm": 2.0, "y_norm": 4.0}
        np.testing.assert_allclose(ax.lines[0].get_ydata(), x**2 / 4)
        assert ax.lines[1].get_color() == "blue"
        assert ax.lines[0].get_marker() == "o"
        out = p2l.plot_multiline([x, x], [x, x], color_list=np.array([1.0, 1.0]),
                                new_fig=False, fig=fig, ax=ax)
        assert len(calls) == 4
        out = p2l.plot_multiline([x, x], [x, x], normalise_list={"y_norm": [2, 4]},
                                linewidth=[1, 2], linestyle=["solid", "dashed"],
                                mark_flag=True, marker="*",
                                new_fig=False, fig=fig, ax=ax)
        np.testing.assert_allclose(ax.lines[-1].get_ydata(), x / 4)
        assert ax.lines[-1].get_linewidth() == 2
        assert ax.lines[-1].get_marker() == "*"
        fig.savefig(io.BytesIO(), format="png")
    finally:
        plt.close(fig)


def test_bad_line_inputs():
    """Invalid normalizations/windows fail before a curve is drawn."""
    fig, ax = plt.subplots()
    try:
        x = np.arange(7)
        for kwargs in ({"normalise": (0, 1)}, {"smooth_window": 4}, {"smooth_window": True}):
            with pytest.raises(ValueError):
                p2l.plot_line(x, x, ax=ax, **kwargs)
        assert not ax.lines
    finally:
        plt.close(fig)
