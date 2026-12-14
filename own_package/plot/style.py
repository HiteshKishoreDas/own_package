"""Opt-in Matplotlib styles and fonts, inspired by dbfplot's public features."""

from contextlib import ExitStack, contextmanager
from functools import lru_cache
from importlib.resources import as_file, files
import warnings

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.markers import MarkerStyle


# family, math renderer, optional external-LaTeX preamble
_FONTS = {
    "computer-modern": ("cmr10", "cm", ""),
    "computer-modern-sans": ("cmss10", "dejavusans", r"\usepackage{sfmath}"),
    "times": ("STIXGeneral", "stix", r"\usepackage{mathptmx}"),
    "palatino": ("Palatino", "stix", r"\usepackage{mathpazo}"),
    "helvetica": ("Helvetica", "dejavusans", r"\usepackage{helvet}\usepackage{sfmath}"),
    "erewhon": ("erewhon", "custom", r"\usepackage{erewhon}\usepackage[erewhon]{newtxmath}"),
    "libertinus": ("Libertinus Serif", "custom", r"\usepackage{libertinus}\usepackage{libertinust1math}"),
    "xcharter": ("XCharter", "custom", r"\usepackage{XCharter}\usepackage[xcharter]{newtxmath}"),
    "fira": ("Fira Sans", "custom", r"\usepackage[sfdefault]{FiraSans}\usepackage{newtxsf}"),
    "arsenal": ("Arsenal", "custom", None),
}
_ALIASES = {"cm": "computer-modern", "cmr": "computer-modern",
            "cmss": "computer-modern-sans", "libertinus-serif": "libertinus",
            "fira-sans": "fira", "x-charter": "xcharter"}
_FONT_FILES = ExitStack()  # Keep extracted resources alive for deferred rendering.


def font_presets(latex=False):
    """List presets; latex=True excludes unsupported classic-LaTeX setups."""
    return tuple(name for name, (_, _, tex) in _FONTS.items()
                 if not latex or tex is not None)


@lru_cache(maxsize=1)
def _load_fonts():
    for item in files("own_package").joinpath("plot/fonts").iterdir():
        if item.name.endswith(".otf"):
            path = _FONT_FILES.enter_context(as_file(item))
            font_manager.fontManager.addfont(str(path))


def _font_settings(font, latex):
    opts = {"text.usetex": latex}
    if font is None:
        font = "computer-modern" if latex else "default"
    if not isinstance(font, str):
        if latex:
            raise ValueError("LaTeX requires a named font preset, not a fallback list")
        names = list(font)
        if not names or any(not isinstance(name, str) or not name.strip() for name in names):
            raise ValueError("font must be a nonempty family name or list of names")
        opts["font.family"] = names
        return opts

    name = font.strip().lower().replace(" ", "-").replace("_", "-")
    name = _ALIASES.get(name, name)
    if latex and name in ("serif", "sans", "sans-serif"):
        name = "computer-modern" if name == "serif" else "computer-modern-sans"
    if name in ("default", "matplotlib"):
        keys = [key for key in mpl.rcParamsDefault
                if key.startswith(("font.", "mathtext.")) or key == "text.latex.preamble"]
        opts.update({key: mpl.rcParamsDefault[key] for key in keys})
        return opts
    if name not in _FONTS:
        if latex:
            raise ValueError("Unknown LaTeX preset; choose from " + ", ".join(font_presets(True)))
        if not font.strip():
            raise ValueError("font name must not be empty")
        opts["font.family"] = [font]
        return opts

    face, math, tex = _FONTS[name]
    sans = name in ("computer-modern-sans", "helvetica", "fira", "arsenal")
    family = "sans-serif" if sans else "serif"
    if latex and tex is None:
        raise ValueError("Arsenal needs LuaLaTeX/XeLaTeX; use font='arsenal' without latex=True")
    if math == "custom":
        _load_fonts()
        opts.update({"mathtext.rm": face, "mathtext.it": face + ":italic",
                     "mathtext.bf": face + ":bold", "mathtext.cal": "STIXGeneral",
                     "mathtext.sf": face if sans else "DejaVu Sans",
                     "mathtext.tt": "DejaVu Sans Mono", "mathtext.fallback": "stix"})
        if "mathtext.bfit" in mpl.rcParams:
            opts["mathtext.bfit"] = face + ":italic:bold"
    if latex and name == "computer-modern":
        face = "Computer Modern Roman"
    elif latex and name == "computer-modern-sans":
        face = "Computer Modern Sans Serif"
    opts.update({"font.family": [family], "font." + family: [face, "DejaVu Sans" if sans else "DejaVu Serif"],
                 "mathtext.fontset": math, "text.latex.preamble": tex or ""})
    return opts


