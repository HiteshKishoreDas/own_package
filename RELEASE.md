# own-package 0.1.0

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
