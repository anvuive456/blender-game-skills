import bpy
import numpy as np

from .material_for import material_for
from .smooth import smooth


def load_human(library, female=False, head=1.08, keep=None):
    """Nạp lưới người CC0 của Blender Studio vào collection "Hero": trả về (thân, [mắt trái, mắt phải]).

    Đưa về gốc toạ độ, bỏ Multires, phóng đầu `head` lần. `keep(points)` trả về mặt nạ các đỉnh giữ lại
    (ví dụ chỉ đầu và cổ khi nhân vật mặc giáp kín, hoặc bỏ hai bàn tay xoè).
    """
    source = "GEO-body_female_realistic" if female else "GEO-body_male_realistic"
    with bpy.data.libraries.load(str(library)) as (_, target):
        target.objects = [source, f"{source}.eye.L", f"{source}.eye.R"]
    collection = bpy.data.collections["Hero"]
    for obj in target.objects:
        collection.objects.link(obj)
    bpy.context.view_layer.update()
    # Trong thư viện các lưới xếp cạnh nhau, mắt là con của thân: quy hết về hệ trục của thân.
    home = target.objects[0].matrix_world.inverted()
    moves = [home @ obj.matrix_world for obj in target.objects]
    # Mắt nữ thấp hơn nam 4 cm; nâng lên để mũ, tóc dùng chung toạ độ.
    pivot, raised = np.array([0, -0.02, 1.45]), np.array([0, 0, 0.040 if female else 0])
    for obj, move in zip(target.objects, moves):
        obj.parent = None
        obj.modifiers.clear()
        obj.matrix_world.identity()
        obj.data.transform(move)
        points = np.empty(len(obj.data.vertices) * 3)
        obj.data.vertices.foreach_get("co", points)
        points = points.reshape(-1, 3) + raised
        points += (points - pivot) * (smooth(points[:, 2], 1.38, 1.46) * (head - 1))[:, None]
        obj.data.vertices.foreach_set("co", points.ravel())
        obj.data.materials.clear()
        obj.data.materials.append(material_for("skin" if obj == target.objects[0] else "eye"))
        obj.data.shade_smooth()
        obj.data.update()
    body, *eyes = target.objects
    body.name, eyes[0].name, eyes[1].name = "Body", "Eye.L", "Eye.R"
    if keep is not None:
        import bmesh

        points = np.array([v.co for v in body.data.vertices])
        wanted = keep(points)
        bm = bmesh.new()
        bm.from_mesh(body.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not wanted[v.index]], context="VERTS")
        bm.to_mesh(body.data)
        bm.free()
    return body, eyes
