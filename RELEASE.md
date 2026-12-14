# own-package 0.2.0

2026-12-14. Feature release of the committed post-baseline GitHub issue work.
No dbfplot integration. Published tags remain immutable; pin v0.1.0 to roll back.

## Changes since 0.1.0

- Vectorized single-image projection with optional thread workers (#2).
- Linked Markdown documentation and runnable examples (#4).
- Cartesian enstrophy with explicit spacing and boundary conventions (#5).
- Shared Athena/PLUTO reader fields and callback-derived fields (#6).
- Selective screenshot dark mode, curve lightening and recoloring (#7).
- Full-FFT power and radial shell spectra (#8).
- Composable line smoothing, normalization and outlines (#9).
- Native plotting/histogram keyword forwarding (#10).
- Dictionary-driven job/input template writers, without execution or submission (#1).
- Lazy LIC import: core image plotting no longer requires LIC.

## Release procedure and qualification

Release only the committed issue work plus version, release notes and version
regression check. Uncommitted AREPO/3D-render changes and their two tests remain
excluded. Validate the exact staged export, build wheel/source distributions,
then install the wheel outside the checkout and check metadata, resources and
new APIs. Upload wheel, source archive and SHA256SUMS to GitHub under v0.2.0.
Push only the release tag; do not merge main or publish to PyPI.

Qualification is local macOS ARM64 / Python 3.14, synthetic numerical tests and
tiny generated native-reader fixtures; not cluster execution, production datasets,
all optional dependencies, older Python versions or scientific approval.
LIC-containing extras retain the documented Python 3.14 resolution limitation.

Verified on 2026-12-14: all 54 tests pass in the exact staged source export;
wheel and source archive build successfully using isolated build dependencies.
A fresh core-only wheel installation passes `pip check` and out-of-checkout
version/resource checks, spectrum conservation, zero-curl enstrophy, job-template
writing, screenshot inversion and core image-module import without LIC.
One existing PLUTO docstring invalid-escape warning remains. The first
non-isolated build lacked setuptools; isolated builds resolved that tooling issue.

---

# own-package 0.1.0 (historical)

Baseline release of the existing simulation-analysis and plotting toolbox,
before dbfplot integration. No numerical algorithms or plotting behavior changed.

## Packaging repairs

- Store the version inside the package, with build metadata reading the same
  value. Installed imports no longer require a repository-level pyproject or toml.
- Declare core NumPy/SciPy/Matplotlib/CMasher dependencies and optional plotting,
  simulation-reader, analysis and test dependencies.
- Include cooling tables and Matplotlib style resources in distributions.
- Make the two substantive legacy tests independent of the checkout folder name.
- Add a version/resource regression check.

## Validation

Release preparation on macOS ARM64, Python 3.14:

- Original snapshot: wheel/source build succeeded; four legacy tests passed with
  explicit import paths; installed package import failed (missing pyproject).
- Repaired snapshot: five tests pass; wheel and source archive build successfully.
- Fresh-environment core wheel installation passes `pip check`. Outside the
  checkout, version metadata, array dot product, histogram count, cooling-table
  lookup, and installed table/style resource checks pass.
- Installing the plotting extra fails on Python 3.14: LIC resolution backtracks
  to old Numba, whose metadata build fails on missing `numpy.distutils`. Extras
  containing LIC and the image-plotting module (which imports LIC eagerly) are
  not qualified on this interpreter. No dependency replacement attempted.

Existing Athena/PLUTO tests are placeholders. These checks do not validate real
simulation datasets, all optional dependencies, external tools, older Python
versions, or scientific correctness.

## Scope and preservation

Started from commit 3070f4ed9b791fb2896d529cdcd5d2ee3f2ef361. Preparation is in an
isolated release worktree. Original uncommitted edits (including removal of the
top-level LIC import) and untracked files are excluded and preserved. No dbfplot
integration, broad import cleanup, or scientific bug fixes are included.

## Repeat checks

```sh
python -m pip install '.[test]'
MPLBACKEND=Agg python -m pytest tests -q
python -m pip install build
python -m build
```

Install the built wheel in a fresh environment and verify imports away from the
checkout before publishing. Revert to the previous pinned commit if this initial
release is unsuitable; do not move an already published version tag.
