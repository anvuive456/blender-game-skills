import numpy as np

from .curve import curve
from .frames import frames


def tube_surface(points, radius, hint=(0, -1, 0)):
    """Mặt ống quanh một đường: surface(góc, t) với radius(góc, t); góc 0 hướng theo `hint`."""
    line = curve(points, 161)
    _, normals, sides = frames(line, hint)

    def surface(angle, t):
        s = min(max(t, 0), 1) * 160
        i = min(int(s), 159)
        f = s - i
        center = line[i] * (1 - f) + line[i + 1] * f
        n = normals[i] * (1 - f) + normals[i + 1] * f
        b = sides[i] * (1 - f) + sides[i + 1] * f
        r = radius(angle, t)
        extra = (t - min(max(t, 0), 1)) * (line[-1] - line[-2]) * 160
        return center + extra + (n * np.cos(angle) + b * np.sin(angle)) * r

    return surface
