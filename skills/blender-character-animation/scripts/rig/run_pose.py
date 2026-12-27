from math import cos, pi, sin

from .foot_path import foot_path
from .leg_angles import leg_angles

LEAN = 7.0  # độ chúi của hông


def run_pose(phase, holds=(), armed=(), stride_size=1.0):
    """Tư thế chạy tại `phase` 0..1; chân trái chạm đất ở pha 0, chân phải ở 0.5. `holds` là các tay đang giữ cán dài,
    `armed` là các tay cầm vũ khí buông (vung nhẹ hơn), `stride_size` dưới 1 là sải ngắn cho áo thụng.

    Trục như `idle_pose`: X sang trái tướng, -Y về trước, Z lên; xoay X dương là chúi về trước.
    """

    def wave(times, delay=0.0):
        return sin(2 * pi * (times * phase - delay))

    stride = cos(2 * pi * (phase + 0.06))  # +1 khi chân trái ở trước nhất
    bob = -cos(4 * pi * (phase - 0.11))  # thấp nhất giữa lúc chân trụ
    height = -0.085 * stride_size + 0.028 * bob * stride_size
    pose = {
        "Hips": (LEAN, 1.5 * wave(1, 0.1), -7.0 * stride, 0, 0, height),
        "Spine": (5.0 + 1.0 * bob, 0, 6.0 * stride, 0, 0, 0),
        "Chest": (3.0, 0, 9.0 * stride, 0, 0, 0),
        "Neck": (-5.0, 0, -4.0 * stride, 0, 0, 0),
        "Head": (-8.0 - 1.2 * bob, 0, -4.0 * stride, 0, 0, 0),
        "Hair": (16 + 5 * wave(2, 0.15), 0, 4 * wave(1, 0.2), 0, 0, 0),
        "Plume": (-4 + 6 * wave(2, 0.2), 0, 14 + 5 * wave(1, 0.3), 0, 0, 0),
        "Flag": (0, 5 * wave(2, 0.1), 34 + 11 * wave(2, 0.25), 0, 0, 0),
    }
    for side, letter, offset in ((1, "L", 0.0), (-1, "R", 0.5)):
        ahead, lift, toe = foot_path(phase + offset)
        ahead, lift, toe = ahead * stride_size, lift * stride_size, toe * stride_size
        pose[f"FootTarget.{letter}"] = (toe, 0, -6 * side, -0.075 * side, -ahead - 0.053, lift)
        # Gập sẵn đùi và cẳng để IK luôn bẻ gối về phía trước.
        pose[f"Thigh.{letter}"] = (-35, 0, 0, 0, 0, 0)
        pose[f"Shin.{letter}"] = (60, 0, 0, 0, 0, 0)

        # Vạt áo ôm theo đùi thật, phần dưới gối rủ xuống; cộng bù độ chúi của hông.
        thigh, shin = leg_angles(0.92 + height, ahead, 0.10 + lift)
        front = max(5, thigh + 4)
        back = max(9 + 4 * wave(2, 0.2), 4 - thigh)
        hang_front = min(front, max(3, shin + 6))
        hang_back = max(back, min(48, -0.8 * shin))
        pose[f"SkirtFront.{letter}"] = (-front - LEAN, 0, 0, 0, 0, 0)
        pose[f"HemFront.{letter}"] = (front - hang_front, 0, 0, 0, 0, 0)
        pose[f"SkirtBack.{letter}"] = (back - LEAN, 0, 0, 0, 0, 0)
        pose[f"HemBack.{letter}"] = (hang_back - back, 0, 0, 0, 0, 0)
        pose[f"Skirt.{letter}"] = (-LEAN - 0.4 * thigh, -5 * side, 0, 0, 0, 0)
        if side > 0:
            pose["Sash"] = (-0.65 * front - LEAN + 5 * wave(2, 0.2), 6 * wave(1, 0.25), 0, 0, 0, 0)

        swing = stride * side  # chân bên nào ở trước thì tay bên đó ở sau
        pose[f"Shoulder.{letter}"] = (0, 0, 5 * stride, 0, 0, 0)
        if letter in holds:
            # Nhấc cán khỏi mặt đất, chúi mũi về trước và nhún theo người.
            pose[f"HandTarget.{letter}"] = (24 + 3 * wave(2, 0.1), 0, 0, 0.03 * side, -0.05 + 0.05 * swing, 0.10 + height + 0.02 * wave(2, 0.12))
        else:
            power = 0.5 if letter in armed else 1.0
            pose[f"UpperArm.{letter}"] = (8 + 34 * power * swing, 5 * side, 0, 0, 0, 0)
            pose[f"ForeArm.{letter}"] = (-52 * (0.5 + 0.5 * power) + 14 * power * swing, 0, 0, 0, 0, 0)
            pose[f"Hand.{letter}"] = (6 * wave(1, 0.2), 0, 0, 0, 0, 0)
        for k, (rest, sway) in enumerate(((16, 3), (15, 6), (8, 10))):
            pose[f"Cape{k + 1}.{letter}"] = (rest + sway * wave(2, 0.14 * (k + 1) + 0.05 * side), 1.5 * sway * 0.4 * wave(1, 0.15 * k), 0, 0, 0, 0)
    return pose
