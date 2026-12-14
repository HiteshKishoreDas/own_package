"""Fixed-canvas figure export; no implicit style, resize, crop or close."""
from io import BytesIO
from pathlib import Path
import warnings
import matplotlib as mpl
from matplotlib.figure import Figure
from own_package import __version__
from .layout import check_naked
from .style import polish


_PROFILES = {
    'paper': ((6.5, 4.), 240, ('pdf', 'png')),
    'full-width': ((6.5, 4.), 240, ('pdf', 'png')),
    'single-column': ((3.25, 2.), 240, ('pdf', 'png')),
    'notebook': ((6.5, 4.), 240, ('png',)),
    'slides': ((8., 4.5), 240, ('png',)),
}


def export_profiles():
    """List supported destination profiles."""
    return tuple(_PROFILES)


def _profile(name):
    if not isinstance(name, str) or name not in _PROFILES:
        raise ValueError('Unknown profile; choose ' + ', '.join(_PROFILES))
    return _PROFILES[name]


def figsize(profile='paper'):
    """Return a destination's physical canvas in inches."""
    return _profile(profile)[0]


def savefig(fig, path, *, profile='paper', transparent=False, overwrite=False,
            strict=False, ignore=(), warn=True):
    """Export PDF/PNG or requested SVG; return a dictionary of output paths."""
    if not isinstance(fig, Figure):
        raise TypeError('fig must be one Matplotlib Figure')
    _, dpi, formats = _profile(profile)
    path = Path(path)
    if path.suffix:
        ext = path.suffix.lower().lstrip('.')
        if ext not in ('pdf', 'png', 'svg'):
            raise ValueError('Explicit output must be PDF, PNG or SVG')
        outputs = [(path, ext)]
    else:
        outputs = [(path.with_suffix('.' + ext), ext) for ext in formats]
    for output, _ in outputs:
        if output.is_dir() or (output.exists() and not overwrite):
            raise FileExistsError(output)
        if not output.parent.is_dir():
            raise FileNotFoundError(output.parent)
    check_naked(fig)
    # Audit owns log-label warnings, avoiding duplicate polish warnings.
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', UserWarning)
        polish(fig)
    from .audit import audit
    report = audit(fig, profile=profile, strict=strict, ignore=ignore, warn=warn)
    stamp = f'own-package {__version__}; Matplotlib {mpl.__version__}'
    buffers = []
    with mpl.rc_context({'savefig.bbox': None, 'savefig.pad_inches': 0.,
                         'pdf.fonttype': 42, 'pdf.use14corefonts': False, 'svg.fonttype': 'path'}):
        for output, ext in outputs:
            metadata = ({'Software': stamp} if ext == 'png' else
                        {'Creator': stamp} if ext == 'pdf' else
                        {'Creator': stamp, 'Description': stamp})
            data = BytesIO()
            fig.savefig(data, format=ext, dpi=dpi, bbox_inches=None, pad_inches=0,
                        transparent=transparent, metadata=metadata)
            buffers.append(data.getvalue())
    # Render all formats before creating files; exclusive creation protects originals.
    for (output, _), data in zip(outputs, buffers):
        with output.open('wb' if overwrite else 'xb') as stream:
            stream.write(data)
    return {'paths': tuple(output for output, _ in outputs), 'report': report}
