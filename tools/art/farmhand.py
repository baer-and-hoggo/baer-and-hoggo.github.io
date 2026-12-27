"""Farmion's own farmers for a picture: dressed as in the game's wardrobe, with a face to choose, and posed here.

Read by farmion_home.py inside Blender. The clothes, faces, colours and skeleton come from the game's sources in
aVoxelFarm/Tools/soft_voxel_character, which are only read. Lengths are metres; a farmer faces -Y, with +Z up, and their
right hand is at -X.
"""
import math
import sys
from array import array
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
FRONT = -Y
PALM = .10  # from the wrist to the middle of what a hand holds


def kit(game):
    sys.path.insert(0, str(Path(game) / "Tools/soft_voxel_character"))
    import character_materials
    import character_parts
    import character_rig
    import face_atlas
    import field_day_face
    import wardrobe_preview
    from generate_soft_voxel_character import build_part_surface
    globals().update(mats=character_materials, parts=character_parts, rig=character_rig, atlas=face_atlas, relief=field_day_face,
                     wardrobe=wardrobe_preview, surface=build_part_surface)
    globals()["REST"] = {b.name: blender(b.position) for b in rig.BONES}


def blender(p):
    return Vector((p[0], -p[2], p[1]))


def turned(axis, degrees):
    return Matrix.Rotation(math.radians(degrees), 3, axis)


def between(a, b):
    return a.rotation_difference(b).to_matrix()


class Pose:
    """Turns of the joints: `local` ones against the parent, `world` ones against the farmer."""

    def __init__(self):
        self.local, self.world, self.hips = {}, {}, Vector()

    def solve(self):
        turn, at = {}, {}
        for b in rig.BONES:
            up = turn.get(b.parent, Matrix.Identity(3))
            at[b.name] = at[b.parent] + up @ (REST[b.name] - REST[b.parent]) if b.parent else REST[b.name].copy()
            if b.name == "pelvis":
                at[b.name] += self.hips
            turn[b.name] = self.world.get(b.name) or up @ self.local.get(b.name, Matrix.Identity(3))
        return turn, at

    def aim(self, bone, child, towards):
        turn, _ = self.solve()
        parent = next(b.parent for b in rig.BONES if b.name == bone)
        now = turn[parent] @ (REST[child] - REST[bone])
        self.world[bone] = between(now, Vector(towards)) @ turn[parent]

    def limb(self, a, b, c, target, pole):
        """Bend a, b and c so that c reaches the target, with b towards the pole."""
        _, at = self.solve()
        one, two = (REST[b] - REST[a]).length, (REST[c] - REST[b]).length
        way = Vector(target) - at[a]
        d = min(way.length, (one + two) * .999)
        way.normalize()
        out = Vector(pole) - at[a]
        out = (out - out.dot(way) * way).normalized()
        u = (one * one - two * two + d * d) / (2 * d)
        knee = way * u + out * math.sqrt(max(0, one * one - u * u))
        self.aim(a, b, knee)
        self.aim(b, c, way * d - knee)

    def grip(self, side, palm, thumb, reach, pole):
        """Close a hand round a handle: where its middle is, which way it points by the thumb, and where the knuckles go."""
        f, u = Vector(thumb).normalized(), -Vector(reach)
        u = (u - u.dot(f) * f).normalized()
        hand = Matrix((u.cross(f), -f, u)).transposed()
        along = (REST["hand_" + side] - REST["lowerarm_" + side]).normalized()
        self.limb("upperarm_" + side, "lowerarm_" + side, "hand_" + side, Vector(palm) - hand @ along * PALM, pole)
        turn, at = self.solve()
        fore = (at["hand_" + side] - at["lowerarm_" + side]).normalized()
        q = (hand @ turn["hand_" + side].inverted()).to_quaternion()
        twist = 2 * math.atan2(Vector((q.x, q.y, q.z)).dot(fore), q.w)
        twist = (twist + math.pi) % math.tau - math.pi
        self.world["lowerarm_" + side] = Matrix.Rotation(twist, 3, fore) @ turn["lowerarm_" + side]
        self.world["hand_" + side] = hand
        s = 1 if side == "r" else -1
        for bone, curl in (("thumb_01", -36), ("thumb_02", 16), ("index_01", -11), ("middle_01", -9), ("ring_01", -8), ("pinky_01", -6)):
            self.local[f"{bone}_{side}"] = turned(FRONT, s * curl)

    def wave(self, side, swing, up=(-.95, -.24, .12)):
        """An open hand, up beside the head."""
        s = 1 if side == "r" else -1
        upper = Vector((up[0] * s, up[1], up[2])).normalized()
        a = math.radians(swing)
        lower = Vector((-math.sin(a) * s, -.33, math.cos(a))).normalized()
        self.aim("upperarm_" + side, "lowerarm_" + side, upper)
        self.aim("lowerarm_" + side, "hand_" + side, lower)
        turn, _ = self.solve()
        b = turn["lowerarm_" + side]

        def square(v):
            return (v - v.dot(lower) * lower).normalized()
        palm, front = square(b @ (X * s)), square(FRONT)
        twist = math.atan2(lower.dot(palm.cross(front)), palm.dot(front))
        self.world["lowerarm_" + side] = Matrix.Rotation(.65 * twist, 3, lower) @ b
        self.world["hand_" + side] = Matrix.Rotation(twist, 3, lower) @ b
        for digit, spread in zip(rig.DIGITS, (8, 2, -4, -12, 46)):
            thumb = digit == "thumb"
            fan = turned((-Z).cross(FRONT), s * spread)
            self.local[f"{digit}_01_{side}"] = fan @ turned((-Z).cross(-X), s * (18 if thumb else 20))
            self.local[f"{digit}_02_{side}"] = turned((-Z).cross(FRONT), s * (16 if thumb else 0)) @ turned((-Z).cross(-X), s * (-19 if thumb else 62))


