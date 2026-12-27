import numpy as np
from mathutils import Vector

from .arm_joints import arm_joints


def bend_arm(points, weights, side, pose="hold"):
    """Nắn đỉnh của tay (hoặc tay áo) từ thế buông sang `pose`, theo trọng số đã tính ở thế buông.

    Cần khi lưới có sẵn cánh tay: `build_rig` đặt xương ở thế giữ cán, nên lưới phải ở đúng thế đó.
    """
    letter = "L" if side > 0 else "R"
    before, after = arm_joints(side), arm_joints(side, pose)

    def turned(k):
        old, new = Vector(before[k + 1] - before[k]), Vector(after[k + 1] - after[k])
        return (points - before[k]) @ np.array(old.rotation_difference(new).to_matrix()).T + after[k]

    upper = np.asarray(weights[f"UpperArm.{letter}"])[:, None]
    lower = np.asarray(weights[f"ForeArm.{letter}"] + weights[f"Hand.{letter}"])[:, None]
    return points * (1 - upper - lower) + turned(0) * upper + turned(1) * lower
