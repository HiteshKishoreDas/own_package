# Plotting and rendering

[Home](index.md) · [Readers](readers.md) · [Analysis](analysis.md) ·
[Utilities](utilities.md) · [Dependencies](dependencies.md)

## Entry points

| Source | Purpose and result |
| --- | --- |
| [plot_2d_image.py](../own_package/plot/plot_2d_image.py) | `plot_slice`, `plot_projection`, `plot_streamline`, `plot_line_integral_convolution`; dictionaries containing `fig`, `ax`, `slc`, and optionally `cbar`. Existing figure/axes can be passed where supported. |
| [plot_2d_line.py](../own_package/plot/plot_2d_line.py) | `line_outline` for existing lines, `plot_line` for one curve, and `plot_multiline` for lists of curves. Shared smoothing/scaling/outline logic. |
| [plot_histogram.py](../own_package/plot/plot_histogram.py) | `calc_histogram_1d`, `plot_histogram_1d`, `plot_histogram_2d`. Histogram calculation returns NumPy's counts and bin edges. |
| [plot_3d.py](../own_package/plot/plot_3d.py) | Scatter/voxel experiments, opacity functions, and four-layer `full_render`; Matplotlib, not an external ray-marching engine. |
| [projection_render.py](../own_package/plot/projection_render.py) | `project_on_plane`, `project_along_normal`; camera-oriented weighted projection into a NumPy image. |
| [parallel.py](../own_package/plot/parallel.py) | `parallelise` uses a process pool for independent function calls; `parallel_plot_fn` is an experiment-oriented snapshot driver. |
| [color.py](../own_package/plot/color.py) | Color construction/lightness helpers. |
| [image_reverse.py](../own_package/plot/image_reverse.py) | Pillow-based inversion and custom image transformations. |
| [video.py](../own_package/plot/video.py) | `make_video` invokes external ffmpeg through a shell command. |

Other presentation helpers live in [axes.py](../own_package/plot/axes.py),
[legend.py](../own_package/plot/legend.py),
[marker.py](../own_package/plot/marker.py),
[text.py](../own_package/plot/text.py), and
[combine.py](../own_package/plot/combine.py).
[style_lib](../own_package/plot/style_lib/) holds packaged Matplotlib styles.

## Opt-in styles and fonts (dbfplot integration, batch 1)

[style.py](../own_package/plot/style.py) adds `use`, `style_context`, `subplots`,
`polish`, `suppress_minor_labels` and `font_presets`. Importing it does not apply
a style. Existing plot helpers and palettes keep their behavior.

```python
import matplotlib.pyplot as plt
from own_package.plot import style

with style.style_context(font="libertinus", overrides={"lines.linewidth": 2}):
    fig, ax = style.subplots()
    ax.plot([1, 2, 3], [2, 4, 3])
    ax.set(xlabel="Sample", ylabel="Value")
    style.polish(fig)  # Repeat after final limits/locators are set.
    # Save inside the context: rendering settings are restored on exit.
    fig.savefig("styled_plot.png")
    plt.close(fig)
```

The context uses a 6.5-by-4-inch, 240-DPI canvas, inward ticks on all four sides,
and rounded line/tick caps. It restores rcParams even after exceptions. `use`
applies the same settings globally; `subplots` alone uses the current style.
Explicit styling now selects Dark2; pass cycle=None to retain the current cycle.
`overrides` accepts native Matplotlib rcParams and takes precedence.

Five bundled presets (`erewhon`, `libertinus`, `xcharter`, `fira`, `arsenal`)
register packaged fonts lazily, without installing system fonts. Other presets:
`computer-modern`, `computer-modern-sans`, `times`, `palatino`, `helvetica`.
Use an installed family name or fallback list for custom fonts, or `default`
for Matplotlib typography. Nonbundled fonts use installed families and fallbacks;
Times uses STIXGeneral for its native Times-like face. Custom math letters use
the selected font with STIX symbol fallback, not a complete matching math font.
See [font sources and licenses](../own_package/plot/fonts/README.md).

