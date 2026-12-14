# Palette provenance

cycles.json contains fixed color data extracted (without executing code) from
dbfplot 0.15.0's palette tables. No upstream Python implementation is bundled.
ColorBrewer and tab10 come from Matplotlib; sequential maps use CMasher and
cmcrameri. Named palette order is preserved; palettes are never interpolated.

- Carbon: IBM categorical 14-color light-theme order, Apache-2.0; see licenses/.
- Okabe-Ito: credit Masataka Okabe and Kei Ito, Color Universal Design guidance.
- Tol: Paul Tol's bright/vibrant/muted/high-contrast schemes, BSD-3-Clause;
  original notice in licenses/.
- Petroff6/8/10: Matthew A. Petroff, Accessible Color Sequences for Data
  Visualization; palette data dedicated to the public domain (CC0).
- Tableau-colorblind10: Matplotlib's tableau-colorblind10 style data.

Sources: https://carbondesignsystem.com/data-visualization/color-palettes/,
https://jfly.uni-koeln.de/color/, https://sronpersonalpages.nl/~pault/,
https://github.com/mpetroff/accessible-color-cycles . These source URLs record
upstream provenance, not new retrievals or accessibility guarantees.
