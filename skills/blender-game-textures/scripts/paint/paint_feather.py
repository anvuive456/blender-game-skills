import numpy as np

from .mix import mix
from .noise import noise
from .save_image import save_image
from .save_relief import save_relief
from .srgb import srgb
from .step import step


def paint_feather(folder):
    """Một chiếc lông vũ phủ kín ảnh: sống giữa theo V, tơ xiên hai bên, chóp đổi màu."""
    size = 512
    yy, xx = np.mgrid[:size, :size] / size
    side = np.abs(xx - 0.5) * 2
    barb = 0.5 + 0.5 * np.sin((yy * 46 + side * 13) * 2 * np.pi / 1.0)
    split = step(0.75, 1.0, noise((size, size), (4, 30), 161)) * side
    quill = 1 - step(0.03, 0.08, side)
    height = 0.35 * barb + 0.5 * (1 - side) + 0.8 * quill - 0.6 * split
    colors = {
        "white": ("#cfc8b8", "#fbf7ec", "#c98a78"),
        "gold": ("#5f3512", "#d9a243", "#8f1f18"),
        "blue": ("#123a5e", "#4fb0c9", "#c9f0ea"),
    }
    for name, (dark, light, tip) in colors.items():
        color = mix(srgb(dark), srgb(light), np.clip(0.65 * height + 0.3, 0, 1))
        color = mix(color, srgb(tip), step(0.72, 0.95, yy - 0.04 + 0.08 * (side - 0.5)) * 0.8)
        save_image(folder, f"feather_{name}_color", color * (1 - 0.35 * split[..., None]))
    save_relief(folder, "feather", height, 0.65, 0.0, 3)
