from math import radians
import bpy


def animate(tracks: list, objects, rig=None):
    """Key local XYZ rotation in degrees or local translation."""
    scene = bpy.context.scene
    scene.frame_end = 1
    for track in tracks:
        target = (
            rig.pose.bones[track["bone"]]
            if "bone" in track
            else objects[track["object"]]
        )
        target.rotation_mode = "XYZ"
        for frame, value in track["keys"]:
            prop = track.get("property", "rotation_euler")
            if prop == "rotation_euler":
                value = tuple(map(radians, value))
            elif prop != "location":
                raise ValueError(
                    "Only location and rotation_euler tracks are supported"
                )
            setattr(target, prop, value)
            target.keyframe_insert(data_path=prop, frame=frame)
            scene.frame_end = max(frame, scene.frame_end)
    scene.frame_set(1)
