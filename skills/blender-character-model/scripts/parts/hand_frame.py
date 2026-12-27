import numpy as np


def hand_frame(side, pose="down", armed=False, aim=None):
    """Hệ trục bàn tay nắm: gốc cổ tay, hướng cẳng tay, trục chuôi vũ khí, hướng lòng bàn tay."""
    if pose == "hold":
        wrist = np.array([0.318 * side, -0.225, 1.112])
        along = np.array([0.08 * side, -0.99, 0.04])
        aim = np.array(aim or (0.05, -0.04, 1.0)) * (side, 1, 1)
    else:
        wrist = np.array([0.366 * side, -0.066, 0.872])
        along = np.array([0.30 * side, -0.28, -0.90])
        aim = np.array(aim or (0.55, -0.72, -0.42)) * (side, 1, 1)
    along /= np.linalg.norm(along)
    aim = aim / np.linalg.norm(aim)
    if armed and pose == "down":
        along = along - aim * 0.38  # tay cầm vũ khí gập cổ tay
        along /= np.linalg.norm(along)
    grip = aim - along * np.dot(aim, along)
    grip /= np.linalg.norm(grip)
    palm = np.cross(along, grip)
    palm = palm if palm[0] * side < 0 else -palm
    return wrist, along, grip, palm
