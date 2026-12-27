import numpy as np

from kit.smooth import smooth

from .arm_joints import arm_joints
from .arm_weights import arm_weights
from .head_weights import head_weights
from .leg_weights import leg_weights
from .torso_weights import torso_weights


def body_weights(points):
    """Trọng số cho lưới người liền khối ở tư thế buông tay: tách tay khỏi thân rồi hoà đầu, thân, chân."""
    side_way, height = np.abs(points[:, 0]), points[:, 2]
    edge = np.interp(height, [0.60, 0.872, 1.13, 1.375, 1.5], [0.300, 0.300, 0.222, 0.138, 0.150])
    soft = np.interp(height, [1.20, 1.32], [0.010, 0.050])
    arm = smooth(side_way - edge, -soft, soft) * (height < 1.46)
    top, low = smooth(height, 1.36, 1.40), 1 - smooth(height, 0.94, 0.98)
    zones = [
        (top * (1 - arm), head_weights(points, 0)),
        (low * (1 - arm), leg_weights(points)),
        ((1 - top - low) * (1 - arm), torso_weights(points)),
    ]
    for side, letter in ((1, "L"), (-1, "R")):
        zones.append((arm * (points[:, 0] * side > 0), arm_weights(points, arm_joints(side), letter)))
    total = {}
    for mask, weights in zones:
        for bone, value in weights.items():
            total[bone] = total.get(bone, 0) + mask * value
    return total
