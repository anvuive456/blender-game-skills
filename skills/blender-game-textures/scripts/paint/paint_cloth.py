import numpy as np

from .cloth_colors import cloth_colors
from .grunge import grunge
from .mix import mix
from .noise import noise
from .save_image import save_image
from .save_relief import save_relief
from .shade_relief import shade_relief
from .srgb import srgb
from .step import step


def paint_cloth(folder):
    """Vải dệt thô đủ màu: sợi ngang dọc, thớ nhăn dọc, chỗ sờn sáng."""
    size, seed = 1024, 201
    yy, xx = np.mgrid[:size, :size]
    thread = 0.5 + 0.25 * np.sin(xx * 2 * np.pi / 8) + 0.25 * np.sin(yy * 2 * np.pi / 8)
    fold = noise((size, size), (90, 14), seed)
    dirt = grunge((size, size), seed + 3)
    worn_mask = step(0.66, 0.95, noise((size, size), (9, 5), seed + 5)) * 0.35
    height = 0.175 * thread * (0.6 + 0.4 * dirt) + 0.9 * fold + 0.35 * noise((size, size), 5, seed + 8)
    for name, (dark, light, worn) in cloth_colors().items():
        color = mix(mix(srgb(dark), srgb(light), 0.6 * dirt + 0.4 * fold), srgb(worn), worn_mask)
        save_image(folder, f"cloth_{name}_color", shade_relief(color, height, 0.45, 0.25, 14)[::2, ::2])
    save_relief(folder, "cloth", height[::2, ::2], (0.85 + 0.1 * dirt)[::2, ::2], 0.0, 4)
