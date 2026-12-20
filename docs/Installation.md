# Installation

Install Blender from [blender.org](https://www.blender.org/download/). BlenderForge uses the Python interpreter shipped with Blender. No add-on, cloud token or paid service is required.

## Check your runtime

```bash
blender --version
```

Tested with Blender 5.3.1 in background mode on Linux x64. Other Blender releases and platforms have not been verified. If Blender isn't on PATH, substitute the quoted path to your executable. On PowerShell use the call operator `&` before a quoted executable.

## Install the skill

Extract the release. Open a terminal inside the folder that contains SKILL.md. For Codex, copy that entire folder into your project as `.agents/skills/blenderforge/`. For other agents, follow their local skill discovery instructions or ask the agent to read SKILL.md. Grant access only to trusted projects and a writable output directory.

## Check the installation

```bash
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tests/run.py
```

This launches a disposable session, resets its scene and exercises the exporters and Cycles CPU bake. Do not run tests inside a working scene. Missing exporter errors usually mean that your Blender distribution omits a bundled extension.
