import numpy as np

from .curve import curve
from .frames import frames
from .grid import grid


def tube(name, points, radius, material, tile=(1, 4), count=24, sides=8, flat=1.0, hint=(0, -1, 0)):
    """Ống tròn (hoặc dẹt) dọc đường cong; `radius` là số hoặc hàm t. V chạy dọc ống."""
    line = curve(points, count)
    _, normals, others = frames(line, hint)
    rows = []
    for k in range(sides):
        a = 2 * np.pi * k / sides
        row = []
        for i in range(count):
            r = radius(i / (count - 1)) if callable(radius) else radius
            row.append(line[i] + (normals[i] * np.cos(a) * flat + others[i] * np.sin(a)) * r)
        rows.append(row)
    length = np.linalg.norm(np.diff(line, axis=0), axis=1).sum()
    return grid(name, rows, lambda i, j: (i / sides * tile[0], j / (count - 1) * length * tile[1]), material, True, 70)
