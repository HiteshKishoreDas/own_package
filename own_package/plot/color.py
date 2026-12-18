"""
Created Date: 2022-10-26 14:49:55 
Author: Hitesh Kishore Das
"""

import numpy as np

# import cmasher as cr
import colorsys
import json
import re
from importlib.resources import files
from functools import lru_cache

import matplotlib as mt
import matplotlib.pyplot as plt
import matplotlib.colors as mc


def create_color(col_list, cmap="plasma", log=False, vmin=None, vmax=None):
    """Legacy numeric-to-hex colors; accepts the new colormap names too."""
    norm = mc.LogNorm(vmin, vmax) if log else mc.Normalize(vmin, vmax)
    scale = continuous_line_colors(col_list, cmap, norm=norm)
    return [mc.to_hex(c) for c in scale['colors']]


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


_MPL_CYCLES = {'accent': 'Accent', 'dark2': 'Dark2', 'paired': 'Paired',
               'pastel1': 'Pastel1', 'pastel2': 'Pastel2', 'set1': 'Set1',
               'set2': 'Set2', 'set3': 'Set3', 'tab10': 'tab10'}


@lru_cache(maxsize=1)
def _palettes():
    path = files('own_package').joinpath('plot/palettes/cycles.json')
    return json.loads(path.read_text())


def color_cycles():
    """List named qualitative cycles, whose order and capacity are fixed."""
    return tuple(_MPL_CYCLES) + tuple(_palettes())


def _cycle_name(name):
    if not isinstance(name, str):
        return None
    key = re.sub(r'[\s_–—-]+', '', name.lower())
    aliases = {'ibm': 'carbon', 'ibmcarbon': 'carbon', 'petroff': 'petroff10',
               'tol': 'tol-bright', 'default': 'dark2', 'matplotlib': 'tab10'}
    return aliases.get(key) or next((s for s in color_cycles() if s.replace('-', '') == key), None)


def resolve_cmap(cmap):
    """Resolve a Matplotlib, CMasher or Scientific Colour Maps name/object."""
    if isinstance(cmap, mc.Colormap):
        return cmap
    import cmasher  # Register cmr.* only when color tools are used.
    import cmcrameri.cm
    for name in (cmap, 'cmr.' + str(cmap), 'cmc.' + str(cmap)):
        if name in mt.colormaps:
            return mt.colormaps[name]
    raise ValueError(f'Unknown colormap: {cmap!r}')


def colors(cmap, n=None, *, start=0., stop=1., fmt='float'):
    """Sample a colormap, or take the first n designed qualitative colors."""
    cycle = _cycle_name(cmap)
    palette = None
    if cycle is not None:
        palette = (mt.colormaps[_MPL_CYCLES[cycle]].colors if cycle in _MPL_CYCLES
                   else _palettes()[cycle])
    else:
        cmap = resolve_cmap(cmap)
        if cmap.name.startswith('cmc.') and cmap.name.endswith('S'):
            palette = cmap.colors
    if n is not None and (isinstance(n, bool) or not isinstance(n, (int, np.integer)) or n < 1):
        raise ValueError('n must be a positive integer or None')
    if not np.isfinite([start, stop]).all() or not 0 <= start < stop <= 1:
        raise ValueError('require 0 <= start < stop <= 1')
    if palette is not None:
        if (start, stop) != (0., 1.):
            raise ValueError('Qualitative palettes cannot be resampled with start/stop')
        n = len(palette) if n is None else n
        if n > len(palette):
            raise ValueError(f'Palette has only {len(palette)} colors')
        rgba = mc.to_rgba_array(palette[:n])
    else:
        n = cmap.N if n is None else n
        rgba = cmap(np.linspace(start, stop, n))
    if fmt == 'hex':
        return [mc.to_hex(c) for c in rgba]
    if fmt == 'int':
        return [tuple(c) for c in np.round(rgba[:, :3] * 255).astype(int)]
    if fmt != 'float':
        raise ValueError('fmt must be float, int or hex')
    return [tuple(c) for c in rgba[:, :3]]


