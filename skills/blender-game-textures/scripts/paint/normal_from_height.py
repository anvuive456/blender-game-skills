import numpy as np


def normal_from_height(height, strength):
    """Đổi bản đồ chiều cao thành normal map kiểu OpenGL (trục Y hướng lên), lặp được."""
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    length = np.sqrt(dx * dx + dy * dy + 1)
    return np.stack([-dx / length, dy / length, 1 / length], -1) * 0.5 + 0.5
