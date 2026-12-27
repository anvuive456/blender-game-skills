"""Chụp bảng ảnh kiểm tra từ một file .blend (không ghi lại file đó).

  blender -b model.blend --python-exit-code 1 -P render_sheet.py -- out.png
      [--views front,side,back,threequarter,top] [--actions Run,Attack | --actions all] [--times 6]
      [--size 360] [--target x,y,z] [--span 2.4]

Không có --actions: một hàng, mỗi góc nhìn một ô. Có --actions: mỗi hàng là một (action, góc nhìn), mỗi cột một thời điểm.
Model quay mặt về -Y. --target và --span để chụp cận cảnh (span là bề cao vùng nhìn, mét); mặc định ôm trọn model.
"""

import argparse
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

VIEWS = {"front": (0, -1, 0.12), "side": (-1, -0.1, 0.1), "back": (0.15, 1, 0.15), "threequarter": (-0.6, -0.8, 0.2), "top": (0, -0.55, 0.85)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output")
    parser.add_argument("--views")
    parser.add_argument("--actions", default="")
    parser.add_argument("--times", type=int, default=6)
    parser.add_argument("--size", type=int, default=360)
    parser.add_argument("--target")
    parser.add_argument("--span", type=float)
    given = sys.argv[sys.argv.index("--") + 1 :]
    if "--target" in given[:-1]:
        # argparse tưởng toạ độ âm ("-0.3,0,1") là một tuỳ chọn khác.
        at = given.index("--target")
        given[at : at + 2] = [f"--target={given[at + 1]}"]
    args = parser.parse_args(given)
    scene = bpy.context.scene
    views = (args.views or ("side,threequarter" if args.actions else "front,threequarter,side,back")).split(",")

    corners = [o.matrix_world @ Vector(c) for o in scene.objects if o.type == "MESH" and not o.hide_render for c in o.bound_box]
    if not corners:
        raise SystemExit("Không có lưới nào để chụp")
    low = Vector([min(c[i] for c in corners) for i in range(3)])
    high = Vector([max(c[i] for c in corners) for i in range(3)])
    target = Vector([float(v) for v in args.target.split(",")]) if args.target else (low + high) / 2
    # Chừa chỗ cho tay chân, vũ khí vung ra khi diễn hoạt.
    span = args.span or max(high.z - low.z, high.x - low.x, high.y - low.y) * (1.45 if args.actions else 1.12)

    camera = bpy.data.objects.new("SheetCamera", bpy.data.cameras.new("SheetCamera"))
    camera.data.type, camera.data.ortho_scale = "ORTHO", span
    scene.collection.objects.link(camera)
    scene.camera = camera
    if not any(o.type == "LIGHT" for o in scene.objects):
        for place, energy in (((-0.5, -0.7, -0.6), 3.5), ((0.8, -0.3, -0.3), 1.2), ((0.3, 0.9, -0.5), 2.5)):
            lamp = bpy.data.objects.new("SheetSun", bpy.data.lights.new("SheetSun", "SUN"))
            lamp.data.energy = energy
            lamp.rotation_euler = Vector(place).to_track_quat("-Z", "Y").to_euler()
            scene.collection.objects.link(lamp)
    if scene.world is None:
        scene.world = bpy.data.worlds.new("Sheet")
        scene.world.color = (0.08, 0.10, 0.11)
    # Mặt đất để thấy chân lún hay lơ lửng.
    ground = bpy.data.meshes.new("SheetGround")
    ground.from_pydata([(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [], [(0, 1, 2, 3)])
    scene.collection.objects.link(bpy.data.objects.new("SheetGround", ground))
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 8
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_x = scene.render.resolution_y = args.size
    scene.render.resolution_percentage = 100

    rows = []
    if args.actions:
        rig = next((o for o in scene.objects if o.type == "ARMATURE"), None)
        if rig is None:
            raise SystemExit("File không có armature nên không có action để chụp")
        names = [a.name for a in bpy.data.actions] if args.actions == "all" else args.actions.split(",")
        for name in names:
            start, end = bpy.data.actions[name].frame_range
            frames = [round(start + (end - start) * i / args.times) for i in range(args.times)]
            rows += [[(rig, name, frame, view) for frame in frames] for view in views]
        print("Hàng:", [f"{row[0][1]}/{row[0][3]}" for row in rows])
    else:
        rows = [[(None, None, scene.frame_current, view) for view in views]]

    cell = str(Path(tempfile.mkdtemp()) / "cell.png")
    lines = []
    for row in rows:
        line = []
        for rig, action, frame, view in row:
            if action:
                # Xương không có keyframe trong action này phải về tư thế gốc, đừng giữ tư thế của action trước.
                for bone in rig.pose.bones:
                    bone.matrix_basis.identity()
                rig.animation_data_create().action = bpy.data.actions[action]
            scene.frame_set(frame)
            away = Vector(VIEWS[view]).normalized()
            camera.location = target + away * 12
            camera.rotation_euler = (-away).to_track_quat("-Z", "Y").to_euler()
            scene.render.filepath = cell
            bpy.ops.render.render(write_still=True)
            image = bpy.data.images.load(cell)
            pixels = np.empty(args.size * args.size * 4, np.float32)
            image.pixels.foreach_get(pixels)
            bpy.data.images.remove(image)
            line.append(pixels.reshape(args.size, args.size, 4))
        lines.append(np.concatenate(line, 1))
    sheet = np.concatenate(lines[::-1], 0)  # Blender lưu ảnh từ dưới lên
    result = bpy.data.images.new("Sheet", sheet.shape[1], sheet.shape[0])
    result.pixels.foreach_set(sheet.ravel())
    result.filepath_raw, result.file_format = str(Path(args.output).resolve()), "PNG"
    result.save()
    print("Đã ghi", args.output)


main()
