import numpy as np


def surface_normal(surface, u, v, step=2e-3):
    """Pháp tuyến đơn vị của mặt tham số surface(u, v)."""
    du = surface(u + step, v) - surface(u - step, v)
    dv = surface(u, v + step) - surface(u, v - step)
    normal = np.cross(du, dv)
    return normal / (np.linalg.norm(normal) + 1e-12)
