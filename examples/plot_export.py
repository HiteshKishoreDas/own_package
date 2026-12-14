"""Export and effects showcase; pass a suffixless output path."""
import sys
import numpy as np
import matplotlib.pyplot as plt
from own_package.plot import effects, export, style


def main(path):
    y, x = np.mgrid[-2:2:150j, -3:3:200j]
    field = np.cos(x*x + y*y)
    with style.style_context(font='libertinus'):
        fig, ax = style.subplots(profile='paper', layout='constrained')
        mesh = ax.pcolormesh(x, y, field, cmap='viridis', shading='auto')
        effects.rasterize(mesh)
        line, = ax.plot(x[0], np.sin(x[0]), color='red', lw=1.5)
        text = ax.text(.05, .9, 'Vector line and text / raster mesh', transform=ax.transAxes, color='white')
        effects.outline(line, width=4, color='white')
        effects.outline(text, width=2, color='black')
        ax.set(xlabel='Horizontal coordinate', ylabel='Vertical coordinate')
        export.savefig(fig, path, overwrite=True)
        plt.close(fig)


if __name__ == '__main__':
    main(sys.argv[1])
