"""CLI entry point for Blender background mode and standalone bpy."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bpy
from forge import baking, export, scene, studio, validation


def run(args):
    spec = json.loads(args.spec.read_text(encoding="utf8"))
    formats = args.formats or spec.get("formats", ["blend", "glb", "png"])
    if not formats or set(formats) - export.FORMATS:
        raise ValueError(f"Expected formats from {sorted(export.FORMATS)}")
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if args.source and args.source.resolve() == (out / "model.blend").resolve():
        raise ValueError("Choose a different output folder to preserve the source")
    objects = scene.construct(spec, args.source.resolve() if args.source else None)
    report = validation.inspect(objects, spec.get("budget"), repair=not args.source)
    report.update(blender=bpy.app.version_string, files={})
    if "obj" in formats and spec.get("tracks"):
        report["warnings"].append("OBJ captures a static frame only")
    if any(
        isinstance(m, dict) and "noise" in m for m in spec.get("materials", {}).values()
    ):
        report["warnings"].append("Procedural shaders require baking for interchange")
    log = out / "report.json"
    try:
        if report["errors"]:
            raise ValueError("; ".join(report["errors"]))
        if args.inspect:
            return
        if not args.source or "studio" in spec or not bpy.context.scene.camera:
            studio.setup(objects, spec.get("studio", {}))
        for i, name in enumerate(spec.get("bake", [])):
            path = out / f"bake{i}.png"
            baking.bake(objects[name], path)
            report["files"][path.name] = export.verify(path)
        for fmt in formats:
            path = out / ("model." + fmt)
            report["files"][path.name] = export.write(path)
    except Exception as exc:
        if not report["errors"]:
            report["errors"].append(str(exc))
        raise
    finally:
        log.write_text(json.dumps(report, indent=2))
        print(log.read_text())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("spec", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--formats", nargs="+")
    parser.add_argument("--source", type=Path)
    parser.add_argument("--inspect", action="store_true")
    run(
        parser.parse_args(
            sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
        )
    )
