import numpy as np
import pytest

from own_package.plot import projection_render as pr


def old_project(arr, points, camera_view, assign_type, alpha):
    """Small loop reference for the original camera and deposition rules."""
    theta, phi = camera_view
    normal = np.array([np.sin(phi), np.cos(phi) * np.sin(theta), np.cos(phi) * np.cos(theta)])
    normal /= np.linalg.norm(normal)
    v1 = np.array([-np.cos(phi), np.sin(phi) * np.sin(theta), np.sin(phi) * np.cos(theta)])
    v1 /= np.linalg.norm(v1)
    v2 = np.cross(normal, v1)
    v2 /= np.linalg.norm(v2)
    proj_xyz = (np.eye(3) - np.outer(normal, normal)) @ points.astype(float).T
    proj = np.array([[np.dot(v1, p), np.dot(v2, p)] for p in proj_xyz.T])
    proj -= proj.min(axis=0)
    index = proj.astype(int)
    size = int(np.sqrt(3) * max(arr.shape))
    shift = ((size - (index.max(axis=0) + 1)) / 2).astype(int)
    index += shift
    proj += shift
    out_arr = np.zeros((size, size))
    plot_arr = arr if alpha is None else arr * alpha

    for i, point in enumerate(points):
        value = plot_arr[tuple(point)]
        row, col = index[i]
        if assign_type == "nearest":
            out_arr[row, col] += value
            continue
        a = np.abs(np.round(proj[i]) - proj[i])
        sign = np.sign(np.round(proj[i]) - proj[i]).astype(int)
        out_arr[row, col] += (a[0] + 0.5) * (a[1] + 0.5) * value
        out_arr[row - sign[0], col] += (0.5 - a[0]) * (a[1] + 0.5) * value
        out_arr[row, col - sign[1]] += (a[0] + 0.5) * (0.5 - a[1]) * value
        out_arr[row - sign[0], col - sign[1]] += (0.5 - a[0]) * (0.5 - a[1]) * value

    return out_arr


@pytest.mark.parametrize("assign_type", ["nearest", "CIC"])
@pytest.mark.parametrize("shape", [(4, 5, 6), (8, 8, 8)])
def test_projection_workers(assign_type, shape):
    """One-image serial and parallel projections retain the old pixel values."""
    rng = np.random.default_rng(7)
    arr = rng.uniform(1, 10, shape)
    points = np.indices(arr.shape).reshape(3, -1).T
    # Repeated source points also exercise multiple writes to the same pixel.
    points = np.concatenate((points, points[:7]))
    alpha_arr = rng.uniform(0, 1, arr.shape)

    views = [[a, b] for a in (0, np.pi / 4, np.pi / 2, np.pi, 2 * np.pi)
             for b in (0, np.pi / 4, np.pi / 2)]
    views += rng.uniform(-np.pi, np.pi, (10, 2)).tolist()
    for view in views:
        for alpha in (None, alpha_arr):
            ref_arr = old_project(arr, points, view, assign_type, alpha)
            for workers in (1, 2, 3):
                out_arr = pr.project_along_normal(
                    arr, points, view, assign_type, alpha, workers=workers)
                np.testing.assert_allclose(out_arr, ref_arr, rtol=1e-12, atol=1e-12)
                assert out_arr.sum() == pytest.approx(ref_arr.sum())


@pytest.mark.parametrize("workers", [0, -1, 1.5, True])
def test_bad_worker_count(workers):
    """Reject invalid worker budgets before creating a pool."""
    with pytest.raises(ValueError, match="positive integer"):
        pr.project_along_normal(np.ones((2, 2, 2)), [[0, 0, 0]], [0, 0], workers=workers)


def test_bad_projection_inputs():
    """Reject an unknown deposition mode or an empty point selection."""
    arr = np.ones((2, 2, 2))
    with pytest.raises(ValueError, match="assign_type"):
        pr.project_along_normal(arr, [[0, 0, 0]], [0, 0], assign_type="unknown")
    with pytest.raises(ValueError, match="nonempty"):
        pr.project_along_normal(arr, np.empty((0, 3), dtype=int), [0, 0])
