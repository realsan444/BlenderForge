# Animation

Use `tracks` for local transforms on an `object` or a `bone` in the generated rig. Each key is a frame and an XYZ vector. Properties are `rotation_euler` (degrees, default) and `location` (local units).

```json
{"tracks":[{"bone":"Neck","keys":[[1,[0,0,0]],[24,[0,30,8]],[48,[0,0,0]]]}]}
```

The timeline ends at the last key. Playback uses Blender's default interpolation. This example matches the rover project. Inspect frame 24 for clearance. The PNG is a still, not a video. Export animations with glTF or FBX and check the imported animation in the destination tool.
