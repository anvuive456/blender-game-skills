import numpy as np
from PIL import Image


def save_image(folder, name, data):
    """Ghi mảng màu 0..1 thành `<name>.png`."""
    folder.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(data, 0, 1) * 255).astype("uint8")).save(folder / f"{name}.png", optimize=True)
