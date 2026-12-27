import numpy as np


def smooth_table(rows, x):
    """Nội suy trơn (Hermite) một bảng [(x, a, b, ...)] tại x."""
    table = np.array(rows, float)
    xs, ys = table[:, 0], table[:, 1:]
    x = min(max(x, xs[0]), xs[-1])
    i = min(int(np.searchsorted(xs, x, "right")) - 1, len(xs) - 2)
    slope = np.gradient(ys, xs, axis=0)
    span = xs[i + 1] - xs[i]
    t = (x - xs[i]) / span
    return (
        (2 * t**3 - 3 * t**2 + 1) * ys[i]
        + (t**3 - 2 * t**2 + t) * span * slope[i]
        + (-2 * t**3 + 3 * t**2) * ys[i + 1]
        + (t**3 - t**2) * span * slope[i + 1]
    )
