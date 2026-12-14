# dbfplot integration proposal

2026-12-14. Revised scope: user wants as many dbfplot features as possible.
This document records the expanded plan and implementation receipts below.
Baseline: own-package v0.2.0. Existing unrelated AREPO/3D-render edits stay out.

## Current status

Batches 1–5 committed sequentially; batch 6 completes public/image integration
and package qualification. Historical proposal and earlier receipts below are
preserved as chronology, not outstanding work. See showcase.md for the current
implemented mapping and documented interface differences. No push/release here.

## Evidence and direction

## Batch 1 receipt — styles and fonts

2026-12-14: implemented own_package.plot.style with explicit use/style_context,
subplots, polish, suppress_minor_labels and font_presets. New opt-in packaged
scientific style; existing defaults, palettes, helper signatures and return
values unchanged. Independent Matplotlib-based implementation; no copied
dbfplot Python modules or private-repo runtime dependency. Five third-party font
families (20 unmodified OTF faces) included with five original license notices.

Four new regression tests cover context nesting/exception restoration, invalid
settings without partial global updates, all bundled faces, preset/LaTeX
configuration, tick behavior and preserved data/layout. All 60 working-tree
tests pass; focused exported snapshot excludes unrelated AREPO/render edits and
passes 58 tests. Wheel and sdist build; fresh installed-wheel checks outside the
checkout confirm 20 font files, five notices and five rendered native presets.
Saved example font gallery visually inspected. External TeX configurations
tested as settings only, not rendered; bundled fonts do not install TeX packages.
Existing PLUTO invalid-escape warning remains. One gallery font-manager message
mentions Apple Chancery fallback; no rendering failure or clipped labels observed.

Deliberate differences from dbfplot: no implicit style in subplots, no automatic
Dark2 cycle yet (batch 2), native Times preset uses STIXGeneral, and all current
minor log labels are flagged rather than only LogFormatter-derived labels.
Work is uncommitted, awaiting review; next batch is palettes and line-color tools.

## Initial investigation

Inspected both plotting trees, dbfplot's README, public exports, style/export
dependencies and style guide. own_package already has colors, line/text outlines,
legends and image colorbars; extend these rather than introduce another plot API.
dbfplot's colorbar, style and export modules depend on one another, so copying
whole modules is not a small isolated port.

Prefer selective, self-contained functionality using Matplotlib and existing
CMasher; no mandatory dependency on a private dbfplot checkout. Before copying
source/assets, establish redistribution terms: no top-level license was found
in the inspected tree. Preserve author attribution and applicable asset licenses.
An original implementation against Matplotlib is an alternative to copying.

## Scope correction

The initial selective-port recommendation was too narrow for the user's intent.
Target the full current public feature set (inspected dbfplot version 0.15.0),
not merely a subset of color helpers. Opt-in means existing plots retain their
behavior, not that fonts, audits or export profiles are omitted. Preserve native
Matplotlib interoperability and avoid reproducing unnecessary internal machinery.

## Ordered increments (supersedes the initial selective scope)

1. **Styles and fonts.** Explicit use/style_context, configurable default style,
   subplots, polish and minor-log-label suppression. Support bundled Erewhon,
   Libertinus, XCharter, Fira and Arsenal fonts, installed-font fallbacks, mathtext
   and supported external-LaTeX presets. Package font files with their notices;
   no system installation or mandatory external TeX. Keep existing palettes and
   current plotting defaults usable without global import-time style changes.
2. **All color tools.** CMasher and cmcrameri sampling, named qualitative cycles
   and capacity validation, continuous/discrete synchronized line-color scales,
   Normalize/LogNorm/SymLogNorm support. Include the documented ColorBrewer,
   Tableau, Carbon, Okabe-Ito, Tol and Petroff cycles with source notices.
   Preserve create_color's legacy interface and fix obsolete cmap lookup when
   touching it. Reuse Matplotlib mappables and plain working data where practical.
3. **Colorbars and layouts.** Matched bars on all four sides, peer-panel balancing,
   inset locations/orientations, label sides, decoration colors and nudges.
   Support existing image mappables as well as line scales. Include naked,
   borderless simulation snapshots with explicit full-canvas placement and
   fixed-aspect safety checks. Never silently alter data limits or stretch data.
4. **Effects and export.** Generalized line/text/collection outlines, selective
   artist rasterization, figure-size helpers, paper/full-width/single-column/
   notebook/slides profiles, PDF/PNG and explicitly requested SVG. Preserve
   canvas size, transparency choices and open figures; embed fonts and version
   metadata. Connect existing outline helpers without changing their width
   conventions silently (dbfplot uses total stroke width).
