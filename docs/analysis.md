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

## Scientific assumptions

Specify periodicity, array axes, physical cell sizes, weighting, threshold sign,
and sampling before interpreting a result. A connected component is not
automatically a physically independent cloud. Graph-based clump length and
structure-tensor anisotropy are diagnostic definitions, not interchangeable
measurements of an unspecified universal length/shape.

The clump wrapper currently ignores its `above_cut` argument; this local finding
is tracked in [ISSUES.md](../ISSUES.md). Review the direct routine and the exact
data contract before relying on a threshold-selection result. Existing tests are
engineering checks, not comprehensive scientific validation of these routines.
