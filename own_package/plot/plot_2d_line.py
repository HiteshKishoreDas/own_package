"""Composable single-curve plotting and the legacy multiline entry point."""

import numpy as np
import cmasher as cr
import matplotlib as mt
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from own_package.data_analysis import array_operations as ao
from own_package.plot.text import text_outline


def line_outline(line, border_width=1, color=None):
    """Outline an existing line without changing its data; return the same artist."""
    if not np.isfinite(border_width) or border_width < 0:
        raise ValueError("border_width must be finite and nonnegative")
    color = mt.rcParams["lines.color"] if color is None else color
    text_outline(line, lw=line.get_linewidth() + border_width, color=color)
    return line


def plot_line(x_data, y_data, ax, normalise=(1.0, 1.0), smooth_window=None,
              border_width=1, **kwargs):
    """Plot one curve on caller axes, with optional smoothing, scaling and outline.
    Native Matplotlib options stay in kwargs; return the Line2D artist.
    """
    plot_x = np.asarray(x_data)
    plot_y = np.asarray(y_data)
    x_norm, y_norm = normalise
    if plot_x.ndim != 1 or plot_y.ndim != 1 or len(plot_x) != len(plot_y):
        raise ValueError("x_data and y_data must be matching one-dimensional arrays")
    if not np.all(np.isfinite(normalise)) or x_norm == 0 or y_norm == 0:
        raise ValueError("normalisation factors must be finite and nonzero")

    if smooth_window is not None:
        if (not isinstance(smooth_window, (int, np.integer)) or isinstance(smooth_window, bool) or
                smooth_window < 1 or smooth_window % 2 == 0 or smooth_window > len(plot_y)):
            raise ValueError("smooth_window must be an odd positive integer within the data length")
        plot_y = ao.smoothen(plot_y, window=smooth_window)
        start = smooth_window // 2
        plot_x = plot_x[start:start + len(plot_y)]

    plot_x = plot_x / x_norm
    plot_y = plot_y / y_norm
    line, = ax.plot(plot_x, plot_y, **kwargs)
    line_outline(line, border_width=border_width)
    return line


