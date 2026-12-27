import numpy as np

from .grid import grid
from .smooth_table import smooth_table


def blade_plate(name, at, outline, thickness, material="blade", count=22):
    """Lưỡi thép từ biên dạng [(x, mép dưới, mép trên)], dày ở sống, mỏng dần ra hai mép."""
    start, end = outline[0][0], outline[-1][0]
    rows = [[], [], [], []]
    for i in range(count):
        t = i / (count - 1)
        x = start + (end - start) * t
        low, high = smooth_table(outline, x)
        mid = low + (high - low) * 0.42
        body = thickness * min(1, (1 - t) * 6 + 0.05)
        for row, (y, z) in zip(rows, ((low, 0), (mid, body), (high, 0), (mid, -body))):
            row.append(at(x, y, z))
    v = (0, 0.45, 1, 0.45, 0)
    return grid(name, rows, lambda i, j: (j / (count - 1), v[i]), material, True, 25)
