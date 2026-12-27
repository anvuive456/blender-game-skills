import numpy as np


def step(low, high, value):
    """Chuyển mượt từ 0 sang 1 khi `value` đi từ `low` tới `high`."""
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)
