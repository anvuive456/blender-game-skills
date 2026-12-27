import numpy as np

from .grid import grid


def sweep(name, points, normals, width, height, material, tile, profile=None, closed=False):
    """Kéo một thanh dẹt dọc theo đường; `width`/`height` là số hoặc hàm t (0..1). U chạy dọc, V chạy ngang."""
    profile = profile or [(-0.5, -0.3), (-0.5, 0.6), (-0.42, 1), (0.42, 1), (0.5, 0.6), (0.5, -0.3)]
    points, normals = np.array(points, float), np.array(normals, float)
    count = len(points)
    if closed:
        tangent = np.roll(points, -1, 0) - np.roll(points, 1, 0)
    else:
        tangent = np.gradient(points, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True) + 1e-12
    side = np.cross(tangent, normals)
    side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-12
    up = np.cross(side, tangent)
    length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
    if closed:
        length = np.append(length, length[-1] + np.linalg.norm(points[0] - points[-1]))
    repeat = max(1, round(length[-1] * tile)) if closed else length[-1] * tile
    rows = []
    for i in range(count):
        t = i / max(1, count - 1)
        w = width(t) if callable(width) else width
        h = height(t) if callable(height) else height
        rows.append([points[i] + side[i] * a * w + up[i] * b * h for a, b in profile])
    spread = [a + 0.5 for a, _ in profile]

    def uv(i, j):
        return length[i] / length[-1] * repeat, spread[j]

    return grid(name, rows, uv, material, closed, 50)
