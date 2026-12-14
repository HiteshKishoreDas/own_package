import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import LogLocator, LogFormatterMathtext
import pytest
from own_package.plot import style, layout, export
from own_package.plot.audit import audit, AUDIT_CODES


def test_diagnostic_codes_and_repairs(tmp_path):
    with style.style_context():
        fig, ax = style.subplots(layout='constrained')
        fig.suptitle('Intentional title')
        ax.set_title('Panel title')
        ax.plot([0, 1], [0, 1], color='red', label='A')
        second, = ax.plot([0, 1], [1, 0], color='red', label='B')
        outside = fig.text(1.01, .5, 'Outside canvas')
        report = audit(fig, warn=False)
        codes = {i['code'] for i in report['issues']}
        assert {'title.suptitle', 'title.axes', 'label.axis-x', 'label.axis-y',
                'color.qualitative-repeat', 'canvas.artist-outside'} <= codes
        with pytest.raises(ValueError, match='audit failed'):
            export.savefig(fig, tmp_path / 'failed', strict=True)
        assert not list(tmp_path.iterdir())
        ax.set(xlabel='Coordinate', ylabel='Value', title='')
        outside.remove()
        second.set_linestyle('--')
        report = audit(fig, warn=False, ignore=['title.suptitle'], strict=True)
        assert report['ok'] and report['ignored'][0]['code'] == 'title.suptitle'
        export.savefig(fig, tmp_path / 'passed.png', strict=True, ignore=['title.suptitle'])
        assert (tmp_path / 'passed.png').is_file()
        with pytest.raises(ValueError, match='Unknown audit codes'):
            audit(fig, ignore=['all'])
        with pytest.raises(TypeError):
            audit(fig, ignore='title.suptitle')
        plt.close(fig)


def test_profile_bar_layout_and_log_checks():
    fig, axes = plt.subplots(1, 2, figsize=(9, 3), dpi=100)
    try:
        img = axes[0].imshow(np.arange(4).reshape(2, 2), aspect='auto')
        fig.colorbar(img, ax=axes[0])
        axes[1].set_yscale('log')
        axes[1].set_ylim(2, 8)
        axes[1].yaxis.set_minor_locator(LogLocator(subs=(2, 3, 4, 5, 6, 7, 8)))
        axes[1].yaxis.set_minor_formatter(LogFormatterMathtext(minor_thresholds=(np.inf, np.inf)))
        codes = {i['code'] for i in audit(fig, warn=False)['issues']}
        assert {'figure.size', 'figure.dpi', 'label.colorbar', 'layout.unbalanced-panels', 'axis.log-minor-labels'} <= codes
    finally:
        plt.close(fig)


def test_naked_gutters_and_unbypassable_safety(tmp_path):
    fig, ax = style.subplots(naked=True)
    try:
        ax.imshow(np.ones((2, 8)))
        report = audit(fig, warn=False)
        assert any(i['code'] == 'layout.naked-gutter' and i['severity'] == 'error' for i in report['issues'])
        layout.naked(ax, fill_canvas=False)
        assert 'layout.naked-gutter' not in {i['code'] for i in audit(fig, warn=False)['issues']}
        ax.set_adjustable('datalim')
        before = ax.get_xlim(), ax.get_ylim()
        with pytest.raises(ValueError, match='datalim'):
            export.savefig(fig, tmp_path / 'unsafe', strict=False, ignore=AUDIT_CODES)
        assert before == (ax.get_xlim(), ax.get_ylim()) and not list(tmp_path.iterdir())
    finally:
        plt.close(fig)
