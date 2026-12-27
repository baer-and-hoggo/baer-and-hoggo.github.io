"""Farmion's picture on the home page: a sunny day on the farm, with two farmers, the red tractor and the animals.

    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P tools/art/farmion_home.py -- [draft] [wide|tall] [path to aVoxelFarm]

The farmers, animals, tractor, crops and buildings are the game's own models, only read from aVoxelFarm. The land, the woods
and the clouds are made here. It renders on the graphics card into tools/art/farmion/: home.jpg for a wide screen, with calm
room at the left for the words, and home-tall.jpg for a phone, with that room at the top. farmion_home_web.py then writes the
pictures the site uses. `draft` renders small and rough.
"""
import json
import math
import random
import struct
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DRAFT = "draft" in ARGS
SHOTS = [a for a in ARGS if a in ("wide", "tall")] or ["wide", "tall"]
GAME = Path(next((a for a in ARGS if a not in ("draft", "wide", "tall")), ROOT.parent / "aVoxelFarm"))
OBJECTS = GAME / "Content/VoxelFarm/Objects"
OUT = HERE / "farmion"
sys.path[:0] = [str(HERE), str(GAME / "Tools/FieldDayAnimals")]
import farmhand  # noqa: E402

farmhand.kit(GAME)
from equipment.shape import Model, ink  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
rng = random.Random(7)
HAZE = (.50, .74, .95)
UP = Vector((0, 0, 1))


# ---- meshes and materials

def linear(c):
    c = np.asarray(c, float)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def rgb(text):
    return linear(np.array([int(text[i:i + 2], 16) for i in (0, 2, 4)]) / 255)


def material(name, glow=0., haze=1., rough=.72):
    """The colours painted on the mesh, fading into the air with distance."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    n, skin = t.nodes, t.nodes["Principled BSDF"]
    skin.inputs["Roughness"].default_value = rough
    skin.inputs["Specular IOR Level"].default_value = .2
    col = n.new("ShaderNodeAttribute")
    col.attribute_name = "Col"
    t.links.new(col.outputs["Color"], skin.inputs["Base Color"])
    if glow:
        t.links.new(col.outputs["Color"], skin.inputs["Emission Color"])
        skin.inputs["Emission Strength"].default_value = glow
    if haze:
        eye, part, air, both = n.new("ShaderNodeCameraData"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeEmission"), n.new("ShaderNodeMixShader")
        part.inputs["From Min"].default_value, part.inputs["From Max"].default_value = 25, 330
        part.inputs["To Max"].default_value = .72 * haze
        air.inputs["Color"].default_value = (*HAZE, 1)
        air.inputs["Strength"].default_value = .95
        t.links.new(eye.outputs["View Distance"], part.inputs["Value"])
        t.links.new(part.outputs["Result"], both.inputs["Fac"])
        t.links.new(skin.outputs["BSDF"], both.inputs[1])
        t.links.new(air.outputs["Emission"], both.inputs[2])
        t.links.new(both.outputs["Shader"], n["Material Output"].inputs["Surface"])
    return m


PAINT, LIT, GLOSS = material("paint"), material("lit", 1.2), material("gloss", rough=.34)
FAR = material("far", haze=.62)
CLOUD, CLOTH = material("cloud", .20, .35, 1.), material("cloth", haze=0, rough=.8)


def painted(mesh, colours):
    """One colour for each corner of the mesh."""
    rgba = np.ones((len(colours), 4))
    rgba[:, :3] = colours
    mesh.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", rgba.ravel())
    return mesh


def built(name, points, faces, colours, finish=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    painted(mesh, np.array(colours))
    mesh.materials.append(finish or PAINT)
    return mesh


def shaped(name, m, finish=None):
    """A model of the game's animal kit, in metres."""
    points, faces, colours = [], [], []
    for polygon, _, colour in m.faces:
        faces.append(list(range(len(points), len(points) + len(polygon)))[::-1])
        points += [(x / 100, -y / 100, z / 100) for x, y, z in polygon]
        colours += [linear(np.array(colour.rgb) / 255)] * len(polygon)
    return built(name, points, faces, colours, finish)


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
    """One frame of a .vxa: its cells as [z, y, x] palette numbers, its palette (sRGB, 0 to 1), and metres per voxel."""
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


def voxel(path, frame=0):
    """A voxel model of the game's: the faces that show, standing on the ground, centred, a block to a metre."""
    cells, palette, step = voxels(OBJECTS / f"{path}.vxa", frame)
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
    points = (quads - middle).reshape(-1, 3) * step
    return built(path, points.tolist(), np.arange(len(points)).reshape(-1, 4).tolist(), np.repeat(linear(palette)[colours - 1], 4, 0))