5. **Full audit workflow.** Structured findings with stable codes, warnings,
   opt-in strict mode and narrow exemptions: titles, axis/colorbar labels,
   repeated categorical appearances, log minor labels, panel balance, profile
   size/DPI, naked-layout gutters and clipped decorations. Keep scientific
   safety errors distinct from optional aesthetic policy. No automatic title
   deletion, invented labels, resizing or normalization changes.
6. **Integration and documentation.** Make capabilities available through the
   existing plotting package, adapt line/image helpers where useful, preserve
   existing signatures/results, and provide examples covering the public feature
   inventory. Test built-wheel font/palette/style resources away from checkout.

Prefer a self-contained implementation over a required private-repo dependency.
Record any deliberate departures from dbfplot behavior; do not claim parity just
because matching function names exist. Establish source redistribution terms
before porting upstream implementation; asset licenses are documented separately.

## Initial proposal (historical; superseded above)

1. **Color mapping and line colorbars.** Extend plot/color.py with sampling and
   continuous/discrete line color scales sharing one cmap/norm with their bar.
   Support caller axes and explicit normalization; numeric colors must match
   their colorbar. Keep create_color compatible; fix its obsolete cmap lookup
   while touching it. Return simple working data, not a new class hierarchy.
   Start with existing palettes; defer bundled fonts and third-party palettes.
2. **Colorbar placement.** Add opt-in matched and inset bars for existing
   mappables. Integrate with image helpers only when requested. Verify peer panel
   sizes and preserve limits, extent, aspect and normalization; do not silently
   stretch an image or reorganize an existing figure.
3. **Scoped styling.** Add a resource-backed style context that restores
   rcParams. Preserve current palettes and defaults. Fonts, external LaTeX and
   dbfplot's particular tick/DPI/title preferences remain explicit choices.
4. **Export.** Add an opt-in save helper with explicit destination size/DPI,
   PDF/PNG and requested SVG, selective rasterization, and unchanged canvas/data
   limits. Reuse existing outlines rather than duplicate them. Export must not
   implicitly enable dbfplot styling or its audit policy.
5. **Diagnostics only if useful.** Start with clipped decorations, missing labels
   and confusing repeated line appearances. Findings advise; they do not invent
   labels, remove titles or change scientific values. Defer the full style audit
   and profile machinery until the simpler workflow shows a concrete need.

## Gates per increment

- One focused commit after review; preserve existing signatures and return values.
- Small runnable example and meaningful regression checks for the new behavior.
- Headless Agg render of a line plot and/or image panels as applicable; inspect
  saved output. Check color-to-bar agreement, layout and unchanged scientific
  settings, not just successful rendering.
- Run existing tests, update plotting docs, then continue to the next increment.
- No code changes, commits or release publication made by this planning step.

## Execution sequence authorized

User requests continuing all batches, with docs, showcase, checks and a commit
before each next batch. Batch 1 is ready for its focused commit; showcase is
examples/showcase/style-fonts.png, reproducible with examples/plot_style.py.
Next: add palette assets/notices and sampling, synchronized line-scale dictionaries
and colorbar helpers; validate norm/color agreement and backward-compatible
create_color before committing batch 2. No push or new release in this workflow.

## Batch 2 receipt — colors

Batch 1 committed as a7a4522. Added 19 designed qualitative cycles and notices,
CMasher/Crameri sampling (new cmcrameri core dependency), shared continuous and
discrete line-scale dictionaries, native colorbar attachment and scoped cycle
selection. Norms copied before autoscaling, invalid/masked/log inputs rejected;
legacy create_color preserves its signature/hex result and uses current APIs.
No new record classes. All 63 working-tree tests pass. Showcase colors.png
rendered and visually inspected. Full usage documented in plotting.md.
Next: matched/inset bars and naked snapshots, with layout/limit safety tests and
a dedicated image showcase before the next commit.

## Batch 3 receipt — placement and snapshots

Batch 2 committed as 976d2fe. Added matched colorbars with resize-aware locators,
peer-balanced space reservation and explicit opt-outs; inset bars with corner
orientation, inward labels, decoration colors and nudges; naked snapshots with
fixed-aspect/datalim preflight. No automatic image stretching or limit changes.
69 working-tree tests pass, including all four bar locations and resize checks.
Layout and naked PNG showcases rendered and visually inspected; usage updated.
Next: generalized outlines/selective rasterization and profile-sized, metadata-
recording PDF/PNG/explicit-SVG export; test dimensions, fonts and transparency.

