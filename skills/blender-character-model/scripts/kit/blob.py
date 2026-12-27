import bpy

from .add_mesh import add_mesh


def blob(name, capsules, voxel, smooth, material, scale=8):
    """Hoà nhiều viên nang (đầu, cuối, bán kính đầu, bán kính cuối) thành một khối liền mạch, trơn."""
    import bmesh
    from mathutils import Vector

    bm = bmesh.new()
    for a, b, ra, rb in capsules:
        a, b = Vector(a), Vector(b)
        steps = max(2, int((b - a).length / (min(ra, rb) * 0.35)) + 1)
        for i in range(steps):
            t = i / (steps - 1)
            made = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=ra + (rb - ra) * t)
            bmesh.ops.translate(bm, verts=made["verts"], vec=a.lerp(b, t))
    mesh = bpy.data.meshes.new("blob_source")
    bm.to_mesh(mesh)
    bm.free()
    source = bpy.data.objects.new("blob_source", mesh)
    bpy.data.collections["Hero"].objects.link(source)
    remesh = source.modifiers.new("Remesh", "REMESH")
    remesh.mode, remesh.voxel_size = "VOXEL", voxel
    relax = source.modifiers.new("Smooth", "SMOOTH")
    relax.factor, relax.iterations = 0.5, smooth
    result = source.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    points = [v.co.copy() for v in result.vertices]
    faces = [list(p.vertices) for p in result.polygons]
    uvs = [(points[i].x * scale + points[i].y * scale, points[i].z * scale) for f in faces for i in f]
    bpy.data.objects.remove(source)
    bpy.data.meshes.remove(mesh)
    return add_mesh(name, points, faces, uvs, material, 180)
