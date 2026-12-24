"""Export Crown & Coffer's pictures, logo, emblems and display font for the website.

    python tools/art/crown_and_coffer.py [path to CrownAndCoffer] [path to Steam screenshots]

Reads the logo, title painting, nation emblems and Fondamento font from the CrownAndCoffer checkout,
and the 16:9 illuminated screenshots from the Steam art folder. Missing sources are skipped so the
already-exported WebP assets stay intact. Writes assets/crown-and-coffer/* and assets/fonts/Fondamento.ttf.
"""
import shutil
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
GAME = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"C:\git\CrownAndCoffer")
SHOTS_DIR = Path(sys.argv[2]) if len(sys.argv) > 2 else Path.home() / "Videos/CrownAndCoffer/steam-art/illuminated/screenshots"
OUT = ROOT / "assets/crown-and-coffer"
FONTS = ROOT / "assets/fonts"

SHOTS = {
    "market": "02-market-and-army.png",
    "combos": "06-units-work-together.png",
    "town": "07-building-the-town.png",
    "map": "04-campaign-map.png",
    "duel": "03-duel.png",
    "desert": "01-desert-charge.png",
    "bolts": "05-burning-bolts.png",
    "meadow": "09-meadow-charge.png",
    "mountains": "10-mountain-clash.png",
}
NATIONS = ("england", "france", "holy-roman-empire", "mongols", "ayyubids", "byzantium")


def save_pair(source, name, full_w=1920, small_w=900, quality=84):
    im = Image.open(source).convert("RGB")
    if im.width > full_w:
        im = im.resize((full_w, round(full_w * im.height / im.width)), Image.LANCZOS)
    im.save(OUT / f"{name}.webp", quality=quality, method=5)
    small = im.resize((small_w, round(small_w * im.height / im.width)), Image.LANCZOS)
    small.save(OUT / f"{name}-s.webp", quality=80, method=5)
    print(f"{name}.webp ({(OUT / f'{name}.webp').stat().st_size // 1000} KB)")


def main():
    OUT.mkdir(parents=True, exist_ok=True)

    logo = GAME / "FlutterUi/assets/title/logo.webp"
    if logo.exists():
        im = Image.open(logo).convert("RGBA")
        w = min(1200, im.width)
        im.resize((w, round(w * im.height / im.width)), Image.LANCZOS).save(OUT / "logo.webp", quality=88, method=5)
        print(f"logo.webp ({(OUT / 'logo.webp').stat().st_size // 1000} KB)")

    hero = GAME / "FlutterUi/assets/title/field-of-crowns.webp"
    if hero.exists():
        save_pair(hero, "field-of-crowns", full_w=2400, small_w=1100, quality=84)

    for name, filename in SHOTS.items():
        src = SHOTS_DIR / filename
        if src.exists():
            save_pair(src, name)
        else:
            print(f"{name}: skipped, missing {src}")

    for nation in NATIONS:
        src = GAME / f"FlutterUi/assets/emblems/{nation}.svg"
        if src.exists():
            shutil.copy2(src, OUT / f"emblem-{nation}.svg")
    print(f"{len(NATIONS)} nation emblems copied")

    font_src = GAME / "FlutterUi/fonts/Fondamento-Regular.ttf"
    ofl_src = GAME / "FlutterUi/fonts/OFL-Fondamento.txt"
    if font_src.exists():
        shutil.copy2(font_src, FONTS / "Fondamento.ttf")
    if ofl_src.exists():
        shutil.copy2(ofl_src, FONTS / "Fondamento.OFL.txt")
    print("Fondamento font copied")


if __name__ == "__main__":
    main()