`latex=True` selects external LaTeX (Computer Modern by default); it requires a
working TeX installation and the chosen preset's packages. `font_presets(latex=True)`
lists supported configurations. Arsenal requires a different TeX engine and is
rejected with `latex=True`; font fallback lists are native-renderer only.
External TeX rendering has not been qualified in this environment.

`polish` warns about visible minor log labels without changing them. Call
`suppress_minor_labels(ax, axis="y")` to hide those labels while retaining tick
marks. These helpers accept a Figure, Axes or nested axes arrays, retain limits,
normalization, aspect and layout, and never choose a GUI/backend for the user.
Temporary font registration remains process-wide, but style settings restore.

Runnable gallery: [plot_style.py](../examples/plot_style.py). For automated runs,
set `MPLBACKEND=Agg` before invoking Python; the example saves and closes figures.

## Standalone line helpers

`line_outline(line, border_width=1, color=None)` changes only an existing
Matplotlib line's path effects and returns the same artist. Its outline stroke
width is the native line width plus `border_width`; `color=None` uses the current
`lines.color` rcParam, preserving the old multiline convention. It reuses
[text_outline](../own_package/plot/text.py), whose Stroke/Normal operation works
on line artists as well as text. Existing text callers remain unchanged.

`plot_line(x_data, y_data, ax, normalise=(1.0, 1.0), smooth_window=None,
border_width=1, **kwargs)` plots one matching pair of one-dimensional arrays on
caller-supplied axes and returns its `Line2D`. Pass native Matplotlib color,
label, linestyle, linewidth and marker options through `kwargs`. Normalization
factors are finite and nonzero; smoothing uses the existing valid-window average
with center-sample x coordinates and requires an odd positive window within the
data length. Disable smoothing with `None`.

`plot_multiline` preserves its keyword names, positional order, figure/axes reuse,
and `{"fig": fig, "ax": ax}` result. It prepares per-curve options and calls
`plot_line` once per curve. Scalar or per-curve normalizations/styles/widths are
supported without mutating caller settings. Integer line widths and NumPy color
arrays are handled; numeric color values use native Matplotlib normalization,
including equal values. Named-color lists retain their supplied colors.
The compact keyword interface below builds on this extraction.

```python
import matplotlib.pyplot as plt
from own_package.plot.plot_2d_line import plot_line, line_outline

fig, ax = plt.subplots()
line = plot_line([0, 1, 2], [1, 3, 2], ax=ax, color="tab:blue", label="signal")
assert line.axes is ax
line_outline(line, border_width=2, color="black")
ax.set_xlabel("sample")
ax.set_ylabel("signal")
fig.canvas.draw()
plt.close(fig)
```

[Focused regressions](../tests/plot/test_line_helpers.py) check unchanged native
line data/colors, expected transformed coordinates, marker/style options,
multiline delegation, reusable settings, invalid input and real PNG creation.
They do not assert pixel-identical output across Matplotlib versions or qualify
the old interactive demonstration code.

## Compact keyword forwarding

`plot_multiline(x_data_list, y_data_list, *args, kwargs=None, **plot_kwargs)`
requires only its two data lists. Put reusable plot defaults in `kwargs`, or
pass native Matplotlib keywords directly. Dictionaries are copied; direct
keywords override dictionary values, including aliases such as `lw`/`linewidth`,
`ls`/`linestyle`, and `c`/`color`, using Matplotlib's alias normalizer.
Duplicate aliases within a single option source are rejected by Matplotlib.

Method-specific controls are consumed before drawing: `color_list`, `ax_log`,
`normalise_list`, `label_list`, smoothing settings, marker-flag settings, `cmap`,
`new_fig`, `fig`, `ax`, and `border_width`. Remaining native options reach
`plot_line`/`Axes.plot`; unknown properties raise their native errors.
Per-curve `color_list` and `label_list` take precedence over common `color` and
`label`. Per-curve linewidth/linestyle lists remain supported. The default
linewidth reads current rcParams at call time, rather than being frozen at import.

