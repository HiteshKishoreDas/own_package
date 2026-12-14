# own_package documentation

Personal scientific Python toolbox: read simulation outputs, compute diagnostics,
and make plots. Reusable helpers coexist with experiment scripts and saved results;
not every Python file is a safe importable API.

## Navigate

- [Readers](readers.md): Athena, PLUTO, AREPO, and history files.
- [Analysis](analysis.md): array operations, clumps, turbulence, and streamlines.
- [Plotting](plotting.md): slices, histograms, transfer-controlled rendering,
  single-image projection, and worker budgets.
- [Cooling](cooling.md): cooling tables, fits, and cooling times.
- [Utilities](utilities.md): units, timing, job/input template generation, physical
  estimates, and exploratory code.
- [Dependencies](dependencies.md): actual module imports, external requirements,
  and the distinction between import dependencies and data flow.

## Install for development

From the repository root:

```sh
python -m pip install -e '.[test]'
MPLBACKEND=Agg python -m pytest tests -q
```

Core NumPy, SciPy, Matplotlib, CMasher and cmcrameri requirements are in
[pyproject.toml](../pyproject.toml). Optional extras are described in
[Dependencies](dependencies.md). Installing the core is not a promise that every
experiment script or optional backend will run.

The import name is `own_package`; the distribution name is `own-package`.
The tagged [0.2.0 release](../RELEASE.md) includes lazy LIC loading and projection
workers. The new dbfplot-inspired presentation tools are in the development
checkout; see the [showcase and feature map](showcase.md).
These docs describe source interfaces; local findings and implementation states
are recorded separately in [ISSUES.md](../ISSUES.md).

## Runnable projection example

No simulation files, yt, external renderer, or GUI required. The camera angles
are radians. `points` lists integer cell indices, not physical coordinates.

```python
import numpy as np
from own_package.plot.projection_render import project_along_normal

rho = np.arange(1.0, 121.0).reshape(4, 5, 6)
points = np.indices(rho.shape).reshape(3, -1).T
alpha_arr = np.full(rho.shape, 0.5)

image = project_along_normal(
    rho, points, camera_view=[0.7, 0.8],
    assign_type="CIC", alpha=alpha_arr, workers=2,
)

assert image.ndim == 2
np.testing.assert_allclose(image.sum(), (rho * alpha_arr).sum())
```

See [Plotting](plotting.md) for image semantics and
[the regression](../tests/plot/test_projection.py) for the old-loop comparison.

## Use in Obsidian

Open the repository root as an existing vault, then open this page. Standard
relative Markdown links work both on GitHub and in Obsidian. Use local graph view
to browse the guide pages, backlinks to find related notes, and the explicit
[dependency map](dependencies.md) to distinguish import direction from navigation.
No `.obsidian` configuration, plugins, or private workspace state is committed.
The graph of guide links is a navigation graph, not an automatically inferred
Python call graph. A repository checkout, not just a wheel, contains these guides.

## Scope and maintenance

These are practical module guides, not generated documentation for every symbol,
vendored routine, or old experiment. Source links are the authority for exact
signatures. When changing a public helper, update its guide and dependency edges,
run affected examples/checks, and keep unverified scientific claims separate from
engineering tests. Avoid importing all modules just to build documentation:
some select global styles, launch analysis, or access hardcoded simulation paths.
