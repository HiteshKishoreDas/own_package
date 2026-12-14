"""Colorbar placement and limit-safe borderless snapshots."""

import numpy as np
from matplotlib.transforms import Bbox
from mpl_toolkits.axes_grid1.inset_locator import inset_axes
from .style import _axes


def _scale(scale, ticklabels):
    mappable = scale['mappable'] if isinstance(scale, dict) else scale
    ticks = scale.get('ticks') if isinstance(scale, dict) else None
    labels = scale.get('ticklabels') if isinstance(scale, dict) else None
    labels = labels if ticklabels is None else list(ticklabels)
    if ticks is not None and len(labels) != len(ticks):
        raise ValueError('ticklabels must have one entry per discrete block')
    if ticks is None and ticklabels is not None:
        raise ValueError('ticklabels requires a discrete scale')
    if mappable.norm.vmin is not None and mappable.norm.vmin == mappable.norm.vmax:
        raise ValueError('Colorbar needs distinct limits; supply explicit vmin/vmax')
    return mappable, ticks, labels


def _finish(bar, ticks, labels, label, color=None):
    if ticks is not None:
        bar.set_ticks(ticks, labels=labels)
    if label is not None:
        bar.set_label(label)
    if color is not None:
        bar.outline.set_edgecolor(color)
        bar.ax.tick_params(colors=color, which='both')
        for axis in (bar.ax.xaxis, bar.ax.yaxis):
            axis.label.set_color(color)
            axis.get_offset_text().set_color(color)
    return bar


def colorbar(scale, ax, *, label=None, ticklabels=None, layout_axes=None, **kwargs):
    """Match a colorbar to target axes, reserving space equally across peer panels."""
    targets = list(dict.fromkeys(_axes(ax)))
    if not targets:
        raise ValueError('At least one target axes is required')
    fig = targets[0].figure
    peers = [a for a in fig.axes if not hasattr(a, '_colorbar')] if layout_axes is None else list(_axes(layout_axes))
    peers = list(dict.fromkeys(peers + targets))
    if any(a.figure is not fig for a in peers):
        raise ValueError('All axes must belong to the same figure')
    mappable, ticks, labels = _scale(scale, ticklabels)
    match = kwargs.get('cax') is None and not {'shrink', 'anchor'} & kwargs.keys()
    if kwargs.get('cax') is not None and kwargs['cax'].figure is not fig:
        raise ValueError('cax must belong to the target figure')
    bar = fig.colorbar(mappable, ax=peers, **kwargs)
    bar.ax._own_bar_targets = targets
    bar.ax._own_bar_peers = peers
    if match:
        locator = bar.ax.get_axes_locator()

        def locate(cax, renderer):
            box = locator(cax, renderer) if locator else cax.get_position(original=True)
            target = Bbox.union([a.get_position() for a in targets])
            if bar.orientation == 'vertical':
                return Bbox.from_extents(box.x0, target.y0, box.x1, target.y1)
            return Bbox.from_extents(target.x0, box.y0, target.x1, box.y1)

        bar.ax.set_axes_locator(locate)
        bar.ax._own_bar_match = True
    return _finish(bar, ticks, labels, label)


def inset_colorbar(scale, ax, *, loc='upper right horizontal', label_side=None,
                   label=None, ticklabels=None, width=None, height=None,
                   nudge=(0., 0.), color=None, borderpad=.5, **kwargs):
    """Inset a bar; compound edge locations infer orientation and inward labels."""
    parts = loc.lower().split()
    compound = parts[-1] in ('horizontal', 'vertical')
    orientation = parts.pop() if compound else kwargs.pop('orientation', 'vertical')
    loc = ' '.join(parts)
    if compound and label_side is not None:
        raise ValueError('Use compound loc or explicit label_side, not both')
    if orientation not in ('horizontal', 'vertical'):
        raise ValueError('orientation must be horizontal or vertical')
    if len(nudge) != 2 or not np.isfinite(nudge).all() or not np.isfinite(borderpad) or borderpad < 0:
        raise ValueError('nudge must have two finite axes fractions; borderpad >= 0')
    if compound:
        if orientation == 'horizontal' and ('upper' not in parts and 'lower' not in parts):
            raise ValueError('Horizontal compound loc needs upper/lower')
        if orientation == 'vertical' and ('left' not in parts and 'right' not in parts):
            raise ValueError('Vertical compound loc needs left/right')
        label_side = ('bottom' if 'upper' in parts else 'top') if orientation == 'horizontal' else ('right' if 'left' in parts else 'left')
    label_side = label_side or ('bottom' if orientation == 'horizontal' else 'right')
    allowed = ('top', 'bottom') if orientation == 'horizontal' else ('left', 'right')
    if label_side not in allowed:
        raise ValueError('label_side conflicts with orientation')
    mappable, ticks, labels = _scale(scale, ticklabels)
    width = width if width is not None else ('35%' if orientation == 'horizontal' else '5%')
    height = height if height is not None else ('5%' if orientation == 'horizontal' else '35%')
    cax = inset_axes(ax, width=width, height=height, loc=loc, borderpad=borderpad,
                     bbox_to_anchor=(*nudge, 1., 1.), bbox_transform=ax.transAxes)
    cax.set_in_layout(False)
    bar = ax.figure.colorbar(mappable, cax=cax, orientation=orientation, **kwargs)
    axis = bar.ax.xaxis if orientation == 'horizontal' else bar.ax.yaxis
    axis.set_ticks_position(label_side)
    axis.set_label_position(label_side)
    bar.ax._own_bar_targets = [ax]
    return _finish(bar, ticks, labels, label, color)


def check_naked(fig):
    """Reject unsafe post-setup aspect changes before any rendering/export."""
    for ax in fig.axes:
        if hasattr(ax, '_own_naked') and ax.get_aspect() != 'auto' and ax.get_adjustable() == 'datalim':
            raise ValueError('Naked fixed-aspect axes require adjustable="box", not "datalim"')


def naked(target, *, fill_canvas=True):
    """Hide axes decoration without changing data; fill only a one-axes figure."""
    axes = list(_axes(target))
    for ax in axes:
        if ax.get_aspect() != 'auto' and ax.get_adjustable() == 'datalim':
            raise ValueError('Naked fixed-aspect axes require adjustable="box"')
    for ax in axes:
        ax.set_axis_off()
        ax.set_title('')
        ax._own_naked = {'fill_canvas': bool(fill_canvas)}
        if fill_canvas and len(axes) == 1 and len(ax.figure.axes) == 1:
            ax.figure.set_layout_engine(None)
            ax.set_position([0, 0, 1, 1])
    return target
