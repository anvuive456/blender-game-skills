import numpy as np

from kit.smooth import smooth


def leg_weights(points):
    """Trọng số chân theo độ cao, bên trái là +X."""
    z = points[:, 2]
    hips, shin, foot = smooth(z, 0.80, 0.95), 1 - smooth(z, 0.44, 0.54), 1 - smooth(z, 0.07, 0.13)
    left = smooth(points[:, 0], -0.015, 0.015)
    weights = {"Hips": hips}
    for letter, own in (("L", left), ("R", 1 - left)):
        weights[f"Thigh.{letter}"] = own * (1 - hips - shin)
        weights[f"Shin.{letter}"] = own * (shin - foot)
        weights[f"Foot.{letter}"] = own * foot
    return {bone: np.clip(value, 0, 1) for bone, value in weights.items()}