Legacy keyword names and all 15 former optional positional slots remain accepted;
duplicate positional/keyword assignments and excess positional arguments fail
explicitly. Prefer keywords/dictionaries for new code. The return value remains
the same `fig`/`ax` dictionary.

`calc_histogram_1d(hist_data, *args, kwargs=None, **hist_kwargs)` applies the same
copy-and-override rule to NumPy histogram options, including `bins`, `density`,
`weights`, and `range`. It consumes `log_bin` before forwarding. Old positional
`bins`, `log_bin`, `norm`, and dictionary slots still work; the legacy `norm`
option remains unused just as before. No implicit rescaling was introduced.

```python
import numpy as np
import matplotlib.pyplot as plt
from own_package.plot.plot_2d_line import plot_multiline
from own_package.plot.plot_histogram import calc_histogram_1d

style = {"linewidth": 3, "color": "tab:blue", "alpha": 0.7}
out = plot_multiline([[0, 1, 2]], [[1, 3, 2]], kwargs=style, lw=2)
assert out["ax"].lines[0].get_linewidth() == 2
assert style["linewidth"] == 3
plt.close(out["fig"])

hist, edges = calc_histogram_1d([0.1, 0.3, 0.8], kwargs={"bins": 2}, density=True)
np.testing.assert_allclose(np.sum(hist * np.diff(edges)), 1)
```

[Forwarding regressions](../tests/plot/test_kwargs.py) cover real line properties,
reusable dictionaries, direct aliases/precedence, legacy positional options,
duplicate arguments, and native NumPy weighted/density results. This is a focused
line/histogram-wrapper improvement, not a blanket rewrite of all plotting APIs.
Other image/colorbar/histogram plotting dictionaries retain their existing APIs.

## External plots on a dark background

Use `dark_plot` from [image_reverse.py](../own_package/plot/image_reverse.py) for
PNG/JPEG screenshots. It returns a Pillow image; save it explicitly to a new path:

```python
# Requires an external screenshot; compile-only documentation example.
from own_package.plot.image_reverse import dark_plot

image = dark_plot(
    "external_plot.png", lighten=0.35,
    color_map={"#d62728": "#ff8080"},
)
image.save("external_plot_dark.png")
```

- Near-neutral pixels (white/black/gray) invert. This includes text, axes,
  background, grid lines and gray/black curves; black curves become visible
  against black instead of being left invisible.
- Colored pixels are blended toward white using `lighten`, from 0 (unchanged)
  to 1 (white). Hue is retained apart from byte rounding; saturation decreases.
  The default is 0.35. Classification uses RGB channel spread, not brightness,
  so a dark blue curve is not automatically treated as black text.
- `neutral_tol=12` is the maximum RGB channel spread classed as neutral, on the
  byte scale. Adjust it for JPEG noise or tinted paper. Larger values also risk
  classifying low-saturation curve colors as neutral.
- Optional `color_map` accepts Pillow color names, RGB hex strings or integer RGB
  triples. It matches original colors within `color_tol=20` per channel, then
  applies the target color exactly, overriding automatic inversion/lightening.
  First matching mapping wins; replacements do not cascade. Use a smaller
  tolerance for closely spaced palette colors and zero for exact matching.
- Pixel dimensions are preserved except for honoring EXIF orientation. PNG alpha
  is preserved. RGB/grayscale/JPEG inputs return RGB; alpha inputs return RGBA.
  Save as PNG for lossless output; JPEG saving can alter colors. Convert RGBA to
  RGB explicitly if JPEG output is needed. No implicit writes/overwrites occur.

This is pixel classification, not OCR or semantic curve/text separation. Color
matching affects all matching pixels, including legends and colored annotations.
It cannot recover exact original strokes from JPEG loss or mixed anti-aliased
pixels. Review the output, especially faint/pastel curves and tinted backgrounds.
No PDF/SVG/vector processing or manual-mask interface is included in this version.
Pillow's normal image-size safeguards remain enabled.

