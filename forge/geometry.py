"""Build local-space meshes, retaining editable modifier stacks."""

from math import radians
import bpy
from mathutils import Matrix


def activate(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def strand(p):
    data = bpy.data.curves.new(p["name"], "CURVE")
    data.dimensions = "3D"
    data.resolution_u = 6
    data.bevel_depth = p.get("radius", 0.1)
    data.bevel_resolution = 2
    data.use_fill_caps = True
    spline = data.splines.new("BEZIER")
    spline.bezier_points.add(len(p["points"]) - 1)
    for point, coords in zip(spline.bezier_points, p["points"]):
        point.co = coords[:3]
        point.radius = coords[3] if len(coords) > 3 else 1
        point.handle_left_type = point.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(p["name"], data)
    bpy.context.collection.objects.link(obj)
    activate(obj)
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=0.00001)
    bpy.ops.object.mode_set(mode="OBJECT")
    return bpy.context.object


def primitive(p):
    op = bpy.ops.mesh
    n = p.get("segments", 24)
    builders = {
        "box": lambda: op.primitive_cube_add(size=1),
        "ico": lambda: op.primitive_ico_sphere_add(
            subdivisions=p.get("detail", 2), radius=0.5
        ),
        "sphere": lambda: op.primitive_uv_sphere_add(
            segments=n, ring_count=max(4, n // 2), radius=0.5
        ),
        "cone": lambda: op.primitive_cone_add(
            vertices=n, radius1=0.5, radius2=p.get("top", 0) / 2, depth=1
        ),
        "cylinder": lambda: op.primitive_cylinder_add(vertices=n, radius=0.5, depth=1),
        "ring": lambda: op.primitive_torus_add(
            major_segments=n, minor_segments=10, major_radius=0.4, minor_radius=0.1
        ),
    }
    if p["type"] == "strand":
        return strand(p)
    if p["type"] == "mesh":
        for face in p["faces"]:
            if (
                len(set(face)) != len(face)
                or len(face) < 3
                or any(
                    type(i) is not int or not 0 <= i < len(p["vertices"]) for i in face
                )
            ):
                raise ValueError(
                    "Each face needs at least three distinct valid vertex indices"
                )
        data = bpy.data.meshes.new(p["name"])
        data.from_pydata(p["vertices"], [], p["faces"])
        obj = bpy.data.objects.new(p["name"], data)
        bpy.context.collection.objects.link(obj)
        return obj
    if p["type"] not in builders:
        raise ValueError(f"Unknown primitive: {p['type']}")
    builders[p["type"]]()
    return bpy.context.object


def build(p: dict, palette, objects):
    for key, lo, hi in [
        ("segments", 3, 512),
        ("detail", 1, 6),
        ("subdivision", 0, 4),
        ("steps", 1, 16),
    ]:
        if key in p and (type(p[key]) is not int or not lo <= p[key] <= hi):
            raise ValueError(f"{key} must be an integer in [{lo},{hi}]")
    if "instance" in p:
        obj = objects[p["instance"]].copy()
        bpy.context.collection.objects.link(obj)
    else:
        obj = primitive(p)
        size = p.get("size", [1] * 3)
        if len(size) != 3 or min(size) <= 0:
            raise ValueError("Expected three positive size factors")
        obj.data.transform(Matrix.Diagonal((*size, 1)))
        obj.data.materials.append(palette[p["material"]])
        for face in obj.data.polygons:
            face.use_smooth = p.get("smooth", p["type"] in ("sphere", "strand", "ring"))
        if p.get("bevel"):
            mod = obj.modifiers.new("Edge finish", "BEVEL")
            mod.width, mod.segments = p["bevel"], p.get("steps", 2)
            obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")
        if p.get("subdivision"):
            mod = obj.modifiers.new("Smooth", "SUBSURF")
            mod.levels = mod.render_levels = p["subdivision"]
        if p.get("taper"):
            mod = obj.modifiers.new("Shape", "SIMPLE_DEFORM")
            mod.deform_method, mod.deform_axis, mod.factor = "TAPER", "Z", p["taper"]
        if p.get("lod", 1) != 1:
            if not 0 < p["lod"] < 1:
                raise ValueError("lod must be in (0,1]")
            obj.modifiers.new("LOD", "DECIMATE").ratio = p["lod"]
    obj.name = p["name"]
    obj.location = p.get("at", [0] * 3)
    obj.rotation_euler = tuple(map(radians, p.get("rotation", [0] * 3)))
    return obj
