import numpy as np

from kit.smooth import smooth


def skirt_weights(points):
    """Trọng số váy, tà áo: cạp theo hông, vạt trước và sau ôm theo từng đùi, dưới gối chuyển sang xương gấu áo."""
    x, y, z = points.T
    left = smooth(x, -0.07, 0.07)
    front, back = smooth(-y, 0.01, 0.10), smooth(y, 0.01, 0.10)
    flap, side = 1 - smooth(z, 0.80, 0.97), 1 - smooth(z, 0.50, 0.97)
    hem = 1 - smooth(z, 0.40, 0.58)
    weights = {"Hips": (front + back) * (1 - flap) + (1 - front - back) * (1 - side)}
    for letter, own in (("L", left), ("R", 1 - left)):
        weights[f"SkirtFront.{letter}"] = own * front * flap * (1 - hem)
        weights[f"HemFront.{letter}"] = own * front * flap * hem
        weights[f"SkirtBack.{letter}"] = own * back * flap * (1 - hem)
        weights[f"HemBack.{letter}"] = own * back * flap * hem
        weights[f"Skirt.{letter}"] = own * (1 - front - back) * side
    return weights
