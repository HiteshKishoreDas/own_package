# Analysis

[Home](index.md) · [Readers](readers.md) · [Plotting](plotting.md) ·
[Utilities](utilities.md) · [Dependencies](dependencies.md)

Most reusable calculations accept NumPy arrays or backend datasets rather than
loading a simulation themselves. Keep [reader](readers.md) conventions and
[physical units](utilities.md) explicit at that boundary.

## Module map

| Source | Main operations | Dependencies and limits |
| --- | --- | --- |
| [array_operations.py](../own_package/data_analysis/array_operations.py) | `dot_product`, `gradient`, `magnitude`, smoothing, periodic padding, radial profiles, time-array matching | NumPy/SciPy. `dot_product` returns both the dot product and cosine of the angle; zero-vector handling is not supplied. |
| [turbulence.py](../own_package/data_analysis/turbulence.py) | `turbulent_field` | Array operations; separates a weighted average or Gaussian bulk field from fluctuations. Returns `turb`, `bulk`, `turb_prof`. |
| [velocity.py](../own_package/data_analysis/velocity.py) | `velocity_structure_function`, `cross_velocity_structure_function` | `helpers`, SciPy pairwise distances; yt-style dataset/data selection inputs, sample caps and bin settings. |
| [helpers.py](../own_package/data_analysis/helpers.py) | Weighted percentile and filesystem/logging helpers | Used by velocity statistics. |
| [clump_analysis.py](../own_package/data_analysis/clump_analysis.py) | Connected components, selecting/centering clumps, covariance, size/length, boundaries, shear, surface statistics | SciPy, NetworkX, scikit-learn, CMasher, and the 3-D plotting module. Length estimation has explicit sampling/neighbor/worker knobs. |
| [coherence.py](../own_package/data_analysis/coherence.py) | `coherence`, `fractional_anisotropy`, window scans | Array operations, timer, external structure-tensor code and the local implementation. Supports selected parallel structure-tensor paths. |
| [structure_tensor_own.py](../own_package/data_analysis/structure_tensor_own.py) | Local tensor/eigenvalue calculations | Array operations and timer; an alternate implementation, not proof of equivalence to the external package. |
| [streamlines.py](../own_package/data_analysis/streamlines.py) | `array_to_ds`, `streamline_length` | yt uniform-grid construction and yt streamline integration, distinct from 2-D Matplotlib streamplots. |

Other files include [peak_recog.py](../own_package/data_analysis/peak_recog.py)
and experimental [clump_finder.py](../own_package/data_analysis/clump_finder.py).
[clump_count.py](../own_package/data_analysis/clump_count.py) and
[clump_morphology.py](../own_package/data_analysis/clump_morphology.py) contain
experiment-specific imports/top-level work. Do not treat them as safe entry points
merely because their filenames resemble library modules.

## Runnable array example

```python
from own_package.data_analysis.array_operations import dot_product

dot, cos_angle = dot_product([0, 0, 1], [0, 1, 0])
assert dot == 0
assert cos_angle == 0
```

## Enstrophy

The backend-independent `enstrophy(vel_list, spacing, axes=None, periodic=False)`
helper in [array_operations.py](../own_package/data_analysis/array_operations.py)
calculates the local half-squared curl:

$$
e(\mathbf{x}) = \frac{1}{2}|\boldsymbol{\omega}(\mathbf{x})|^2,
\qquad \boldsymbol{\omega} = \nabla \times \mathbf{v}.
$$

Here $e$ is local enstrophy, $\mathbf{x}$ is position, $\mathbf{v}$ is the
Cartesian velocity vector, $\boldsymbol{\omega}$ is vorticity, $\nabla\times$ is
the curl operator using physical spatial derivatives, and $|\cdot|$ is the
Euclidean vector magnitude. The equation turns velocity rotation into a scalar
field; no density weighting, averaging, or volume integration is applied.

Pass two velocity components for a 2-D grid, or three for a 3-D grid; all must
have the same shape and at least three cells along every spatial axis. A scalar
`spacing` means equal steps; otherwise supply positive finite steps in physical
x/y/z order. `axes` maps that physical order to NumPy array axes, defaulting to
`(0, 1)` or `(0, 1, 2)`. For an array stored in z/y/x order, use `axes=(2, 1, 0)`
while still passing velocity components and spacings in x/y/z order. Never infer
array-axis order from a reader's field names alone.

`periodic=True` uses centered wrapped differences along all spatial axes and
assumes the supplied data really is periodic. The default uses centered interior
differences and second-order one-sided differences at nonperiodic edges, reusing
the existing `gradient` wrapper. Integer fields are converted before taking
differences. NaNs in velocity data propagate; they are not filled or filtered.

Only uniform Cartesian grids are supported. This does not supply derivatives
on raw AMR meshes, unstructured particles, nonuniform grids, spherical coordinates,
or singleton-axis slices. It does not automatically add fields to a reader.
With consistent velocity/length units, the returned field has inverse-time-squared
units. Choose mean/integrated/density-weighted statistics explicitly afterward.
For reader output, pass `out_dict["vel"]` after checking its axis order and the
simulation's cell spacing; no field-name-to-coordinate inference is performed.

```python
import numpy as np
from own_package.data_analysis.array_operations import enstrophy

dx, dy = 0.2, 0.3
x, y = np.meshgrid(np.arange(5) * dx, np.arange(6) * dy, indexing="ij")
ens = enstrophy([-3 * y, 3 * x], spacing=(dx, dy))
np.testing.assert_allclose(ens, 18)
```

[Analytic checks](../tests/data_analysis/test_enstrophy.py) cover solid rotation,
uniform and potential flows, spacing/axis conventions, invalid inputs, and
second-order periodic convergence. Real simulation datasets are not qualified by
those checks.

## Other scientific assumptions

Specify periodicity, array axes, physical cell sizes, weighting, threshold sign,
and sampling before interpreting a result. A connected component is not
automatically a physically independent cloud. Graph-based clump length and
structure-tensor anisotropy are diagnostic definitions, not interchangeable
measurements of an unspecified universal length/shape.

The clump wrapper currently ignores its `above_cut` argument; this local finding
is tracked in [ISSUES.md](../ISSUES.md). Review the direct routine and the exact
data contract before relying on a threshold-selection result. Existing tests are
engineering checks, not comprehensive scientific validation of these routines.
