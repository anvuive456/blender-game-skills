from .surface_normal import surface_normal
from .sweep import sweep


def strip(name, surface, path, width, height, material="trim", tile=2.6, closed=False, profile=None):
    """Dán một dải viền lên mặt tham số, đi theo các điểm (u, v) của `path`; mặt phải có pháp tuyến ra ngoài (xem `lifted`)."""
    points = [surface(u, v) for u, v in path]
    normals = [surface_normal(surface, u, v) for u, v in path]
    return sweep(name, points, normals, width, height, material, tile, profile, closed)
