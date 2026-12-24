"""Farmion's corn maze with 404 cut through it at night: the picture of the page shown where there is none (404.html).

    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P tools/art/maze404.py -- [draft] [path to aVoxelFarm]

Built out of the game's own voxel models (corn, lanterns, the farmer), which are only read. It renders on the graphics card into
tools/art/farmion/: maze-404.jpg for a wide screen, with calm room at the left for the words, and maze-404-tall.jpg for a phone.
`draft` renders both small and rough. tools/art/farmion.py then writes the pictures the site uses.
"""
import json
import math
import random
import struct
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DRAFT = "draft" in ARGS
GAME = Path(next((a for a in ARGS if a != "draft"), ROOT.parent / "aVoxelFarm"))
OBJECTS = GAME / "Content/VoxelFarm/Objects"
OUT = ROOT / "tools/art/farmion"

# One letter is one plot of corn (2 x 2 blocks, a length of 1 here); X is path. The bars are three plots deep: corn stands 1.5 high
# and hides the near part of whatever lies behind it.
FOUR = ["XX..XX"] * 4 + ["XXXXXX"] * 3 + ["....XX"] * 4
NOUGHT = ["XXXXXX"] * 3 + ["XX..XX"] * 5 + ["XXXXXX"] * 3
GAP = 2


def varint(b, p):
    n = shift = 0
    while True:
        c = b[p]
        p += 1
        n |= (c & 127) << shift
        shift += 7
        if c < 128:
            return n, p


def voxels(path, frame):
    """One frame of a .vxa: its cells as [z, y, x] palette numbers, its palette (sRGB, 0 to 1), and blocks per voxel."""
    b = path.read_bytes()
    p, palette, meta, frames = 12, None, None, []
    while p + 12 <= len(b):
        kind, size = b[p:p + 4], struct.unpack("<Q", b[p + 4:p + 12])[0]
        d = b[p + 12:p + 12 + size]
        p += 12 + size
        if kind == b"META":
            meta = json.loads(d)
        elif kind == b"PALT":
            palette = np.frombuffer(d[1:1 + d[0] * 5], np.uint8).reshape(-1, 5)[:, :3] / 255
        elif kind == b"FRAM":
            frames.append(d)
    d, q, dims = frames[frame], 2, []
    for _ in range(3):
        n, q = varint(d, q)
        dims.append(n)
    total, q = varint(d, q)
    counts, values, done = [], [], 0
    while done < total:
        n, q = varint(d, q)
        v, q = varint(d, q)
        counts.append(n)
        values.append(v)
        done += n
    return np.repeat(values, counts).reshape(dims[2], dims[1], dims[0]), palette, 1 / meta["microPerBlock"]


def linear(c):
    c = np.asarray(c, float)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def material(name, glow=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes
    skin = n["Principled BSDF"]
    skin.inputs["Roughness"].default_value = .75
    skin.inputs["Specular IOR Level"].default_value = .25
    col = n.new("ShaderNodeAttribute")
    col.attribute_name = "Col"
    m.node_tree.links.new(col.outputs["Color"], skin.inputs["Base Color"])
    if glow:
        m.node_tree.links.new(col.outputs["Color"], skin.inputs["Emission Color"])
        skin.inputs["Emission Strength"].default_value = glow
    return m


def model(name, path, frame=0, glows=None, boxed=False):
    """A mesh of the faces that show, standing on the ground, two blocks to a length of 1, centred on itself or (`boxed`) on its box."""
    cells, palette, step = voxels(path, frame)
    pad = np.pad(cells, 1)
    quads, colours = [], []
    corners = {(1, 0, 0): [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], (-1, 0, 0): [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)],
               (0, 1, 0): [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)], (0, -1, 0): [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)],
               (0, 0, 1): [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], (0, 0, -1): [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)]}
    for (dx, dy, dz), face in corners.items():
        beside = np.roll(pad, (-dz, -dy, -dx), (0, 1, 2))[1:-1, 1:-1, 1:-1]
        z, y, x = np.nonzero((cells > 0) & (beside == 0))
        quads.append(np.stack([x, y, z], 1)[:, None, :] + np.array(face)[None])
        colours.append(cells[z, y, x])
    quads, colours = np.concatenate(quads).astype(float), np.concatenate(colours)
    solid = np.nonzero(cells)
    middle = [(solid[2].min() + solid[2].max() + 1) / 2, (solid[1].min() + solid[1].max() + 1) / 2, solid[0].min()]
    if boxed:
        middle[:2] = cells.shape[2] / 2, cells.shape[1] / 2
    points = (quads - middle).reshape(-1, 3) * step / 2
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points.tolist(), [], np.arange(len(points)).reshape(-1, 4).tolist())
    layer = mesh.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    rgba = np.ones((len(points), 4))
    rgba[:, :3] = np.repeat(linear(palette)[colours - 1], 4, 0)
    layer.data.foreach_set("color", rgba.ravel())
    mesh.materials.append(material(name))
    if glows:
        mesh.materials.append(material(name + " glow", 2.2))
        lit = np.array([sum(abs(palette[c - 1] * 255 - g)) < 60 for c in range(1, len(palette) + 1) for g in [np.array(glows)]])
        mesh.polygons.foreach_set("material_index", lit[colours - 1].astype(np.int32))
    print(f"{name}: {len(colours)} faces, {cells.shape[::-1]}")
    return mesh


