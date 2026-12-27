import numpy as np

from .add_mesh import add_mesh
from .curve import curve
from .frames import frames


def strands(name, lines, radius, material, count=8, flat=0.45, hint=(1, 0, 0)):
    """Nhiều lọn lông thuôn nhọn (tiết diện tam giác) gộp vào một object."""
    points, faces, uvs = [], [], []
    for index, line in enumerate(lines):
        path = curve(line, count)
        _, normals, sides = frames(path, hint)
        base = len(points)
        shift = (index * 0.377) % 1
        size = radius[index] if hasattr(radius, "__len__") else radius
        for i in range(count):
            t = i / (count - 1)
            r = size * (0.55 + 0.9 * t) * (1 - t**2.2) + 1e-4 if t < 1 else 1e-4
            for k in range(3):
                a = 2 * np.pi * k / 3
                points.append(path[i] + normals[i] * np.cos(a) * r * flat + sides[i] * np.sin(a) * r)
        for i in range(count - 1):
            for k in range(3):
                n = (k + 1) % 3
                faces.append([base + i * 3 + k, base + i * 3 + n, base + i * 3 + 3 + n, base + i * 3 + 3 + k])
                for a, b in ((k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1)):
                    uvs.append((shift + a * 0.05, b / (count - 1)))
    return add_mesh(name, points, faces, uvs, material, 180)