def _values(values):
    if np.ma.isMaskedArray(values) and np.ma.getmaskarray(values).any():
        raise ValueError('Masked values need an explicit selection before color mapping')
    arr = np.asarray(values, dtype=float)
    if arr.ndim != 1 or not arr.size or not np.isfinite(arr).all():
        raise ValueError('values must be a nonempty finite one-dimensional array')
    return arr.copy()


def continuous_line_colors(values, cmap='rainforest', *, norm=None, vmin=None,
                           vmax=None, start=0., stop=1.):
    """Return values/colors/norm/cmap/mappable sharing one numeric color mapping."""
    values = _values(values)
    if norm is not None and (vmin is not None or vmax is not None):
        raise ValueError('Pass norm or vmin/vmax, not both')
    norm = mc.Normalize(vmin, vmax) if norm is None else norm
    if not isinstance(norm, mc.Normalize):
        raise TypeError('norm must be a Matplotlib Normalize')
    # Copy so autoscaling cannot mutate the caller's norm.
    import copy
    norm = copy.deepcopy(norm)
    norm.autoscale_None(values)
    if not np.isfinite([norm.vmin, norm.vmax]).all() or norm.vmin > norm.vmax:
        raise ValueError('Invalid normalization limits')
    if isinstance(norm, mc.LogNorm) and (np.any(values <= 0) or norm.vmin <= 0):
        raise ValueError('LogNorm requires positive values and limits')
    mapped = norm(values)
    if np.ma.getmaskarray(mapped).any() or not np.isfinite(mapped).all():
        raise ValueError('norm must map every value to a finite color coordinate')
    cmap = resolve_cmap(cmap)
    if (start, stop) != (0., 1.):
        # ponytail: subranges use 256 samples; increase only if finer truncation is needed.
        cmap = mc.ListedColormap(colors(cmap, 256, start=start, stop=stop))
    mappable = mt.cm.ScalarMappable(norm=norm, cmap=cmap)
    mappable.set_array(values)
    return {'values': values, 'colors': mappable.to_rgba(values), 'norm': norm,
            'cmap': cmap, 'mappable': mappable}


def discrete_line_colors(values, cmap='rainforest', *, norm=None, start=0., stop=1.):
    """Return equal color blocks in input order, with numeric centered labels."""
    values = _values(values)
    if len(np.unique(values)) != len(values):
        raise ValueError('Discrete values must be unique')
    if norm is None:
        rgba = colors(cmap, len(values), start=start, stop=stop)
    else:
        rgba = continuous_line_colors(values, cmap, norm=norm, start=start, stop=stop)['colors']
    cmap = mc.ListedColormap(rgba)
    centers = np.arange(len(values))
    boundaries = np.arange(len(values) + 1) - .5
    block_norm = mc.BoundaryNorm(boundaries, cmap.N)
    mappable = mt.cm.ScalarMappable(norm=block_norm, cmap=cmap)
    mappable.set_array(centers)
    return {'values': values, 'colors': mappable.to_rgba(centers), 'norm': block_norm,
            'cmap': cmap, 'mappable': mappable, 'ticks': centers,
            'ticklabels': [f'{v:g}' for v in values], 'boundaries': boundaries}


line_colors = continuous_line_colors


def colorbar(scale, ax, *, label=None, ticklabels=None, **kwargs):
    """Attach a matched, peer-balanced colorbar to a scale or native mappable."""
    from .layout import colorbar as place_bar
    return place_bar(scale, ax, label=label, ticklabels=ticklabels, **kwargs)


def inset_colorbar(scale, ax, **kwargs):
    """Attach an inset bar to a line scale or native image mappable."""
    from .layout import inset_colorbar as place_bar
    return place_bar(scale, ax, **kwargs)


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
