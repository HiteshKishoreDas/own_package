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
