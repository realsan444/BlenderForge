# BlenderForge

**An open-source procedural 3D modelling toolkit for Blender and AI coding agents.**

BlenderForge is a Python-based toolkit designed to help developers and AI agents create, modify, validate and export 3D assets using Blender's Python API.

The goal is to make procedural 3D modelling more accessible, reusable and efficient.

## Features

Planned and developing capabilities:

- Procedural 3D geometry generation
- Stylised and low-poly modelling
- Organic shape generation
- Hard-surface modelling utilities
- Material and shader generation
- Scene and camera configuration
- Lighting utilities
- Character rigging and animation helpers
- Mesh validation
- GLB, GLTF, FBX and OBJ export support
- AI agent skill integration

Feature availability depends on the current implementation.

## Requirements

- Blender (supported versions will be documented)
- Python compatible with the selected Blender version
- Git

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/blenderforge.git
cd blenderforge
```

Install any documented dependencies:

```bash
pip install -r requirements.txt
```

Some functionality must be executed inside Blender's Python environment.

## Usage

Example Blender Python workflow:

```python
import bpy

# Create a basic example object
bpy.ops.mesh.primitive_uv_sphere_add(
    segments=32,
    ring_count=16,
    radius=1
)

obj = bpy.context.object
obj.name = "BlenderForge_Example"

# Smooth shading
bpy.ops.object.shade_smooth()
```

Run scripts through Blender's scripting workspace or command-line Python interface.

You can check some of the examples in the examples folder.

## Contributing

Contributions are welcome.

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before submitting a pull request.

## Roadmap

- [ ] Core geometry generation
- [ ] Reusable modelling utilities
- [ ] Material generation
- [ ] Scene generation
- [ ] Model validation
- [ ] Export utilities
- [ ] AI agent integration
- [ ] Automated testing
- [ ] More example projects
- [ ] Community contributions

Roadmap items are goals and should only be marked complete when implemented and verified.

## Licence

BlenderForge is distributed under the MIT License.

See [LICENSE](LICENSE) for details.

## Project status

This project is under active development. APIs, features and compatibility may change.

## Maintainer

Created and maintained by realsan444.

GitHub: https://github.com/realsan444

---

**BlenderForge — Making procedural 3D modelling more accessible.**
