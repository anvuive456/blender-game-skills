import numpy as np

from .hand_frame import hand_frame


def weapon_frame(side, pose="down", aim=None):
    """Hàm at(x, y, z) đặt điểm theo vũ khí: x dọc cán về phía mũi, y ngang bản, z theo bề dày; gốc ở lòng bàn tay."""
    wrist, along, grip, palm = hand_frame(side, pose, True, aim)
    axis = grip + along * (0.42 if pose == "down" else 0)
    axis /= np.linalg.norm(axis)
    flat = along - axis * np.dot(along, axis)
    flat /= np.linalg.norm(flat)
    origin = wrist + along * 0.064 + palm * 0.024

    def at(x, y=0.0, z=0.0):
        return origin + axis * x + flat * y + palm * z

    return at
