import numpy as np


def srgb(code):
    """Đổi mã màu "#rrggbb" thành mảng 0..1."""
    return np.array([int(code[i : i + 2], 16) / 255 for i in (1, 3, 5)])
