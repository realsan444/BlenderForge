"""Inspect evaluated triangles and source topology without rewriting user meshes."""

import math
import bmesh
import bpy


def components(bm):
    unseen = set(bm.verts)
    count = 0
    while unseen:
        stack = [unseen.pop()]
        count += 1
        while stack:
            v = stack.pop()
            for edge in v.link_edges:
                other = edge.other_vert(v)
                if other in unseen:
                    unseen.remove(other)
                    stack.append(other)
    return count


def inspect(objects, budget=None, repair=False):
    errors, warnings, fixes = [], [], []
    triangles = 0
    if not objects:
        errors.append("Missing mesh geometry")
    for name, obj in objects.items():
        data = obj.data if repair else obj.data.copy()
        if data.validate():
            (fixes if repair else errors).append(f"{name}: invalid mesh data")
        if not repair:
            bpy.data.meshes.remove(data)
        if not obj.material_slots or any(not s.material for s in obj.material_slots):
            errors.append(f"{name}: missing material")
        if any(not math.isfinite(x) or x <= 0 for x in obj.scale):
            errors.append(f"{name}: invalid scale")
        elif any(abs(x - 1) > 0.0001 for x in obj.scale):
            warnings.append(f"{name}: unapplied scale")
        bm = bmesh.new()
        try:
            bm.from_mesh(obj.data)
            if components(bm) > 1:
                warnings.append(f"{name}: disconnected mesh islands")
            if any(not e.is_manifold for e in bm.edges):
                warnings.append(f"{name}: open or non-manifold edges")
            elif bm.faces and (
                any(not e.is_contiguous for e in bm.edges)
                or bm.calc_volume(signed=True) < 0
            ):
                if repair and components(bm) == 1:
                    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
                    bm.to_mesh(obj.data)
                    fixes.append(f"{name}: reoriented normals")
                else:
                    warnings.append(f"{name}: inspect normals")
        finally:
            bm.free()
    graph = bpy.context.evaluated_depsgraph_get()
    for name, obj in objects.items():
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        try:
            mesh.calc_loop_triangles()
            triangles += len(mesh.loop_triangles)
            if not mesh.loop_triangles or not all(
                math.isfinite(x) for v in mesh.vertices for x in v.co
            ):
                errors.append(f"{name}: empty or non-finite evaluated geometry")
        finally:
            evaluated.to_mesh_clear()
    if budget is not None and triangles > budget:
        errors.append(
            f"{triangles} triangles exceed budget {budget}; reduce segments or lod"
        )
    return dict(
        objects=len(objects),
        triangles=triangles,
        warnings=warnings,
        errors=errors,
        fixes=fixes,
    )
