import bpy
import numpy as np


def bake_shade(obj, distance=0.16, floor=0.70):
    """Bake bóng khe (AO) vào màu đỉnh "Shade" của object đã gộp; khe ngả nâu ấm, càng gần chân càng tối.

    Lưới có sẵn thuộc tính màu "Tint" (môi, hốc mắt, sắc da) thì nhân vào kết quả rồi gỡ "Tint" đi.
    `distance` là tầm AO (mét), `floor` là độ sáng ở mặt đất. Chạy trong Blender, trước khi gắn xương.
    """
    mesh = obj.data
    old = mesh.color_attributes.get("Shade")
    if old:
        mesh.color_attributes.remove(old)
    layer = mesh.color_attributes.new("Shade", "FLOAT_COLOR", "POINT")
    mesh.color_attributes.active_color = layer
    mesh.color_attributes.render_color_index = mesh.color_attributes.active_color_index
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    engine, reach = scene.render.engine, scene.world.light_settings.distance
    scene.render.engine = "CYCLES"
    scene.cycles.device, scene.cycles.samples = "CPU", 48
    scene.world.light_settings.distance = distance
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")
    scene.world.light_settings.distance = reach
    scene.render.engine = engine

    count = len(mesh.vertices)
    data, points = np.empty(count * 4), np.empty(count * 3)
    layer.data.foreach_get("color", data)
    mesh.vertices.foreach_get("co", points)
    shade = np.clip(data.reshape(-1, 4)[:, :1], 0, 1)
    height = points.reshape(-1, 3)[:, 2:]
    warm = np.array([[0.30, 0.22, 0.20]])
    color = (warm + (1 - warm) * shade**0.9) * (floor + (1 - floor) * np.clip(height, 0, 1))
    tint = mesh.color_attributes.get("Tint")
    if tint:
        paint = np.empty(count * 4)
        tint.data.foreach_get("color", paint)
        color *= paint.reshape(-1, 4)[:, :3]
        mesh.color_attributes.remove(tint)
        layer = mesh.color_attributes["Shade"]
    layer.data.foreach_set("color", np.column_stack([color, np.ones(count)]).ravel())
    mesh.update()
