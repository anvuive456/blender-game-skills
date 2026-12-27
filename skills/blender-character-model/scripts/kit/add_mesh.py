from math import radians

import bmesh
import bpy

from .material_for import material_for


def add_mesh(name, points, faces, uvs, material, sharp=40, inside=False):
    """Tạo object lưới trong collection đang dựng. `uvs` có một cặp cho mỗi góc của từng mặt.

    Mặt được tự quay ra ngoài; `inside` quay ngược vào trong, dùng cho lớp lót.
    """
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(map(float, p)) for p in points], [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", [float(c) for uv in uvs for c in uv])
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if inside:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material_for(material))
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=radians(sharp))
    obj = bpy.data.objects.new(name, mesh)
    bpy.data.collections["Hero"].objects.link(obj)
    return obj
