import numpy as np
from scipy.ndimage import gaussian_filter


def noise(shape, sigma, seed):
    """Nhiễu mờ lặp được theo hai chiều, giá trị 0..1. `sigma` là số hoặc cặp (dọc, ngang)."""
    field = gaussian_filter(np.random.default_rng(seed).random(shape), sigma, mode="wrap")
    low, high = np.percentile(field, (1, 99))
    return np.clip((field - low) / (high - low), 0, 1)
