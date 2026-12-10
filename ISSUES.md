# Post-0.1.0 issues

Work through one focused issue at a time. No dbfplot integration yet. The published
0.1.0 tag/assets stay unchanged; these are development fixes, not a new release.

## 1. Optional LIC blocks ordinary image plots — fixed locally

2026-12-10. Used the repository's shit-coder skill: direct function-level change,
existing names/return contracts, no new abstraction or scientific changes.

- Traced every LIC import/call and the image-helper callers. Only
  `plot_line_integral_convolution` uses LIC.
- Regression first: importing `plot_2d_image` with LIC unavailable failed at the
  eager module import. That direct traceback made broader hypothesis/profiling
  phases unnecessary.
- Moved the import to the LIC function before any figure creation. Missing LIC
  now gives an actionable error; failures in LIC's own dependencies propagate.
- Check ordinary slice/projection data against the input slice/sum, exercise a
  streamline plot, and ensure missing LIC does not create a stray figure.
- Run: `MPLBACKEND=Agg python -m pytest tests/plot/test_image.py -q`.
- The regression failed before the fix and passed afterward. Full suite: six
  tests pass with the disposable release Python 3.14 environment. The streamline
  check uses a nonzero arrow size; the existing zero-size default triggers a
  Matplotlib warning and is left unchanged by this import-only fix.

This fixes import coupling, NOT LIC installation on Python 3.14. The real LIC
backend remains untested; its dependency compatibility is still open. No fallback
algorithm, replacement dependency, or incorrect placeholder LIC output added.

## Remaining known issues — not fixed

1. LIC dependency compatibility (especially Python 3.14).
2. Reader field-selection expressions with always-truthy string operands.
3. Combined reader dispatch falls through for the Athena backend.
4. Clump wrapper ignores its `above_cut` argument.
5. Rust experimental renderer writes density into its pressure output.
6. Broader import-path fragility and hardcoded experiment paths.

This is the known reconnaissance list, not an exhaustive correctness audit.
