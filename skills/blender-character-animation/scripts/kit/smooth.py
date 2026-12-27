import numpy as np


def smooth(value, low, high):
    """Chuyển mượt từ 0 (tại `low`) sang 1 (tại `high`)."""
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)
