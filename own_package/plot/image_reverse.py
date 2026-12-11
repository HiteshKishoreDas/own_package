"""
@Author: Hitesh Kishore Das 
@Date: 2022-09-12 14:38:26 
@Last Modified by:   Hitesh Kishore Das 
@Last Modified time: 2022-09-12 14:38:26 
"""

import numpy as np
import PIL.Image as pim
import PIL.ImageOps as pio
from PIL import ImageColor


def image_arr(im_path):
    return np.array(pim.open(im_path))


def image_reverse(im_path):
    return pio.invert(pim.open(im_path))


def image_modify(im_path, fn):
    return fn(np.array((pim.open(im_path))))


def _rgb(color):
    """Parse a named/hex color or a three-channel byte RGB tuple."""
    value = ImageColor.getrgb(color) if isinstance(color, str) else color
    value = np.asarray(value, dtype=float)
    if (value.shape != (3,) or not np.all(np.isfinite(value)) or
            np.any(value < 0) or np.any(value > 255) or np.any(value != np.rint(value))):
        raise ValueError("colors must be names, RGB hex strings, or three integer channels in 0..255")
    return value


def dark_plot(im_path, lighten=0.35, neutral_tol=12, color_map=None, color_tol=20):
    """Invert neutral screenshot pixels and lift colored pixels toward white.
    Return a Pillow image; explicit color replacements override the automatic transform.
    """
    if not np.isfinite(lighten) or not 0 <= lighten <= 1:
        raise ValueError("lighten must be within 0..1")
    for value in (neutral_tol, color_tol):
        if not np.isfinite(value) or not 0 <= value <= 255:
            raise ValueError("color tolerances must be within 0..255")
    pairs = [] if color_map is None else [(_rgb(old), _rgb(new)) for old, new in color_map.items()]
    with pim.open(im_path) as image:
        has_alpha = "A" in image.getbands() or "transparency" in image.info
        rgba = np.array(pio.exif_transpose(image).convert("RGBA"))
    # ponytail: full-image arrays; process tiles if very large images become memory-bound.
    rgb = rgba[:, :, :3].astype(float)
    neutral = rgb.max(axis=2) - rgb.min(axis=2) <= neutral_tol
    mapped = np.zeros(neutral.shape, dtype=bool)

    # Classify chroma, not brightness: dark blue/red must not become white text.
    out_rgb = rgb + lighten * (255 - rgb)
    out_rgb[neutral] = 255 - rgb[neutral]
    for old, new in pairs:
        match = np.max(np.abs(rgb - old), axis=2) <= color_tol
        match &= ~mapped
        out_rgb[match] = new
        mapped |= match

    rgba[:, :, :3] = np.rint(out_rgb).astype(np.uint8)
    result = pim.fromarray(rgba if has_alpha else rgba[:, :, :3])
    return result


def fn_outflow_modify(A):

    A_r = A[:, :, 0].astype(float) / 255
    A_g = A[:, :, 1].astype(float) / 255
    A_b = A[:, :, 2].astype(float) / 255

    A_mag = 0.2989 * A_r + 0.5870 * A_g + 0.1140 * A_b

    A_r = 1.0 - A_r
    A_g = 1.0 - A_g

    A_new = A_r - A_g
    A_new = 1 - A_new

    A_new -= A_new.min()
    A_new /= A_new.max()

    A_new[A_mag < 0.12] = 1.0
    A_new[A_mag > 0.95] = 1.0

    return A_new


def fn_dark(A):

    A_r = A[:, :, 0].astype(float) / 255
    A_g = A[:, :, 1].astype(float) / 255
    A_b = A[:, :, 2].astype(float) / 255

    A_mag = 0.2989 * A_r + 0.5870 * A_g + 0.1140 * A_b

    A_new = np.copy(A) / 255

    A_new[:, :, 0][A_mag < 0.25] = 1.0
    A_new[:, :, 1][A_mag < 0.25] = 1.0
    A_new[:, :, 2][A_mag < 0.25] = 1.0

    A_new[:, :, 0][A_mag > 0.75] = 0.0
    A_new[:, :, 1][A_mag > 0.75] = 0.0
    A_new[:, :, 2][A_mag > 0.75] = 0.0

    # A_mag[A_mag<0.25] = 1.0
    A_mag[A_mag > 0.75] = 0.0

    return A_new
    # return A_mag


if __name__ == "__main__":

    import matplotlib.pyplot as plt

    # im  = pil.Image.open('test/solar_prominence2.png')
    # im_path = 'test/cgm.png'
    # im_path = 'test/GO_2021.png'
    im_path = "/home/mpaadmin/Downloads/stab3351fig8.jpeg"

    plt.figure()
    plt.imshow(image_arr(im_path))
    plt.axis("off")
    plt.show()

    # A_new = image_modify(im_path, fn_dark)
    A_new = image_reverse(im_path)

    plt.figure(figsize=(25, 25))
    plt.imshow(A_new, cmap="gray")
    plt.axis("off")
    # plt.colorbar()
    # plt.show()
    plt.savefig("test/GO_2021_dark.jpeg")
