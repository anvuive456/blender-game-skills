import numpy as np

from .armor_colors import armor_colors
from .grunge import grunge
from .mix import mix
from .noise import noise
from .save_image import save_image
from .save_relief import save_relief
from .shade_relief import shade_relief
from .srgb import srgb
from .step import step


def paint_lamellar(folder):
    """Giáp vảy đủ màu: 8 x 6 lá dài đáy bo tròn, đè lên nhau, có dây buộc và đinh đồng."""
    size, columns, rows = 1024, 8, 6
    yy, xx = np.mgrid[:size, :size]
    height = np.zeros((size, size))
    ident = np.zeros((size, size))
    edge = np.zeros((size, size))
    bronze = np.zeros((size, size))
    rng = np.random.default_rng(4)
    tone = rng.random((rows, columns))
    for row in range(rows - 1, -2, -1):
        # Hàng trên đè hàng dưới, nên vẽ từ dưới lên.
        for column in range(columns):
            u = (xx / size * columns - column) % columns
            u = np.where(u > columns - 0.5, u - columns, u)
            v = yy / size * rows - row
            lift = 0.16 * np.clip(np.abs(u - 0.5) * 2, 0, 1) ** 3
            bottom = 1.24 - lift
            side = np.minimum(u, 1 - u)
            inside = np.minimum(side * 1.0, bottom - v)
            mask = (inside > 0.02) & (v > 0) & (u >= 0) & (u <= 1)
            body = 0.35 + 0.42 * v + 0.16 * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1))
            body = body * step(0.02, 0.1, inside)
            height = np.where(mask, body, height)
            ident = np.where(mask, tone[row % rows, column], ident)
            edge = np.where(mask, 1 - step(0.03, 0.1, inside), edge)
            rivet = np.minimum.reduce([np.hypot(u - cx, (v - cy) * 1.33) for cx, cy in ((0.5, 1.03), (0.34, 0.42), (0.66, 0.42))])
            dot = mask * (1 - step(0.045, 0.07, rivet))
            height = height + dot * 0.18
            bronze = np.where(mask, dot, bronze)
    dirt = grunge((size, size), 20)
    scratches = noise((size, size), (14, 0.8), 31)
    height = height + scratches * 0.03
    for name, (dark, light, worn) in armor_colors().items():
        color = mix(srgb(dark), srgb(light), 0.55 * ident + 0.45 * dirt)
        color = mix(color, srgb(worn), step(0.7, 1.0, scratches) * 0.35)
        color = mix(color, srgb("#7a6338"), edge * (0.35 + 0.5 * dirt))
        color = mix(color, srgb("#c29a56"), bronze)
        save_image(folder, f"lamellar_{name}_color", shade_relief(color, height, 0.9, 0.55, 12))
    save_relief(folder, "lamellar", height, 0.42 + 0.25 * dirt, 0.35 + 0.25 * bronze, 9)
