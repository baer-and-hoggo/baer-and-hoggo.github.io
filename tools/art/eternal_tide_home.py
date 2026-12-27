"""Write Eternal Tide's picture on the home page for the web: one frame of the game, as it was filmed.

    python tools/art/eternal_tide_home.py

Reads tools/art/eternal-tide/home.jpg. Writes assets/eternal-tide/home.webp and home-s.webp.
To film it again, with another army or in another light, change home.json beside it (a battle and a view, for the game's own
Tools/film) and run in the game's checkout, then keep the frame that came out best as home.jpg:

    python Tools/film/film.py <path to home.json> --stills 3.2,3.6,4,4.4 --cut ultra --side 1440
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
picture = Image.open(ROOT / "tools/art/eternal-tide/home.jpg").convert("RGB")
for name, width, quality in (("home", 2560, 78), ("home-s", 1600, 78)):
    path = ROOT / f"assets/eternal-tide/{name}.webp"
    picture.resize((width, round(picture.height * width / picture.width)), Image.LANCZOS).save(path, quality=quality, method=6)
    print(path.name, path.stat().st_size // 1000, "KB")
