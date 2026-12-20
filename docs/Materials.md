# Materials

The top-level `materials` dictionary maps names to six-digit sRGB hex strings or Principled BSDF settings. Available presets are `clay`, `steel`, `glass` (alpha transparency) and `neon`. Override them by name.

```json
{
  "materials": {
    "paint":"ee5522",
    "metal":{"color":"acaabb","metallic":0.92,"roughness":0.25},
    "mist":{"color":"80cfff","alpha":0.45,"emission":0.15},
    "marble":{"color":"ffffff","noise":6,"secondary":"344557"}
  },
  "parts":[{"name":"Tile","type":"box","material":"marble"}],
  "bake":["Tile"]
}
```

Metallic, roughness and alpha range from 0 to 1. Emission sets shader strength. Noise is the procedural texture scale. For portability, `bake` lists single-material object names to bake as 512px Cycles diffuse colour maps. The baker uses existing UVs or smart-projects missing ones, creates independent data, connects a packed image and writes a PNG. Use for nonmetallic opaque diffuse surfaces only. It does not bake roughness, metallic, emission or normals. Inspect UV seams and padding in the target renderer.
