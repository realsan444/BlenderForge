# Contributing

Start with a minimal recipe or an issue describing the intended behaviour. Discuss breaking recipe changes before implementation. Branch from main and keep unrelated edits separate. Use descriptive commits and explain modelling decisions.

## Development loop

1. Follow docs/Installation.md. Use a disposable Blender session.
2. Implement reusable features in forge, not the command wrapper. Add docstrings and avoid new runtime dependencies. Format Python with Black.
3. Add a regression case to tests/run.py. Run the command in README.md and record actual output, OS and Blender version. If unavailable, explicitly mark the test unrun.
4. For changed recipes, edit scripts/examples.py, regenerate inputs, then rebuild only affected assets into a fresh folder. Inspect framing, topology, normals, materials, budget and export imports before replacing checked-in assets.
5. Update the relevant guide and changelog. Open a focused pull request with checks, limitations and provenance for new assets. Only include work you may license under MIT.

Maintainers: for a release, verify the tests and example reports from a clean checkout, bump forge.__version__, document compatibility, create a matching semantic version tag and package the tag with git archive. Never include local settings or private source files.
