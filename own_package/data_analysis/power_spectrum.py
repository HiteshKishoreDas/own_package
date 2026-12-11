"""Full-grid Fourier power and shell reductions for uniform Cartesian data."""

import numpy as np


def power_spectrum(arr, spacing=1.0):
    """Return per-mode power and angular |k| arrays in native FFT order.
    Full-mode power sums to mean |arr| squared; no mean subtraction or window.
    """
    arr = np.asarray(arr)
    if arr.ndim == 0 or arr.size == 0:
        raise ValueError("arr must be a nonempty array with at least one dimension")
    if not (np.issubdtype(arr.dtype, np.number) or arr.dtype == bool) or not np.all(np.isfinite(arr)):
        raise ValueError("arr must contain finite numeric values")
    if np.iscomplexobj(spacing):
        raise ValueError("spacing must be real")
    step = np.asarray(spacing, dtype=float)
    if step.ndim == 0:
        step = np.full(arr.ndim, step)
    if step.shape != (arr.ndim,) or not np.all(np.isfinite(step)) or np.any(step <= 0):
        raise ValueError("spacing must be positive finite scalar or one step per array axis")

    fft_arr = np.fft.fftn(arr, norm="forward")
    power = np.abs(fft_arr)**2
    k_axes = [2 * np.pi * np.fft.fftfreq(n, d=step[i]) for i, n in enumerate(arr.shape)]
    k_grid = np.meshgrid(*k_axes, indexing="ij", sparse=True)
    k_sq = np.zeros(arr.shape)
    for axis_k in k_grid:
        k_sq += axis_k**2
    k_mag = np.sqrt(k_sq)

    return power, k_mag


def radial_spectrum(power, k_mag, bins=50):
    """Reduce a 2-D/3-D full-mode spectrum into radial sums, means and counts.
    Bins must cover all modes; empty-bin means and mean wavenumbers are NaN.
    """
    out_dict = {}
    if np.iscomplexobj(power) or np.iscomplexobj(k_mag):
        raise ValueError("power and k_mag must be real")
    power = np.asarray(power, dtype=float)
    k_mag = np.asarray(k_mag, dtype=float)
    if power.ndim not in (2, 3) or power.shape != k_mag.shape or power.size == 0:
        raise ValueError("power and k_mag must share a nonempty 2-D or 3-D shape")
    if (not np.all(np.isfinite(power)) or not np.all(np.isfinite(k_mag)) or
            np.any(power < 0) or np.any(k_mag < 0)):
        raise ValueError("power and k_mag must be finite and nonnegative")

    edges = np.histogram_bin_edges(k_mag.ravel(), bins=bins)
    if not np.all(np.isfinite(edges)) or np.any(np.diff(edges) <= 0):
        raise ValueError("bin edges must be finite and strictly increasing")
    N_bin = len(edges) - 1
    k_flat = k_mag.ravel()
    i_bin = np.searchsorted(edges, k_flat, side="right") - 1
    i_bin[k_flat == edges[-1]] = N_bin - 1
    if np.any(i_bin < 0) or np.any(i_bin >= N_bin):
        raise ValueError("bins must cover every wavenumber")
    # Bin-local sums avoid losing small shells beside a very large DC mode.
    counts = np.bincount(i_bin, minlength=N_bin)
    shell_power = np.bincount(i_bin, weights=power.ravel(), minlength=N_bin)
    k_sum = np.bincount(i_bin, weights=k_flat, minlength=N_bin)
    mean_power = np.full(shell_power.shape, np.nan)
    mean_k = np.full(shell_power.shape, np.nan)
    np.divide(shell_power, counts, out=mean_power, where=counts > 0)
    np.divide(k_sum, counts, out=mean_k, where=counts > 0)

    out_dict["k"] = mean_k
    out_dict["power"] = shell_power
    out_dict["mean_power"] = mean_power
    out_dict["counts"] = counts
    out_dict["bin_edges"] = edges
    return out_dict
