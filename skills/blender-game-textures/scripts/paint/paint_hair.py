from .mix import mix
from .noise import noise
from .save_image import save_image
from .save_relief import save_relief
from .shade_relief import shade_relief
from .srgb import srgb


def paint_hair(folder):
    """Sợi lông, tóc chạy dọc theo V, đủ màu."""
    shape, seed = (512, 512), 241
    strand = 0.6 * noise(shape, (70, 2.5), seed) + 0.4 * noise(shape, (40, 0.9), seed + 1)
    colors = {
        "red": ("#5a0d0c", "#c5291f"),
        "black": ("#131112", "#4b4744"),
        "gray": ("#1b1919", "#6b665f"),
        "white": ("#8f8a80", "#ece7da"),
        "blue": ("#0e2a4a", "#4f9cc4"),
        "brown": ("#2c1c10", "#8a6340"),
        "straw": ("#7d6738", "#dcc890"),
    }
    for name, (dark, light) in colors.items():
        save_image(folder, f"hair_{name}_color", shade_relief(mix(srgb(dark), srgb(light), strand), strand, 0.6, 0.4, 6))
    save_relief(folder, "hair", strand, 0.85, 0.0, 3)