def put(mesh, x, y, turn=0.0, size=1.0, z=0.0):
    o = bpy.data.objects.new(mesh.name, mesh)
    o.location, o.rotation_euler, o.scale = (x, y, z), (0, 0, turn), (size,) * 3
    bpy.context.collection.objects.link(o)
    return o


def light(x, y, z, power, colour, radius=.25):
    d = bpy.data.lights.new("lantern", "POINT")
    d.energy, d.color, d.shadow_soft_size = power, colour, radius
    o = bpy.data.objects.new("lantern", d)
    o.location = (x, y, z)
    bpy.context.collection.objects.link(o)


bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(404)
rows = [("." * GAP).join(r) for r in zip(FOUR, NOUGHT, FOUR)]
wide, deep = len(rows[0]), len(rows)
path = {(c - (wide - 1) / 2, (deep - 1) / 2 - r) for r, line in enumerate(rows) for c, ch in enumerate(line) if ch == "X"}

# ---- the ground: small squares, pale on the path, dark under the corn, and gold where straw lies along the path's edge
X, Y = range(-48, 34), range(-24, 36)
half = (wide - 1) / 2 % 1, (deep - 1) / 2 % 1
kinds = {"soil": (.17, .085, .045), "path": (.74, .53, .29), "straw": (.86, .62, .16)}
points, shades, high = [], [], []
for i in X:
    for j in Y:
        x, y = i + half[0], j + half[1]
        on = (x, y) in path
        SMALL = 10 if on else 3  # squares to a plot
        for u in range(SMALL):
            for v in range(SMALL):
                a, b, s = x - .5 + u / SMALL, y - .5 + v / SMALL, 1 / SMALL
                edge = on and ((u < 2 and (x - 1, y) not in path) or (u > SMALL - 3 and (x + 1, y) not in path) or
                               (v < 2 and (x, y - 1) not in path) or (v > SMALL - 3 and (x, y + 1) not in path))
                kind = "straw" if edge and random.random() < .85 else "path" if on else "soil"
                patch = 1 + .10 * math.sin(a * 1.7 + 3 * math.sin(b * .9)) if kind == "path" else 1
                points += [(a, b, 0), (a + s, b, 0), (a + s, b + s, 0), (a, b + s, 0)]
                shades += [np.append(linear(kinds[kind]) * patch * random.uniform(.84, 1.12), 1)] * 4
mesh = bpy.data.meshes.new("ground")
mesh.from_pydata(points, [], np.arange(len(points)).reshape(-1, 4).tolist())
mesh.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.array(shades).ravel())
mesh.materials.append(material("ground"))
put(mesh, 0, 0)

