# Scene & lighting

A new recipe resets the scene. The studio frames evaluated mesh bounds with an orthographic camera, three area lights, a soft world, Cycles and a transparent PNG background.

```json
{"studio":{"view":[5,-8,4],"padding":1.1,"resolution":1024,"samples":12}}
```

Merge this block into a recipe. View is a nonzero direction from the centre toward the camera. Increase padding to zoom out. Resolution is the square image width. Try 512 and 4 samples while iterating, then inspect noise at delivery size. Change view to `[0,-1,0]` for a front elevation. The studio frames one pose; check extremes before rendering an animation manually.
