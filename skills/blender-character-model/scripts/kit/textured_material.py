from pathlib import Path

import bpy


def textured_material(name, folder, emission=0.0):
    """Vật liệu PBR từ bộ ảnh `<name>_color/_normal/_orm`, nhân với màu đỉnh "Shade" (bóng khe, sắc da)."""
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes["Principled BSDF"]

    def image(suffix, data):
        # Các biến thể màu ("lamellar_red") dùng chung normal và ORM của chất liệu gốc ("lamellar").
        path = Path(folder) / f"{name}_{suffix}.png"
        if not path.exists():
            path = Path(folder) / f"{name.rsplit('_', 1)[0]}_{suffix}.png"
        node = nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(path), check_existing=True)
        node.image.colorspace_settings.name = "Non-Color" if data else "sRGB"
        return node

    shade = nodes.new("ShaderNodeVertexColor")
    shade.layer_name = "Shade"
    multiply = nodes.new("ShaderNodeMix")
    multiply.data_type, multiply.blend_type = "RGBA", "MULTIPLY"
    multiply.inputs[0].default_value = 1
    links.new(image("color", False).outputs[0], multiply.inputs[6])
    links.new(shade.outputs[0], multiply.inputs[7])
    links.new(multiply.outputs[2], shader.inputs["Base Color"])
    bump = nodes.new("ShaderNodeNormalMap")
    links.new(image("normal", True).outputs[0], bump.inputs["Color"])
    links.new(bump.outputs[0], shader.inputs["Normal"])
    split = nodes.new("ShaderNodeSeparateColor")
    links.new(image("orm", True).outputs[0], split.inputs[0])
    links.new(split.outputs[1], shader.inputs["Roughness"])
    links.new(split.outputs[2], shader.inputs["Metallic"])
    if emission:
        links.new(image("emit", False).outputs[0], shader.inputs["Emission Color"])
        shader.inputs["Emission Strength"].default_value = emission
    return material
