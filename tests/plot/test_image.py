import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pytest


def test_image_plots_without_lic(monkeypatch):
    """Ordinary plots need no LIC; requesting LIC fails before making a figure."""
    monkeypatch.setitem(sys.modules, "lic", None)
    from own_package.plot import plot_2d_image as p2i

    img_arr = np.arange(64).reshape(4, 4, 4)
    fig_list = []

    try:
        for plot_fn, ref_arr in (
            (p2i.plot_slice, img_arr[:, :, 2]),
            (p2i.plot_projection, img_arr.sum(axis=2)),
        ):
            out_dict = plot_fn(img_arr, cbar_flag=False)
            fig_list.append(out_dict["fig"])
            plot_arr = out_dict["slc"].get_array()
            np.testing.assert_array_equal(plot_arr.ravel(), ref_arr.ravel())

        vel_x = np.ones_like(img_arr)
        vel_y = np.zeros_like(img_arr)
        out_dict = p2i.plot_streamline(vel_x, vel_y, arrowsize=1)
        fig_list.append(out_dict["fig"])
        assert out_dict["slc"].lines is not None

        fig_before = plt.get_fignums()
        with pytest.raises(ImportError, match="LIC.*optional"):
            p2i.plot_line_integral_convolution(img_arr, img_arr)
        assert plt.get_fignums() == fig_before
    finally:
        for fig in fig_list:
            plt.close(fig)
