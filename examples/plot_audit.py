"""Audit failure/repair showcase; pass an output directory."""
import json
import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from own_package.plot import style, export
from own_package.plot.audit import audit


def main(directory):
    directory = Path(directory)
    x = np.linspace(0, 5, 80)
    with style.style_context():
        fig, ax = style.subplots(profile='paper', layout='constrained')
        ax.plot(x, np.exp(-x), color='red', label='Case A')
        second, = ax.plot(x, np.exp(-x / 2), color='red', label='Case B')
        ax.set_title('Audit intentionally flags this title')
        ax.legend()
        bad = audit(fig, warn=False)
        export.savefig(fig, directory / 'audit-before.png', warn=False, overwrite=True)
        ax.set(xlabel='Coordinate', ylabel='Normalized profile', title='')
        second.set_linestyle('--')
        ax.legend()
        good = audit(fig, strict=True)
        export.savefig(fig, directory / 'audit-after.png', strict=True, overwrite=True)
        (directory / 'audit-report.json').write_text(json.dumps({'before': bad, 'after': good}, indent=2) + '\n')
        plt.close(fig)


if __name__ == '__main__':
    main(sys.argv[1])
