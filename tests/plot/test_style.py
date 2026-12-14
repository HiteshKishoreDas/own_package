import importlib
from io import BytesIO

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import LogLocator, LogFormatterMathtext
import numpy as np
import pytest

from own_package.plot import style


def test_scoped_style_restoration_and_validation():
    with mpl.rc_context():
        mpl.rcParams['figure.dpi'] = 91
        before = dict(mpl.rcParams)
        importlib.reload(style)
        assert dict(mpl.rcParams) == before
        with pytest.raises(RuntimeError):
            with style.style_context(font='fira', overrides={'lines.linewidth': 4}):
                assert mpl.rcParams['figure.dpi'] == 240
                assert mpl.rcParams['lines.linewidth'] == 4
                with style.style_context(font='libertinus'):
                    assert mpl.rcParams['font.serif'][0] == 'Libertinus Serif'
                assert mpl.rcParams['font.sans-serif'][0] == 'Fira Sans'
                raise RuntimeError('restore even on failure')
        assert dict(mpl.rcParams) == before
        for opts in ({'font': 'arsenal', 'latex': True},
                     {'font': 'unknown', 'latex': True},
                     {'font': []}, {'overrides': {'figure.dpi': 'invalid'}},
                     {'overrides': {'not.a.setting': 1}}):
            with pytest.raises((ValueError, KeyError)):
                style.use(**opts)
            assert dict(mpl.rcParams) == before
        style.use(overrides={'figure.dpi': 123})
        assert mpl.rcParams['figure.dpi'] == 123


def test_bundled_fonts_render_all_faces():
    for name in ('erewhon', 'libertinus', 'xcharter', 'fira', 'arsenal'):
        with style.style_context(font=name):
            fig, ax = style.subplots()
            try:
                for i, (weight, slant) in enumerate((('normal', 'normal'), ('bold', 'normal'),
                                                    ('normal', 'italic'), ('bold', 'italic'))):
                    txt = ax.text(.1, .2 + i * .15, r'Text $v^2 + \alpha$',
                                  weight=weight, style=slant)
                    path = font_manager.findfont(txt.get_fontproperties(), fallback_to_default=False)
                    assert 'plot/fonts/' in path
                output = BytesIO()
                fig.savefig(output, format='png')
                assert output.tell() > 1000
            finally:
                plt.close(fig)


def test_font_choices_and_latex_configuration():
    assert 'arsenal' in style.font_presets()
    assert 'arsenal' not in style.font_presets(latex=True)
    for name in style.font_presets(latex=True):
        with style.style_context(font=name, latex=True):
            assert mpl.rcParams['text.usetex']
    with style.style_context(font=['DejaVu Serif', 'serif']):
        assert mpl.rcParams['font.family'] == ['DejaVu Serif', 'serif']
    with style.style_context(font='cm'):
        assert mpl.rcParams['mathtext.fontset'] == 'cm'


def test_polish_and_minor_labels_preserve_science():
    with style.style_context():
        fig, axs = style.subplots(1, 2)
        try:
            line, = axs[0].plot([1, 2, 3], [2, 5, 4])
            axs[0].set_ylim(2, 8)
            axs[0].set_yscale('log')
            axs[0].yaxis.set_minor_locator(LogLocator(subs=(2, 3, 4, 5, 6, 7, 8)))
            axs[0].yaxis.set_minor_formatter(LogFormatterMathtext(labelOnlyBase=False, minor_thresholds=(np.inf, np.inf)))
            image = axs[1].imshow(np.arange(12).reshape(3, 4), origin='lower')
            fig.canvas.draw()
            bounds = [ax.get_position().bounds for ax in axs]
            limits = [(ax.get_xlim(), ax.get_ylim()) for ax in axs]
            norm = image.norm
            with pytest.warns(UserWarning, match='Log y-axis'):
                assert style.polish(fig) is fig
            assert style.suppress_minor_labels([axs], axis='y')[0] is axs
            style.polish(fig)
            fig.canvas.draw()
            assert limits == [(ax.get_xlim(), ax.get_ylim()) for ax in axs]
            assert bounds == [ax.get_position().bounds for ax in axs]
            assert image.norm is norm and image.get_extent() == [-.5, 3.5, -.5, 2.5]
            assert list(line.get_ydata()) == [2, 5, 4]
            tick = axs[0].yaxis.get_minor_ticks()[0]
            assert not tick.label1.get_visible() and tick.tick1line.get_visible()
            assert tick.tick1line._marker.get_capstyle() == 'round'
        finally:
            plt.close(fig)
