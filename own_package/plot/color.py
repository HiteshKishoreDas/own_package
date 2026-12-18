"""
Created Date: 2022-10-26 14:49:55 
Author: Hitesh Kishore Das
"""

import numpy as np

# import cmasher as cr
import colorsys

import matplotlib as mt
import matplotlib.pyplot as plt
import matplotlib.colors as mc


def create_color(col_list, cmap="plasma", log=False, vmin=None, vmax=None):

    cb_qnt = np.array(col_list)
    
    if vmin is None:
        vmin_arg = cb_qnt.min()
    else:
        vmin_arg = vmin
    if vmax is None:
        vmax_arg = cb_qnt.max()
    else:
        vmax_arg = vmax

    if log:
        cb_qnt = np.log10(cb_qnt)
        vmin_arg = np.log10(vmin_arg)
        vmax_arg = np.log10(vmax_arg)

    cmap_fn = mt.cm.get_cmap(cmap)
    line_col = cmap_fn((cb_qnt - vmin_arg) / (vmax_arg - vmin_arg))
    line_col = [mc.rgb2hex(line_col[i,:]) for i in range(np.shape(line_col)[0])]

    return line_col


def adjust_lightness(color, amount=0.5):
    try:
        c = mc.cnames[color]
    except:
        if "C" in color:
            c = list(mt.rcParams["axes.prop_cycle"])[int(color[1:])]["color"]
        else:
            c = color
    c = colorsys.rgb_to_hls(*mc.to_rgb(c))
    c = colorsys.hls_to_rgb(c[0], max(0, min(1, amount * c[1])), c[2])

    return mc.to_hex(c)


# Björn Ottosson's OKLab matrices; RGB below is linear-light sRGB.
_RGB_TO_LMS = np.array([
    [0.4122214708, 0.5363325363, 0.0514459929],
    [0.2119034982, 0.6806995451, 0.1073969566],
    [0.0883024619, 0.2817188376, 0.6299787005],
])
_LMS_TO_LAB = np.array([
    [0.2104542553, 0.7936177850, -0.0040720468],
    [1.9779984951, -2.4285922050, 0.4505937099],
    [0.0259040371, 0.7827717662, -0.8086757660],
])
_LAB_TO_LMS = np.linalg.inv(_LMS_TO_LAB)
_LMS_TO_RGB = np.linalg.inv(_RGB_TO_LMS)


def piecewise_log_norm(anchors, positions=None):
    """Map positive anchors to increasing colour coordinates, linear in log between anchors."""
    anchors = np.array(anchors, dtype=float)
    if anchors.ndim != 1 or anchors.size < 2:
        raise ValueError("supply at least two anchors on one axis")
    if positions is None:
        positions = np.linspace(0, 1, anchors.size)
    positions = np.array(positions, dtype=float)
    if positions.shape != anchors.shape or not np.all(np.isfinite(positions)):
        raise ValueError("supply one finite position per anchor")
    if not np.all(np.isfinite(anchors)) or np.any(anchors <= 0):
        raise ValueError("anchors must be finite and positive")
    if np.any(np.diff(anchors) <= 0) or np.any(np.diff(positions) <= 0):
        raise ValueError("anchors and positions must increase strictly")
    if positions[0] != 0 or positions[-1] != 1:
        raise ValueError("positions must span 0 to 1")

    log_anchors = np.log(anchors)

    def forward(values):
        return np.interp(np.log(values), log_anchors, positions)

    def inverse(values):
        return np.exp(np.interp(values, positions, log_anchors))

    return mc.FuncNorm((forward, inverse), vmin=anchors[0], vmax=anchors[-1], clip=True)


