import numpy as np
from scipy.ndimage import gaussian_filter


def shade_relief(color, height, dark=0.75, light=0.5, radius=6):
    """Vẽ tối khe lõm và sáng gờ nổi vào màu, cho ra nét tranh vẽ tay."""
    relief = height - gaussian_filter(height, radius, mode="wrap")
    relief = np.clip(relief / (np.abs(relief).max() + 1e-6), -1, 1)[..., None]
    color = color * (1 + np.minimum(relief, 0) * dark)
    return np.clip(color + np.maximum(relief, 0) * light * (color * 0.8 + 0.12), 0, 1)