The old `image_reverse` still inverts every color, and legacy `fn_dark` retains
its earlier brightness-threshold behavior; neither is the new selective helper.
[Pixel/file regressions](../tests/plot/test_dark_plot.py) cover neutral inversion,
dark-colored curves, brightness/hue behavior, source preservation, original-color
mapping, alpha, grayscale, JPEG/PNG I/O and invalid options. A repository external
plot was also converted and visually inspected; no universal screenshot fidelity
is claimed.

## Different meanings of projection/rendering

- `plot_projection` sums a 3-D field along one array axis, optionally with weights.
  It does not automatically divide by a weight sum.
- `project_along_normal` projects selected cell indices using the existing
  two-angle camera convention, then assigns values by nearest or the existing
  CIC (cloud-in-cell) rule. Optional `alpha` multiplies source values. It does
  not implement depth-ordered absorption/emission compositing or a pinhole camera.
- `render_scatter_3d` maps scalars to RGBA and plots 3-D markers with an opacity
  callback and camera orientation. `full_render` overlays four such layers;
  [cup_render.py](../own_package/athena/cup_render.py) is the older driver.
- [render_example.py](../own_package/plot/render_example.py) uses a logistic alpha
  callback and camera rotation around the projection routine. Passing `alpha`
  into the projection is currently commented out; it is not active by default.

See the [runnable projection example](index.md) and the
[source-level dependency map](dependencies.md).

## Parallel single-image projection

Use `workers=1` for vectorized serial accumulation or a positive integer for
threaded point chunks. Each worker owns its accumulation image, then images are
summed in chunk order. Changing reduction order may change floating-point last
bits. Regression tests check equivalence to the original loop rules, including
camera-grid boundaries; they do not redefine or validate the physical kernel.

The example exposes `N_proj_workers` independently of the outer frame process
count. Do not multiply both settings without a CPU/memory budget. Memory includes
volume/point/projection arrays plus one output image per active worker. Threads
are not guaranteed faster for every volume; vectorization supplied most of the
measured improvement. See [the implementation record](../ISSUES.md).

## Headless slice example

Run with `MPLBACKEND=Agg`; the library should not force a user's notebook/GUI backend.

```python
import numpy as np
import matplotlib.pyplot as plt
from own_package.plot.plot_2d_image import plot_slice

rho = np.arange(1.0, 121.0).reshape(4, 5, 6)
out = plot_slice(rho, cbar_flag=False)
assert out["slc"].get_array().size == 20
plt.close(out["fig"])
```

Core image helpers no longer import LIC eagerly in development, but
`plot_line_integral_convolution` still requires the optional LIC package.
The released 0.1.0 image module imports it eagerly. See
[dependency limits](dependencies.md). Preserve caller-chosen array coordinates,
normalization and physical units; style choices do not establish data correctness.

## Script and compatibility boundaries

Rendering drivers may read cluster-specific files immediately at import, select
global styles, or assume external tools. The Rust
[projection experiment](../own_package/plot/projection_rust/src/main.rs) reconstructs
HDF5 arrays and writes NPY; it does not supply a complete replacement camera renderer.
Modern Matplotlib compatibility changes for the scatter path exist locally; the
voxel path and old demonstration scripts are not covered by that render check.

## Palettes and synchronized line colorbars (batch 2)

`color.colors(name, n=None, start=0, stop=1, fmt='float')` accepts native maps,
CMasher names such as rainforest and Crameri names such as batlow. cmcrameri is
now a core dependency. Formats: RGB floats, RGB byte integers or hex strings.
`color_cycles()` lists 19 qualitative palettes; `colors(name)` returns the whole
palette, or the first n designed entries. Exceeding capacity or resampling a
qualitative palette (including Crameri S maps) raises an error.

```python
from matplotlib.colors import LogNorm
from own_package.plot import color

scale = color.line_colors([1, 3, 10], 'batlow', norm=LogNorm())
# For each corresponding curve: ax.plot(x, y, color=scale['colors'][i])
```

