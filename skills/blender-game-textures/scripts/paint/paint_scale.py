import numpy as np

from .armor_colors import armor_colors
from .grunge import grunge
from .mix import mix
from .save_image import save_image
from .save_relief import save_relief
from .shade_relief import shade_relief
from .srgb import srgb
from .step import step


def paint_scale(folder):
    """Vảy rồng/vảy cá: hàng so le, mỗi vảy vồng và có mép ánh kim."""
    size, count = 1024, 10
    yy, xx = np.mgrid[:size, :size]
    height, edge, ident = np.zeros((size, size)), np.zeros((size, size)), np.zeros((size, size))
    tone = np.random.default_rng(8).random((count, count))
    for row in range(count, -3, -1):
        for column in range(count):
            u = (xx / size * count - column - 0.5 * (row % 2)) % count
            u = np.where(u > count - 0.5, u - count, u) - 0.5
            v = yy / size * count - row
            inside = 1.0 - np.sqrt((u / 0.56) ** 2 + ((v - 0.55) / 1.0) ** 2)
            mask = (inside > 0) & (v > 0)
            body = 0.3 + 0.35 * v + 0.35 * np.sqrt(np.clip(inside, 0, 1)) - 0.12 * np.clip(1 - np.abs(u) / 0.06, 0, 1)
            height = np.where(mask, body, height)
            edge = np.where(mask, 1 - step(0.04, 0.17, inside), edge)
            ident = np.where(mask, tone[row % count, column], ident)
    dirt = grunge((size, size), 151)
    for name, (dark, light, worn) in armor_colors().items():
        if name not in ("blue", "jade", "teal"):
            continue
        color = mix(srgb(dark), srgb(light) * 1.15, 0.5 * ident + 0.5 * dirt)
        color = mix(color, mix(srgb(worn), srgb("#c9a45c"), dirt), edge * 0.7)
        save_image(folder, f"scale_{name}_color", shade_relief(color, height, 0.9, 0.6, 12))
    save_relief(folder, "scale", height, 0.3 + 0.25 * dirt, 0.4, 9)
