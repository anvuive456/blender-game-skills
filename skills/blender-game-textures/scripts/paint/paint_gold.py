import numpy as np

from .gold_color import gold_color
from .noise import noise
from .save_set import save_set


def paint_gold(folder):
    """Đồng trơn có vết búa và xước, dùng cho cuộn mây, khuyên và cánh chim."""
    shape = (512, 512)
    height = 0.8 * noise(shape, 16, 51) + 0.12 * noise(shape, 3, 52) + 0.06 * noise(shape, (1, 18), 53)
    save_set(folder, "gold", gold_color(height * 0.6, 55), height, 0.36 + 0.22 * noise(shape, 25, 54), 0.6, 2.2)
