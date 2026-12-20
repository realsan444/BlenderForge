"""Regenerate the checked-in JSON recipes with Python alone."""

import json
from math import cos, sin, radians
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1] / "examples"
rng = Random(42)
parts = []


def part(kind, material, at, size, rotation=(0, 0, 0), name=None, **kw):
    parts.append(
        dict(
            name=name or f"{material}.{len(parts):03}",
            type=kind,
            material=material,
            at=at,
            size=size,
            rotation=rotation,
            **kw,
        )
    )


def box(m, x, y, z, w, d, h, b=0.025, rot=(0, 0, 0)):
    part("box", m, (x, y, z), (w, d, h), rot, bevel=b)


def pebble(m, x, y, z, w, d, h):
    part("ico", m, (x, y, z), (w, d, h), (0, 0, rng.randrange(360)), detail=1)


def save(name, palette, **extra):
    data = dict(budget=120000, materials=palette, parts=parts, **extra)
    (ROOT / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n")
    parts.clear()


# Island, foundation and rendered plaster
box("earth", 0, 0, -0.32, 6.85, 5.95, 0.66, 0.24)
box("grass", 0, 0, 0.01, 7, 6.1, 0.34, 0.17)
box("stone", 0, 0.42, 0.38, 3.7, 3.13, 0.48, 0.08)
box("cream", 0, 0.42, 1.48, 3.54, 3.02, 2.08)
part(
    "mesh",
    "cream",
    (0, 0.42, 2.5),
    (1, 1, 1),
    vertices=[
        [-1.77, -1.51, 0],
        [1.77, -1.51, 0],
        [0, -1.51, 2],
        [-1.77, 1.51, 0],
        [1.77, 1.51, 0],
        [0, 1.51, 2],
    ],
    faces=[[0, 1, 2], [5, 4, 3], [0, 3, 4, 1], [2, 1, 4, 5], [0, 2, 5, 3]],
)
for x in [-1.74, 1.74]:
    for y in [-1.08, 1.92]:
        box("wood", x, y, 1.52, 0.19, 0.2, 2.23)
    box("wood", x, 0.42, 2.46, 0.23, 3.48, 0.21)
for y in [-1.12, 1.96]:
    box("wood", 0, y, 2.49, 3.65, 0.18, 0.17)
    for x in [-1.17, 1.17]:
        box("wood", x, y, 2.83, 0.14, 0.16, 0.62)
# Roof planes and courses of individually bevelled clay shingles
for side in [-1, 1]:
    tilt = side * 48
    box("wood", side * 1.02, 0.42, 3.4, 3.17, 3.97, 0.21, 0.04, (0, tilt, 0))
    for row in range(8):
        x = 1.98 - row * 0.253
        for col in range(9):
            box(
                rng.choice(["tile", "red", "tile", "apricot"]),
                side * x,
                -1.34 + col * 0.44,
                4.76 - x * 1.111,
                0.445,
                0.432,
                0.112,
                0.036,
                (0, tilt - side * 6, 0),
            )
    for y in [-1.61, 2.45]:
        box("oak", side * 1.05, y, 3.41, 3.22, 0.18, 0.24, 0.045, (0, tilt, 0))
    box("wood", side * 2.07, 0.42, 2.3, 0.19, 4.12, 0.22)
for i in range(10):
    box("red", 0, -1.46 + i * 0.416, 4.76, 0.34, 0.405, 0.23, 0.075)
box("brick", 0.92, 1.17, 4.29, 0.58, 0.63, 1.75, 0.05)
for i in range(4):
    box("tile", 0.92 + (-1) ** i * 0.11, 0.845, 3.98 + i * 0.26, 0.28, 0.06, 0.12)
box("cream", 0.92, 1.17, 5.08, 0.68, 0.72, 0.14)
box("wood", 0.92, 1.17, 5.23, 0.8, 0.83, 0.19, 0.04)
box("dark", 0.92, 1.17, 5.33, 0.5, 0.52, 0.03)
# Door, lintel, windows, shutters, flower boxes
box("wood", -0.64, -1.16, 1.28, 1.24, 0.21, 1.96, 0.06)
for i in range(5):
    box("teal", -1.04 + i * 0.2, -1.28, 1.21, 0.193, 0.1, 1.74)
for z in [0.66, 1.85]:
    box("mint", -0.64, -1.35, z, 1.03, 0.07, 0.105)
part("sphere", "gold", (-0.33, -1.43, 1.2), (0.16, 0.15, 0.16))
for i in range(2):
    box(
        "slate",
        -0.65,
        -1.48 - i * 0.32,
        0.33 - i * 0.1,
        1.45 + i * 0.16,
        0.46,
        0.23,
        0.05,
    )
for i in range(3):
    part(
        "cylinder",
        "slate",
        (-0.65 + i * 0.18, -2.18 - i * 0.32, 0.198),
        (0.73, 0.38, 0.09),
        (0, 0, -12 + i * 10),
        segments=8,
        bevel=0.026,
    )
for x, y, side in [(0.88, -1.15, False), (1.82, -0.32, True), (1.82, 1.07, True)]:

    def trim(m, u, v, z, w, d, h):
        if side:
            box(m, x + v, y + u, z, d, w, h)
        else:
            box(m, x + u, y - v, z, w, d, h)

    trim("oak", 0, 0, 1.5, 1.02, 0.17, 1.16)
    trim("window", 0, 0.09, 1.5, 0.83, 0.06, 0.94)
    trim("wood", 0, 0.14, 1.5, 0.065, 0.075, 1)
    trim("wood", 0, 0.14, 1.5, 0.86, 0.075, 0.069)
    trim("wood", 0, 0.14, 0.94, 1.19, 0.35, 0.13)
    trim("oak", 0, 0.23, 0.79, 1.02, 0.29, 0.25)
    for i in range(5):
        u = -0.4 + i * 0.2
        a, b = (x + 0.26, y + u) if side else (x + u, y - 0.26)
        pebble("leaf", a, b, 0.99, 0.31, 0.29, 0.35)
        pebble("pink" if i % 2 else "yellow", a, b, 1.13, 0.18, 0.17, 0.17)
for m, y, d in [("wood", -1.18, 0.99), ("window", -1.25, 0.75)]:
    part("cylinder", m, (0, y, 3.3), (d, d, 0.12), (90, 0, 0), segments=16, bevel=0.025)
box("oak", 0, -1.33, 3.3, 0.075, 0.07, 0.8)
box("oak", 0, -1.33, 3.3, 0.8, 0.07, 0.075)
# Faceted conifers, garden and fence
for x, y, h in [
    (-2.55, 1.8, 4.1),
    (-2.69, 0.22, 3),
    (-2.9, -1.2, 1.93),
    (2.66, 2.12, 3.6),
    (2.86, 0.97, 2.18),
]:
    box("wood", x, y, 0.64, 0.28, 0.28, 1)
    for i, m in enumerate(["pine", "fern", "leaf"]):
        w = h * (0.49 - i * 0.074)
        part(
            "cone",
            m,
            (x, y, 0.18 + h * (0.4 + i * 0.196)),
            (w, w, h * 0.45),
            (0, 0, i * 17),
            segments=8,
        )
for x in [-3.12, -2.45, -1.78, 1.67, 2.34, 3.01]:
    box("oak", x, -2.41, 0.63, 0.17, 0.18, 0.92)
    part("cone", "oak", (x, -2.41, 1.16), (0.24, 0.24, 0.2), (0, 0, 45), segments=4)
for x in [-2.45, 2.34]:
    for z in [0.52, 0.87]:
        box("honey", x, -2.39, z, 1.55, 0.14, 0.14)
for x, y in [
    (-1.7, -1.69),
    (1.34, -1.97),
    (2.4, -1.2),
    (2.79, -0.45),
    (-2.67, -1.95),
    (0.51, -1.7),
]:
    pebble("leaf", x, y, 0.42, 0.9, 0.87, 0.84)
    pebble("lime", x + 0.22, y - 0.21, 0.39, 0.66, 0.53, 0.64)
for i in range(62):
    x, y = rng.uniform(-3.18, 3.18), rng.uniform(-2.83, -1.68)
    if -1.42 < x < 0.21:
        continue
    if i % 5 == 0:
        pebble("slate", x, y, 0.23, 0.33, 0.32, 0.29)
    else:
        pebble("fern", x, y, 0.27, 0.14, 0.12, 0.33)
        pebble(rng.choice(["yellow", "pink", "cream"]), x, y, 0.43, 0.16, 0.16, 0.19)
save(
    "cottage",
    dict(
        wood="603327",
        oak="915033",
        honey="bb7441",
        cream="ffe4af",
        tile="dd5425",
        red="b83819",
        apricot="f47731",
        brick="ae4731",
        grass="99bb4b",
        earth="855639",
        stone="8b8183",
        slate="bbb4af",
        pine="185841",
        fern="248052",
        leaf="57a942",
        lime="96c932",
        teal="127079",
        mint="359694",
        window={"color": "ffbd55", "emission": 0.42},
        gold="ffb020",
        dark="361f25",
        pink="ff5480",
        yellow="ffd535",
    ),
    studio=dict(view=[5, -8, 4.25], padding=1.01),
)

# Pocket robot with articulated head and antenna
part("sphere", "violet", (0, 0, 1.18), (1.54, 1.2, 1.65), name="Body", taper=-0.23)
part("box", "snow", (0, 0, 2.4), (2.22, 1.53, 1.64), name="Head", bevel=0.52, steps=7)
part(
    "box", "ink", (0, -0.69, 2.41), (1.81, 0.38, 1.05), name="Mask", bevel=0.18, steps=6
)
for i in [-1, 1]:
    part("sphere", "neon", (0.44 * i, -0.89, 2.44), (0.2, 0.08, 0.43), name=f"Eye{i}")
    part("sphere", "snow", (0.88 * i, 0, 1.12), (0.46, 0.63, 1.03), (0, -18 * i, 0))
    part("sphere", "ink", (0.42 * i, -0.12, 0.35), (0.68, 0.92, 0.61))
parts.append(
    dict(
        type="strand",
        name="Wire",
        material="ink",
        points=[[0, 0, 3], [0.03, 0, 3.41], [0.37, 0, 3.79]],
        radius=0.055,
    )
)
part("sphere", "violet", (0.37, 0, 3.79), (0.39,) * 3, name="Tip")
save(
    "rover",
    dict(violet="7557ee", snow="edf4ff", ink="1a1831"),
    bones=[
        dict(
            name="Root",
            head=[0, 0, 0],
            tail=[0, 0, 1.62],
            parts=["Body", "snow.004", "ink.005", "snow.007", "ink.008"],
        ),
        dict(
            name="Neck",
            parent="Root",
            head=[0, 0, 1.62],
            tail=[0, 0, 2.8],
            parts=["Head", "Mask", "Eye-1", "Eye1", "Wire", "Tip"],
        ),
    ],
    tracks=[
        dict(bone="Neck", keys=[[1, [0, 0, 0]], [24, [0, 30, 8]], [48, [0, 0, 0]]])
    ],
)

box("leather", 0, 0, 0.76, 0.24, 0.26, 1.29, 0.06)
for i in range(6):
    part("cylinder", "brass", (0, 0, 0.25 + i * 0.19), (0.34, 0.34, 0.05), segments=10)
part("ico", "brass", (0, 0, 0.11), (0.52, 0.52, 0.48))
box("brass", 0, 0, 1.42, 1.73, 0.35, 0.26, 0.08)
part("ico", "gem", (0, -0.21, 1.42), (0.48, 0.28, 0.49))
part("cone", "steel", (0, 0, 2.98), (0.86, 0.28, 2.92), segments=4, top=0.73)
part("cone", "steel", (0, 0, 4.77), (0.628, 0.204, 0.67), segments=4)
box("gem", 0, -0.128, 2.76, 0.06, 0.033, 2.32, 0.01)
save(
    "sword",
    dict(
        leather="412039",
        brass={"color": "efa637", "metallic": 0.57},
        gem={"color": "38bdff", "emission": 0.45},
    ),
    studio=dict(view=[3, -8, 2]),
)
