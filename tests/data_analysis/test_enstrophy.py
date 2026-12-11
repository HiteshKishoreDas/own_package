import numpy as np
import pytest

from own_package.data_analysis import array_operations as ao


def test_enstrophy_rotation_and_axes():
    """Solid rotation checks spacing, the half factor, and nonstandard array axes."""
    dx, dy, dz = 0.2, 0.3, 0.4
    x, y, z = np.meshgrid(np.arange(5) * dx, np.arange(6) * dy,
                          np.arange(7) * dz, indexing="ij")
    rate = 3.0
    vel = [-rate * y, rate * x, np.zeros_like(z)]
    out = ao.enstrophy(vel, spacing=(dx, dy, dz))
    np.testing.assert_allclose(out, 2 * rate**2)

    vel_zyx = [v.transpose(2, 1, 0) for v in vel]
    out_zyx = ao.enstrophy(vel_zyx, spacing=(dx, dy, dz), axes=(2, 1, 0))
    np.testing.assert_allclose(out_zyx, out.transpose(2, 1, 0))

    out_2d = ao.enstrophy([vel[0][:, :, 0], vel[1][:, :, 0]], spacing=(dx, dy))
    np.testing.assert_allclose(out_2d, 2 * rate**2)

    # Rotation about all three axes exercises every off-diagonal derivative.
    vel = [2 * z - 3 * y, 3 * x - z, y - 2 * x]
    np.testing.assert_allclose(ao.enstrophy(vel, spacing=(dx, dy, dz)), 28)


def test_enstrophy_periodic_convergence():
    """A periodic sine shear has a known curl, including at the wrapped boundary."""
    errors = []
    for n in (32, 64):
        step = 2 * np.pi / n
        x, y = np.meshgrid(np.arange(n) * step, np.arange(4) * step, indexing="ij")
        out = ao.enstrophy([np.zeros_like(x), np.sin(x)], spacing=step, periodic=True)
        ref = 0.5 * np.cos(x)**2
        errors.append(np.max(np.abs(out - ref)))
        assert np.max(np.abs(out[0] - ref[0])) < 0.01
    assert errors[1] < errors[0] / 3.9


def test_enstrophy_zero_curl():
    """A uniform flow and a linear potential flow both have zero enstrophy."""
    x, y, z = np.indices((4, 5, 6))
    for vel in ([np.ones_like(x)] * 3, [2 * x, 3 * y, 4 * z], [y + z, x + z, x + y]):
        np.testing.assert_allclose(ao.enstrophy(vel, spacing=1), 0)


def test_enstrophy_bad_inputs():
    """Reject ambiguous spacing, incompatible fields, and insufficient grid extent."""
    vel = [np.ones((4, 5))] * 2
    for spacing in (0, -1, np.nan, (1, 0), (1, 2, 3)):
        with pytest.raises(ValueError):
            ao.enstrophy(vel, spacing=spacing)
    with pytest.raises(ValueError):
        ao.enstrophy([np.ones((4, 5)), np.ones((3, 5))], spacing=1)
    with pytest.raises(ValueError):
        ao.enstrophy(vel, spacing=1, axes=(0, 0))
    with pytest.raises(ValueError):
        ao.enstrophy([np.ones((1, 5))] * 2, spacing=1)