ENAMEL = {2: (.88, .16, .10), 3: (.60, .10, .08)}  # the red the tractor comes in


def stylized(path, finish=None):
    """One of the game's stylized meshes, in metres, its nose to +Y as the file has it."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(GAME / "Tools" / f"{path}.glb"), merge_vertices=False)
    new = [o for o in bpy.data.objects if o not in before]
    o = next(o for o in new if o.type == "MESH")
    mesh = o.data
    mesh.transform(o.matrix_world)
    source = mesh.color_attributes.active_color
    rows = np.array([c.color[:3] for c in source.data])
    if source.domain == "POINT":
        rows = rows[np.array([l.vertex_index for l in mesh.loops])]
    names = [m.name for m in mesh.materials]
    if any("Palette" in n for n in names):  # the player's own paint
        layer = mesh.uv_layers[1].data
        for p in mesh.polygons:
            if "Palette" in names[p.material_index]:
                for i in p.loop_indices:
                    rows[i] *= linear(ENAMEL[round(layer[i].uv[0])])
    while mesh.color_attributes:
        mesh.color_attributes.remove(mesh.color_attributes[0])
    painted(mesh, rows)
    mesh.materials.clear()
    mesh.materials.append(finish or PAINT)
    for n in new:
        bpy.data.objects.remove(n)
    return mesh


def box(mesh):
    p = np.array([v.co for v in mesh.vertices])
    return p.min(0), p.max(0)


def centred(mesh):
    lo, hi = box(mesh)
    mesh.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))
    return mesh


def put(mesh, x, y, turn=0., size=1., z=None, lift=0., tilt=0., roll=0.):
    """On the land at x, y, unless it is given a height."""
    o = bpy.data.objects.new(mesh.name, mesh)
    o.location = x, y, (land(x, y) if z is None else z) + lift
    o.rotation_euler, o.scale = (tilt, roll, turn), (size,) * 3 if isinstance(size, (int, float)) else size
    bpy.context.collection.objects.link(o)
    return o


def smooth(a, b, v):
    t = max(0., min(1., (v - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---- the land

ROAD = (-.95, 2.75)
FIELD = (3.9, 34.)
BEDS = ["tulip:4", "lavender", "tulip:1", "marigold", "tulip:2", "peony", "tulip:3", "lavender", "tulip:0", "daisy"]


def edge(x, side):
    """The road's own edge wanders a little."""
    return ROAD[side] + .13 * math.sin(x * 1.1 + side * 2) + .07 * math.sin(x * 2.7 + side)


def land(x, y):
    h = .05 * math.sin(x * .7 + y * .4) * smooth(26, 40, y)
    h += 30 * smooth(62, 175, y) * (.62 + .30 * math.sin(x * .021 + 1.1) + .16 * math.sin(x * .053 + 4)) * (1 - .45 * math.exp(-((x - 6) / 34) ** 2))
    h += 1.6 * smooth(38, 70, y) * math.sin(x * .06 + y * .05)
    dirt = smooth(-.25, .15, min(y - edge(x, 0), edge(x, 1) - y))
    return h - .05 * dirt - .02 * dirt * math.sin(y * 9) ** 2


def ground():
    xs = np.concatenate([np.arange(-240, -9, 5.), np.arange(-9, 7, .17), np.arange(7, 201, 5.)])
    ys = np.concatenate([np.arange(-3.2, 4.4, .17), np.arange(4.4, 40, 1.1), np.arange(40, 176, 4.)])
    points, faces, colours, index = [], [], [], {}
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            near = .3 if -9 < x < 7 and y < 4.4 else .9
            a, b = x + rng.uniform(-.17, .17) * near, y + rng.uniform(-.17, .17) * near
            index[i, j] = len(points)
            points.append((a, b, land(a, b)))
    grass = [rgb(c) for c in ("6db42f", "7bbf35", "62a72d", "86c63d")]
    dirt = [rgb(c) for c in ("b07b47", "b37e4a", "ad7844", "b6814d")]
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            a, b, c, d = index[i, j], index[i + 1, j], index[i + 1, j + 1], index[i, j + 1]
            for tri in (((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d))):
                x, y = (sum(points[k][n] for k in tri) / 3 for n in (0, 1))
                if edge(x, 0) < y < edge(x, 1):
                    track = min(abs(y - 1.62), abs(y - .42))
                    shade = dirt[rng.randrange(4)] * (.88 if track < .15 else 1)
                elif FIELD[0] - .2 < y < FIELD[1]:
                    shade = rgb("5d7a34")
                else:
                    patch = rng.randrange(4) if y < 4.4 else hash((round(x / 6), round(y / 5))) % 4
                    shade = grass[patch] * (1 - .22 * smooth(60, 160, y))
                faces.append(tri)
                colours += [shade * rng.uniform(.975, 1.02)] * 3
    put(built("land", points, faces, colours), 0, 0, z=0)


