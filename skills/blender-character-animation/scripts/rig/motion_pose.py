from kit.ease_table import ease_table

from .leg_angles import leg_angles


def motion_pose(phase, keys, armed=(), stride_size=1.0):
    """Tư thế tại `phase` 0..1 của động tác một lần, nội suy giữa các mốc `keys` = [(pha, {kênh: giá trị})].

    Kênh thiếu nghĩa là tư thế đứng. "Arm" là (cánh tay, cẳng tay, bàn tay) của tay buông, "Blade" thay cho "Arm" khi
    tay trái cũng cầm vũ khí, "Pole" là đích của tay giữ cán dài, "Wind" là độ tung của áo choàng và tóc,
    "Flare" là độ xoè của váy. Trục như `idle_pose`.
    """

    def channel(name, size=3, at=phase):
        def flat(value):
            if value is None:
                return (0,) * size
            if not isinstance(value, tuple):
                return (value,)
            return tuple(n for v in value for n in (v if isinstance(v, tuple) else (v,)))

        table = [(t, *flat(pose.get(name))) for t, pose in keys]
        return [float(v) for v in ease_table(table, min(max(at, 0), 1))]

    still = (0, 0, 0)
    hips = channel("Hips", 6)
    pose = {"Root": (*channel("Root"), *still), "Hips": hips}
    for name in ("Spine", "Chest", "Head"):
        pose[name] = (*channel(name), *still)

    def wind(delay):
        return channel("Wind", 1, phase - delay)[0] * (1 - max(0, phase - 0.85) / 0.15)

    flare = channel("Flare", 1)[0]
    pose["Hair"] = (0.6 * wind(0.05), 0, 0, *still)
    pose["Plume"] = (-0.3 * wind(0.05), 0, 0.5 * wind(0.08), *still)
    pose["Flag"] = (0, 0, 1.2 * wind(0.04), *still)
    for side, letter in ((1, "L"), (-1, "R")):
        toe, roll, turn, out, back, lift = channel(f"FootTarget.{letter}", 6)
        back, lift = back * stride_size, lift * stride_size
        pose[f"FootTarget.{letter}"] = (toe * stride_size, roll, turn, out, back, lift)
        # Gập sẵn đùi và cẳng để IK luôn bẻ gối về phía trước.
        pose[f"Thigh.{letter}"] = (-35, 0, 0, *still)
        pose[f"Shin.{letter}"] = (60, 0, 0, *still)

        # Vạt áo ôm theo đùi, phần dưới gối rủ theo cẳng chân; bù lại độ chúi của hông.
        thigh, shin = leg_angles(0.92 + hips[5], -0.045 - back + hips[4], 0.10 + lift)
        rest, _ = leg_angles(0.92, -0.045, 0.10)
        front = max(0, 1.12 * (thigh - rest)) + flare
        behind = max(0, rest - thigh, 0.35 * wind(0.08)) + flare
        pose[f"SkirtFront.{letter}"] = (-front - hips[0], 0, 0, *still)
        pose[f"HemFront.{letter}"] = (front - min(front, max(flare, shin + 10)), 0, 0, *still)
        pose[f"SkirtBack.{letter}"] = (behind - hips[0], 0, 0, *still)
        pose[f"HemBack.{letter}"] = (max(behind, min(48, -0.8 * shin)) - behind, 0, 0, *still)
        pose[f"Skirt.{letter}"] = (-hips[0], -flare * side, 0, *still)
        if side > 0:
            pose["Sash"] = (-0.65 * front - hips[0], 0, 0, *still)

        blade = side > 0 and letter in armed and any("Blade.L" in key for _, key in keys)
        arm = channel(f"{'Blade' if blade else 'Arm'}.{letter}", 9)
        for k, bone in enumerate(("UpperArm", "ForeArm", "Hand")):
            pose[f"{bone}.{letter}"] = (*arm[3 * k : 3 * k + 3], *still)
        pose[f"HandTarget.{letter}"] = channel(f"Pole.{letter}", 6)
        for k, weight in enumerate((0.55, 0.45, 0.35)):
            pose[f"Cape{k + 1}.{letter}"] = (weight * wind(0.05 * (k + 1)), 0, 0, *still)
    return pose
