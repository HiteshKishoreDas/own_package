# own_package
Python package with all the code that I frequently use.

Start with the [documentation](docs/index.md): installation, runnable examples,
module guides, and the [dependency map](docs/dependencies.md). The linked Markdown
also works as an Obsidian vault; no plugin or documentation build is required.

Release 0.3.0 includes dbfplot-inspired styles/fonts, 19 palettes, synchronized
line colorbars, matched/inset bars, naked snapshots, effects, export and audits.
All styling is opt-in; no private dbfplot installation required. See the
[showcase and feature map](docs/showcase.md).

To start using the package, run `pip install -e .` in the cloned repository.

Then you can access the scripts as usual, for example `import own_package.plot.plot_2d_image as p2i`.

Then you can use the function as `p2i.plot_streamline()`.

NOTE: Scipy sometimes doesn't get installed with conda. Install it in the environment using pip instead!

## Release 0.3.0

This includes the post-baseline issue work and dbfplot-inspired presentation tools.
Download the wheel or source distribution from the
[GitHub release](https://github.com/HiteshKishoreDas/own_package/releases/tag/v0.3.0).
See [release notes](RELEASE.md) for features and qualification limits.

Core dependencies install automatically. For image plotting (including LIC),
install `pip install 'own-package[plot] @ git+https://github.com/HiteshKishoreDas/own_package.git@v0.3.0'`.
Other extras are `athena`, `pluto`, `data_analysis`, and `test`; their dependencies
are separate from the core install. Some experiment scripts require additional
tools or local simulation data. The structure-tensor fork is not bundled.

The legacy LIC dependency does not resolve on the tested Python 3.14 environment;
extras containing `lic` are not verified there. In release 0.1.0, the image-plotting
module imports LIC at module load, so its slice/projection helpers also require it.
Since release 0.2.0, LIC is loaded only by `plot_line_integral_convolution`;
slices, projections and streamlines work with the core dependencies alone.
See [issue progress](ISSUES.md).

## Parallel single-image projection

`project_along_normal` now accepts a worker count without changing the camera,
alpha weighting, image size, or nearest/CIC assignment convention:

```python
from own_package.plot.projection_render import project_along_normal

image = project_along_normal(
    rho, points, camera_view=[0.7, 0.8],
    assign_type="CIC", alpha=alpha_arr, workers=4,
)
```

`points` contains integer cell indices with shape `(N, 3)`; angles are in radians.
The default `workers=1` uses the vectorized serial path. Larger values use threads
with private accumulation images, then sum them in chunk order. Floating-point
reduction order may change the last few bits. Benchmark your volume: removing
Python loops provides most of the speedup; threads are optional, not a guarantee.
This remains the existing weighted projection, not a new ray-casting renderer.
The rendering example exposes `N_proj_workers`; when using an outer frame pool,
budget total concurrency as frame processes times projection threads.

Version 0.1.0 is a research-code baseline, not certification of every scientific
routine. Existing reader-selection bugs, path-dependent imports, hardcoded
experiment paths, and limited test coverage remain. See [release notes](RELEASE.md).

### Continuous 2D colourmaps

Use one colour per pair of physical parameters. Corners run left to right along
the **bottom** row, then left to right along the **top** row. RGB is blended
in OKLab; alpha is blended linearly.

```python
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LogNorm
from own_package.plot.color import BivariateColormap, piecewise_log_norm

mach_norm = LogNorm(vmin=0.3, vmax=2)
cool_norm = piecewise_log_norm([0.001, 0.1, 10], [0, 0.7, 1])
cmap = BivariateColormap(["navy", "gold", "teal", "crimson"], mach_norm, cool_norm)

time = np.linspace(0, 5, 200)
fig, ax = plt.subplots()
for mach, cooling in [(0.3, 0.001), (1, 0.1), (2, 10)]:
    ax.plot(time, mach * np.exp(-cooling * time), color=cmap(mach, cooling))
bar = cmap.colorbar(ax, xlabel="Mach", ylabel="Cooling ratio",
                    xscale="log", yscale="log", yticks=[0.001, 0.1, 10],
                    bounds=(0.65, 0.58, 0.28, 0.32))
plt.show()
```

The colours and anchors above are illustrative. Each axis defaults to linear
on 0–1; pass a Matplotlib norm or an array callable returning unit coordinates.
Set the limits or anchors once and reuse them across subsets. The piecewise
norm spaces anchors evenly in colour space unless you supply their positions.
A scalar pair gives one RGBA value; array inputs give their NumPy broadcast
shape followed by four channels.

Finite values beyond fixed bounds clip by default. Set `out_of_range="raise"`
or `"transparent"` to reject or hide them. Masked/nonfinite inputs and undefined
norm results are transparent unless the policy is `"raise"`. Out-of-gamut
RGB channels clip independently; set `out_of_gamut="raise"` to reject those
colours instead.

The colourbar samples the same map at cell centres in display space. Set
`xlim` and `ylim` to choose the displayed parameter range (required for
callables without limits); `xticks` and `yticks` use parameter values.
Pass an existing `cax` instead of inset `bounds` for external placement.