`continuous_line_colors` (alias `line_colors`) returns a dictionary containing
values, RGBA colors, cmap, norm and a native ScalarMappable. Use
`color.colorbar(scale, ax, label='Parameter')` after plotting. `norm` is copied
before autoscaling; pass either a norm or vmin/vmax, not both. Supports native
Normalize, LogNorm and SymLogNorm. Values must be finite; LogNorm values positive.
Full-range mapping keeps the native cmap, including resolution, alpha and
under/over colors. Explicit start/stop subranges use a 256-entry sampled map.
The [color-fidelity showcase](../examples/showcase/color-fidelity.png) documents
the corrected legacy mapping regression; its [script](../examples/plot_color_fidelity.py)
compares native, previous-regression and fixed colors.

`discrete_line_colors(values, cmap, norm=None)` adds ticks, ticklabels and
boundaries: equal-width blocks preserve input order, labels are centered, and
values must be unique. A supplied norm selects colors, not block widths.
Use the same colorbar helper for either scale. Keep the dictionary's mappable
and colors together; do not mutate its norm after drawing lines.

`style.use(cycle='petroff6')` / `style_context(cycle=...)` select a named cycle.
Explicit style activation now defaults to Dark2; cycle=None retains the current
cycle. Existing helpers/imports do not activate a style. `create_color` still
returns hex lists, now uses native normalization and handles constant values.
Showcase: [colors.png](../examples/showcase/colors.png), regenerated by
[plot_colors.py](../examples/plot_colors.py). Sources/notices:
[palettes](../own_package/plot/palettes/README.md).

## Matched/inset colorbars and naked snapshots (batch 3)

`color.colorbar(scale_or_image, ax, location='right', layout_axes=None, label=...)`
now reserves space equally across all non-colorbar figure axes by default. The
bar's long dimension follows its target Axes (or union of target axes), including
on resize. Use layout_axes to exclude auxiliary panels. Explicit cax, shrink or
anchor opts out of automatic matching; layout balancing still uses the selected
peers. All axes must share a figure. Native kwargs remain available.

```python
from own_package.plot import layout
# image = ax.imshow(field)
# color.inset_colorbar(image, ax, loc='upper left horizontal', label='Density')
```

`inset_colorbar` accepts scale dictionaries or native mappables; compound loc
adds horizontal/vertical to a corner and chooses inward labels. Plain legend loc
supports explicit label_side and orientation. width/height accept axes-relative
percent strings or inches, borderpad is the native legend-font padding, and
nudge=(dx,dy) shifts by parent-Axes fractions. color changes decorations only.
Do not combine compound loc with label_side. Insets do not reserve panel space.

`layout.naked(ax, fill_canvas=True)` hides decoration; a one-Axes figure gets
zero margins and disables its layout engine. Collections retain panel positions.
`style.subplots(naked=True)` is shorthand. Limits, cmap/norm, origin, extent and
aspect stay unchanged. Fixed aspect can leave gutters; choose a matching canvas
rather than silently stretching. Fixed aspect with adjustable='datalim' is
rejected. `layout.check_naked(fig)` checks later aspect edits before rendering;
our export helper will enforce that check automatically. Native Figure.savefig
cannot enforce checks against later user mutations.

Showcases: [layout](../examples/showcase/layout.png),
[naked snapshot](../examples/showcase/naked.png). Regenerate with
[plot_layout.py](../examples/plot_layout.py).

## Effects and fixed-canvas export (batch 4)

`effects.outline(target, color='white', width=3)` accepts lines, text,
LineCollection or nested lists. Width is the total stroke in points and must
exceed the selected line widths. Existing path effects are replaced; original
artists/data are returned unchanged. Legacy line_outline still treats its
border_width as extra width, and text_outline retains its old interface.
`effects.rasterize(mesh_or_collection)` rasterizes only selected artists; whole
Figures/Axes are rejected so labels and axes stay vector.

