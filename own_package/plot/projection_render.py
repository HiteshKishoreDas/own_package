import numpy as np
from concurrent.futures import ThreadPoolExecutor


# TODO: Add ray-casting (pin-hole camera) to this
def project_on_plane(points, camera_view):
    """
    Project (N, 3) points to (N, 2) plane coordinates.
    camera_view contains theta and phi in radians, using the existing camera convention.
    """
    # * Ensure points and plane_normal are numpy arrays
    camera_view = np.asarray(camera_view).astype(float)

    points = np.asarray(points).astype(float)

    theta, phi = camera_view

    plane_normal = np.array(
        [
            np.sin(phi),
            np.cos(phi) * np.sin(theta),
            np.cos(phi) * np.cos(theta),
        ]
    )

    # * Ensure plane_normal is a unit vector
    plane_normal /= np.linalg.norm(plane_normal)

    # * Calculate the projection matrix
    projection_matrix = np.eye(3) - np.outer(plane_normal, plane_normal)

    # * Project each point onto the plane
    projected_points = np.matmul(projection_matrix, points.T).T

    # * Create an orthonormal basis for the plane
    # * Choose an arbitrary vector perpendicular to the plane normal
    # * Let plane normal be [a,b,c], and the perp. one be [x, y, z]
    # * Then perpendicular vector follows: a*x + b*y + c*z = 0
    # *  Take x=1, y=1, => a + b + cz = 0 => z = -a/c
    v1 = np.array(
        [
            -np.cos(phi),
            np.sin(phi) * np.sin(theta),
            np.sin(phi) * np.cos(theta),
        ]
    )
    v1 /= np.linalg.norm(v1)

    # * Calculate the second basis vector by taking the cross product
    v2 = np.cross(plane_normal, v1)
    v2 /= np.linalg.norm(v2)

    # * Convert the projected points to the plane coordinate system
    # Batched vector dots retain the old rounding at integer pixel boundaries.
    point_cols = projected_points[:, :, None]
    coord_1 = np.matmul(v1[None, :], point_cols).ravel()
    coord_2 = np.matmul(v2[None, :], point_cols).ravel()
    plane_coordinates = np.column_stack((coord_1, coord_2))

    return plane_coordinates


def project_along_normal(arr, points, camera_view, assign_type="nearest", alpha=None, workers=1):
    """
    Project selected integer cell indices with optional alpha weights, using nearest or CIC.
    workers splits one image's accumulation across threads; sums can differ by roundoff.
    """
    if not isinstance(workers, (int, np.integer)) or isinstance(workers, bool) or workers < 1:
        raise ValueError("workers must be a positive integer")
    if assign_type not in ("nearest", "CIC"):
        raise ValueError("assign_type must be 'nearest' or 'CIC'")

    points = np.asarray(points)
    if points.ndim != 2 or points.shape[1] != 3 or len(points) == 0:
        raise ValueError("points must be a nonempty (N, 3) array of cell indices")

    # * Project the points onto the plane
    projected_points = project_on_plane(points, camera_view)

    # * Calculate the origin of the projected points
    origin = np.min(projected_points, axis=0)

    # * Shift the projected points to start from the origin
    projected_points -= origin
    projected_index = projected_points.astype(int)

    # * Calculate the actual size of the projected array
    proj_size_actual = np.max(projected_index, axis=0) + 1
    proj_size = int(np.sqrt(3) * np.max(np.shape(arr)))

    # * Center the projected points in the array
    projected_index += ((proj_size - proj_size_actual) / 2).astype(int)
    projected_points += ((proj_size - proj_size_actual) / 2).astype(int).astype(float)

    # * Initialize the projected array
    arr_proj = np.zeros((proj_size, proj_size), dtype=float)

    # * Determine the array to plot
    if alpha is None:
        plot_arr = arr
    else:
        plot_arr = arr * alpha

    values = plot_arr[tuple(points.T)]

    def deposit(chunk):
        """Accumulate one point chunk into its own image, avoiding write races."""
        image = np.zeros_like(arr_proj)
        index = projected_index[chunk]
        value = values[chunk]
        row, col = index.T

        if assign_type == "nearest":
            np.add.at(image, (row, col), value)
            return image

        proj = projected_points[chunk]
        delta = np.round(proj) - proj
        a = np.abs(delta)
        sign = np.sign(delta).astype(int)
        np.add.at(image, (row, col), (a[:, 0] + 0.5) * (a[:, 1] + 0.5) * value)
        np.add.at(image, (row - sign[:, 0], col), (0.5 - a[:, 0]) * (a[:, 1] + 0.5) * value)
        np.add.at(image, (row, col - sign[:, 1]), (a[:, 0] + 0.5) * (0.5 - a[:, 1]) * value)
        np.add.at(image, (row - sign[:, 0], col - sign[:, 1]), (0.5 - a[:, 0]) * (0.5 - a[:, 1]) * value)
        return image

    if workers == 1:
        return deposit(slice(None))

    workers = min(workers, len(points))
    chunk_size = (len(points) + workers - 1) // workers
    chunks = [slice(i, i + chunk_size) for i in range(0, len(points), chunk_size)]
    # Shared read-only point arrays avoid copying the volume between processes.
    # ponytail: one image per worker; tile images if output size becomes memory-bound.
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for image in pool.map(deposit, chunks):
            arr_proj += image

    return arr_proj


# Regression checks: tests/plot/test_projection.py
if __name__ == "__main__":
    print("Check out render_example.py for an example script!")
