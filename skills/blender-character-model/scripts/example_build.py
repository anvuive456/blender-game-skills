"""Ví dụ trọn vẹn: người đóng váy vải cầm giáo, đứng chờ + chạy + đâm, xuất .blend và .gltf.

  blender -b --factory-startup --python-exit-code 1 -P example_build.py -- <human_base_meshes_bundle.blend> <thư mục ra>

Mục đích là cho thấy THỨ TỰ các bước ghép bốn skill lại; hình khối cố ý tối giản. Chép về làm khung rồi thay bộ phận.
"""

import sys
from math import pi, sin
from pathlib import Path

import bpy
import numpy as np

SKILLS = Path(__file__).resolve().parents[2]
for skill in ("blender-character-model", "blender-character-animation", "blender-game-textures", "blender-to-bevy"):
    sys.path.insert(0, str(SKILLS / skill / "scripts"))
# Hai skill cùng có gói `kit`; trong dự án thật hãy gộp chúng vào một thư mục và bỏ dòng này.
import kit  # noqa: E402

kit.__path__ = [str(SKILLS / skill / "scripts/kit") for skill in ("blender-character-model", "blender-character-animation")]

from bake_shade import bake_shade  # noqa: E402
from export_game_gltf import export_game_gltf  # noqa: E402
from kit.blade_plate import blade_plate  # noqa: E402
from kit.lifted import lifted  # noqa: E402
from kit.load_human import load_human  # noqa: E402
from kit.prepare_collection import prepare_collection  # noqa: E402
from kit.ring_point import ring_point  # noqa: E402
from kit.shell import shell  # noqa: E402
from kit.strip import strip  # noqa: E402
from kit.tube import tube  # noqa: E402
from parts.build_hand import build_hand  # noqa: E402
from parts.weapon_frame import weapon_frame  # noqa: E402
from rig.bend_arm import bend_arm  # noqa: E402
from rig.body_weights import body_weights  # noqa: E402
from rig.build_rig import build_rig  # noqa: E402
from rig.idle_pose import idle_pose  # noqa: E402
from rig.motion_pose import motion_pose  # noqa: E402
from rig.motions.thrust import thrust  # noqa: E402
from rig.record_action import record_action  # noqa: E402
from rig.run_pose import run_pose  # noqa: E402
from rig.skirt_weights import skirt_weights  # noqa: E402
from rig.weight_part import weight_part  # noqa: E402


def read(obj):
    points = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get("co", points)
    return points.reshape(-1, 3)


def main():
    library, output = sys.argv[sys.argv.index("--") + 1 :]
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    hero = prepare_collection("Hero")
    # Màu nháp; có texture thì đổi thành tên bộ ảnh và đặt hero["textures"].
    hero["palette"] = {"skin": [0.50, 0.28, 0.18], "eye": [0.75, 0.72, 0.68], "cloth": [0.35, 0.04, 0.03], "leather": [0.12, 0.06, 0.03], "wood": [0.18, 0.09, 0.04], "bronze": [0.45, 0.28, 0.08]}
    arms = {-1: ("hold", True), 1: ("down", False)}  # -1 là tay phải; (tư thế, có cầm vũ khí)

    # 1. Dựng từng bộ phận, ghi lại trọng số xương của nó.
    weights = {}

    def no_hands(points):
        wrists = (np.abs(points[:, 0]) > 0.28) & (points[:, 2] < 0.885)
        return ~wrists

    body, eyes = load_human(library, keep=no_hands)
    rest = read(body)
    weights[body] = body_weights(rest)
    for side, (pose, armed) in arms.items():
        if pose == "hold":
            rest = bend_arm(rest, weights[body], side)
        build_hand(side, pose, armed)
        weights[hero.objects["HandL" if side > 0 else "HandR"]] = {f"Hand.{'L' if side > 0 else 'R'}": 1.0}
    body.data.vertices.foreach_set("co", rest.ravel())
    for eye in eyes:
        weights[eye] = {"Head": 1.0}

    # theta tăng về +X, t tăng lên trên: pháp tuyến hướng ra ngoài. tile âm theo v để ảnh không lộn ngược.
    def skirt(theta, t):
        drop = 1 - t
        fold = 0.012 * drop * sin(9 * theta)
        flare = 0.095 * drop**0.6 + fold  # ôm eo, nở nhanh qua hông
        return ring_point(theta, 0.158 + flare, 0.112 + flare, 0.122 + flare, 0.005, 0.56 + 0.46 * t)

    cloth = shell("Skirt", skirt, (-pi, pi, 97), (0, 1, 21), "cloth", (5, -2), closed=True, sharp=180)
    weights[cloth] = skirt_weights(read(cloth))
    belt = strip("Belt", lifted(skirt, 0.004), [(a, 0.95) for a in np.linspace(-pi, pi, 65)[:-1]], 0.045, 0.010, "leather", closed=True)
    weights[belt] = {"Hips": 1.0}

    at = weapon_frame(-1, "hold")  # x dọc cán, gốc trong lòng bàn tay
    shaft = tube("SpearShaft", [at(x) for x in np.linspace(-1.08, 0.80, 6)], 0.0145, "wood", (1, 2), sides=10)
    head = blade_plate("SpearHead", at, [(0.76, -0.012, 0.012), (0.84, -0.038, 0.038), (0.94, -0.030, 0.030), (1.08, -0.001, 0.001)], 0.009, "bronze")
    weights[shaft] = weights[head] = {"Hand.R": 1.0}

    # 2. Ghi trọng số TRƯỚC khi gộp, rồi gộp thành một lưới.
    parts = [obj for obj in hero.objects if obj.type == "MESH"]
    for obj in parts:
        weight_part(obj, weights[obj])  # KeyError nghĩa là quên khai báo cho bộ phận này
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    body.name = body.data.name = "Example"

    # 3. Bake bóng khe ở tư thế đứng, rồi mới gắn xương.
    bake_shade(body)
    rig = build_rig("Example", arms, lift=0.0, scale=1.0)
    body.parent = rig
    body.modifiers.new("Armature", "ARMATURE").object = rig

    # 4. Ghi animation ở 30 hình/giây; Idle ghi cuối để file mở ra ở tư thế đứng.
    bpy.context.scene.render.fps = 30
    holds, armed = ["R"], ["R"]
    frames, keys = thrust()
    record_action(rig, "Attack", frames, 1, lambda phase: motion_pose(phase, keys, armed))
    record_action(rig, "Run", 18, 1, lambda phase: run_pose(phase, holds, armed))
    record_action(rig, "Idle", 180, 3, idle_pose)
    bpy.context.scene.frame_set(0)

    # 5. Lưu nguồn và xuất cho game.
    bpy.ops.wm.save_as_mainfile(filepath=str(output / "example.blend"))
    export_game_gltf(body, output / "example.gltf", 0.5)


main()