## Batch 4 receipt — effects and export

Batch 3 committed as a3174a5. Added prevalidated generalized outlines reusing
text_outline, selective rasterization, five figure/export profiles, fixed-canvas
PDF/PNG and explicit SVG, font embedding and version metadata. Existing files
protected by default; no implicit crop/resize/style/close. Naked unsafe mutations
rejected before draw. 72 working-tree tests pass, including PNG dimensions,
PDF FontFile2/no Type3, metadata, transparency restoration and no-file preflight.
Export PNG visually inspected, PDF generated; code and usage documented.
Next: full structured audit diagnostics, strict mode/exemptions and export
preflight integration. Showcase a bad figure, repairs and narrow exceptions;
verify strict failure creates no files and cannot bypass scientific safety.

## Batch 5 receipt — audit workflow

Batch 4 committed as d5f8663. Added 12 stable audit codes and structured plain
reports, warning/strict modes, exact exemptions, profile/label/title/appearance/
log/layout/naked/canvas diagnostics. Export now audits before writes and returns
the report. Naked unsafe aspect changes cannot be exempted. Geometric checks
remain explicit heuristics and repetition requires distinct labeled categories.
75 working-tree tests pass; one expected figure.size diagnostic from an export
test remains. Before/after showcase and JSON report rendered and inspected.
Next/final batch: expose a concise public plotting interface; wire optional
matched bars into image helpers without changing their defaults; document the
feature mapping, build/install and verify the committed snapshot plus examples.

## Batch 6 receipt — integration and final qualification

Batch 5 committed as 2e1d285. Added public opt-in presentation imports and image
helper integration (legacy/matched/inset), preserving old signatures/defaults
and result keys. Bare CMasher/Crameri map names now resolve in image helpers.
Fixed the weighted projection's array==None guard in the shared path. Norms are
deep-copied so autoscaling cannot signal caller callbacks; masked values require
explicit selection. Added a plain-Axes compatibility guard to audit geometry.
Usage, dependency map, quickstart and feature/showcase mapping updated.

Final validation on macOS ARM64 / Python 3.14, Matplotlib 3.11.2:

- Full working tree: 83 tests pass, including two unrelated local tests.
- Exact staged source export excluding those unrelated edits: 81 tests pass.
- Wheel and sdist build successfully with all font/palette/style resources.
- Fresh environment, installed wheel outside checkout: all 81 tests pass;
  pip check clean; 20 fonts, five font notices and 19 palettes verified.
- Integrated line/slice showcase renders from both checkout and installed wheel,
  passes strict audit without exemptions, and is visually inspected. PNG/PDF
  outputs committed; all six batches have reproducible showcase scripts.
- Relative README/guide links checked (182 resolved before final receipt).
- Expected diagnostic: intentional figure.size warning in one export test.
  Existing PLUTO docstring invalid-escape warning occurs on fresh source compile.
- External TeX rendering, older Python/Matplotlib versions, arbitrary GUI
  backends and production scientific datasets are not qualified by these checks.

All six planned feature families are implemented and documented. This is not
byte-for-byte dbfplot/API-class parity; deliberate dictionary interfaces and
heuristic diagnostic differences are listed in showcase.md. No private dbfplot
Python source or mandatory private checkout dependency. No changes to the old
uncommitted AREPO/3D-render edits; no push or release. Next step after this list
is user review of the showcase/API, not another unrequested feature batch.

## Post-integration compatibility fix

User approved the reproduced color-fidelity regression fix. Full-range numeric
mapping now keeps the native cmap rather than resampling it, repairing legacy
create_color and both shared scale paths. Regression checks compare exact native
RGBA/hex at categorical boundaries, high-resolution/CMasher maps, log inputs,
alpha and under/over colors. Explicit truncated ranges retain their documented
256-sample LUT. Compatibility report, usage and showcase updated; rendered
native/regressed/fixed comparison inspected. 84 full-tree and 82 isolated staged
snapshot tests pass. Other opt-in style/outline/export/layout differences remain
unchanged. No push/release; no changes to the preserved unrelated local edits.

## 0.3.0 release preparation

User requested committing everything and publishing a release. Remaining AREPO
field-selection and modern 3D-render changes/tests are now included rather than
excluded. Release/version/docs updated to 0.3.0; reader test resolves package
location for installed-wheel validation. All 84 source-snapshot and fresh
installed-wheel tests pass; wheel/sdist, pip check, resources and both strict
integrated/fidelity showcases pass. Release notes record scope/limits. Only the
new release tag is pushed; no main merge or PyPI publication.
