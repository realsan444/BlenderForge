# Quick start

Run commands from the extracted repository root. Start with a complete recipe and change one feature at a time.

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/build.py -- examples/cottage.json --out build/cottage
```

Open `build/cottage/model.blend` in Blender. Compare the PNG to the GLB in your target viewer. Check `report.json` for triangle count, warnings, repairs, errors and verified output sizes. Use a new output directory for each run.

## Ask an agent

> Use BlenderForge to turn the cottage into a snow cabin. Keep the shape and warm windows, change the roof palette to ice blue, and deliver a Blender project and GLB under 35,000 triangles. Inspect the render before handing it over.

The coding agent interprets the request. The toolkit itself is a deterministic JSON-to-Blender pipeline, not an embedded language model.

## Edit an existing project

Save this as `paint.json` to recolour the robot's shell and add an editable decimation modifier.

```json
{"materials":{"coral":"ff6252"},"edit":{"Body":{"material":"coral","lod":0.8}}}
```

```bash
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/build.py -- paint.json --source assets/rover/model.blend --out build/coral
```

Edit keys are exact Blender mesh names. Supported properties are `at`, `material` and `lod`. Recolouring makes a local mesh copy and replaces all slots. A source project keeps its camera unless you specify studio settings. Use only trusted inputs. Existing scene lights, animation and other data may affect results.
