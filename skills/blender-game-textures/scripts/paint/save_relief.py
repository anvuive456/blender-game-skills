import numpy as np

from .normal_from_height import normal_from_height
from .save_image import save_image


def save_relief(folder, base, height, rough, metal, strength):
    """Ghi normal và ORM dùng chung cho mọi biến thể màu của `base`."""
    orm = np.stack([np.ones_like(height), np.broadcast_to(rough, height.shape), np.broadcast_to(metal, height.shape)], -1)
    save_image(folder, f"{base}_normal", normal_from_height(height, strength))
    save_image(folder, f"{base}_orm", orm)
