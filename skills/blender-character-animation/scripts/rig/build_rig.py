import bpy

from .arm_joints import arm_joints


def build_rig(name, poses, lift, scale):
    """Tạo bộ xương của tướng; tay "hold" và hai bàn chân có đích IK đứng yên trên mặt đất."""
    data = bpy.data.armatures.new(f"{name}_rig")
    rig = bpy.data.objects.new(f"{name}_rig", data)
    bpy.data.collections["Hero"].objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(label, head, tail, parent=None, deform=True):
        item = data.edit_bones.new(label)
        item.head, item.tail = [c * scale for c in head], [c * scale for c in tail]
        item.parent = data.edit_bones[parent] if parent else None
        item.use_deform = deform

    bone("Root", (0, 0, 0), (0, 0, 0.2))
    bone("Hips", (0, 0, 0.95), (0, 0, 1.05), "Root")
    bone("Spine", (0, 0, 1.05), (0, 0, 1.22), "Hips")
    bone("Chest", (0, 0, 1.22), (0, 0, 1.42), "Spine")
    bone("Neck", (0, 0, 1.42 + lift * 0.4), (0, -0.01, 1.51 + lift), "Chest")
    bone("Head", (0, -0.01, 1.51 + lift), (0, -0.01, 1.76 + lift), "Neck")
    bone("Hair", (0, 0.10, 1.52 + lift), (0, 0.24, 1.20 + lift), "Head")
    bone("Plume", (0, -0.03, 1.84 + lift), (0.17, 0.22, 1.84 + lift), "Head")
    bone("Sash", (0.02, -0.15, 0.97), (0.10, -0.20, 0.55), "Hips")
    for side, letter in ((1, "L"), (-1, "R")):
        pose, _ = poses.get(side, ("down", False))
        shoulder, elbow, wrist = arm_joints(side, pose)
        tip = wrist + (wrist - elbow) * 0.35
        bone(f"SkirtFront.{letter}", (0.09 * side, -0.10, 0.96), (0.12 * side, -0.20, 0.5), "Hips")
        bone(f"SkirtBack.{letter}", (0.09 * side, 0.10, 0.96), (0.12 * side, 0.20, 0.5), "Hips")
        bone(f"HemFront.{letter}", (0.12 * side, -0.20, 0.5), (0.13 * side, -0.24, 0.1), f"SkirtFront.{letter}")
        bone(f"HemBack.{letter}", (0.12 * side, 0.20, 0.5), (0.13 * side, 0.24, 0.1), f"SkirtBack.{letter}")
        bone(f"Skirt.{letter}", (0.16 * side, 0, 0.96), (0.25 * side, 0, 0.5), "Hips")
        bone(f"Shoulder.{letter}", (0.04 * side, 0, 1.40), shoulder, "Chest")
        bone(f"UpperArm.{letter}", shoulder, elbow, f"Shoulder.{letter}")
        bone(f"ForeArm.{letter}", elbow, wrist, f"UpperArm.{letter}")
        bone(f"Hand.{letter}", wrist, tip, f"ForeArm.{letter}")
        bone(f"Thigh.{letter}", (0.105 * side, 0.01, 0.92), (0.133 * side, 0.012, 0.49), "Hips")
        bone(f"Shin.{letter}", (0.133 * side, 0.012, 0.49), (0.173 * side, 0.053, 0.10), f"Thigh.{letter}")
        bone(f"Foot.{letter}", (0.173 * side, 0.053, 0.10), (0.20 * side, -0.10, 0.03), f"Shin.{letter}")
        chain = [(0.10, 0.17, 1.42), (0.14, 0.24, 1.08), (0.18, 0.31, 0.72), (0.22, 0.38, 0.28)]
        for k in range(3):
            (x0, y0, z0), (x1, y1, z1) = chain[k], chain[k + 1]
            bone(f"Cape{k + 1}.{letter}", (x0 * side, y0, z0), (x1 * side, y1, z1), f"Cape{k}.{letter}" if k else "Chest")
        bone(f"FootTarget.{letter}", (0.173 * side, 0.053, 0.10), (0.20 * side, -0.10, 0.03), "Root", False)
        if pose == "hold":
            bone(f"HandTarget.{letter}", wrist, tip, "Root", False)
            if side > 0:
                bone("Flag", (wrist[0], wrist[1] - 0.06, 2.3), (wrist[0] + 0.3, wrist[1], 2.3), f"Hand.{letter}")
    bpy.ops.object.mode_set(mode="OBJECT")

    holds = [("Foot", "Shin")] * 2 + [("Hand", "ForeArm")] * 2
    for (end, limb), letter in zip(holds, "LRLR"):
        target = f"{end}Target.{letter}"
        if target not in data.bones:
            continue
        reach = rig.pose.bones[f"{limb}.{letter}"].constraints.new("IK")
        reach.target, reach.subtarget, reach.chain_count = rig, target, 2
        turn = rig.pose.bones[f"{end}.{letter}"].constraints.new("COPY_ROTATION")
        turn.target, turn.subtarget = rig, target
    return rig
