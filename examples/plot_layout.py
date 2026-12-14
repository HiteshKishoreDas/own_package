"""Matched and inset image bars plus a naked snapshot; pass output PNG path."""
import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from own_package.plot import color, style


def main(path):
    y, x = np.mgrid[-2:2:100j, -3:3:150j]
    field = np.sin(3 * x) * np.exp(-y*y)
    with style.style_context():
        fig, axes = style.subplots(1, 2, figsize=(9, 4), layout='constrained')
        images = []
        for ax in axes:
            images.append(ax.imshow(field, extent=(-3, 3, -2, 2), origin='lower', cmap='viridis', aspect='auto'))
            ax.set(xlabel='Horizontal coordinate', ylabel='Vertical coordinate')
        color.colorbar(images[0], axes[0], label='Field', location='bottom')
        color.inset_colorbar(images[1], axes[1], loc='upper right horizontal', label='Field', color='white')
        fig.savefig(path)
        plt.close(fig)
        fig, ax = style.subplots(naked=True, figsize=(6, 4))
        ax.imshow(field, origin='lower', interpolation='nearest', aspect='equal')
        fig.savefig(Path(path).with_name('naked.png'))
        plt.close(fig)


if __name__ == '__main__':
    main(sys.argv[1])
