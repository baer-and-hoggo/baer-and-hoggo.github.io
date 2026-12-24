"""Make the pictures a link to the site is shown with (1200 by 630): the studio's, Eternal Tide's and Crown & Coffer's.

    python tools/art/og.py

Run it after wall.py, gameplay.py and crown_and_coffer.py. Writes assets/og/home.jpg, eternal-tide.jpg and crown-and-coffer.jpg.
"""
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
SIZE = (1200, 630)


def filled(path, across=.5, down=.5):
    """The picture, filled to the size: `across` and `down` say which part of it stays."""
    im = Image.open(ROOT / path).convert("RGB")
    k = max(SIZE[0] / im.width, SIZE[1] / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = round((im.width - SIZE[0]) * across), round((im.height - SIZE[1]) * down)
    return im.crop((x, y, x + SIZE[0], y + SIZE[1]))


def logo(im, path, width, x, y):
    """The logo with its middle at x, y, on a soft shadow."""
    mark = Image.open(ROOT / path).convert("RGBA")
    mark = mark.resize((width, round(width * mark.height / mark.width)), Image.LANCZOS)
    at = (round(x - mark.width / 2), round(y - mark.height / 2))
    shadow = Image.new("L", SIZE, 0)
    shadow.paste(mark.getchannel("A"), (at[0], at[1] + 8))
    im.paste("#05060f", (0, 0), shadow.filter(ImageFilter.GaussianBlur(14)).point(lambda a: round(a * .8)))
    im.paste(mark, at, mark)


def shaded(im, colour, strength):
    """Darkened towards a colour, by a mask drawn small and smoothed out: strength(across, down) from 0 to 1."""
    mask = Image.new("L", (60, 32))
    mask.putdata([round(255 * max(0, min(1, strength((i % 60) / 59, (i // 60) / 31)))) for i in range(60 * 32)])
    im.paste(colour, (0, 0), mask.resize(SIZE, Image.BICUBIC))


home = filled("assets/home/wall.webp")
shaded(home, "#150e1e", lambda x, y: .86 - .5 * min(1, ((x - .5) ** 2 / .16 + (y - .5) ** 2 / .2)))
logo(home, "assets/brand/logo-white.webp", 600, 600, 315)
home.save(ROOT / "assets/og/home.jpg", quality=88)

game = filled("assets/eternal-tide/game/landing.webp")
shaded(game, "#0e0f22", lambda x, y: .78 - x * 1.25)
logo(game, "assets/eternal-tide/wordmark.webp", 600, 340, 315)
game.save(ROOT / "assets/og/eternal-tide.jpg", quality=88)

cc = filled("assets/crown-and-coffer/field-of-crowns.webp", across=.42, down=.5)
logo(cc, "assets/crown-and-coffer/logo.webp", 470, 275, 315)
cc.save(ROOT / "assets/og/crown-and-coffer.jpg", quality=88)
print("link pictures written")