def mountains(y, deep, height, seed, rock, snow, across=520, step=9.):
    """A far range, faceted, with snow on its tops and shoulders."""
    r = np.random.default_rng(seed)
    xs, ys = np.arange(-across, across + 1, step), np.linspace(0, 1, 13)
    gx, gy = np.meshgrid(xs, ys)
    tall = np.zeros_like(gx)
    for size, share in ((150, .52), (64, .28), (27, .14), (12, .06)):  # sharp crests, ever smaller
        n = r.random((int(deep / size) + 4, int(2 * across / size) + 4))
        u, v = (gx + across) / size, gy * deep / size
        i, j, fu, fv = u.astype(int), v.astype(int), u % 1, v % 1
        value = (n[j, i] * (1 - fu) + n[j, i + 1] * fu) * (1 - fv) + (n[j + 1, i] * (1 - fu) + n[j + 1, i + 1] * fu) * fv
        tall += share * (1 - abs(2 * value - 1))
    tall = height * tall * np.sin(np.pi * np.clip(gy * .62, 0, 1)) ** .9 * 1.25
    points = np.stack([gx + r.uniform(-.3, .3, gx.shape) * step, y + gy * deep + r.uniform(-.3, .3, gx.shape) * deep / 13, tall - 2], -1).reshape(-1, 3)
    faces, colours, w = [], [], len(xs)
    base, white = rgb(rock), rgb("f6faff")
    for j in range(len(ys) - 1):
        for i in range(w - 1):
            a, b, c, d = j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i
            for tri in (((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d))):
                p, q, t = points[list(tri)]
                n = np.cross(q - p, t - p)
                flat = abs(n[2]) / np.linalg.norm(n)
                high = (p[2] + q[2] + t[2]) / 3 / height
                faces.append(tri)
                colours += [(white if high + .30 * (flat - .6) > snow else base) * r.uniform(.90, 1.06)] * 3
    put(built("mountains", points.tolist(), faces, colours, FAR), 0, 0, z=0)


ground()
mountains(290, 170, 74, 5, "6d7b98", .60)

# ---- the flower fields, in long rows away from us

FLOWERS = {}


def flower(kind):
    if kind not in FLOWERS:
        folder = {"marigold": "MarigoldTile/marigold_tile", "tulip": "TulipTile/tulip_tile", "lavender": "LavenderTile/lavender_tile",
                  "peony": "PeonyTile/peony_tile", "daisy": "DaisyTile/daisy_tile", "poppy": "PoppyTile/poppy_tile", "wildflower": "WildflowerTile/wildflower_tile"}[kind.split(":")[0]]
        FLOWERS[kind] = centred(voxel(f"Crops/Flowers/{folder}", 5))
        if ":" in kind:  # a row of one colour: the blooms, which are not green, take it
            tint = [rgb(c) for c in ("ee3b2f", "ffc928", "ff7fb2", "ff8a2b", "b25be0")][int(kind[-1])]
            data = FLOWERS[kind].color_attributes["Col"].data
            row = np.empty(len(data) * 4)
            data.foreach_get("color", row)
            row = row.reshape(-1, 4)
            bloom = row[:, 0] > row[:, 1] * 1.02
            light = row[bloom, :3].max(1)
            row[bloom, :3] = tint * np.clip(.55 + .55 * light / max(light.max(), 1e-6), 0, 1.1)[:, None]
            data.foreach_set("color", row.ravel())
    return FLOWERS[kind]


SLANT = -.10  # the rows lean a little
for k in range(-30, 22):
    kind = BEDS[k % len(BEDS)]
    for j in range(int(FIELD[1] - FIELD[0])):
        for half in (-.42, .42):
            y = FIELD[0] + .5 + j
            x = k * 2.05 + half + SLANT * (y - 4) + .4
            if -9 - y * .80 < x < 7 + y * .56:
                put(flower(kind), x + rng.uniform(-.04, .04), y, rng.randrange(4) * math.pi / 2, .92 * rng.uniform(.94, 1.06))

# ---- the buildings behind them

MOVING = {}


