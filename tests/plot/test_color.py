import matplotlib.colors as mc
import matplotlib.pyplot as plt
import numpy as np
import pytest

from own_package.plot.color import BivariateColormap, piecewise_log_norm


def test_bilinear_oklab_and_broadcast():
    corners = ["black", "red", "blue", "white"]
    cmap = BivariateColormap(corners)
    xy = np.array([0, 1])
    rgba = cmap(xy[None, :], xy[:, None])
    np.testing.assert_allclose(rgba.reshape(4, 4), mc.to_rgba_array(corners), atol=1e-12)
    assert mc.to_hex(cmap(0.5, 0)) == "#630000"  # Half the OKLab lightness, not half the sRGB.
    np.testing.assert_array_equal(cmap(0, 1), rgba[1, 0])
    assert cmap([], []).shape == (0, 4)


def test_piecewise_and_independent_norms():
    norm = piecewise_log_norm([1, 4, 100], [0, 0.2, 1])
    values = [1, 2, 4, 20, 100]
    np.testing.assert_allclose(norm(values), [0, 0.1, 0.2, 0.6, 1])
    np.testing.assert_allclose(norm.inverse(norm(values)), values)
    for anchors in ([0, 10], [2, 1], [1, 1]):
        with pytest.raises(ValueError):
            piecewise_log_norm(anchors)

    corners = ["red", "green", "black", "blue"]
    cmap = BivariateColormap(corners, norm, mc.LogNorm(1, 100))
    np.testing.assert_allclose(cmap(4, 10), BivariateColormap(corners)(0.2, 0.5))
    np.testing.assert_array_equal(cmap(4, 10), cmap(values, 10)[2])


def test_colour_policies():
    corners = ["red", "blue", "red", "blue"]
    cmap = BivariateColormap(corners, mc.LogNorm(1, 10, clip=True))
    np.testing.assert_array_equal(cmap(-1, 0), cmap(1, 0))
    assert cmap(np.nan, 0)[3] == 0
    assert cmap(np.ma.masked, 0)[3] == 0
    for policy in ("transparent", "raise"):
        cmap = BivariateColormap(corners, mc.LogNorm(1, 10, clip=True), out_of_range=policy)
        if policy == "raise":
            with pytest.raises(ValueError, match="domain"):
                cmap(11, 0)
        else:
            assert cmap(11, 0)[3] == 0

    # The OKLab segment from blue to green exits linear sRGB at its midpoint.
    cmap = BivariateColormap(["blue", "lime"] * 2, out_of_gamut="raise")
    with pytest.raises(ValueError, match="gamut"):
        cmap(0.5, 0)


def test_colourbar_samples_display_coordinates():
    cmap = BivariateColormap(["red", "blue", "black", "white"], mc.LogNorm(1, 100))
    fig, ax = plt.subplots()
    try:
        bar = cmap.colorbar(ax, xscale="log", xlabel="Mach", ylabel="Ratio",
                            xticks=[1, 10, 100], yticks=[0, 1], resolution=2)
        fig.canvas.draw()
        assert bar in ax.child_axes
        assert bar.get_xscale() == "log"
        assert (bar.get_xlabel(), bar.get_ylabel()) == ("Mach", "Ratio")
        np.testing.assert_array_equal(bar.get_xticks(), [1, 10, 100])
        expected = cmap(np.array([10**0.5, 10**1.5]), np.array([[0.25], [0.75]]))
        np.testing.assert_allclose(bar.collections[0].get_facecolors(), expected.reshape(-1, 4))
        assert cmap.colorbar(ax, cax=bar, xlim=(2, 3), ylim=(1, 0)) is bar
        np.testing.assert_allclose(bar.get_ylim(), [1, 0])
    finally:
        plt.close(fig)
