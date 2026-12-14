from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from PIL import Image
import numpy as np
import pytest
from own_package.plot import effects, export, style


def test_selective_effects_and_prevalidation():
    fig, ax = plt.subplots()
    try:
        lines = ax.plot([0, 1], [1, 0], lw=1)
        text = ax.text(.2, .5, 'Text')
        coll = ax.hlines(.2, 0, 1, lw=1)
        assert effects.outline([lines, text, coll], width=3)
        assert len(lines[0].get_path_effects()) == 2
        mesh = ax.pcolormesh(np.arange(9).reshape(3, 3))
        effects.rasterize(mesh)
        assert mesh.get_rasterized() and not text.get_rasterized()
        before = lines[0].get_path_effects()
        with pytest.raises(TypeError):
            effects.outline([lines, mesh])
        assert lines[0].get_path_effects() is before
        with pytest.raises(TypeError):
            effects.rasterize(fig)
        with pytest.raises(ValueError):
            effects.outline(lines, width=1)
    finally:
        plt.close(fig)


def test_fixed_canvas_export_metadata_and_fonts(tmp_path):
    with style.style_context(font='libertinus'):
        fig, ax = style.subplots(profile='single-column', layout='constrained')
        ax.plot([0, 1], [1, 2])
        ax.set(xlabel='Coordinate', ylabel='Value')
        fig.canvas.draw()
        size, dpi = fig.get_size_inches().copy(), fig.dpi
        with mpl.rc_context({'savefig.bbox': 'tight', 'savefig.dpi': 99}):
            result = export.savefig(fig, tmp_path / 'paper', profile='single-column')
        assert {p.suffix for p in result['paths']} == {'.pdf', '.png'}
        image = Image.open(tmp_path / 'paper.png')
        assert image.size == (780, 480) and 'own-package' in image.info['Software']
        pdf = (tmp_path / 'paper.pdf').read_bytes()
        assert b'/FontFile2' in pdf and b'/Subtype /Type3' not in pdf
        assert np.allclose(fig.get_size_inches(), size) and fig.dpi == dpi
        assert plt.fignum_exists(fig.number)
        export.savefig(fig, tmp_path / 'paper.svg', profile='single-column')
        assert 'own-package' in (tmp_path / 'paper.svg').read_text()
        with pytest.raises(FileExistsError):
            export.savefig(fig, tmp_path / 'paper.png')
        rgba = fig.get_facecolor()
        export.savefig(fig, tmp_path / 'clear.png', transparent=True)
        assert fig.get_facecolor() == rgba
        assert Image.open(tmp_path / 'clear.png').getpixel((0, 0))[3] == 0
        plt.close(fig)


def test_profiles_and_naked_export_guard(tmp_path):
    for name in export.export_profiles():
        fig, ax = style.subplots(profile=name)
        assert tuple(fig.get_size_inches()) == export.figsize(name)
        plt.close(fig)
    with pytest.raises(ValueError):
        style.subplots(profile='paper', dpi=10)
    fig, ax = style.subplots(naked=True)
    try:
        ax.imshow(np.ones((2, 3)))
        ax.set_adjustable('datalim')
        limits = ax.get_xlim(), ax.get_ylim()
        with pytest.raises(ValueError):
            export.savefig(fig, tmp_path / 'unsafe')
        assert not list(tmp_path.iterdir())
        assert limits == (ax.get_xlim(), ax.get_ylim())
    finally:
        plt.close(fig)
