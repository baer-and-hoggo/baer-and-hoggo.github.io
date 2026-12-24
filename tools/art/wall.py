"""Make the still picture behind the logo on the home page: a tilted wall of pictures from every game.

    python tools/art/wall.py

Run it after farmion.py and gameplay.py. For a new game, add its pictures to WALL, spread over the rows.
Writes assets/home/wall.webp and wall-tall.webp (phones).
"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/home"
F, W, C = "assets/farmion/{}.webp".format, "assets/eternal-tide/game/{}.webp".format, "assets/crown-and-coffer/{}.webp".format
WALL = [
    [F("tulip-canal"), W("titan"), C("meadow"), F("harvest"), W("station"), C("market")],
    [W("city"), C("duel"), F("village"), W("winch"), C("mountains"), F("autumn")],
    [F("tractor"), W("town"), C("map"), F("waterfall-ponds"), W("heart"), C("desert")],
    [W("legion"), F("first-snow"), C("bolts"), W("clip-snow"), F("by-the-lanterns"), W("siege")],
    [C("town"), F("corn-maze-night"), W("riders"), C("meadow"), F("rain"), W("rome")],
    [W("wake"), C("combos"), F("orchard-terraces"), W("titan"), C("duel"), F("farmer")],
    [F("tulip-canal"), W("storm"), C("mountains"), F("tractor"), W("heart"), C("market")],
]


def tile(path, w, h, radius):
    """One picture, filled to 16:9 with rounded corners."""
    im = Image.open(ROOT / path).convert("RGB")
    k = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    im = im.crop((x, y, x + w, y + h)).convert("RGBA")
    mask = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), radius * 2, fill=255)
    im.putalpha(mask.resize((w, h), Image.LANCZOS))
    return im


def wall(name, width, height, w):
    h, gap = round(w * 9 / 16), round(w * .042)
    side = int((width ** 2 + height ** 2) ** .5) + w  # room to turn without empty corners
    sheet = Image.new("RGB", (side, side), "#150e1e")
    rows, made = side // (h + gap) + 1, {}
    for y in range(rows):
        row = WALL[y % len(WALL)]
        for x in range(side // (w + gap) + 2):
            path = row[x % len(row)]
            made.setdefault(path, tile(path, w, h, round(w * .036)))
            sheet.paste(made[path], (x * (w + gap) - (w // 2 if y % 2 else 0), y * (h + gap)), made[path])
    sheet = sheet.rotate(7, Image.BICUBIC, fillcolor="#150e1e")
    x, y = (side - width) // 2, (side - height) // 2
    sheet.crop((x, y, x + width, y + height)).save(OUT / f"{name}.webp", quality=76, method=5)
    print(name, (OUT / f"{name}.webp").stat().st_size // 1000, "KB")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    wall("wall", 2240, 1260, 540)
    wall("wall-tall", 1000, 1700, 620)
