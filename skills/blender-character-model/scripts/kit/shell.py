import numpy as np

from .grid import grid


def shell(name, surface, us, vs, material, tile, closed=False, sharp=50, inside=False):
    """Lát mặt surface(u, v) trên khoảng us x vs; tile = số lần lặp texture theo (u, v).

    v = đầu khoảng nằm ở đỉnh ảnh. Mặt có v tăng lên trên thì cho tile v âm để hoa văn không lộn ngược.
    """
    u_list, v_list = np.linspace(*us), np.linspace(*vs)
    if closed:
        u_list = u_list[:-1]
    points = [[surface(u, v) for v in v_list] for u in u_list]
    rows = us[2] - 1
    columns = vs[2] - 1

    def uv(i, j):
        return i / rows * tile[0], 1 - j / columns * tile[1]

    return grid(name, points, uv, material, closed, sharp, inside)