def plot_multiline(x_data_list, y_data_list, *args, kwargs=None, **plot_kwargs):
    """Draw curves with copied plot defaults and direct keyword overrides.
    Legacy optional positional/keyword options and the fig/ax result remain supported.
    """
    old_names = ("color_list", "ax_log", "normalise_list", "label_list", "linestyle",
                 "linewidth", "mark_flag", "markevery", "smooth_flag", "smooth_window",
                 "cmap", "new_fig", "fig", "ax", "border_width")
    if len(args) > len(old_names):
        raise TypeError("Too many positional options for plot_multiline")
    for name, value in zip(old_names, args):
        if name in plot_kwargs:
            raise TypeError(f"Multiple values for '{name}'")
        plot_kwargs[name] = value

    # Normalize aliases separately so direct lw/ls/c can override dictionary defaults.
    opts = mt.cbook.normalize_kwargs(dict(kwargs or {}), Line2D)
    opts.update(mt.cbook.normalize_kwargs(plot_kwargs, Line2D))
    color_list = opts.pop("color_list", None)
    ax_log = opts.pop("ax_log", None)
    normalise_list = opts.pop("normalise_list", None)
    label_list = opts.pop("label_list", None)
    linestyle = opts.pop("linestyle", "solid")
    linewidth = opts.pop("linewidth", mt.rcParams["lines.linewidth"])
    mark_flag = opts.pop("mark_flag", False)
    markevery = opts.pop("markevery", 10)
    smooth_flag = opts.pop("smooth_flag", False)
    smooth_window = opts.pop("smooth_window", 5)
    cmap = opts.pop("cmap", cr.rainforest)
    new_fig = opts.pop("new_fig", True)
    fig = opts.pop("fig", None)
    ax = opts.pop("ax", None)
    border_width = opts.pop("border_width", 1)
    common_color = opts.pop("color", None)
    common_label = opts.pop("label", None)

    N_line = len(y_data_list)
    ax_log = {} if ax_log is None else ax_log
    normalise_list = {} if normalise_list is None else normalise_list
    if len(x_data_list) != N_line:
        raise ValueError("x_data_list and y_data_list must have matching lengths")

    if color_list is None:
        line_col = [common_color] * N_line if common_color is not None else [f"C{i}" for i in range(N_line)]
    elif len(color_list) != N_line:
        raise ValueError("color_list needs one entry per curve")
    elif all(isinstance(col, str) for col in color_list):
        line_col = list(color_list)
    else:
        cb_qnt = np.asarray(color_list, dtype=float)
        if cb_qnt.ndim != 1 or not np.all(np.isfinite(cb_qnt)):
            raise ValueError("numeric colors must be a finite one-dimensional list")
        if ax_log.get("col_log", False):
            if np.any(cb_qnt <= 0):
                raise ValueError("logarithmic color values must be positive")
            cb_qnt = np.log10(cb_qnt)
        norm = mt.colors.Normalize(vmin=cb_qnt.min(), vmax=cb_qnt.max())
        line_col = mt.colormaps.get_cmap(cmap)(norm(cb_qnt))

    norms = []
    for name in ("x_norm", "y_norm"):
        values = normalise_list.get(name)
        if values is None:
            values = [1.0] * N_line
        elif np.isscalar(values):
            values = [values] * N_line
        elif len(values) == 1 and values[0] is None:
            values = [1.0] * N_line
        else:
            values = [1.0 if value is None else value for value in values]
        if len(values) != N_line or not np.all(np.isfinite(values)) or np.any(np.asarray(values) == 0):
            raise ValueError(f"{name} needs finite nonzero factors for every curve")
        norms.append(values)

    labels = [common_label] * N_line if label_list is None else label_list
    styles = [linestyle] * N_line if isinstance(linestyle, str) else linestyle
    widths = [linewidth] * N_line if np.isscalar(linewidth) else linewidth
    if any(len(values) != N_line for values in (labels, styles, widths)):
        raise ValueError("labels, line styles and widths need one entry per curve")
    line_args = opts
    if mark_flag:
        line_args.setdefault("marker", "o")
        line_args["markevery"] = markevery
    if new_fig:
        fig, ax = plt.subplots()
    elif fig is None or ax is None:
        raise ValueError("fig and ax are required when new_fig=False")

    for i in range(N_line):
        plot_line(x_data_list[i], y_data_list[i], ax=ax,
                  normalise=(norms[0][i], norms[1][i]),
                  smooth_window=smooth_window if smooth_flag else None,
                  border_width=border_width, color=line_col[i],
                  linestyle=styles[i], linewidth=widths[i], label=labels[i], **line_args)

    if ax_log.get("x_log", False):
        ax.set_xscale("log")
    if ax_log.get("y_log", False):
        ax.set_yscale("log")
    return {"fig": fig, "ax": ax}


if __name__ == "__main__":
    from PIL import Image, ImageOps

    style_lib = "../plot/style_lib/"
    # pallette = style_lib + "new_dark_pallette.mplstyle"
    pallette = style_lib + "new_bright_pallette.mplstyle"
    plot_style = style_lib + "plot_style.mplstyle"
    text_style = style_lib + "text.mplstyle"

    plt.style.use([pallette, plot_style, text_style])

    x_data_list = []
    x_data_list.append(np.linspace(0, 1, num=100))
    x_data_list.append(np.linspace(0, 1, num=100))
    x_data_list.append(np.linspace(0, 1, num=100))
    x_data_list.append(np.linspace(0, 1, num=100))
    x_data_list.append(np.linspace(0, 1, num=100))

    y_data_list = []
    y_data_list.append(np.sin(6 * np.linspace(0, 1, num=100)))
    y_data_list.append(np.sin(-2 * np.linspace(0, 1, num=100)))
    y_data_list.append(np.sin(3 * np.linspace(0, 1, num=100)))
    y_data_list.append(np.sin(-4 * np.linspace(0, 1, num=100)))
    y_data_list.append(np.sin(5 * np.linspace(0, 1, num=100)))

    plt_dict = plot_multiline(x_data_list, y_data_list)
    fig = plt_dict["fig"]
    fig.canvas.draw()

    im = Image.frombytes(
        "RGB", fig.canvas.get_width_height(), fig.canvas.tostring_rgb()
    )

    gray_im = ImageOps.grayscale(im)

    gray_im.show()
