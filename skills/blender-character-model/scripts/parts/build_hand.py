import numpy as np

from kit.blob import blob
from .hand_frame import hand_frame


def build_hand(side, pose="down", armed=False, aim=None):
    """Bàn tay nắm lại: lòng tay, bốn ngón gập, ngón cái chặn ngoài."""
    wrist, along, grip, palm = hand_frame(side, pose, armed, aim)

    def at(d, g, n):
        return wrist + along * d + grip * g + palm * n

    capsules = [
        (at(-0.03, 0, 0), at(0.03, 0, 0), 0.027, 0.027),
        (at(-0.01, 0.010, 0), at(0.03, 0.014, 0), 0.024, 0.022),
        (at(-0.01, -0.010, 0), at(0.03, -0.014, 0), 0.023, 0.021),
        (at(0.032, 0.026, 0.012), at(0.046, 0.022, 0.018), 0.019, 0.014),
    ]
    for i, g in enumerate((0.031, 0.0105, -0.0105, -0.030)):
        size = (0.0125, 0.013, 0.0125, 0.0112)[i]
        reach = (0.084, 0.088, 0.085, 0.078)[i]
        capsules += [
            (at(0.025, g * 0.72, -0.002), at(reach, g, 0.0), size * 1.15, size),
            (at(reach, g, 0.0), at(reach + 0.012, g, 0.034), size, size * 0.94),
            (at(reach + 0.012, g, 0.034), at(reach - 0.022, g, 0.050), size * 0.94, size * 0.88),
            (at(reach - 0.022, g, 0.050), at(reach - 0.038, g * 0.96, 0.034), size * 0.88, size * 0.8),
        ]
    capsules += [
        (at(0.012, 0.024, 0.010), at(0.044, 0.044, 0.026), 0.017, 0.014),
        (at(0.044, 0.044, 0.026), at(0.066, 0.036, 0.052), 0.013, 0.012),
        (at(0.066, 0.036, 0.052), at(0.072, 0.010, 0.060), 0.012, 0.010),
    ]
    blob(f"Hand{'L' if side > 0 else 'R'}", capsules, 0.005, 2, "skin")
