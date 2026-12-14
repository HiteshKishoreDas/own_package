"""Conservative figure diagnostics; findings never invent or repair plot content."""
import warnings
import numpy as np
from matplotlib.figure import Figure
from matplotlib.colors import to_rgba
from .layout import check_naked


AUDIT_CODES = (
    'title.suptitle', 'title.axes', 'label.axis-x', 'label.axis-y', 'label.colorbar',
    'color.qualitative-repeat', 'axis.log-minor-labels', 'layout.unbalanced-panels',
    'layout.naked-gutter', 'figure.size', 'figure.dpi', 'canvas.artist-outside',
)


def _text(artist):
    return artist is not None and artist.get_visible() and bool(artist.get_text().strip())


def audit(fig, *, profile='paper', ignore=(), warn=True, strict=False):
    """Return {'ok', 'issues', 'ignored'}; strict raises for any unexempted finding."""
    from .export import _profile
    if not isinstance(fig, Figure):
        raise TypeError('fig must be a Matplotlib Figure')
    if isinstance(ignore, str):
        raise TypeError('ignore must be a sequence of exact audit codes')
    ignore = set(ignore)
    unknown = ignore.difference(AUDIT_CODES)
    if unknown:
        raise ValueError('Unknown audit codes: ' + ', '.join(sorted(unknown)))
    size, dpi, _ = _profile(profile)
    check_naked(fig)  # Cannot ignore settings that would alter scientific limits.
    fig.canvas.draw()
    if hasattr(fig.canvas, 'get_renderer'):
        renderer = fig.canvas.get_renderer()
    else:
        from matplotlib.backend_bases import _get_renderer
        renderer = _get_renderer(fig)
    issues = []

    def add(code, message, remedy, axes=None, severity='warning'):
        issues.append({'code': code, 'severity': severity, 'message': message,
                       'remedy': remedy, 'axes': axes})

    if not np.allclose(fig.get_size_inches(), size):
        add('figure.size', 'Canvas differs from selected profile', 'Create with subplots(profile=...), or exempt intentional size')
    if not np.isclose(fig.dpi, dpi):
        add('figure.dpi', 'Figure DPI differs from selected profile', 'Set figure DPI explicitly or exempt intentional DPI')
    if _text(fig._suptitle):
        add('title.suptitle', 'Figure has an exceptional suptitle', 'Prefer a caption or exempt the intentional title')
    decorations = list(fig.texts) + list(fig.legends)
    for attr in ('_supxlabel', '_supylabel'):
        artist = getattr(fig, attr, None)
        if artist is not None:
            decorations.append(artist)
    for i, ax in enumerate(fig.axes):
        if not ax.get_visible():
            continue
        bar = getattr(ax, '_colorbar', None)
        is_naked = hasattr(ax, '_own_naked')
        if is_naked:
            if ax._own_naked['fill_canvas'] and len(fig.axes) == 1:
                if not np.allclose(ax.get_position().bounds, (0, 0, 1, 1), atol=1e-6):
                    add('layout.naked-gutter', 'Fixed aspect leaves a naked gutter',
                        'Match canvas/data aspect or choose fill_canvas=False; do not silently stretch', i, 'error')
        elif ax.axison:
            if bar is not None:
                if not (_text(ax.xaxis.label) or _text(ax.yaxis.label)):
                    add('label.colorbar', 'Colorbar lacks a quantity label', 'Set colorbar label with quantity and units', i)
            else:
                for name, axis in (('x', ax.xaxis), ('y', ax.yaxis)):
                    shared = getattr(fig, '_supxlabel' if name == 'x' else '_supylabel', None)
                    if axis.get_visible() and not _text(axis.label) and not _text(shared):
                        add('label.axis-' + name, f'{name}-axis lacks a quantity label',
                            'Set an explicit quantity/unit label or exempt an intentional omission', i)
            if any(_text(t) for t in (ax.title, ax._left_title, ax._right_title)):
                add('title.axes', 'Axes has an exceptional title', 'Prefer labels/in-panel context or exempt the intentional title', i)
        signatures = {}
        for line in ax.lines:
            label = line.get_label()
            if not line.get_visible() or not label or label.startswith('_'):
                continue
            signature = (to_rgba(line.get_color(), line.get_alpha()), line.get_linestyle(),
                         str(line.get_marker()), line.get_linewidth())
            if signature in signatures and signatures[signature] != label:
                add('color.qualitative-repeat', 'Distinct labeled categories have identical line appearance',
                    'Use distinct colors, dashes or markers; inspect overlapping curves', i)
                break
            signatures[signature] = label
        decorations.extend(ax.texts)
        legend = ax.get_legend()
        if legend is not None:
            decorations.append(legend)
        if not ax.axison:
            continue
        decorations.extend([ax.title, ax._left_title, ax._right_title])
        for name, axis in (('x', ax.xaxis), ('y', ax.yaxis)):
            if not axis.get_visible():
                continue
            decorations.extend([axis.label, axis.get_offset_text()])
            lo, hi = sorted(axis.get_view_interval())
            for minor in (False, True):
                ticks = axis.get_minor_ticks() if minor else axis.get_major_ticks()
                locs = axis.get_minorticklocs() if minor else axis.get_majorticklocs()
                active = [tick for pos, tick in zip(locs, ticks) if lo <= pos <= hi]
                for tick in active:
                    decorations.extend([tick.label1, tick.label2])
                if minor and axis.get_scale() == 'log' and any(_text(t.label1) or _text(t.label2) for t in active):
                    add('axis.log-minor-labels', f'{name}-axis has labeled minor log ticks',
                        f'Use suppress_minor_labels(ax, axis="{name}") or exempt intentional labels', i)
        if getattr(ax, '_own_bar_match', False):
            peers = ax._own_bar_peers
            sizes = [(a.get_position().width, a.get_position().height) for a in peers]
            # ponytail: geometric heuristic, compare only same-sized original slots.
            slots = [(a.get_position(original=True).width, a.get_position(original=True).height) for a in peers]
            for j in range(1, len(peers)):
                if np.allclose(slots[j], slots[0], rtol=.01) and not np.allclose(sizes[j], sizes[0], rtol=.01):
                    add('layout.unbalanced-panels', 'Peer panels have unequal drawn sizes',
                        'Check aspect ratios; use matching geometry or explicit layout_axes', i)
                    break
    # Also diagnose ordinary native colorbars that stole space from one grid peer.
    panels = [a for a in fig.axes if not hasattr(a, '_colorbar') and a.get_visible()]
    groups = {}
    for ax in panels:
        spec = getattr(ax, 'get_subplotspec', lambda: None)()
        if spec is not None:
            spec = spec.get_topmost_subplotspec()
            key = (spec.get_gridspec(), spec.rowspan.stop - spec.rowspan.start,
                   spec.colspan.stop - spec.colspan.start)
            groups.setdefault(key, []).append(ax)
    for peers in groups.values():
        if len(peers) < 2:
            continue
        # Unequal explicit GridSpec ratios are intentional, not an imbalance.
        grid = peers[0].get_subplotspec().get_topmost_subplotspec().get_gridspec()
        if len(set(grid.get_width_ratios())) > 1 or len(set(grid.get_height_ratios())) > 1:
            continue
        sizes = [(a.get_position().width, a.get_position().height) for a in peers]
        if not np.allclose(sizes, sizes[0], rtol=.01) and any(hasattr(a, '_colorbar') for a in fig.axes):
            add('layout.unbalanced-panels', 'Equal GridSpec peers have unequal drawn sizes',
                'Use matched colorbar with all peer layout_axes or exempt intentional geometry')
    canvas = fig.bbox
    for artist in dict.fromkeys(decorations):
        if not artist.get_visible() or (hasattr(artist, 'get_text') and not _text(artist)):
            continue
        box = artist.get_window_extent(renderer)
        if not np.isfinite(box.extents).all() or box.width == 0 or box.height == 0:
            continue
        if box.x0 < canvas.x0 - 1 or box.y0 < canvas.y0 - 1 or box.x1 > canvas.x1 + 1 or box.y1 > canvas.y1 + 1:
            add('canvas.artist-outside', 'Text or decoration extends outside the fixed canvas',
                'Move the decoration or adjust explicit layout; export does not crop/resize', severity='error')
    active = [issue for issue in issues if issue['code'] not in ignore]
    report = {'ok': not active, 'issues': active,
              'ignored': [issue for issue in issues if issue['code'] in ignore]}
    codes = ', '.join(dict.fromkeys(issue['code'] for issue in active))
    if strict and active:
        raise ValueError('Figure audit failed: ' + codes)
    if warn and active:
        warnings.warn('Figure audit: ' + codes, UserWarning, stacklevel=2)
    return report
