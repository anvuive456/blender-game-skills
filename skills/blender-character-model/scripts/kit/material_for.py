from pathlib import Path

import bpy

from .textured_material import textured_material


def material_for(key):
    """Vật liệu cho một chất liệu chung ("steel", "cloth"...), tra qua bảng `palette` của collection "Hero".

    Giá trị trong bảng là tên bộ texture, hoặc màu (r, g, b) tuyến tính để dựng khối nháp khi chưa có texture.
    """
    collection = bpy.data.collections["Hero"]
    value = collection.get("palette", {}).get(key, key)
    folder = collection.get("textures", "")
    name = value if isinstance(value, str) else key
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    if isinstance(value, str) and folder and (Path(folder) / f"{name}_color.png").exists():
        return textured_material(name, folder)
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    color = (0.5, 0.5, 0.5) if isinstance(value, str) else tuple(value)
    material.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1)
    return material
