"""Palette and synchronized colorbar showcase; output PNG is the first argument."""
import sys
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from own_package.plot import color, style


def main(path):
    x = np.linspace(0, 5, 100)
    values = [1, 3, 10, 30]
    with style.style_context():
        fig, axes = style.subplots(1, 3, figsize=(12, 4), layout='constrained')
        for i, name in enumerate(color.color_cycles()):
            palette = color.colors(name)
            axes[0].scatter(np.arange(len(palette)), np.full(len(palette), i), c=palette, marker='s')
        axes[0].set_yticks(range(len(color.color_cycles())), labels=color.color_cycles())
        axes[0].set_xlabel('Palette entry')
        scales = [color.line_colors(values, 'batlow', norm=LogNorm()),
                  color.discrete_line_colors(values, 'rainforest')]
        for ax, scale in zip(axes[1:], scales):
            for value, col in zip(values, scale['colors']):
                ax.plot(x, np.exp(-x / value), color=col)
            ax.set(xlabel='Coordinate', ylabel='Normalized profile')
            color.colorbar(scale, ax, label='Parameter')
        style.polish(fig)
        fig.savefig(path)
        plt.close(fig)


if __name__ == '__main__':
    main(sys.argv[1])
