import numpy as np

from kit.smooth import smooth


def arm_weights(points, joints, letter):
    """Trọng số theo vị trí dọc cánh tay: vai, bắp tay, cẳng tay, bàn tay."""
    shoulder, elbow, wrist = joints
    upper, lower = elbow - shoulder, wrist - elbow
    along_upper = (points - shoulder) @ upper / (upper @ upper)
    along_lower = (points - elbow) @ lower / (lower @ lower)
    # Mặt phân giác ở khuỷu tách bắp tay với cẳng tay.
    bend = upper / np.linalg.norm(upper) + lower / np.linalg.norm(lower)
    past_elbow = smooth((points - elbow) @ (bend / np.linalg.norm(bend)), -0.035, 0.035)
    hand = smooth(along_lower, 0.93, 1.06) * past_elbow
    root = 1 - smooth(along_upper, -0.10, 0.30)
    return {
        f"Shoulder.{letter}": root * (1 - past_elbow),
        f"UpperArm.{letter}": (1 - root) * (1 - past_elbow),
        f"ForeArm.{letter}": past_elbow - hand,
        f"Hand.{letter}": hand,
    }
