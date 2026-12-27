from .grunge import grunge
from .mix import mix
from .noise import noise
from .save_set import save_set
from .shade_relief import shade_relief
from .srgb import srgb


def paint_leather(folder):
    """Da thuộc nâu sẫm, nhăn và nứt."""
    shape = (512, 512)
    dirt = grunge(shape, 71)
    crack = abs(noise(shape, 5, 72) - 0.5) * 2
    height = 0.5 * crack**0.5 + 0.5 * noise(shape, (6, 30), 73)
    color = shade_relief(mix(srgb("#2b211c"), srgb("#5e4735"), dirt), height, 0.6, 0.35, 8)
    save_set(folder, "leather", color, height, 0.62 + 0.2 * dirt, 0.0, 3)