def _settings(font, latex, overrides, cycle):
    with as_file(files("own_package").joinpath("plot/style_lib/scientific.mplstyle")) as path:
        opts = dict(mpl.rc_params_from_file(path, use_default_template=False))
    opts.update(_font_settings(font, latex))
    if cycle is not None:
        from .color import colors, _cycle_name
        if _cycle_name(cycle) is None:
            raise ValueError('cycle must be a named qualitative palette')
        opts['axes.prop_cycle'] = mpl.cycler(color=colors(cycle))
    if overrides is not None:
        opts.update(overrides)
    return mpl.RcParams(opts)  # Validate everything before changing global settings.


def use(*, font=None, latex=False, overrides=None, cycle='dark2'):
    """Apply the scientific style globally; overrides are native rcParams."""
    mpl.rcParams.update(_settings(font, latex, overrides, cycle))


@contextmanager
def style_context(*, font=None, latex=False, overrides=None, cycle='dark2'):
    """Apply the scientific style temporarily, restoring rcParams on exit."""
    with mpl.rc_context(_settings(font, latex, overrides, cycle)):
        yield


def _axes(target):
    if isinstance(target, Axes):
        yield target
    elif isinstance(target, Figure):
        yield from target.axes
    else:
        for item in target:
            yield from _axes(item)


def suppress_minor_labels(target, axis="both"):
    """Hide minor labels on axes/figure/axes arrays without removing ticks."""
    if axis not in ("x", "y", "both"):
        raise ValueError("axis must be x, y or both")
    for ax in _axes(target):
        if axis in ("x", "both"):
            ax.tick_params(axis="x", which="minor", labelbottom=False, labeltop=False)
        if axis in ("y", "both"):
            ax.tick_params(axis="y", which="minor", labelleft=False, labelright=False)
    return target


def polish(target):
    """Round tick caps and warn about visible log-minor labels; retain data/layout."""
    for ax in _axes(target):
        for name, axis in (("x", ax.xaxis), ("y", ax.yaxis)):
            for tick in axis.get_major_ticks() + axis.get_minor_ticks():
                for line in (tick.tick1line, tick.tick2line):
                    line.set_marker(MarkerStyle(line.get_marker(), capstyle="round", joinstyle="round"))
            if axis.get_scale() != "log":
                continue
            locs = axis.get_minorticklocs()
            labels = axis.get_minor_formatter().format_ticks(locs)
            lo, hi = sorted(axis.get_view_interval())
            ticks = axis.get_minor_ticks(len(locs))
            if any(lo <= pos <= hi and label and
                   (tick.label1.get_visible() or tick.label2.get_visible())
                   for pos, label, tick in zip(locs, labels, ticks)):
                warnings.warn(f"Log {name}-axis has minor labels; use suppress_minor_labels(target, axis='{name}')",
                              UserWarning, stacklevel=2)
    return target


def subplots(*args, naked=False, profile=None, **kwargs):
    """Create ordinary Matplotlib subplots and polish ticks; no implicit style."""
    if profile is not None:
        from .export import _profile
        if 'figsize' in kwargs or 'dpi' in kwargs:
            raise ValueError('Use profile or explicit figsize/dpi, not both')
        size, dpi, _ = _profile(profile)
        kwargs.update(figsize=size, dpi=dpi)
    fig, ax = plt.subplots(*args, **kwargs)
    if naked:
        from .layout import naked as hide_axes
        hide_axes(ax)
    polish(fig)
    return fig, ax