def windmill(x, y, turn, size):
    MOVING["mill"] = [put(voxel("Buildings/Decorations/DecoKit/deco_dutch_windmill"), x, y, turn, size), None]
    sails = voxel("Buildings/Decorations/DecoKit/deco_dutch_windmill_sails")
    lo, hi = box(sails)
    sails.transform(Matrix.Translation((0, 0, -(lo[2] + hi[2]) / 2)))
    out = Matrix.Rotation(turn, 3, "Z") @ Vector((0, -1, 0)) * 3.8 * .74 * size
    MOVING["mill"][1] = o = put(sails, x + out.x, y + out.y, turn, size, z=land(x, y) + 7.05 * size)
    o.rotation_euler = (0, .42, turn)


HOUSE, MILL, BARN = ((5.6, 48.), (20.6, 46.), (-14.2, 52.))
HOUSE_TALL, MILL_TALL = (-3.6, 50.), (7.1, 48.)  # a phone sees a narrow strip of the land, so they move into it
MOVING["house"] = [put(voxel("Buildings/PlayerHousing/player_house"), *HOUSE, .16, 1.3)]
windmill(*MILL, -.34, 1.12)
put(voxel("Buildings/barn_red_5x8"), *BARN, .30, 1.3)
put(voxel("Buildings/silo"), BARN[0] - 8, BARN[1] + 3, .2, 1.25)
picket = voxel("Buildings/Fences/fence_white_picket")
for i in range(-30, 20):
    put(picket, i * 1.9, FIELD[1] + 1.2, 0, 1)

# ---- the tractor and who drives it

EQUIPMENT = "soft_voxel_character/equipment/generated/SM_FieldDay_"
BODY = .78  # the game draws the tractor at this size, next to a farmer of 1
WHERE, HEADING = Vector((1.95, 1.05, -.035)), -.60
rig = Matrix.Translation(WHERE) @ Matrix.Rotation(HEADING, 4, "Z")
model = rig @ Matrix.Scale(BODY, 4) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((-1, 1.5, 0))  # its own metres: x across, -y back


def bolt(mesh, x, y, z, turn=None):
    o = bpy.data.objects.new(mesh.name, mesh)
    p = Matrix.Translation(Vector((x, -y, z)))
    if turn is None:
        o.matrix_world = model @ p
    else:
        lo, hi = box(mesh)
        o.matrix_world = model @ p @ turn @ Matrix.Translation(-(Vector(lo) + Vector(hi)) / 2)
    bpy.context.collection.objects.link(o)
    return o


body, front, rear, wheel = (stylized(EQUIPMENT + n, GLOSS) for n in ("tractor_voxel", "tractor_red_front_wheel", "tractor_red_rear_wheel", "tractor_voxel_steering"))
bolt(body, 0, 0, 0)
for x in (.3, 1.7):
    bolt(front, x, .80, .38, Matrix.Rotation(.3, 4, "X"))
    bolt(rear, x, 2.16, .60, Matrix.Rotation(.2, 4, "X"))
lean = Matrix.Rotation(math.radians(-20), 4, "X")
column = Vector((1, -1.61, 1.49 + .06 / BODY))
o = bpy.data.objects.new("wheel", wheel)
o.matrix_world = model @ Matrix.Translation(column) @ lean
bpy.context.collection.objects.link(o)

SQUASH = Vector((.88, .84, 1.))  # the driver sits a little smaller, as in the game
seat = model @ Vector((1, -1.90, 1.21))
seat += rig.to_3x3() @ Vector((0, .05, .065))
rest = farmhand.REST["pelvis"]
cab = Matrix.Translation(seat) @ Matrix.Rotation(HEADING, 4, "Z") @ Matrix.Diagonal((*SQUASH, 1)) @ Matrix.Translation(-rest)


def in_cab(p):
    """A place on the tractor, in the driver's own frame."""
    return cab.inverted() @ (model @ Vector(p))


drive = farmhand.Pose()
drive.local.update(pelvis=farmhand.turned(farmhand.X, -3), spine=farmhand.turned(farmhand.X, 4), chest=farmhand.turned(farmhand.X, 2) @ farmhand.turned(farmhand.Z, 6))
for side, s in (("r", -1), ("l", 1)):
    drive.aim("thigh_" + side, "calf_" + side, (s * .10, -1, -.065))
    drive.aim("calf_" + side, "foot_" + side, (s * .03, -.42, -1))
    drive.world["foot_" + side] = Matrix.Identity(3)
