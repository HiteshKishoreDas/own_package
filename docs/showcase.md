# Presentation showcase and dbfplot feature map

[Home](index.md) · [Usage](plotting.md) · [Implementation receipts](dbfplot-integration.md)

Development additions after v0.2.0. Independent Matplotlib implementations,
inspired by dbfplot 0.15.0 public features; licensed font/palette data retain
their notices. No private Python source or runtime dbfplot dependency.

## Start here

```python
from own_package import plot
import matplotlib.pyplot as plt

with plot.style_context(font='libertinus', cycle='petroff6'):
    fig, ax = plot.subplots(profile='paper', layout='constrained')
    ax.plot([0, 1, 2], [1, 3, 2], label='Example')
    ax.set(xlabel='Coordinate', ylabel='Value')
    # plot.savefig(fig, 'figure', strict=True)  # PDF + PNG; parent must exist.
    plt.close(fig)
```

Imports apply no global style. Existing helpers remain available from their
original modules. New public exports live in [plot/__init__.py](../own_package/plot/__init__.py).

## Implemented mapping

| dbfplot feature family | own_package interface | Showcase/reproduction |
| --- | --- | --- |
| use/style_context, font presets, rounded ticks, log minor labels | plot.use/style_context/font_presets/polish/suppress_minor_labels | [fonts](../examples/showcase/style-fonts.png), [script](../examples/plot_style.py) |
| CMasher/Crameri sampling, 19 qualitative cycles | plot.colors/color_cycles; style cycle= | [colors](../examples/showcase/colors.png), [script](../examples/plot_colors.py) |
| Continuous/discrete line-color scales and norms | plot.line_colors/continuous_line_colors/discrete_line_colors | Same colors showcase; shared mappable dictionaries |
| Matched bars, peer balance, insets, nudges and decoration color | plot.colorbar/inset_colorbar | [layout](../examples/showcase/layout.png), [script](../examples/plot_layout.py) |
| Borderless/naked snapshots and fixed-aspect guards | plot.naked; subplots(naked=True) | [snapshot](../examples/showcase/naked.png), same layout script |
| Line/text/collection outlines, selected-artist rasterization | plot.outline/rasterize | [effects/export](../examples/showcase/export.png), [script](../examples/plot_export.py) |
| Figure size/export profiles, PDF/PNG/requested SVG, fonts and metadata | plot.figsize/export_profiles/subplots/savefig | [PDF](../examples/showcase/export.pdf), same export script |
| Structured audits, strict export, exact exemptions | plot.audit/AUDIT_CODES; savefig(strict=True, ignore=...) | [before](../examples/showcase/audit-before.png), [after](../examples/showcase/audit-after.png), [report](../examples/showcase/audit-report.json), [script](../examples/plot_audit.py) |
| Integration with existing image helpers | plot_slice/plot_projection(cbar_mode='matched' or 'inset') | [integrated](../examples/showcase/integrated.png), [script](../examples/plot_integrated.py) |
| Native colormap compatibility fix | Full-range create_color and line scales preserve native colors | [comparison](../examples/showcase/color-fidelity.png), [script](../examples/plot_color_fidelity.py) |

![Integrated public interface](../examples/showcase/integrated.png)

## Deliberate interface differences

- Scale, audit and export results are plain dictionaries, not dbfplot classes.
  Use scale['colors'], scale['mappable'] and plot.colorbar(scale, ax).
- No implicit style in subplots. Activate a style explicitly. Legacy helpers keep
  their defaults, signatures and result keys. Existing outline-width semantics
  remain unchanged; the new outline uses total width.
- Existing output files are protected by default; pass overwrite=True explicitly.
- Font preset aliases cover common names, not every dbfplot spelling. Native Times
  uses STIXGeneral. Font settings configure external TeX but do not install it.
- Audits use native ValueError/UserWarning, not custom report/exception classes.
  Repeated-appearance checks need distinct category labels; layout/clipping checks
  are conservative heuristics, not scientific or accessibility certification.
- Profile names and dimensions match the inspected defaults, not every journal's
  requirements. Explicitly exempt intentional size/DPI/title choices.

## Reproduce showcases

From an installed editable checkout, run scripts with MPLBACKEND=Agg for headless
use. Each script takes an output filename/stem (audit takes a directory). They
save and close figures, never launch a native viewer. Export examples explicitly
allow replacing their generated output. The integrated example requires a clean
strict audit without exemptions. Font and palette source notices are packaged.
