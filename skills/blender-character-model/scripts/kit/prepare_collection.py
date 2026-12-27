import bpy


def prepare_collection(name):
    """Tạo collection trống để dựng; chỉ xoá những gì lần dựng trước để lại trong chính nó."""
    collection = bpy.data.collections.get(name)
    if collection is None:
        collection = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(collection)
    for obj in list(collection.objects):
        bpy.data.objects.remove(obj)
    return collection