rim = column + lean.to_3x3() @ Vector((-.2187, 0, 0))  # the driver's left is the tractor's -x
turn_up = cab.inverted().to_3x3() @ (model.to_3x3() @ (lean.to_3x3() @ UP))
palm = in_cab(rim)
_, at = drive.solve()
drive.grip("l", palm, turn_up, Vector((-1.1, -1, -.1)), at["upperarm_l"] + Vector((.32, .02, -.24)))
drive.wave("r", 24)
drive.world["head"] = farmhand.turned(farmhand.Z, 27) @ farmhand.turned(farmhand.Y, 5) @ farmhand.turned(farmhand.X, -3)
style = farmhand.atlas.FaceStyle
noses = farmhand.atlas.NOSE_STYLES
driver = farmhand.farmer("driver", dict(head=("head_round",), hair=("hair_bob",), hat=("hat_straw", 43, 13), top=("top_overalls", 0, 4), bottom=("bottom_workpants", 1, 4),
                                        feet=("feet_boots", 11, 4)), drive, CLOTH, skin=1, hair=5, style=style(brows=farmhand.atlas.LAYER_BY_ID["brows"].styles.index("arched"), nose=noses.index("freckles")), frames={"eyes": "open"})
o = bpy.data.objects.new("driver", driver)
o.matrix_world = cab
bpy.context.collection.objects.link(o)

# ---- the farmer with the watering can

stand, look = farmhand.Pose(), 34
stand.local.update(spine=farmhand.turned(farmhand.X, 5), chest=farmhand.turned(farmhand.X, 4) @ farmhand.turned(farmhand.Z, -10))
_, at = stand.solve()
for side, s, step in (("r", -1, -.13), ("l", 1, .10)):
    stand.limb("thigh_" + side, "calf_" + side, "foot_" + side, Vector((s * .17, step - .07, .14)), at["thigh_" + side] + Vector((s * .2, -1, 0)))
    stand.world["foot_" + side] = farmhand.turned(farmhand.Z, s * 10)
_, at = stand.solve()
hold = Vector((-.34, -.42, 1.04))  # where the can's handle is
tip = farmhand.turned(farmhand.X, 26)  # the can tips forward
stand.grip("r", hold, tip @ Vector((0, .15, 1)), tip @ Vector((0, -1, .12)), at["upperarm_r"] + Vector((-.4, .1, -.3)))
stand.wave("l", 30, (-.93, -.10, .30))
stand.world["head"] = farmhand.turned(farmhand.Z, look) @ farmhand.turned(farmhand.Y, -6) @ farmhand.turned(farmhand.X, -2)
helper = farmhand.farmer("helper", dict(head=("head_round",), hair=("hair_short",), hat=("hat_straw", 43, 44), top=("top_field_jacket", 45, 46), bottom=("bottom_workpants", 46, 47),
                                        feet=("feet_boots", 48, 49)), stand, CLOTH, skin=4, hair=0, expression="joyful")
place = Matrix.Translation((.17, -.28, -.05)) @ Matrix.Rotation(math.radians(-38), 4, "Z")
o = bpy.data.objects.new("helper", helper)
o.matrix_world = place
bpy.context.collection.objects.link(o)
can = stylized(EQUIPMENT + "farm_tool_watering_can", GLOSS)
lo, hi = box(can)
print("can", lo, hi)
o = bpy.data.objects.new("can", can)
# its spout is at -x; turned to the front
o.matrix_world = place @ Matrix.Translation(hold) @ tip.to_4x4() @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Scale(.68, 4) @ Matrix.Translation((-.8804, .5, -.46))
bpy.context.collection.objects.link(o)
can_at = o.matrix_world.copy()
rose = can_at @ Vector((0, -.5, .66))


# ---- the water, and the flowers it is for

near_bed = [(-6.4 + .62 * i + .31 * (j % 2), -1.32 + .60 * j) for j in range(2) for i in range(9)]
for x, y in near_bed:
    put(flower("tulip"), x + rng.uniform(-.05, .05), y + rng.uniform(-.05, .05), rng.randrange(4) * math.pi / 2, .74 * rng.uniform(.94, 1.06), lift=-.03)
spout = (can_at.to_3x3() @ Vector((-1, 0, .0))).normalized()
drop = Model()
drop.spin((0, 0, 0), (0., 0., 1.), [(-3.2, .4), (-1.6, 1.5), (0, 1.9), (1.4, 1.5), (4.2, .2)], ink("bfeaff"), 8)
drop = shaped("drop", drop, material("water", .55, 0, .12))
for i in range(64):
    a, r, when = rng.uniform(0, math.tau), .052 * math.sqrt(rng.random()), rng.uniform(.02, .40)
    v = spout * 1.45 + Vector((rng.gauss(0, .16), rng.gauss(0, .16), .30 + rng.gauss(0, .14)))
    p = rose + Vector((0, r * math.cos(a), r * math.sin(a))) + v * when + Vector((0, 0, -4.9 * when * when))
    way = v + Vector((0, 0, -9.8 * when))
    o = put(drop, p.x, p.y, 0, rng.uniform(.42, .95), z=p.z)
    o.rotation_euler = (-way).to_track_quat("Z", "Y").to_euler()

