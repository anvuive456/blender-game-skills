import numpy as np


def ease_table(rows, x):
    """Nội suy bảng [(x, a, b, ...)] tại x: đứng yên ở hai đầu, không vọt quá các mốc, trôi liền qua mốc giữa."""
    table = np.array(rows, float)
    xs, ys = table[:, 0], table[:, 1:]
    x = min(max(x, xs[0]), xs[-1])
    i = min(int(np.searchsorted(xs, x, "right")) - 1, len(xs) - 2)
    rise = np.diff(ys, axis=0) / np.diff(xs)[:, None]
    slope = np.zeros_like(ys)
    same_way = rise[:-1] * rise[1:] > 0
    slope[1:-1][same_way] = (2 * rise[:-1] * rise[1:])[same_way] / (rise[:-1] + rise[1:])[same_way]
    span = xs[i + 1] - xs[i]
    t = (x - xs[i]) / span
    return (
        (2 * t**3 - 3 * t**2 + 1) * ys[i]
        + (t**3 - 2 * t**2 + t) * span * slope[i]
        + (-2 * t**3 + 3 * t**2) * ys[i + 1]
        + (t**3 - t**2) * span * slope[i + 1]
    )
