from math import radians

import bpy
from mathutils import Vector


def studio():
    """Dựng đèn, nền và camera chụp thử trong collection "Studio" (đèn chính ấm, viền ngọc lạnh)."""
    collection = bpy.data.collections.get("Studio")
    if collection is None:
        collection = bpy.data.collections.new("Studio")
        bpy.context.scene.collection.children.link(collection)
    for obj in list(collection.objects):
        bpy.data.objects.remove(obj)
    lamps = (
        ("Key", (-2.6, -3.2, 3.4), 330, (1.0, 0.86, 0.70), 1.2),
        ("Fill", (3.2, -2.8, 1.6), 90, (0.62, 0.80, 0.92), 2.5),
        ("RimLeft", (2.6, 2.6, 2.8), 320, (0.45, 0.88, 0.95), 1.0),
        ("RimRight", (-2.8, 2.4, 2.2), 200, (1.0, 0.72, 0.48), 1.0),
    )
    for name, place, power, color, size in lamps:
        light = bpy.data.lights.new(name, "AREA")
        light.energy, light.color, light.size = power, color, size
        obj = bpy.data.objects.new(name, light)
        obj.location = place
        obj.rotation_euler = (Vector((0, 0, 1.1)) - Vector(place)).to_track_quat("-Z", "Y").to_euler()
        collection.objects.link(obj)
    world = bpy.data.worlds.get("Studio") or bpy.data.worlds.new("Studio")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.035, 0.05, 0.055, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 1.6
    bpy.context.scene.world = world
    camera = bpy.data.objects.new("StudioCamera", bpy.data.cameras.new("StudioCamera"))
    camera.data.angle = radians(28)
    collection.objects.link(camera)
    bpy.context.scene.camera = camera
    return camera
