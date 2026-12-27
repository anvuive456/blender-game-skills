import numpy as np


def curve(points, count):
    """Đường Catmull-Rom trơn đi qua các điểm, lấy `count` mẫu."""
    p = np.array(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    result = []
    for s in np.linspace(0, len(p) - 3, count):
        i = min(int(s), len(p) - 4)
        t = s - i
        a, b, c, d = p[i : i + 4]
        result.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return np.array(result)
