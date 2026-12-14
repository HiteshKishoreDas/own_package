"""Opt-in presentation helpers; importing this package applies no style."""
from .style import use, style_context, subplots, polish, suppress_minor_labels, font_presets
from .color import (colors, color_cycles, continuous_line_colors, discrete_line_colors,
                    line_colors, colorbar, inset_colorbar)
from .layout import naked
from .effects import outline, rasterize
from .export import savefig, figsize, export_profiles
from .audit import audit, AUDIT_CODES

__all__ = ['use', 'style_context', 'subplots', 'polish', 'suppress_minor_labels',
           'font_presets', 'colors', 'color_cycles', 'continuous_line_colors',
           'discrete_line_colors', 'line_colors', 'colorbar', 'inset_colorbar',
           'naked', 'outline', 'rasterize', 'savefig', 'figsize', 'export_profiles',
           'audit', 'AUDIT_CODES']
