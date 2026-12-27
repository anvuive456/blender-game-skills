from .save_image import save_image
from .save_relief import save_relief


def save_set(folder, name, color, height, rough, metal, strength):
    """Ghi ba ảnh `<name>_color/_normal/_orm.png` cho một vật liệu."""
    save_image(folder, f"{name}_color", color)
    save_relief(folder, name, height, rough, metal, strength)
