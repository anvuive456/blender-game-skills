import numpy as np


def mix(a, b, factor):
    """Trộn hai màu (hoặc hai ảnh màu) theo mặt nạ `factor` 0..1."""
    return np.asarray(a) * (1 - factor[..., None]) + np.asarray(b) * factor[..., None]
