import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import pytest
from own_package.plot import color, style


def test_native_color_fidelity_at_boundaries_and_high_resolution():
    values = np.unique(np.r_[-.1, np.linspace(0, 1, 1001),
                             np.nextafter(.1, 0), np.nextafter(.1, 1), 1.1])
    alpha_map = mpl.colors.ListedColormap([(1, 0, 0, .2), (0, 1, 0, .6), (0, 0, 1, 1)])
    alpha_map = alpha_map.with_extremes(under='yellow', over='black')
    dense_map = mpl.colors.LinearSegmentedColormap.from_list('dense', ['black', 'cyan', 'white'], N=1024)
    for cmap in (mpl.colormaps['tab10'], alpha_map, dense_map, color.resolve_cmap('rainforest')):
        norm = mpl.colors.Normalize(0, 1)
        expected = cmap(norm(values))
        scale = color.line_colors(values, cmap, vmin=0, vmax=1)
        assert scale['cmap'] is cmap
        np.testing.assert_array_equal(scale['colors'], expected)
        assert color.create_color(values, cmap, vmin=0, vmax=1) == [mpl.colors.to_hex(c) for c in expected]
    log_values = np.logspace(-2, 2, 1001)
    expected = dense_map(mpl.colors.LogNorm(.01, 100)(log_values))
    assert color.create_color(log_values, dense_map, log=True, vmin=.01, vmax=100) == [mpl.colors.to_hex(c) for c in expected]
    discrete = color.discrete_line_colors([0, .1, 1], 'tab10', norm=mpl.colors.Normalize(0, 1))
    np.testing.assert_array_equal(discrete['colors'], mpl.colormaps['tab10']([0., .1, 1.]))
    assert color.create_color([0, .1, 1], 'tab10', vmin=0, vmax=1)[1] == '#ff7f0e'


def test_palettes_sampling_and_capacity():
    for name in color.color_cycles():
        all_colors = color.colors(name)
        assert np.shape(all_colors)[1] == 3
        assert color.colors(name, 2) == all_colors[:2]
        with pytest.raises(ValueError):
            color.colors(name, len(all_colors) + 1)
    assert color.colors('IBM Carbon', 2) == color.colors('carbon', 2)
    assert color.colors('Okabe–Ito', 2) == color.colors('okabe-ito', 2)
    assert color.colors('batlowS', 3) == color.colors('batlowS')[:3]
    assert len(color.colors('rainforest', 5, start=.2, stop=.8, fmt='hex')) == 5
    assert len(color.colors('batlow', 5, fmt='int')) == 5
    for opts in ({'n': 0}, {'n': 1.2}, {'n': 2, 'start': .2}, {'n': 2, 'fmt': 'bad'}):
        with pytest.raises(ValueError):
            color.colors('dark2', **opts)
    with style.style_context(cycle='petroff6'):
        assert len(mpl.rcParams['axes.prop_cycle']) == 6


def test_norms_colorbar_agreement_and_legacy():
    for norm, values in ((mpl.colors.Normalize(), [1, 3, 10]),
                         (mpl.colors.LogNorm(), [1, 3, 10]),
                         (mpl.colors.SymLogNorm(1), [-10, 0, 10])):
        changes = []
        norm.callbacks.connect('changed', lambda: changes.append(True))
        scale = color.line_colors(values, 'batlow', norm=norm, start=.1, stop=.9)
        assert norm.vmin is None
        assert not changes  # autoscaling the copy must not signal the caller's artists
        assert np.allclose(scale['colors'], scale['mappable'].to_rgba(values))
        fig, ax = plt.subplots()
        try:
            bar = color.colorbar(scale, ax, label='Quantity')
            assert bar.norm is scale['norm'] and bar.cmap is scale['cmap']
        finally:
            plt.close(fig)
    assert color.create_color([1, 10, 100], log=True) == color.create_color([0, 1, 2])
    assert len(set(color.create_color([2, 2]))) == 1


def test_discrete_unsorted_blocks_and_bad_values():
    scale = color.discrete_line_colors([10, 1, 3], 'petroff6')
    assert scale['ticklabels'] == ['10', '1', '3']
    assert np.allclose(scale['colors'], scale['mappable'].to_rgba(scale['ticks']))
    fig, ax = plt.subplots()
    try:
        bar = color.colorbar(scale, ax)
        assert [t.get_text() for t in bar.ax.get_yticklabels()] == ['10', '1', '3']
    finally:
        plt.close(fig)
    for values in ([], [np.nan], [[1, 2]], np.ma.array([1, 2], mask=[False, True])):
        with pytest.raises(ValueError):
            color.line_colors(values)
    with pytest.raises(ValueError):
        color.discrete_line_colors([1, 1])
    with pytest.raises(ValueError):
        color.line_colors([-1, 1], norm=mpl.colors.LogNorm())
    with pytest.raises(ValueError):
        color.line_colors([1, 2], norm=mpl.colors.Normalize(), vmin=0)
