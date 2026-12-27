import numpy as np


def arm_joints(side, pose="down"):
    """Vai, khuỷu, cổ tay của một tay, khớp với `arm_surface`."""
    points = {
        "down": [(0.185, 0.008, 1.375), (0.272, -0.006, 1.13), (0.366, -0.066, 0.872)],
        "hold": [(0.185, 0.008, 1.375), (0.276, 0.016, 1.135), (0.318, -0.225, 1.112)],
    }[pose]
    return [np.array([x * side, y, z]) for x, y, z in points]
