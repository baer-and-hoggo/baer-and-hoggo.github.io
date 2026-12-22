"""Export Farmion's current pictures for the website.

    python tools/art/farmion.py [path to aVoxelFarm]

Also writes the press page's gallery. Sources are the dated in-game pictures in Tools/devlog/media and the animal thumbnails.
Swap a file name below when a newer picture of the same thing exists.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
GAME = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "aVoxelFarm"
MEDIA = GAME / "Tools/devlog/media"
OUT = ROOT / "assets/farmion"

# name: (picture, crop box or None)
PICTURES = {
    "wave": ("2026-12-22--a-wave-from-the-field-day-farmer.png", None),
    "village": ("2026-12-22--new-village-buildings.jpg", None),
    "rainbow": ("2026-12-22--the-rainbow-after-a-shower.jpg", None),
    "rain": ("2026-12-22--rain-on-the-farm-road.jpg", None),
    "snow": ("2026-12-22--snow-over-the-barn.jpg", None),
    "harvest": ("2026-12-22--cutting-a-crop.jpg", None),
    "watering": ("2026-12-22--watering-a-tile.jpg", None),
    "tomatoes": ("2026-12-22--a-tomato-plant-bursting.jpg", None),
    "farm": ("2026-12-22--the-farm-before-and-after.jpg", (0, 690, 1200, 1360)),
    "tractor": ("2026-12-22--five-redesigned-rides-and-new-driving-poses.png", (0, 0, 573, 322)),
    "drill": ("2026-12-22--five-redesigned-rides-and-new-driving-poses.png", (0, 326, 573, 646)),
    "hover": ("2026-12-22--five-redesigned-rides-and-new-driving-poses.png", (577, 326, 1150, 646)),
    "boat": ("2026-12-22--five-redesigned-rides-and-new-driving-poses.png", (0, 650, 573, 970)),
    "hat-fox": ("2026-12-22--animal-hats-facial-hair-and-glasses-in-the-game.png", (2, 2, 443, 249)),
    "hat-frog": ("2026-12-22--animal-hats-facial-hair-and-glasses-in-the-game.png", (892, 2, 1333, 249)),
    "hat-mouse": ("2026-12-22--animal-hats-facial-hair-and-glasses-in-the-game.png", (2, 252, 443, 498)),
    "hat-shades": ("2026-12-22--animal-hats-facial-hair-and-glasses-in-the-game.png", (447, 502, 888, 748)),
}
ANIMALS = "cow sheep alpaca corgi duck pig hedgehog goat frog reindeer chicken peacock rabbit yak goose".split()

# full-size JPGs for the press page's gallery, listed in tools/presskit/content.json under "gallery"
PRESS = ["wave", "village", "rainbow", "tomatoes", "harvest", "watering", "rain", "snow"]

OUT.mkdir(parents=True, exist_ok=True)
for name in PRESS:
    Image.open(MEDIA / PICTURES[name][0]).convert("RGB").save(ROOT / f"press/assets/screenshots/farmion-{name}.jpg", quality=92)
total = 0
for name, (source, box) in PICTURES.items():
    image = Image.open(MEDIA / source).convert("RGB")
    image = image.crop(box) if box else image
    for suffix, width in (("", 1920), ("-s", 800)):
        if suffix and image.width <= 800:
            continue
        w = min(width, image.width)
        path = OUT / f"{name}{suffix}.webp"
        image.resize((w, round(image.height * w / image.width)), Image.LANCZOS).save(path, quality=80, method=6)
        total += path.stat().st_size
for name in ANIMALS:
    image = Image.open(GAME / f"Content/VoxelFarm/Objects/Animals/cozy_{name}_Thumbnail.png").convert("RGBA")
    path = OUT / f"animal-{name}.webp"
    image.resize((256, 256), Image.LANCZOS).save(path, quality=84, method=6)
    total += path.stat().st_size
print(f"{len(PICTURES)} pictures and {len(ANIMALS)} animals, {total // 1024} KB")