# ---- the corn, everywhere but on the path
corn = model("corn", OBJECTS / "Crops/corn_plant.vxa", 5, boxed=True)
for i in X:
    for j in Y:
        x, y = i + half[0], j + half[1]
        if (x, y) not in path:
            put(corn, x, y, random.randrange(4) * math.pi / 2, random.uniform(.94, 1.06))

# ---- what makes the numbers glow: a little light over every plot of path, and lanterns with a pool of it each
GOLD = (1, .74, .36)
FACING = math.pi + .35
decor = OBJECTS / "Buildings/Decorations/DecoKit"
lantern = model("lantern", decor / "deco_lantern_pumpkins.vxa", 0, (255, 220, 80))
left, top = -(wide - 1) / 2, (deep - 1) / 2
LANTERNS = [(0, 1), (1, 5.6), (4.6, 1), (4.4, 9.6), (8.5, 1.3), (12.8, 4.2), (8.4, 9.2), (16.2, 5.6), (20.8, .7), (20.6, 9.4)]
for x, y in path:
    if all(math.dist((x, y), (left + a, top - b)) > .95 for a, b in LANTERNS):  # none inside a lantern
        light(x, y, 1.3, 21, GOLD)
for x, y in LANTERNS:
    put(lantern, left + x, top - y, random.uniform(-.4, .4), 1.35)
    light(left + x, top - y - .9, 1.9, 50, GOLD)
for part, z in ("", 0), ("_head", 37 / 25 / 2):  # his head is a model of its own, set on a body 37 voxels high
    put(model("farmer" + part, OBJECTS / f"Characters/farming_character_straw_hat{part}.vxa", boxed=True), left + 11.4, top - 9.0, FACING, 2.0, z * 2.0)
put(model("signpost", decor / "deco_farm_signpost.vxa"), left + 12.9, top - 8.6, -.15, 1.5)

# ---- the night: a blue sky and a low moon from the upper left
world = bpy.data.worlds.new("night")
bpy.context.scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (.07, .11, .30, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = .9
moon = bpy.data.lights.new("moon", "SUN")
moon.energy, moon.color, moon.angle = 1.5, (.62, .76, 1), .03
o = bpy.data.objects.new("moon", moon)
o.rotation_euler = (math.radians(42), 0, math.radians(-140))
bpy.context.collection.objects.link(o)

# ---- the pictures
scene = bpy.context.scene
scene.render.engine = "CYCLES"
cards = bpy.context.preferences.addons["cycles"].preferences
cards.compute_device_type = "OPTIX"
cards.get_devices()
for d in cards.devices:
    d.use = d.type == "OPTIX"
if not any(d.use for d in cards.devices):
    raise SystemExit("no graphics card to render on")
scene.cycles.device = "GPU"
scene.cycles.samples = 24 if DRAFT else 192
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPTIX"
scene.cycles.max_bounces = 4
scene.view_settings.view_transform = "Khronos PBR Neutral"
scene.view_settings.exposure = 0
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 90
PITCH = math.radians(56)


def shoot(name, size, across, at, up):
    """`across`: plots seen from side to side at the numbers. `at`, `up`: where their middle lies in the picture, from the left and top."""
    cam = bpy.data.cameras.new(name)
    cam.lens, cam.sensor_width, cam.sensor_fit = 60, 36, "HORIZONTAL"
    far = across * cam.lens / cam.sensor_width
    o = bpy.data.objects.new(name, cam)
    o.location = (0, -far * math.cos(PITCH), far * math.sin(PITCH))
    o.rotation_euler = (math.pi / 2 - PITCH, 0, 0)
    cam.shift_x, cam.shift_y = .5 - at, (up - .5) * size[1] / size[0]
    cam.clip_end = 500
    bpy.context.collection.objects.link(o)
    scene.camera = o
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.resolution_percentage = 50 if DRAFT else 100
    scene.render.filepath = str(OUT / f"{name}{'-draft' if DRAFT else ''}.jpg")
    bpy.ops.render.render(write_still=True)


shoot("maze-404", (1920, 1080), 37, .675, .5)
shoot("maze-404-tall", (1080, 1440), 25, .5, .47)