# ---- the animals

SPARROW = 0  # at rest
ANIMALS = "FieldDayAnimals/generated/SM_FieldDay_"
beasts = {}


def animal(kind, x, y, turn, size=1., frame=0, **more):
    """Its nose towards us, then turned: to our right when above 0."""
    key = f"{kind}_{frame:02d}"
    if key not in beasts:
        beasts[key] = centred(stylized(ANIMALS + key))
    return put(beasts[key], x, y, turn, size, **more)


cow = animal("cozy_cow", 3.72, 1.35, -.62)
animal("cozy_alpaca", 4.42, 2.75, -.42)
animal("cozy_sheep", 1.28, 3.25, -.30, .95)
animal("cozy_corgi", .98, -.74, -.95, .62, 5, lift=.05)
animal("cozy_pig", 2.74, -.30, -.5, .70)
animal("cozy_chicken", 3.26, -.52, -.55, .54, 2)
animal("cozy_duck", 1.78, -.74, -.70, .66)
animal("cozy_duck", 2.12, -.72, -.80, .42)
animal("cozy_duck", 2.36, -.76, -.85, .40)
animal("cozy_hedgehog", 2.78, -.94, -.45, .44)
animal("cozy_rabbit", 1.46, -.80, -.4, .70)
crown = place @ stand.solve()[1]["hat_wobble"]
top = max(v.z for v in (place @ v.co for v in helper.vertices) if math.dist(v[:2], crown[:2]) < .13)
animal("ambient_sparrow", crown.x, crown.y, -.35, .30, SPARROW, z=top - .006)

# ---- grass, wild flowers and stones


def tuft(k):
    m, r = Model(), random.Random(k)
    for i in range(9):
        a, h, d = r.uniform(0, math.tau), r.uniform(9, 19), r.uniform(.5, 6)
        x, y, lean_ = d * math.cos(a), d * math.sin(a), r.uniform(1, 6)
        u, green = (-math.sin(a) * 1.05, math.cos(a) * 1.05), ink(("7cc433", "93d642", "68ad2c", "a4e04e")[r.randrange(4)])
        mid = (x + math.cos(a) * lean_ * .35, y + math.sin(a) * lean_ * .35, h * .55)
        m.facet([(x - u[0], y - u[1], -1), (x + u[0], y + u[1], -1), (mid[0] + u[0] * .8, mid[1] + u[1] * .8, mid[2]), (mid[0] - u[0] * .8, mid[1] - u[1] * .8, mid[2])], green)
        m.facet([(mid[0] - u[0] * .8, mid[1] - u[1] * .8, mid[2]), (mid[0] + u[0] * .8, mid[1] + u[1] * .8, mid[2]), (x + math.cos(a) * lean_, y + math.sin(a) * lean_, h)], green)
    return shaped(f"tuft {k}", m)


tufts = [tuft(k) for k in range(5)]
for i in range(9000):
    x = rng.uniform(-8.5, 6)
    y = rng.uniform(-2.4, edge(x, 0) + .06) if i % 2 else rng.uniform(edge(x, 1) - .06, FIELD[0] + .15)
    low = x > .5 and -1.45 < y < -.5  # the small animals stand behind it
    put(rng.choice(tufts), x, y, rng.uniform(0, 6.3), rng.uniform(.55, 1.05) * (.45 if low else 1))
wild = flower("wildflower")
for x, y, s in ((3.75, -1.18, .5), (4.3, -.98, .55), (3.35, -1.25, .40), (-.05, -1.42, .36), (4.9, -1.2, .6)):
    put(wild, x, y, rng.uniform(0, 6), s, lift=-.02)
pebble = Model()
pebble.spin((0, 0, 0), (0., 0., 1.), [(-1, 1.6), (.4, 1.9), (1.3, .9)], ink("c79a6b"), 7)
pebble = shaped("pebble", pebble)
for i in range(420):
    x = rng.uniform(-7, 7.5)
    put(pebble, x, rng.uniform(edge(x, 0) + .1, edge(x, 1) - .1), rng.uniform(0, 6), rng.uniform(.4, 1.25))

# ---- trees and woods

trees = [voxel("Environment/Countryside/countryside_trees", k) for k in (1, 5, 9, 13, 17, 21)]  # as they are in summer
fruit = [voxel(f"Crops/{k}_tree_no_fruit", 0) for k in ("apple", "cherry", "apple", "oak")]
taken = [(*HOUSE, 7.5), (*MILL, 6), (*HOUSE_TALL, 6.5), (*MILL_TALL, 5), (*BARN, 9.5), (BARN[0] - 8, BARN[1] + 3, 4)]


