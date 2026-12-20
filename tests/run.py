"""Run only in a disposable background process; tests reset the scene."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from forge import scene, validation, export, baking, studio


def sample():
    return {
        "parts": [
            dict(name="Panel", type="box", size=[2, 1, 1], material="steel", bevel=0.06)
        ]
    }


class Pipeline(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.out = Path(directory.name)

    def test_geometry_and_instance(self):
        spec = sample()
        spec["parts"].append(dict(name="Twin", instance="Panel", at=[3, 0, 0]))
        objects = scene.construct(spec)
        self.assertEqual(objects["Twin"].data, objects["Panel"].data)
        self.assertEqual(objects["Panel"].dimensions.x, 2)
        self.assertGreater(validation.inspect(objects)["triangles"], 24)

    def test_palette(self):
        obj = scene.construct(sample())["Panel"]
        shader = next(
            n
            for n in obj.active_material.node_tree.nodes
            if n.type == "BSDF_PRINCIPLED"
        )
        self.assertAlmostEqual(shader.inputs["Metallic"].default_value, 0.9)

    def test_studio(self):
        objects = scene.construct(sample())
        studio.setup(objects, {})
        self.assertEqual(bpy.context.scene.camera.data.type, "ORTHO")
        self.assertEqual(len(bpy.data.lights), 3)

    def test_validation(self):
        self.assertTrue(validation.inspect({})["errors"])
        objects = scene.construct(sample())
        objects["Panel"].data.materials.clear()
        objects["Panel"].scale.x = -1
        self.assertEqual(len(validation.inspect(objects, 1)["errors"]), 3)

    def test_normals(self):
        objects = scene.construct(sample())
        objects["Panel"].data.flip_normals()
        self.assertTrue(validation.inspect(objects, repair=True)["fixes"])
        self.assertFalse(validation.inspect(objects)["warnings"])

    def test_errors(self):
        spec = sample()
        spec["parts"][0]["type"] = "unknown"
        with self.assertRaisesRegex(ValueError, "Panel"):
            scene.construct(spec)
        with self.assertRaises(IOError):
            export.verify(self.out / "missing.png")
        with self.assertRaises(ValueError):
            export.write(self.out / "model.bad")

    def test_round_trip(self):
        scene.construct(sample())
        for fmt in ("glb", "gltf", "obj", "fbx", "blend"):
            self.assertGreater(export.write(self.out / f"model.{fmt}"), 16)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(self.out / "model.glb"))
        self.assertEqual(bpy.data.objects["Panel"].type, "MESH")
        objects = scene.construct(
            {"edit": {"Panel": {"at": [0, 3, 0], "material": "clay"}}},
            self.out / "model.blend",
        )
        self.assertEqual(objects["Panel"].location.y, 3)

    def test_bake(self):
        spec = sample()
        spec["materials"] = {"steel": dict(color="aaaaaa", noise=5, secondary="443322")}
        obj = scene.construct(spec)["Panel"]
        baking.bake(obj, self.out / "color.png", 64)
        self.assertGreater(export.verify(self.out / "color.png"), 32)

    def test_recipes(self):
        for path in sorted((ROOT / "examples").glob("*.json")):
            with self.subTest(path=path):
                spec = json.loads(path.read_text())
                objects = scene.construct(spec)
                report = validation.inspect(objects, spec["budget"], True)
                self.assertFalse(report["errors"], report)
                if "tracks" in spec:
                    before = objects["Eye1"].matrix_world.copy()
                    bpy.context.scene.frame_set(24)
                    self.assertNotEqual(before, objects["Eye1"].matrix_world)


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Pipeline)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise RuntimeError("BlenderForge tests failed")
