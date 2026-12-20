# Export

Set the top-level `formats` list or override it at the command line. Defaults: blend, glb, png.

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build.py -- examples/sword.json --out build/sword --formats blend glb gltf fbx obj png
```

- **BLEND** retains the editable scene, modifiers, rig and materials.
- **GLB** is binary glTF. Separate **glTF** requires its buffer and any image files beside the JSON. Modifiers are evaluated; check deformation and animation after importing.
- **FBX** uses Blender's bundled exporter where available. Check axes, rig and scale in the target engine.
- **OBJ** is a static mesh exchange. Include its MTL and texture files. It does not preserve a rig or animation.
- **PNG** renders the studio camera using Cycles on new scenes.

Use a fresh destination. Check the command exit status, report and actual files. The writer checks sizes, common binary signatures, glTF mesh and resource presence, and OBJ face records. These checks do not certify engine compatibility. Test in the receiving application before delivery.
