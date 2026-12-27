import bpy


def export_game_gltf(hero, output, ratio=0.5):
    """Xuất `hero` (một mesh, cha là armature nếu có xương) ra .gltf + .bin, texture để ở `textures/` bên cạnh.

    Giảm lưới trên bản sao và trước khi gắn Armature, để trọng số được nội suy ở tư thế gốc và file nguồn giữ nguyên.
    """
    rig = hero.parent
    copy = hero.copy()
    copy.data = hero.data.copy()
    copy.modifiers.clear()
    bpy.context.scene.collection.objects.link(copy)
    bpy.ops.object.select_all(action="DESELECT")
    copy.select_set(True)
    bpy.context.view_layer.objects.active = copy
    if ratio < 1:
        copy.modifiers.new("Decimate", "DECIMATE").ratio = ratio
        bpy.ops.object.modifier_apply(modifier="Decimate")
    if rig:
        copy.modifiers.new("Armature", "ARMATURE").object = rig
        rig.select_set(True)
    try:
        bpy.ops.export_scene.gltf(
            filepath=str(output), export_format="GLTF_SEPARATE", export_texture_dir="textures", use_selection=True,
            export_vertex_color="MATERIAL", export_def_bones=True, export_animations=bool(rig), export_animation_mode="ACTIONS",
            export_force_sampling=True, export_frame_step=1, export_optimize_animation_size=True,
        )
    finally:
        bpy.data.meshes.remove(copy.data)