def room(x, y):
    return all(math.dist((x, y), t[:2]) > t[2] for t in taken) and not any(abs(x - t[0] * y / t[1]) < t[2] * .62 and y < t[1] for t in taken)


for i in range(170):
    x, y = rng.uniform(-62, 48), rng.uniform(37.5, 66)
    if room(x, y):
        put(rng.choice(fruit if y < 46 else trees + fruit[:2]), x, y, rng.uniform(0, 6), rng.uniform(1.0, 1.55))
        taken.append((x, y, 2.4))


def fir(k):
    m = Model()
    m.pin((0, 0, -10), (0, 0, 40), 8, ink("6b412c"), 7)
    for i, (z, r, h) in enumerate(((26, 44, 62), (62, 35, 56), (98, 25, 52))):
        m.spin((0, 0, z), (0., 0., 1.), [(0, r * .86), (6, r), (h, r * .12)], ink(("2f8a4a", "3c9c50", "277a45")[(i + k) % 3]), 9, phase=i * .5 + k)
    return shaped(f"fir {k}", m)


def leafy(k):
    m, leaf = Model(), ink(("5cab3a", "74bd42", "4c9c3b")[k])
    m.pin((0, 0, -10), (0, 0, 60), 8, ink("71452e"), 7)
    for (x, y, z), r in (((0, 0, 96), 46), ((30, 8, 82), 32), ((-30, 4, 86), 33), ((4, -10, 128), 30)):
        m.spin((x, y, z), (0., 0., 1.), [(-r * .8, r * .35), (-r * .5, r * .82), (0, r), (r * .5, r * .84), (r * .84, r * .36)], leaf, 9)
    return shaped(f"leafy {k}", m)


woods = [fir(k) for k in range(3)], [leafy(k) for k in range(3)]
for i in range(6000):
    y = rng.uniform(68, 176)
    x = rng.uniform(-1.32, 1) * (30 + y * .62)
    thick = math.sin(x * .055 + 1.3) + math.sin(y * .07 + x * .02) + .9 * smooth(80, 150, y)
    if thick > rng.uniform(-.3, 1.5):
        put(rng.choice(woods[0] if rng.random() < .30 + .6 * smooth(85, 140, y) else woods[1]), x, y, rng.uniform(0, 6), rng.uniform(1.5, 2.7), lift=-.1)

# ---- clouds, a balloon and butterflies


def cumulus(seed, wide):
    """A heap of balls melted together, flat below."""
    r, balls = random.Random(seed), []
    for i in range(64):
        x = r.gauss(0, .40) * wide
        top = max(.12, 1 - (abs(x) / wide) ** 1.5) * .62
        z = r.random() ** 1.3 * top
        balls.append((x, r.uniform(-.24, .24), z, r.uniform(.12, .25) * (1.12 - .5 * z)))
    points, faces = [], []
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1)
    ball = bpy.context.object
    shape = np.array([v.co for v in ball.data.vertices])
    sides = np.array([list(p.vertices) for p in ball.data.polygons])
    bpy.data.objects.remove(ball)
    for x, y, z, size in balls:
        faces += (sides + len(points)).tolist()
        points += (shape * size + (x, y, z)).tolist()
    mesh = bpy.data.meshes.new("balls")
    mesh.from_pydata(points, [], faces)
    o = bpy.data.objects.new("balls", mesh)
    bpy.context.collection.objects.link(o)
    melt = o.modifiers.new("melt", "REMESH")
    melt.mode, melt.voxel_size, melt.use_smooth_shade = "VOXEL", .022, True
    soft = o.modifiers.new("soft", "SMOOTH")
    soft.factor, soft.iterations = .5, 4
    for size, depth in ((.16, .085), (.06, .030)):
        noise = bpy.data.textures.new("puffs", "CLOUDS")
        noise.noise_scale, noise.noise_depth = size, 2
        puff = o.modifiers.new("puff", "DISPLACE")
        puff.texture, puff.strength, puff.mid_level = noise, depth, .45
    done = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    for v in done.vertices:
        v.co.z = max(v.co.z, -.06 + .25 * (v.co.z + .06))
    painted(done, np.ones((len(done.loops), 3)) * (.97, .98, 1.))
    done.materials.clear()
    done.materials.append(CLOUD)
    done.polygons.foreach_set("use_smooth", [True] * len(done.polygons))
    return done


