import numpy as np

from .curve import curve
from .grid import grid


def leaf(name, points, across, width, material, curl=0.15, count=9):
    """Phiến lá/lông vũ dẹt dọc đường cong; `across` là hướng bề ngang, `width` là số hoặc hàm t. Gốc ở mép trên ảnh, ngọn ở đáy ảnh."""
    line = curve(points, count)
    tangent = np.gradient(line, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True) + 1e-12
    rows = []
    for u in (-1, -0.5, 0, 0.5, 1):
        row = []
        for i in range(count):
            side = np.array(across, float) - tangent[i] * np.dot(across, tangent[i])
            side /= np.linalg.norm(side) + 1e-12
            w = width(i / (count - 1)) if callable(width) else width
            row.append(line[i] + side * u * w + np.cross(tangent[i], side) * curl * w * u * u)
        rows.append(row)
    return grid(name, rows, lambda i, j: (i / 4, 1 - j / (count - 1)), material, sharp=180)
