"""Bake diffuse colour into a packed UV texture for a single-material mesh."""

import bpy
from .geometry import activate


def bake(obj, path, size=512):
    if len(obj.material_slots) != 1:
        raise ValueError("Bake requires a single material")
    activate(obj)
    obj.data = obj.data.copy()
    mat = obj.active_material = obj.active_material.copy()
    mat.use_nodes = True
    tree = mat.node_tree
    shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    if not obj.data.uv_layers:
        bpy.ops.object.mode_set(mode="EDIT")
        try:
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.uv.smart_project(island_margin=0.02)
        finally:
            bpy.ops.object.mode_set(mode="OBJECT")
    image = bpy.data.images.new(obj.name + " Color", width=size, height=size)
    node = tree.nodes.new("ShaderNodeTexImage")
    node.image = image
    tree.nodes.active = node
    bpy.context.scene.render.engine = "CYCLES"
    result = bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=3)
    if "FINISHED" not in result:
        raise RuntimeError("Cycles bake failed")
    image.filepath_raw = str(path)
    image.file_format = "PNG"
    image.save()
    image.pack()
    tree.links.new(node.outputs["Color"], shader.inputs["Base Color"])
