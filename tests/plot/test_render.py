import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import Collection
import numpy as np

from own_package.plot import plot_3d as p3d


def test_single_snapshot_render():
    """Render an asymmetric array without changing its points or colors."""
    rho_arr = np.arange(1.0, 25.0).reshape(2, 3, 4)
    ref_col = matplotlib.colormaps["plasma"](rho_arr.ravel() / rho_arr.max())
    ref_col[:, 3] = 0.5
    png = io.BytesIO()

    try:
        fig, ax, sc = p3d.render_scatter_3d(rho_arr, cmap="plasma", pnt_size=2)
        x_arr, y_arr, z_arr = np.meshgrid(np.arange(2), np.arange(3), np.arange(4))
        for coord, ref in zip(sc._offsets3d, (x_arr, y_arr, z_arr)):
            np.testing.assert_array_equal(coord, ref.ravel())
        # Inspect assigned colors before mplot3d sorts and depth-shades them.
        np.testing.assert_allclose(Collection.get_facecolor(sc), ref_col)
        fig.savefig(png, format="png", dpi=40)
        assert png.getvalue().startswith(b"\x89PNG\r\n\x1a\n")
    finally:
        plt.close("all")