class BivariateColormap:
    """Blend lower-left, lower-right, upper-left and upper-right colours in OKLab."""

    def __init__(self, corners, xnorm=None, ynorm=None, *, out_of_range="clip",
                 out_of_gamut="clip"):
        rgba = mc.to_rgba_array(corners)
        if rgba.shape != (4, 4) or not np.all(np.isfinite(rgba)):
            raise ValueError("supply four finite Matplotlib corner colours")
        if out_of_range not in ("clip", "raise", "transparent"):
            raise ValueError("out_of_range must be clip, raise or transparent")
        if out_of_gamut not in ("clip", "raise"):
            raise ValueError("out_of_gamut must be clip or raise")

        self.xnorm = mc.Normalize(0, 1) if xnorm is None else xnorm
        self.ynorm = mc.Normalize(0, 1) if ynorm is None else ynorm
        self.out_of_range = out_of_range
        self.out_of_gamut = out_of_gamut

        rgb = rgba[:, :3]
        linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055)**2.4)
        lab = np.cbrt(linear @ _RGB_TO_LMS.T) @ _LMS_TO_LAB.T
        self._corners = np.column_stack((lab, rgba[:, 3]))

    def _axis_coord(self, values, norm):
        """Keep the input bounds visible even if the normalization itself clips."""
        values = np.ma.asarray(values, dtype=float).filled(np.nan)
        mask = ~np.isfinite(values)
        lo = getattr(norm, "vmin", None)
        hi = getattr(norm, "vmax", None)
        outside = np.zeros(values.shape, dtype=bool)
        if lo is not None:
            outside |= values < lo
            values = np.maximum(values, lo)
        if hi is not None:
            outside |= values > hi
            values = np.minimum(values, hi)

        sample = np.ma.array(values, mask=mask, ndmin=1)
        coord = np.ma.asarray(norm(sample), dtype=float).filled(np.nan).reshape(values.shape)
        invalid = mask | ~np.isfinite(coord)
        outside |= (coord < 0) | (coord > 1)
        if self.out_of_range == "raise" and np.any(outside | invalid):
            raise ValueError("coordinate outside the normalization domain")
        if self.out_of_range == "transparent":
            invalid |= outside
        return np.where(invalid, 0, np.clip(coord, 0, 1)), invalid

    def __call__(self, x, y):
        """Return RGBA with shape broadcast(x, y).shape + (4,); scalars give one colour."""
        x, bad_x = self._axis_coord(x, self.xnorm)
        y, bad_y = self._axis_coord(y, self.ynorm)
        x, y = x[..., None], y[..., None]
        c00, c10, c01, c11 = self._corners

        bottom = (1 - x) * c00 + x * c10
        top = (1 - x) * c01 + x * c11
        blend = (1 - y) * bottom + y * top
        # Use the same three-channel reduction for scalars and batches.
        lms = np.einsum("...j,ij->...i", blend[..., :3], _LAB_TO_LMS)**3
        linear = np.einsum("...j,ij->...i", lms, _LMS_TO_RGB)

        bad = bad_x | bad_y
        if self.out_of_gamut == "raise":
            # Ignore roundoff at black and saturated sRGB endpoints.
            outside = np.any((linear < -1e-10) | (linear > 1 + 1e-10), axis=-1)
            if np.any(outside & ~bad):
                raise ValueError("interpolated colour outside the sRGB gamut")
        linear = np.clip(linear, 0, 1)
        rgb = np.where(linear <= 0.0031308, 12.92 * linear, 1.055 * linear**(1 / 2.4) - 0.055)
        rgba = np.concatenate((rgb, blend[..., 3:]), axis=-1)
        return np.where(bad[..., None], 0, rgba)

    def colorbar(self, ax, *, xlabel="", ylabel="", xlim=None, ylim=None,
                 xticks=None, yticks=None, xscale="linear", yscale="linear",
                 bounds=(0.66, 0.66, 0.30, 0.30), cax=None, resolution=128):
        """Draw the map on cax or an inset in axes-fraction bounds; return its Axes."""
        def samples(norm, limits, scale):
            if limits is None:
                limits = (getattr(norm, "vmin", None), getattr(norm, "vmax", None))
            if None in limits:
                raise ValueError("supply colourbar limits for norms without fixed bounds")
            lo, hi = limits
            if not np.all(np.isfinite(limits)) or lo == hi:
                raise ValueError("supply distinct finite colourbar limits")
            if scale == "log":
                if min(limits) <= 0:
                    raise ValueError("log scale requires positive limits")
                return np.geomspace(lo, hi, 2 * resolution + 1)
            if scale != "linear":
                raise ValueError("colourbar scale must be linear or log")
            return np.linspace(lo, hi, 2 * resolution + 1)

        if not isinstance(resolution, (int, np.integer)) or resolution < 2:
            raise ValueError("resolution must be an integer of at least two")
        x = samples(self.xnorm, xlim, xscale)
        y = samples(self.ynorm, ylim, yscale)
        rgba = self(x[None, 1::2], y[1::2, None])

        if cax is None:
            cax = ax.inset_axes(bounds)
        mesh = cax.pcolormesh(x[::2], y[::2], np.zeros(rgba.shape[:2]), shading="flat")
        mesh.set_array(None)
        mesh.set_facecolors(rgba.reshape(-1, 4))
        cax.set(xscale=xscale, yscale=yscale, xlabel=xlabel, ylabel=ylabel)
        if xticks is not None:
            cax.set_xticks(xticks)
        if yticks is not None:
            cax.set_yticks(yticks)
        cax.set(xlim=(x[0], x[-1]), ylim=(y[0], y[-1]))
        return cax
