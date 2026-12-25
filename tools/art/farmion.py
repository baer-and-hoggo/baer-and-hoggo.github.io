"""Export Farmion's current pictures and trailer for the website and the press page's gallery.

    python tools/art/farmion.py [path to aVoxelFarm]

The trailer frames, stills and Steam screenshots live in the game's Saved/Cinema, which is not in git. So each picture is
also kept here, in tools/art/farmion/ and press/assets/screenshots/: a source that is missing on this computer is skipped
and the kept picture is used. To swap a picture, change its line below. Needs Pillow, and ffmpeg for frames out of a clip.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
GAME = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "aVoxelFarm"
KEPT = ROOT / "tools/art/farmion"
PRESS = ROOT / "press/assets/screenshots"
OUT = ROOT / "assets/farmion"
FILM, STEAM, DEVLOG = "Saved/Cinema/official-remake", "Saved/Cinema/steam/screenshots", "Tools/devlog/media"
HATS = f"{DEVLOG}/2026-12-22--animal-hats-facial-hair-and-glasses-in-the-game.png"

# name: (picture or clip, second in the clip or None, part to keep as left, top, right, bottom from 0 to 1)
PICTURES = {
    "farmer": (f"{FILM}/stills/art-farmer.png", None, (.06, .0, .98, .92)),
    # behind the farmer and the animals on the home page: the part left of the tractor, so nobody stands in front of it
    "fields": (f"{FILM}/stills/art-event.png", None, (0, .2, .615, .888)),
    "trailer": ("Saved/Cinema/steam/trailer-1080p.mp4", 9.4, None),  # shown until the trailer plays
    "village": (f"{FILM}/shots/brick-by-brick.mov", 9.3, None),
    "summer": (f"{FILM}/shots/grain-fleet.mov", .3, None),
    "autumn": (f"{FILM}/shots/fields-up-the-hill.mov", 3.3, None),
    "rain": (f"{FILM}/shots/rain-from-afar.mov", 3.9, None),
    "harvest": (f"{STEAM}/02-wheat-pair.png", None, (.13, .16, .81, .84)),
    "plough": (f"{STEAM}/03-turn-the-soil.png", None, (.14, .22, .8, .88)),
    "watering": (f"{FILM}/shots/soak-the-rows.mov", 2.05, (.2, .22, .82, .84)),
    "restaurant": (f"{FILM}/stills/dinner-served.png", None, None),
    "tractor": (f"{FILM}/stills/art-tractor.png", None, (.2, .38, .8, .98)),
    "harvester": (f"{FILM}/shots/corn-diagonal.mov", 3, (.1, .2, .8, .9)),
    "flight": (f"{FILM}/shots/sprinkler-flight.mov", 1.8, (.38, .12, .92, .66)),
    "boat": (f"{FILM}/shots/skiff-wake.mov", 5.3, (.26, .33, .78, .85)),
    "hat-fox": (HATS, None, (0.0016, .0027, .3322, .3329)),
    "hat-frog": (HATS, None, (.6687, .0027, .9993, .3329)),
    "hat-mouse": (HATS, None, (0.0016, .3369, .3322, .6658)),
    "hat-shades": (HATS, None, (.3351, .6711, .6657, 1)),
}
# 1080p at about 32 MB, made by the game's Tools/Cinema/steam.py; the Steam upload is 440 MB, over GitHub's 100 MB for a file.
TRAILER = "Saved/Cinema/steam/site/trailer/farmion-trailer-1080p.mp4"
# The Steam page's screenshots, in the press page's gallery: tools/presskit/content.json has their titles.
SCREENSHOTS = ("tulip-canal wheat-pair turn-the-soil waterfall-ponds pumpkin-house grocery-sale by-the-lanterns florist "
               "fishing-below-the-falls run-the-bridge first-snow teapot-by-the-daisies farmer-style corn-maze-night orchard-terraces").split()
ANIMALS = "cow sheep alpaca corgi duck pig hedgehog goat frog reindeer chicken peacock rabbit yak goose".split()


WIDE = {"fields"}  # fills the page from edge to edge, so it stays wider than the rest


def keep(source, second, box, path):
    """Save the picture this computer has into the site's own kept copy."""
    source = GAME / source
    if not source.exists():
        return print(f"{path.stem}: {source.name} is not on this computer, using the kept picture")
    with tempfile.TemporaryDirectory() as folder:
        if second is not None:
            frame = Path(folder) / "frame.png"
            subprocess.run(["ffmpeg", "-v", "error", "-ss", str(second), "-i", source, "-frames:v", "1", "-update", "1", frame], check=True)
            source = frame
        image = Image.open(source).convert("RGB")
    if box:
        image = image.crop([round(part * side) for part, side in zip(box, image.size * 2)])
    most = 2400 if path.stem in WIDE else 1920
    if image.width > most:
        image = image.resize((most, round(image.height * most / image.width)), Image.LANCZOS)
    image.save(path, quality=88, optimize=True)


def web(source, name):
    """The page's own copies: full width, and 800 wide for small places and phones."""
    image = Image.open(source)
    for suffix, width in (("", 2400 if name in WIDE else 1920), ("-s", 1100 if name in WIDE else 800)):
        if suffix and image.width <= 800:
            continue
        w = min(width, image.width)
        image.resize((w, round(image.height * w / image.width)), Image.LANCZOS).save(OUT / f"{name}{suffix}.webp", quality=76, method=6)


KEPT.mkdir(parents=True, exist_ok=True)
if (GAME / TRAILER).exists():
    shutil.copyfile(GAME / TRAILER, OUT / "trailer.mp4")
for name, picture in PICTURES.items():
    keep(*picture, KEPT / f"{name}.jpg")
    web(KEPT / f"{name}.jpg", name)
for number, name in enumerate(SCREENSHOTS, 1):
    keep(f"{STEAM}/{number:02}-{name}.png", None, None, PRESS / f"farmion-{name}.jpg")
    web(PRESS / f"farmion-{name}.jpg", name)
for name in ("maze-404", "maze-404-tall"):  # drawn by maze404.py
    web(KEPT / f"{name}.jpg", name)
for name in ANIMALS:
    source = GAME / f"Content/VoxelFarm/Objects/Animals/cozy_{name}_Thumbnail.png"
    if source.exists():
        Image.open(source).convert("RGBA").resize((256, 256), Image.LANCZOS).save(OUT / f"animal-{name}.webp", quality=84, method=6)
print(f"{len(PICTURES)} pictures, {len(SCREENSHOTS)} screenshots and {len(ANIMALS)} animals")
