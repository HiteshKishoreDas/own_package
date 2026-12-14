"""Full public-interface showcase with a legacy image helper; pass output stem."""
import sys
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from own_package import plot
from own_package.plot.plot_2d_image import plot_slice


def main(path):
    x = np.linspace(0, 4, 80)
    y_grid, x_grid = np.mgrid[-2:2:32j, -2:2:32j]
    field = np.exp(-x_grid*x_grid - y_grid*y_grid)
    volume = np.repeat(field[:, :, None], 4, axis=2)
    scale = plot.line_colors([1, 3, 10], 'batlow', norm=LogNorm())

    with plot.style_context(font='fira', cycle='petroff6'):
        fig, axes = plot.subplots(1, 2, profile='paper', layout='constrained')
        for value, col in zip(scale['values'], scale['colors']):
            axes[0].plot(x, np.exp(-x / value), color=col)
        axes[0].set(xlabel='Coordinate', ylabel='Normalized profile')
        axes[0].set_box_aspect(1)
        plot.inset_colorbar(scale, axes[0], loc='lower right horizontal', label='Scale', nudge=(-.06, .04))
        out = plot_slice(volume, new_fig=False, fig=fig, ax=axes[1],
                         cmap='batlow', cbar_mode='matched', cbar_args={'label': 'Field'})
        axes[1].set(xlabel='Column index', ylabel='Row index')
        plot.rasterize(out['slc'])
        plot.savefig(fig, path, strict=True, overwrite=True)
        plt.close(fig)


if __name__ == '__main__':
    main(sys.argv[1])
