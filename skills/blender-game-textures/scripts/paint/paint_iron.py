from .grunge import grunge
from .mix import mix
from .noise import noise
from .save_set import save_set
from .shade_relief import shade_relief
from .srgb import srgb
from .step import step


def paint_iron(folder):
    """Sắt rèn xám đen, có vết búa, xước và gỉ."""
    shape = (1024, 1024)
    dirt = grunge(shape, 81)
    scratch = noise(shape, (1, 26), 82)
    height = 0.5 * noise(shape, 16, 83) + 0.25 * scratch + 0.2 * noise(shape, 3, 84)
    color = mix(srgb("#2c2d2f"), srgb("#6a6b69"), dirt * 0.8)
    color = mix(color, srgb("#9a9a94"), step(0.75, 1, scratch) * 0.4)
    color = mix(color, srgb("#5b4028"), step(0.62, 0.9, noise(shape, 22, 85)) * 0.45)
    save_set(folder, "iron", shade_relief(color, height, 0.6, 0.35, 8), height, 0.36 + 0.3 * dirt, 0.6, 3)
