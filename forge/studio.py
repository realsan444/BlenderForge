"""Frame evaluated bounds with a three-light orthographic studio."""

import bpy
from mathutils import Vector


def setup(objects, config):
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()
    points = [
        o.matrix_world @ Vector(v)
        for obj in objects.values()
        for o in [obj.evaluated_get(graph)]
        for v in o.bound_box
    ]
    low, high = (Vector(fn(axis) for axis in zip(*points)) for fn in (min, max))
    center = (low + high) / 2
    span = max(high - low)
    view = Vector(config.get("view", [5, -8, 4])).normalized()
    bpy.ops.object.camera_add(location=center + view * span * 3)
    cam = scene.camera = bpy.context.object
    rotation = (-view).to_track_quat("-Z", "Y")
    cam.rotation_euler = rotation.to_euler()
    cam.data.type = "ORTHO"
    cam.data.clip_end = max(100, span * 6)
    projected = [rotation.inverted() @ (v - center) for v in points]
    cam.data.ortho_scale = (
        max(max(abs(v.x), abs(v.y)) for v in projected)
        * 2
        * config.get("padding", 1.05)
    )
    for pos, power in [((-1, -1.3, 2), 105), ((1.4, -0.6, 1), 32), ((0, 1.5, 1.3), 80)]:
        direction = Vector(pos)
        bpy.ops.object.light_add(type="AREA", location=center + direction * span)
        light = bpy.context.object
        light.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
        light.data.energy, light.data.size = power * span**2, span * 1.15
    scene.world = bpy.data.worlds.new("Softbox")
    scene.world.color = (0.65, 0.68, 0.82)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = config.get("samples", 12)
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = config.get(
        "resolution", 1024
    )
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Khronos PBR Neutral"