```python
from own_package.plot import export, style

fig, ax = style.subplots(profile='single-column')
# Plot, label axes, then export.savefig(fig, 'figure', profile='single-column').
```

`export_profiles()` lists paper/full-width (6.5x4 inches), single-column
(3.25x2), notebook (6.5x4) and slides (8x4.5). All export at 240 DPI. Paper,
full-width and single-column stems produce PDF+PNG; notebook/slides stems PNG.
Explicit .svg is opt-in; explicit .pdf/.png requests one format. `figsize(name)`
returns the physical size. subplots rejects profile together with figsize/dpi.

`export.savefig(fig, path, profile='paper', transparent=False, overwrite=False)`
returns {'paths': tuple_of_Paths}. It never resizes, crops, closes or implicitly
styles a figure. Global tight-bbox/save-DPI settings are overridden only during
export. Fonts use PDF Type42 embedding and SVG paths; metadata records package
and Matplotlib versions. External TeX controls its own font embedding.
Transparency is temporary. Existing outputs are protected unless overwrite=True;
parents must exist. All formats render before file writes. OS write failures can
still leave a partially written/new output; this is not a transactional store.
Unsafe naked aspect/datalim edits are rejected before rendering.
Showcase: [export PNG](../examples/showcase/export.png),
[export PDF](../examples/showcase/export.pdf), generated by
[plot_export.py](../examples/plot_export.py).

## Figure audits (batch 5)

`plot.audit(fig, profile='paper', ignore=(), warn=True, strict=False)` returns
plain dictionaries: ok, issues and ignored. Each issue records a stable code,
severity, message, remedy and optional axes index. The audit renders for geometry;
it never supplies labels, removes titles, changes norms or repairs the figure.
It checks profile size/DPI, exceptional titles, missing axis/colorbar labels,
identical appearances for differently labeled categories, minor log labels,
unequal equal-slot peers, naked gutters and out-of-canvas text/legends.

```python
from own_package.plot.audit import audit

# report = audit(fig, strict=True, ignore=('figure.size',))
```

AUDIT_CODES lists exact exemption names. Unknown names and blanket strings are
rejected. strict=True raises ValueError if any unexempted warning/error remains;
warn=False silences the summary warning but does not disable checks. Naked
fixed-aspect/datalim safety is unconditional, even with every code exempted.
Canvas clipping and requested naked gutters are errors; other style findings
are warnings. Geometry and repeated-appearance checks are heuristics, not proof
of accessibility or scientific correctness. Unlabeled lines cannot reliably be
classified as categorical, so repetition checks require distinct public labels.

`export.savefig` now polishes, audits and exports, returning paths and report.
It accepts strict/ignore/warn. Strict failures create no output files. Default
strict=False reports findings but allows export, except unsafe naked settings.
Intentional omissions should use specific exemptions rather than disable checks.
Showcase: [before](../examples/showcase/audit-before.png),
[after](../examples/showcase/audit-after.png),
[JSON findings](../examples/showcase/audit-report.json); reproduce with
[plot_audit.py](../examples/plot_audit.py).

## Public imports and image-helper integration (batch 6)

Use `from own_package import plot` for the new presentation API: plot.style_context,
subplots, colors, line_colors, colorbar, inset_colorbar, naked, outline, rasterize,
savefig and audit. This import applies no style and loads no simulation reader.
`plot.audit` is the function; import its module's names explicitly when needed.
Scale/report/export dictionaries deliberately replace dbfplot's record classes.

Legacy plot_slice and plot_projection add keyword-only cbar_mode: legacy
(unchanged default), matched or inset. cbar_args forwards bar settings; cbar_flag
and existing result keys are unchanged. New modes preserve caller layout engines
instead of calling the old global tight_layout. Image helpers now resolve bare
CMasher/Crameri names. The weighted projection's ambiguous array==None guard was
fixed while integrating, so explicit weight arrays work; sum semantics unchanged.
No AREPO/3D-render edits were incorporated.

Full mapping, quickstart and examples: [showcase](showcase.md).
