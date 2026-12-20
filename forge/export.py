"""Export and check output signatures; not a substitute for target-engine inspection."""

import json
import bpy

FORMATS = {"glb", "gltf", "obj", "fbx", "blend", "png"}


def verify(path):
    if not path.is_file() or path.stat().st_size < 16:
        raise IOError(f"Missing or truncated: {path}")
    with path.open("rb") as file:
        head = file.read(16)
    signature = {
        ".glb": b"glTF",
        ".png": b"\x89PNG",
        ".fbx": b"Kaydara FBX",
        ".blend": b"BLENDER",
    }
    if not head.startswith(signature.get(path.suffix, b"")):
        raise IOError(f"Unexpected file header: {path}")
    if path.suffix == ".gltf":
        doc = json.loads(path.read_text())
        if not doc.get("meshes"):
            raise IOError("No exported glTF meshes")
        for entry in doc["buffers"] + doc.get("images", []):
            if "uri" in entry and not (path.parent / entry["uri"]).is_file():
                raise IOError(f"Missing resource: {entry}")
    if path.suffix == ".obj" and "\nf " not in path.read_text():
        raise IOError("No OBJ faces")
    return path.stat().st_size


def write(path):
    fmt = path.suffix[1:]
    arg = dict(filepath=str(path))
    if fmt == "blend":
        result = bpy.ops.wm.save_as_mainfile(**arg, compress=False)
    elif fmt == "png":
        bpy.context.scene.render.filepath = str(path)
        result = bpy.ops.render.render(write_still=True)
    elif fmt in ("glb", "gltf"):
        result = bpy.ops.export_scene.gltf(
            **arg,
            export_format="GLB" if fmt == "glb" else "GLTF_SEPARATE",
            export_apply=True,
        )
    elif fmt == "obj":
        result = bpy.ops.wm.obj_export(**arg)
    elif fmt == "fbx":
        result = bpy.ops.export_scene.fbx(
            **arg, object_types={"MESH", "ARMATURE"}, add_leaf_bones=False
        )
    else:
        raise ValueError(f"Unsupported format: {fmt}")
    if "FINISHED" not in result:
        raise RuntimeError(f"{fmt} export cancelled")
    return verify(path)
