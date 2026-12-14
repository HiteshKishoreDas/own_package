"""Show the native mapping, previous regression and fix; pass output PNG path."""
import sys
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from own_package import plot
from own_package.plot.color import create_color


def main(path):
    values = np.array([0, .1, .2, .3, .5, 1.])
    native = mpl.colormaps['tab10']
    previous = mpl.colors.ListedColormap(native(np.linspace(0, 1, 256))[:, :3])
    norm = mpl.colors.Normalize(0, 1)
    rows = [native(norm(values)), previous(norm(values)),
            create_color(values, 'tab10', vmin=0, vmax=1)]
    with plot.style_context():
        fig, ax = plot.subplots(profile='paper', layout='constrained')
        for i, cols in enumerate(rows):
            ax.scatter(np.arange(len(values)), np.full(len(values), i), c=cols, s=250, marker='s')
        ax.set_xticks(np.arange(len(values)), labels=[f'{v:g}' for v in values])
        ax.set_yticks(range(3), labels=['Native reference', 'Previous regression', 'Fixed helper'])
        ax.set(xlabel='Normalized input value', ylabel='Mapping', ylim=(-.5, 2.5))
        ax.invert_yaxis()
        plot.savefig(fig, path, strict=True, overwrite=True)
        plt.close(fig)


if __name__ == '__main__':
    main(sys.argv[1])