heaps = [cumulus(k, w) for k, w in ((3, 1.), (8, 1.25), (21, .8))]
for k, x, y, z, size in ((1, -186, 520, 66, 78), (0, -330, 500, 58, 60), (0, -78, 560, 92, 40), (1, 236, 520, 62, 84), (2, 140, 560, 66, 40), (2, 44, 560, 92, 30)):
    put(heaps[k], x, y, rng.uniform(-.2, .2), size, z=z)
balloon = put(centred(voxel("SkyBalloons/sky_balloon")), 2.2, 84, .5, 2.0, z=12.6)
for x, y, z, turn, size, roll in ((-.95, -.75, 1.02, .9, .26, .3), (-1.7, .2, 1.25, -.6, .24, -.3), (-3.1, .6, 1.5, .8, .24, .2)):
    animal("ambient_butterfly", x, y, turn, size, z=z, roll=roll, tilt=.5)

# ---- a high sun over our left shoulder, a soft one behind, and a blue sky

world = bpy.data.worlds.new("day")
bpy.context.scene.world = world
world.use_nodes = True
t = world.node_tree
back = t.nodes["Background"]
where, split, ramp, seen, sky, pick = (t.nodes.new(f"ShaderNode{k}") for k in ("TexCoord", "SeparateXYZ", "ValToRGB", "LightPath", "Background", "MixShader"))
back.inputs[0].default_value, back.inputs[1].default_value = (.56, .74, 1., 1), .85
stops = ((0., (.62, .86, 1.)), (.08, (.40, .74, .98)), (.22, (.17, .52, .92)), (.45, (.07, .33, .80)))
e = ramp.color_ramp.elements
while len(e) < len(stops):
    e.new(.5)
for s, (height, c) in zip(e, stops):
    s.position, s.color = height, (*c, 1)
t.links.new(where.outputs["Generated"], split.inputs[0])
t.links.new(split.outputs["Z"], ramp.inputs[0])
t.links.new(ramp.outputs[0], sky.inputs[0])
t.links.new(seen.outputs["Is Camera Ray"], pick.inputs[0])
t.links.new(back.outputs[0], pick.inputs[1])
t.links.new(sky.outputs[0], pick.inputs[2])
t.links.new(pick.outputs[0], t.nodes["World Output"].inputs[0])


def sun(name, towards, power, colour, wide):
    d = bpy.data.lights.new(name, "SUN")
    d.energy, d.color, d.angle = power, colour, math.radians(wide)
    o = bpy.data.objects.new(name, d)
    o.rotation_euler = Vector(towards).to_track_quat("Z", "Y").to_euler()
    bpy.context.collection.objects.link(o)


sun("sun", (-.62, -.62, .72), 4.1, (1, .89, .70), 1.2)
sun("rim", (.55, .80, .50), 1.6, (1, .86, .62), 4)
sun("sky at our back", (.15, -1, .22), .75, (.90, .95, 1), 25)  # under the brims of the hats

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
scene.cycles.samples = 24 if DRAFT else 256
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPTIX"
scene.cycles.max_bounces = 5
scene.view_settings.view_transform = "Khronos PBR Neutral"
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 95


def shoot(name, size, eye, at, lens, sharp, shift=0.):
    cam = bpy.data.cameras.new(name)
    cam.lens, cam.sensor_width, cam.sensor_fit, cam.clip_end, cam.shift_x = lens, 36, "HORIZONTAL", 1500, shift
    cam.dof.use_dof, cam.dof.focus_distance, cam.dof.aperture_fstop = True, sharp, 5.
    o = bpy.data.objects.new(name, cam)
    o.location = eye
    o.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(o)
    scene.camera = o
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.resolution_percentage = 50 if DRAFT else 100
    scene.render.filepath = str(OUT / f"{name}{'-draft' if DRAFT else ''}.jpg")
    bpy.ops.render.render(write_still=True)



# ---- the pictures

OUT.mkdir(exist_ok=True)
if "wide" in SHOTS:
    shoot("home", (3200, 1260), (0, -7.3, 1.75), (0, 0, 1.46), 28.8, 7.9, -.1)  # the extra room is at the left
if "tall" in SHOTS:
    for name, old, new in (("house", HOUSE, HOUSE_TALL), ("mill", MILL, MILL_TALL)):
        for o in MOVING[name]:
            o.location.x += new[0] - old[0]
            o.location.y += new[1] - old[1]
    balloon.hide_render = cow.hide_render = True  # one would hang behind the words, the other be cut in half
    shoot("home-tall", (1080, 2100), (1.17, -14, 1.9), (1.17, 0, 3.9), 112, 14.4)
