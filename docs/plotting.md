# Plotting and rendering

[Home](index.md) · [Readers](readers.md) · [Analysis](analysis.md) ·
[Utilities](utilities.md) · [Dependencies](dependencies.md)

## Entry points

| Source | Purpose and result |
| --- | --- |
| [plot_2d_image.py](../own_package/plot/plot_2d_image.py) | `plot_slice`, `plot_projection`, `plot_streamline`, `plot_line_integral_convolution`; dictionaries containing `fig`, `ax`, `slc`, and optionally `cbar`. Existing figure/axes can be passed where supported. |
| [plot_2d_line.py](../own_package/plot/plot_2d_line.py) | `plot_multiline`; lists of x/y arrays, colors, normalization/log settings, smoothing and Matplotlib keyword options. |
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
There is no dbfplot integration yet.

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
