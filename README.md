# own_package
Python package with all the code that I frequently use.

To start using the package, run `pip install -e .` in the cloned repository.

Then you can access the scripts as usual, for example `import own_package.plot.plot_2d_image as p2i`.

Then you can use the function as `p2i.plot_streamline()`.

NOTE: Scipy sometimes doesn't get installed with conda. Install it in the environment using pip instead!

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
