"""Palette colours are sRGB; Blender shader inputs are linear."""

import bpy

PRESETS = {
    "steel": dict(color="93a4be", metallic=0.9, roughness=0.26),
    "glass": dict(color="8cdfff", alpha=0.35, roughness=0.12),
    "neon": dict(color="61ffdc", emission=3),
    "clay": dict(color="cd7042"),
}


def linear(hexcode: str):
    rgb = bytes.fromhex(hexcode.lstrip("#"))
    if len(rgb) != 3:
        raise ValueError("Use six-digit RGB hex colours")
    return tuple(
        c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
        for c in (v / 255 for v in rgb)
    ) + (1.0,)


def create(name: str, spec):
    p = {"color": spec} if isinstance(spec, str) else spec
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    color = linear(p["color"])
    mat.diffuse_color = color[:3] + (p.get("alpha", 1),)
    for slot, value in {
        "Base Color": color,
        "Metallic": p.get("metallic", 0),
        "Roughness": p.get("roughness", 0.62),
        "Alpha": p.get("alpha", 1),
        "Emission Color": color,
        "Emission Strength": p.get("emission", 0),
    }.items():
        shader.inputs[slot].default_value = value
    if "noise" in p:
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = p["noise"]
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = linear(p["secondary"])
        ramp.color_ramp.elements[1].color = color
        noise.location, ramp.location = (-900, 100), (-600, 100)
        tree.links.new(noise.outputs["Fac"], ramp.inputs[0])
        tree.links.new(ramp.outputs[0], shader.inputs["Base Color"])
    return mat
