# Validation

Use `--inspect` to construct and check without saving a project or exporting. Generated meshes can be repaired in memory; source-project inspection validates copies without repairing the original.

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build.py -- examples/rover.json --out build/check --inspect
```

## Reading report.json

- **Errors:** empty mesh sets, missing material assignments, nonpositive scale, empty or non-finite evaluated geometry and excessive triangle counts. Fix the named part and rebuild.
- **Warnings:** non-manifold edges, disconnected components within a mesh, unapplied scale, suspect normals and some export limitations. Decide whether each is intentional.
- **Fixes:** Blender mesh validation repairs and normal recalculation on single-component closed generated meshes.

Set top-level `budget` to the maximum evaluated triangles including linked copies. The checker examines the current pose, not all frames. It cannot infer intent across separate objects, guarantee collision-free geometry or identify every shading problem. Construction failures may occur before report creation; inspect the terminal traceback and exit code first.

## Independent file checks

For a completed build, run the verifier in another disposable process. Pass one or more trusted output folders:

```bash
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/verify.py -- assets/cottage assets/rover assets/sword
```

It compares file sizes and signatures against report.json, loads PNGs, reopens Blender projects, and reimports GLB, glTF, OBJ or FBX files. It counts evaluated triangles, excluding armature display widgets. A mismatch fails the command. Some modifiers, visibility settings or importer conversions can legitimately change totals; investigate rather than silently accepting a mismatch. Matching counts cannot verify visual appearance, animation fidelity, textures or target-engine behaviour. Never open untrusted content as a test.
