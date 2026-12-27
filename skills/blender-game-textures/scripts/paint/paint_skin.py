from .grunge import grunge
from .mix import mix
from .noise import noise
from .save_set import save_set
from .srgb import srgb


def paint_skin(folder):
    """Da rám nắng, có lỗ chân lông; màu vùng mặt do màu đỉnh lo."""
    shape = (512, 512)
    dirt = grunge(shape, 91)
    height = 0.6 * noise(shape, 1.6, 92) + 0.4 * noise(shape, 6, 93)
    save_set(folder, "skin", mix(srgb("#b57f5a"), srgb("#d09c74"), dirt), height, 0.55 + 0.15 * dirt, 0.0, 0.6)
