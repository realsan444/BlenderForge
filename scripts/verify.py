"""Independently reopen trusted build artifacts in a disposable Blender process."""

import argparse
import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from forge.export import verify


def check_scene(path: Path, expected: int) -> dict:
    """Measure geometry, excluding non-exported display widgets made by glTF import."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    loader = {
        ".blend": lambda: bpy.ops.wm.open_mainfile(
            filepath=str(path), use_scripts=False
        ),
        ".glb": lambda: bpy.ops.import_scene.gltf(filepath=str(path)),
        ".gltf": lambda: bpy.ops.import_scene.gltf(filepath=str(path)),
        ".obj": lambda: bpy.ops.wm.obj_import(filepath=str(path)),
        ".fbx": lambda: bpy.ops.import_scene.fbx(filepath=str(path)),
    }[path.suffix]
    if "FINISHED" not in loader():
        raise RuntimeError(f"Could not reopen {path}")
    scene = bpy.context.scene
    widgets = {
        bone.custom_shape
        for obj in scene.objects
        if obj.type == "ARMATURE"
        for bone in obj.pose.bones
    }
    objects = [
        obj for obj in scene.objects if obj.type == "MESH" and obj not in widgets
    ]
    graph = bpy.context.evaluated_depsgraph_get()
    triangles = 0
    for obj in objects:
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        try:
            mesh.calc_loop_triangles()
            triangles += len(mesh.loop_triangles)
        finally:
            evaluated.to_mesh_clear()
    if not triangles or triangles != expected:
        raise ValueError(
            f"{path}: expected {expected} triangles, found {triangles}; inspect modifiers, visibility and importer settings"
        )
    return dict(meshes=len(objects), triangles=triangles, actions=len(bpy.data.actions))


def check(folder: Path) -> dict:
    report = json.loads((folder / "report.json").read_text())
    if report["errors"] or not report["files"]:
        raise ValueError(f"{folder}: expected a completed export report")
    result = {}
    for name, size in report["files"].items():
        path = (folder / name).resolve()
        if path.parent != folder.resolve() or verify(path) != size:
            raise IOError(f"{name}: file does not match report")
        if path.suffix == ".png":
            image = bpy.data.images.load(str(path))
            try:
                width, height = image.size
                if min(width, height) <= 0:
                    raise ValueError(f"{name}: unreadable image")
                result[name] = dict(width=width, height=height)
            finally:
                bpy.data.images.remove(image)
        else:
            result[name] = check_scene(path, report["triangles"])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folders", nargs="+", type=Path)
    args = parser.parse_args(
        sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    )
    for folder in args.folders:
        print("Verified", folder, json.dumps(check(folder)))
