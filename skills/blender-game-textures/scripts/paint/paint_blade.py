import numpy as np
from PIL import Image

from .grunge import grunge
from .mix import mix
from .noise import noise
from .save_set import save_set
from .shade_relief import shade_relief
from .srgb import srgb
from .step import step


def paint_blade(folder):
    """Hai loại lưỡi: "edge" thép thường và "blade" có ánh ngọc. Lưỡi kiếm thép có rãnh máu; ánh ngọc phát sáng dồn về nửa mũi kiếm (U chạy từ chuôi tới mũi)."""
    shape = (256, 1024)
    yy, xx = np.mgrid[: shape[0], : shape[1]]
    u, v = xx / shape[1], np.abs(yy / shape[0] - 0.5) * 2
    scratch = noise(shape, (1, 30), 131)
    dirt = grunge(shape, 132)
    height = 0.8 * step(0.12, 0.24, v) + 0.12 * scratch - 0.35 * step(0.7, 0.98, v)
    color = mix(srgb("#6b7072"), srgb("#c2c7c4"), 0.6 * dirt + 0.4 * scratch)
    color = mix(color, srgb("#33393a"), step(0.6, 0.9, noise(shape, 9, 133)) * 0.55)
    save_set(folder, "edge", shade_relief(color, height, 0.6, 0.4, 8), height, 0.25 + 0.25 * dirt, 0.55, 5)
    glow = np.exp(-(((u - 0.62) / 0.2) ** 2)) * (0.35 + 0.65 * noise(shape, (8, 26), 134))
    color = shade_relief(mix(color, srgb("#4fd6c0"), glow * 0.7), height, 0.6, 0.4, 8)
    save_set(folder, "blade", color, height, 0.25 + 0.25 * dirt, 0.55, 5)
    emit = np.array([0.1, 0.85, 0.72]) * (glow**1.6)[..., None]
    Image.fromarray((np.clip(emit, 0, 1) * 255).astype("uint8")).save(folder / "blade_emit.png")