def face(style, expression, skin, frames=None):
    """The raised parts of the face that show, and the paint on the cheeks."""
    active, picture, frames = set(), atlas.Canvas(atlas.FRAME_WIDTH, atlas.FRAME_HEIGHT), atlas.resolve_frames(expression, frames)
    for layer in atlas.LAYERS:
        key, number = layer.layer_id, style.style_of(layer)
        code = relief.RELIEF.get(key, {}).get(layer.styles[number])
        if code is None:
            picture.over(atlas.draw_layer(key, number, frames[key]))
            continue
        active.add((code, layer.frames.index(frames[key])))
        if code == relief.FRECKLES:
            active.add((relief.BUTTON, 0))
    image, pixels = bpy.data.images.new("face", picture.width, picture.height, float_buffer=True), []
    for row in reversed(picture.pixels):
        for r, g, b, a in row:
            pixels += [c + (wardrobe.linear(v) - c) * a / 255 for c, v in zip(skin, (r, g, b))] + [1.]
    image.pixels[:] = pixels
    return active, image


def farmer(name, wear, pose, paint, *, skin=3, hair=1, style=None, expression="joyful", frames=None):
    """One mesh of a dressed and posed farmer. `wear` is {slot: (part, cloth, trim)}; `paint` is the material that shows "Col"; `frames` changes a part of the
    expression, as {"eyes": "open"}."""
    turn, at = pose.solve()
    bones = [b.name for b in rig.BONES]
    turns = np.array([turn[b] for b in bones])
    ats, rests = np.array([at[b] for b in bones]), np.array([REST[b] for b in bones])
    tone, lock = wardrobe._swatches("SKIN_TONES")[skin], wardrobe._swatches("HAIR_COLOURS")[hair]
    active, picture = face(style or wardrobe.STARTER_FACE, expression, [wardrobe.linear(c) for c in tone], frames)
    cheeks = paint.copy()
    nodes = cheeks.node_tree.nodes
    tex, uv = nodes.new("ShaderNodeTexImage"), nodes.new("ShaderNodeUVMap")
    tex.image, tex.interpolation, tex.extension = picture, "Closest", "EXTEND"
    uv.uv_map = "UVMap"
    cheeks.node_tree.links.new(uv.outputs[0], tex.inputs[0])
    cheeks.node_tree.links.new(tex.outputs[0], nodes["Principled BSDF"].inputs["Base Color"])
    points, normals, faces, plates, colours, uvs = [], [], [], [], array("f"), array("f")
    base = 0
    for slot, asset in wardrobe.worn_assets({slot: worn[0] for slot, worn in wear.items()}).items():
        dyes = wardrobe.palette(asset.part_id, *wear[slot][1:])
        fixed = parts.fixed_palette(asset.part_id) or {}
        mine = {mats.SKIN: tone, mats.FACE: tone, mats.HAIR: lock, mats.HAIR_LIGHT: wardrobe._scale(lock, 1.3), mats.HAIR_SHADE: wardrobe._scale(lock, .7)}
        dyes.update({k: v for k, v in mine.items() if k not in fixed})
        dyes = {k: tuple(map(wardrobe.linear, v)) for k, v in dyes.items()}
        s = surface(asset)[0]
        p, n = (np.array(s[k], float)[:, [0, 2, 1]] * (1, -1, 1) for k in ("positions", "normals"))
        j, w = np.array(s["joints"]), np.array(s["weights"], float)
        w /= w.sum(1, keepdims=True)
        points.append((w[:, :, None] * (np.einsum("nkab,nkb->nka", turns[j], p[:, None] - rests[j]) + ats[j])).sum(1))
        normals.append((w[:, :, None] * np.einsum("nkab,nb->nka", turns[j], n)).sum(1))
        for finish, group in s["indices_by_material"].items():
            for i in range(0, len(group), 3):
                tri, tint, plate = group[i:i + 3], dyes[finish], False
                if finish == mats.FACE:
                    u, v = s["uvs"][tri[0]]
                    if u < 1.5:
                        plate = True
                    elif (u, v) not in active:
                        continue
                    elif u not in relief.NOSE_CODES:
                        tint = (1., 1., 1.)
                faces.append([base + k for k in tri])
                plates.append(int(plate))
                for k in tri:
                    shade = s["colours"][k] if s.get("colours") else (255, 255, 255)
                    colours.extend((tint[0] * shade[0] / 255, tint[1] * shade[1] / 255, tint[2] * shade[2] / 255, 1.))
                    uvs.extend((s["uvs"][k][0], 1 - s["uvs"][k][1]))
        base += len(p)
    normals = np.concatenate(normals)
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(np.concatenate(points).tolist(), [], faces, shade_flat=False)
    mesh.normals_split_custom_set_from_vertices(normals.tolist())
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", uvs)
    mesh.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", colours)
    mesh.materials.append(paint)
    mesh.materials.append(cheeks)
    mesh.polygons.foreach_set("material_index", plates)
    return mesh
