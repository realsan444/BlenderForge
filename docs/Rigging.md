# Rigging

The `bones` list creates a Blender armature. Supply head and tail in world coordinates, with a unique name and nonzero length. Parents must appear first. Assign each rigid part to only one bone.

```json
{"bones":[{"name":"Base","head":[0,0,0],"tail":[0,0,1],"parts":["Body"]},{"name":"Neck","parent":"Base","head":[0,0,1],"tail":[0,0,2],"parts":["Head"]}]}
```

Merge this block with parts named Body and Head. The bind step preserves their world transforms. See examples/rover.json for a complete articulated character. Rigid bone parenting works for modular characters and mechanical hinges, not continuous skinned anatomy. Weight painting and IK are not generated.
