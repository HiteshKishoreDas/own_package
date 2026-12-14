import importlib
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pytest
from own_package import plot
from own_package.plot.plot_2d_image import plot_slice, plot_projection


def test_public_interface_does_not_apply_style():
    before = dict(mpl.rcParams)
    importlib.reload(plot)
    assert dict(mpl.rcParams) == before
    assert all(callable(getattr(plot, name)) for name in plot.__all__ if name != 'AUDIT_CODES')


@pytest.mark.parametrize('fn', [plot_slice, plot_projection])
@pytest.mark.parametrize('mode', ['legacy', 'matched', 'inset'])
def test_image_colorbar_modes_preserve_array(fn, mode):
    arr = np.arange(60.).reshape(4, 5, 3)
    settings = {'label': 'Value'}
    fig, ax = plt.subplots(layout='constrained' if mode != 'legacy' else None)
    try:
        opts = {'weight_data': np.ones_like(arr) * 2} if fn == plot_projection else {}
        out = fn(arr, new_fig=False, fig=fig, ax=ax, cmap='batlow',
                 cbar_mode=mode, cbar_args=settings, **opts)
        expected = (arr * 2).sum(axis=2) if fn == plot_projection else arr[:, :, 1]
        np.testing.assert_array_equal(np.asarray(out['slc'].get_array()).reshape(expected.shape), expected)
        assert set(out) == {'fig', 'ax', 'slc', 'cbar'}
        assert settings == {'label': 'Value'}
        if mode != 'legacy':
            assert fig.get_layout_engine() is not None
        fig.canvas.draw()
    finally:
        plt.close(fig)


def test_bad_image_mode_does_not_create_figure():
    before = plt.get_fignums()
    with pytest.raises(ValueError):
        plot_slice(np.zeros((2, 2, 2)), cbar_mode='unknown')
    assert plt.get_fignums() == before
