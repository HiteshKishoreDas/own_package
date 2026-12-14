"""Explicit artist outlines and selective rasterization."""
import numpy as np
from matplotlib.artist import Artist
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.collections import LineCollection
from matplotlib.text import Text
from matplotlib.colors import is_color_like
from .text import text_outline


def _artists(target):
    if isinstance(target, (Figure, Axes, str, bytes)):
        raise TypeError('Select individual artists, not Figure/Axes/text strings')
    if isinstance(target, Artist):
        yield target
    else:
        for item in target:
            yield from _artists(item)


def outline(target, *, color='white', width=3.):
    """Outline lines/text/line collections; width is the total stroke in points."""
    artists = list(_artists(target))
    if not artists or not np.isfinite(width) or width <= 0 or not is_color_like(color):
        raise ValueError('Need artists, a valid color and a positive finite width')
    for artist in artists:
        if not isinstance(artist, (Line2D, Text, LineCollection)):
            raise TypeError('Outlines support Line2D, Text and LineCollection')
        widths = ([artist.get_linewidth()] if isinstance(artist, Line2D) else
                  artist.get_linewidths() if isinstance(artist, LineCollection) else [])
        if np.any(np.asarray(widths) >= width):
            raise ValueError('Outline width must exceed every line width')
    for artist in artists:
        text_outline(artist, lw=width, color=color)
    return target


def rasterize(target):
    """Rasterize only selected artists, retaining vector text/axes in exports."""
    artists = list(_artists(target))
    if not artists:
        raise ValueError('Select at least one artist')
    for artist in artists:
        artist.set_rasterized(True)
    return target
