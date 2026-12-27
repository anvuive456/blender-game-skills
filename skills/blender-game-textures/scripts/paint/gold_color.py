from .grunge import grunge
from .mix import mix
from .shade_relief import shade_relief
from .srgb import srgb
from .step import step


def gold_color(height, seed):
    """Màu đồng thau cũ: nền nâu vàng, khe xỉn đen xanh, gờ sáng."""
    dirt = grunge(height.shape, seed)
    color = mix(srgb("#5c4427"), srgb("#a5804a"), dirt)
    color = mix(color, srgb("#38392d"), step(0.6, 0.9, grunge(height.shape, seed + 9)) * 0.7)
    return shade_relief(color, height, 0.9, 0.95, 7)
