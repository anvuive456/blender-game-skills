from math import radians

import bpy
from mathutils import Euler, Vector


def record_action(rig, name, frames, step, pose_at, scale=1.0):
    """Ghi một action dài `frames` hình; `pose_at(phase)` trả về {xương: (xoay x, y, z độ, dời x, y, z mét)}."""
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    rig.animation_data_create().action = action
    for frame in range(0, frames + 1, step):
        for label, (rx, ry, rz, dx, dy, dz) in pose_at(frame / frames).items():
            bone = rig.pose.bones.get(label)
            if bone is None:
                continue
            # Đổi từ trục của tướng sang trục riêng của xương.
            rest = bone.bone.matrix_local.to_quaternion()
            turn = Euler([radians(a) for a in (rx, ry, rz)]).to_quaternion()
            bone.rotation_mode = "QUATERNION"
            bone.rotation_quaternion = rest.inverted() @ turn @ rest
            bone.keyframe_insert("rotation_quaternion", frame=frame)
            if label in ("Hips", "Chest") or "Target" in label:
                bone.location = rest.inverted() @ (Vector((dx, dy, dz)) * scale)
                bone.keyframe_insert("location", frame=frame)
    return action
