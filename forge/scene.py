"""Start clean, or patch named parts of a trusted project in memory."""

import bpy
from . import animation, geometry, materials, rigging


def construct(spec: dict, source=None):
    if source:
        bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    objects = {o.name: o for o in bpy.context.scene.objects if o.type == "MESH"}
    palette = {
        k: materials.create(k, v)
        for k, v in (materials.PRESETS | spec.get("materials", {})).items()
    }
    for name, patch in spec.get("edit", {}).items():
        obj = objects[name]
        if "at" in patch:
            obj.location = patch["at"]
        if "material" in patch:
            obj.data = obj.data.copy()
            obj.data.materials.clear()
            obj.data.materials.append(palette[patch["material"]])
        if "lod" in patch:
            if not 0 < patch["lod"] <= 1:
                raise ValueError(f"{name}: invalid LOD fraction")
            obj.modifiers.new("LOD", "DECIMATE").ratio = patch["lod"]
    for p in spec.get("parts", []):
        name = p["name"]
        if not name or name in bpy.data.objects:
            raise ValueError(f"Empty or duplicate name: {name}")
        try:
            objects[name] = geometry.build(p, palette, objects)
        except Exception as exc:
            raise ValueError(f"{name}: {exc}") from exc
    bpy.context.view_layer.update()
    rig = rigging.bind(spec["bones"], objects) if spec.get("bones") else None
    if spec.get("tracks"):
        animation.animate(spec["tracks"], objects, rig)
    return objects
