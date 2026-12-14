import numpy as np
import matplotlib.pyplot as plt
import pytest
from own_package.plot import color, layout, style


@pytest.mark.parametrize('side', ['left', 'right', 'top', 'bottom'])
def test_matched_balanced_bars(side):
    fig, axs = plt.subplots(2, 2, layout='constrained')
    try:
        scale = color.line_colors([1, 2, 3])
        bar = color.colorbar(scale, axs[0, 0], location=side)
        fig.canvas.draw()
        target = axs[0, 0].get_position()
        box = bar.ax.get_position()
        if side in ('left', 'right'):
            assert np.allclose([box.y0, box.y1], [target.y0, target.y1])
        else:
            assert np.allclose([box.x0, box.x1], [target.x0, target.x1])
        sizes = [(ax.get_position().width, ax.get_position().height) for ax in axs.flat]
        assert np.allclose(sizes, sizes[0])
        fig.set_size_inches(9, 6)
        fig.canvas.draw()
        box, target = bar.ax.get_position(), axs[0, 0].get_position()
        assert np.isclose(box.height, target.height) if side in ('left', 'right') else np.isclose(box.width, target.width)
    finally:
        plt.close(fig)


def test_inset_and_naked_preserve_data():
    fig, ax = plt.subplots()
    try:
        image = ax.imshow(np.arange(24).reshape(4, 6))
        limits = ax.get_xlim(), ax.get_ylim()
        bar = color.inset_colorbar(image, ax, loc='upper left horizontal', color='white', nudge=(.02, -.03))
        fig.canvas.draw()
        assert bar.ax.xaxis.get_label_position() == 'bottom'
        assert bar.ax.xaxis.get_ticklabels()[0].get_color() == 'white'
        assert (ax.get_xlim(), ax.get_ylim()) == limits
        for opts in ({'label_side': 'top'}, {'nudge': (np.nan, 0)}):
            count = len(fig.axes)
            with pytest.raises(ValueError):
                color.inset_colorbar(image, ax, **opts)
            assert len(fig.axes) == count
    finally:
        plt.close(fig)
    fig, ax = style.subplots(naked=True)
    try:
        image = ax.imshow(np.ones((4, 6)))
        limits = ax.get_xlim(), ax.get_ylim()
        layout.naked(ax)
        fig.canvas.draw()
        assert (ax.get_xlim(), ax.get_ylim()) == limits and not ax.axison
        ax.set_adjustable('datalim')
        with pytest.raises(ValueError):
            layout.check_naked(fig)
    finally:
        plt.close(fig)


def test_explicit_layout_and_validation():
    fig, axs = plt.subplots(1, 2)
    other, ax2 = plt.subplots()
    try:
        scale = color.discrete_line_colors([2, 1])
        with pytest.raises(ValueError):
            color.colorbar(scale, [axs[0], ax2])
        count = len(fig.axes)
        with pytest.raises(ValueError):
            color.colorbar(scale, axs[0], ticklabels=['only one'])
        assert len(fig.axes) == count
        bar = color.colorbar(scale, axs[0], layout_axes=[axs[0]], shrink=.5)
        assert not getattr(bar.ax, '_own_bar_match', False)
        axs[1].set_aspect('equal', adjustable='datalim')
        with pytest.raises(ValueError):
            layout.naked(axs)
        assert axs[0].axison  # prevalidate whole collection
    finally:
        plt.close(fig)
        plt.close(other)
