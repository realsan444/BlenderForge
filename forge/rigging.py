"""Hierarchical armature for articulated rigid parts."""

import bpy
from .geometry import activate


def bind(bones: list, objects):
    data = bpy.data.armatures.new("Skeleton")
    rig = bpy.data.objects.new("Rig", data)
    bpy.context.collection.objects.link(rig)
    activate(rig)
    bpy.ops.object.mode_set(mode="EDIT")
    try:
        for spec in bones:
            bone = data.edit_bones.new(spec["name"])
            bone.head, bone.tail = spec["head"], spec["tail"]
            if "parent" in spec:
                bone.parent = data.edit_bones[spec["parent"]]
    finally:
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()
    for spec in bones:
        for name in spec.get("parts", []):
            part = objects[name]
            world = part.matrix_world.copy()
            part.parent, part.parent_type, part.parent_bone = rig, "BONE", spec["name"]
            part.matrix_world = world
    return rig
