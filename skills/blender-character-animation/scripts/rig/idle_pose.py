from math import pi, sin


def idle_pose(phase, energy=1.0):
    """Tư thế idle tại `phase` 0..1 của vòng lặp: {xương: (xoay x, y, z theo độ, dời x, y, z theo mét)}.

    Trục theo tướng: X sang trái tướng, Y ra sau, Z lên. Mỗi vòng thở hai nhịp, ngó đầu và đổi trọng tâm một nhịp.
    """

    def wave(times, delay=0.0):
        return sin(2 * pi * (times * phase - delay))

    breath, late, shift = wave(2), wave(2, 0.10), wave(1, 0.05)
    e = energy
    pose = {
        "Hips": (0.4 * breath, 0.7 * shift * e, 1.2 * shift * e, 0.012 * shift * e, 0, -0.014 + 0.005 * breath),
        "Spine": (-0.9 * breath, -0.6 * shift * e, 0.6 * shift * e, 0, 0, 0),
        "Chest": (-1.7 * late, -0.7 * shift * e, -0.9 * shift * e, 0, 0, 0.003 * late),
        "Neck": (1.0 * late, 0.3 * shift, 1.4 * wave(1, 0.18) * e, 0, 0, 0),
        "Head": (1.3 * wave(2, 0.16), 0.6 * wave(1, 0.12) * e, 3.6 * wave(1, 0.22) * e, 0, 0, 0),
        "Hair": (1.6 * wave(2, 0.30), 0, 1.8 * wave(1, 0.35), 0, 0, 0),
        "Plume": (3.0 * wave(2, 0.25), 2.0 * wave(3, 0.1), 5.0 * wave(1, 0.35), 0, 0, 0),
        "Sash": (-1.6 + 1.6 * wave(2, 0.22), 2.0 * wave(1, 0.30), 0, 0, 0, 0),
        "Flag": (2.0 * wave(3, 0.1), 3.0 * wave(2, 0.2), 9.0 * wave(2), 0, 0, 0),
    }
    for side, letter in ((1, "L"), (-1, "R")):
        lag = 0.04 if side > 0 else 0.0
        pose[f"Shoulder.{letter}"] = (0, -1.8 * side * wave(2, 0.08 + lag), 0, 0, 0, 0)
        pose[f"UpperArm.{letter}"] = (1.6 * wave(2, 0.20 + lag) * e, -1.6 * side * (0.6 + wave(2, 0.12 + lag)), 0, 0, 0, 0)
        pose[f"ForeArm.{letter}"] = (-2.2 - 2.2 * wave(2, 0.26 + lag) * e, 0, 0, 0, 0, 0)
        pose[f"Hand.{letter}"] = (-1.5 * wave(2, 0.34 + lag) * e, 0, 1.2 * wave(1, 0.3 + lag), 0, 0, 0)
        pose[f"SkirtFront.{letter}"] = (0.9 * wave(2, 0.25), 0, 0, 0, 0, 0)
        pose[f"SkirtBack.{letter}"] = (1.1 * wave(2, 0.35), 0, 0, 0, 0, 0)
        # Đích IK đứng yên: chân và cán vũ khí không trượt trên đất.
        for still in ("FootTarget", "HandTarget", "Thigh", "Shin", "HemFront", "HemBack"):
            pose[f"{still}.{letter}"] = (0, 0, 0, 0, 0, 0)
        pose[f"Skirt.{letter}"] = (0, 0.9 * wave(1, 0.15 + lag), 0, 0, 0, 0)
        for k, (swing, twist) in enumerate(((1.0, 0.6), (2.4, 1.2), (4.2, 2.0))):
            delay = 0.16 * (k + 1) + lag * 2
            pose[f"Cape{k + 1}.{letter}"] = (swing * wave(2, delay) + 0.5 * swing * wave(3, delay + 0.1), twist * wave(1, delay), 0, 0, 0, 0)
    return pose
