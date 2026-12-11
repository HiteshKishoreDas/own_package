import numpy as np
import pytest

from own_package.data_analysis.power_spectrum import power_spectrum, radial_spectrum


@pytest.mark.parametrize("shape", [(15,), (5, 8), (3, 4, 5), (2, 3, 4, 2)])
def test_parseval_and_shape(shape):
    """Full-mode power sums to mean square, including odd and higher-dimensional grids."""
    arr = np.random.default_rng(5).normal(size=shape)
    power, k_mag = power_spectrum(arr, spacing=0.2)
    assert power.shape == k_mag.shape == shape
    np.testing.assert_allclose(power.sum(), np.mean(arr**2), rtol=1e-13)
    assert np.all(power >= 0) and np.all(k_mag >= 0)
    assert k_mag.flat[0] == 0


def test_wave_peaks_and_spacing():
    """A known cosine fixes normalization and physical angular wavenumber."""
    shape = (6, 16)
    dx, dy = 0.2, 0.3
    x, y = np.meshgrid(np.arange(shape[0]) * dx, np.arange(shape[1]) * dy, indexing="ij")
    k0 = 2 * np.pi * 3 / (shape[1] * dy)
    arr = 2 * np.cos(k0 * y)
    power, k_mag = power_spectrum(arr, spacing=(dx, dy))
    np.testing.assert_allclose(power[0, [3, -3]], [1, 1])
    np.testing.assert_allclose(k_mag[0, [3, -3]], k0)
    np.testing.assert_allclose(power.sum(), 2)
    shifted, _ = power_spectrum(np.roll(arr, 2, axis=1), spacing=(dx, dy))
    np.testing.assert_allclose(shifted, power, atol=1e-28)


def test_dc_and_complex_wave():
    """The mean is retained, and complex inputs use a full two-sided FFT."""
    power, _ = power_spectrum(np.full((4, 5), 3))
    np.testing.assert_allclose(power.flat[0], 9)
    np.testing.assert_allclose(power.sum(), 9)
    wave = np.exp(2j * np.pi * np.arange(16) / 16)
    power, _ = power_spectrum(wave)
    np.testing.assert_allclose(power[1], 1)
    np.testing.assert_allclose(power.sum(), 1)
    power, k_mag = power_spectrum((-1.0)**np.arange(16), spacing=0.5)
    np.testing.assert_allclose(power[8], 1)
    np.testing.assert_allclose(k_mag[8], np.pi / 0.5)


@pytest.mark.parametrize("shape", [(5, 6), (4, 5, 6)])
def test_radial_power_conservation(shape):
    """Shell sums conserve all modes, with explicit means and empty bins."""
    arr = np.random.default_rng(2).normal(size=shape)
    power, k_mag = power_spectrum(arr, spacing=0.5)
    edges = [0, 0.01, 0.02, k_mag.max()]
    out = radial_spectrum(power, k_mag, bins=edges)
    assert out["counts"].sum() == power.size
    np.testing.assert_allclose(out["power"].sum(), power.sum())
    valid = out["counts"] > 0
    np.testing.assert_allclose(out["mean_power"][valid] * out["counts"][valid], out["power"][valid])
    assert out["counts"][1] == 0 and out["power"][1] == 0
    assert np.isnan(out["mean_power"][1]) and np.isnan(out["k"][1])
    assert out["k"][0] == 0
    default = radial_spectrum(power, k_mag, bins=5)
    np.testing.assert_allclose(default["power"].sum(), np.mean(arr**2))


def test_small_modes_beside_large_dc():
    """Binning must not erase resolved fluctuations beside a much larger DC mode."""
    wave = 1e8 + np.cos(2 * np.pi * np.arange(16) / 16)
    arr = np.broadcast_to(wave, (4, 16))
    power, k_mag = power_spectrum(arr)
    out = radial_spectrum(power, k_mag, bins=[0, 0.01, k_mag.max()])
    ref = power[k_mag > 0].sum()
    assert ref > 0.4
    np.testing.assert_allclose(out["power"][1], ref, rtol=1e-12)


def test_bad_spectrum_inputs():
    """Reject invalid grids, spacing, spectra, and bins that would silently lose power."""
    for arr in (np.array(1), np.array([]), np.array([1, np.nan])):
        with pytest.raises(ValueError):
            power_spectrum(arr)
    for spacing in (0, -1, np.inf, (1, 2, 3)):
        with pytest.raises(ValueError):
            power_spectrum(np.ones((4, 5)), spacing)
    power, k_mag = power_spectrum(np.ones((4, 5)))
    for bins in (0, [0, 0, 10], [0.1, k_mag.max()]):
        with pytest.raises(ValueError):
            radial_spectrum(power, k_mag, bins=bins)
    with pytest.raises(ValueError):
        radial_spectrum(power, k_mag[:-1])
