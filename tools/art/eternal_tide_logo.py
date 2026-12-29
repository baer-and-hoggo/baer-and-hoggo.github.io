"""Make Eternal Tide's logo for the site from the game's own master.

    python tools/art/eternal_tide_logo.py [the game's checkout]

Writes assets/eternal-tide/wordmark.webp. Then run og.py, tools/site/pages.py, tools/presskit/page.py and
tools/stamp_assets.py: the logo's height and its tag are written into the pages.
"""
from pathlib import Path
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
GAME = Path(sys.argv[1] if len(sys.argv) > 1 else "W:/Widdershins/Widdershins")
WIDTH = 1200

mark = Image.open(GAME / "Art/Bellfoundry/01 Masters/Eternal Tide.png").convert("RGBA")
# The master's empty edge carries a trace of alpha nobody sees: cut to what shows.
mark = mark.crop(mark.getchannel("A").point(lambda a: 255 * (a > 8)).getbbox())
mark = mark.resize((WIDTH, round(WIDTH * mark.height / mark.width)), Image.LANCZOS)
mark.save(ROOT / "assets/eternal-tide/wordmark.webp", quality=90, method=6)
print("logo written", mark.size)
