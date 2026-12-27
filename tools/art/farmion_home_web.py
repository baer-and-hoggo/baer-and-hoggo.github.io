"""Write Farmion's picture on the home page for the web, from what farmion_home.py rendered.

    python tools/art/farmion_home_web.py

Reads tools/art/farmion/home.jpg and home-tall.jpg. Writes assets/farmion/home.webp, home-s.webp and home-tall.webp (phones).
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
for name, out, width, quality in (("home", "home", 2880, 80), ("home", "home-s", 1600, 80), ("home-tall", "home-tall", 1080, 80)):
    picture = Image.open(ROOT / f"tools/art/farmion/{name}.jpg").convert("RGB")
    path = ROOT / f"assets/farmion/{out}.webp"
    picture.resize((width, round(picture.height * width / picture.width)), Image.LANCZOS).save(path, quality=quality, method=6)
    print(path.name, path.stat().st_size // 1000, "KB")
