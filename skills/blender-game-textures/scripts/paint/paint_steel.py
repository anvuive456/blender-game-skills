from .armor_colors import armor_colors
from .grunge import grunge
from .mix import mix
from .noise import noise
from .save_image import save_image
from .save_relief import save_relief
from .shade_relief import shade_relief
from .srgb import srgb
from .step import step


def paint_steel(folder):
    """Thép sơn trơn, xước mòn, đủ các màu giáp; dùng cho lòng dải mây và tấm giáp trơn."""
    shape = (512, 512)
    dirt, scratch = grunge(shape, 141), noise(shape, (1.2, 22), 142)
    height = 0.6 * noise(shape, 12, 143) + 0.2 * scratch
    for name, (dark, light, worn) in armor_colors().items():
        color = mix(srgb(dark), srgb(light), dirt)
        color = mix(color, srgb(worn), step(0.7, 1, scratch) * 0.35)
        save_image(folder, f"steel_{name}_color", shade_relief(color, height, 0.6, 0.4, 8))
    save_relief(folder, "steel", height, 0.42 + 0.25 * dirt, 0.35, 3)
