# Geometry

JSON recipes use metres, Z up and XYZ Euler angles in degrees. Each part has a unique `name`, a `type`, a `material`, and optional three-number vectors `at`, `rotation` and `size`. The default position and rotation are zero. Size defaults to unit factors and is applied to mesh data before rotation. The object origin is the primitive centre or the local origin of custom coordinates.

## Primitive library

- `box` — unit cube for panels, beams and armour. Add `bevel` in local units and `steps` (1–16) for edge finish.
- `sphere` — unit diameter UV sphere. Stretch with size for heads, eye shapes or limbs. `segments` defaults to 24 (3–512).
- `ico` — faceted sphere of diameter one, `detail` 1–6. Start at 1 for foliage.
- `cone` and `cylinder` — unit height and base diameter; cone `top` is the top-to-base diameter ratio. Four sides form a diamond section.
- `ring` — torus with major radius 0.4 and tube radius 0.1.
- `mesh` — supply local `vertices` and outward-wound `faces` of zero-based vertex indices.
- `strand` — a Bezier path converted to a capped mesh. Use at least two `points` with optional fourth radius multiplier, and a base `radius`.

```json
{"parts":[{"type":"strand","name":"Tail","material":"clay","radius":0.15,"points":[[0,0,0],[0.1,0.4,0.4],[0,0.8,0.5,0.2]]}]}
```

## Shape and reuse

Set `smooth` for smooth shading, `subdivision` (0–4) for Catmull-Clark smoothing, `taper` for Z-axis deformation and `lod` to the fraction of triangles to retain (0–1, excluding zero). Modifiers run in bevel, subdivision, taper, decimation order. For smooth organic transitions build connected rings as a custom mesh rather than overlapping spheres.

```json
{"parts":[{"name":"Post","type":"box","size":[0.2,0.2,2],"material":"steel"},{"name":"Twin","instance":"Post","at":[2,0,0]}]}
```

An instance references an earlier name, shares its mesh and copies its modifiers. Set only name, instance, at and rotation. Exporters may expand instances. For scripted patterns read scripts/examples.py. Regenerate the bundled recipes with `python3 scripts/examples.py` from a clean checkout.
