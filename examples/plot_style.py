"""Render the five bundled fonts; pass an output PNG path on the command line."""

import sys
import numpy as np
import matplotlib.pyplot as plt
from own_package.plot import style


def main(path):
    x = np.linspace(0, 2 * np.pi, 100)
    names = ['erewhon', 'libertinus', 'xcharter', 'fira', 'arsenal']

    with style.style_context():
        fig = plt.figure(figsize=(10, 6), layout='constrained')
        for i, name in enumerate(names):
            with style.style_context(font=name):
                ax = fig.add_subplot(2, 3, i + 1)
                ax.plot(x, np.sin(x), color='tab:blue')
                ax.set(xlabel=r'$x$ [rad]', ylabel=r'$\sin(x)$')
                ax.text(.05, .85, name, transform=ax.transAxes)
        style.polish(fig)
        fig.savefig(path)
        plt.close(fig)


if __name__ == '__main__':
    main(sys.argv[1])
