"""Export Widdershins' in-game pictures and clips for the website.

    python tools/art/gameplay.py [path to WiddershinsGame]

The sources are what the game's own checks drew into its Tools/out, which is not in git: put newer ones in STILLS and
CLIPS as the game changes. Writes assets/widdershins/game/<name>.webp, <name>-s.webp and <name>.mp4. Needs Pillow and ffmpeg.
The frame counter in the HUD is painted over with the bar beside it. Nothing else in a picture is touched.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
GAME = (Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "WiddershinsGame") / "Tools/out"
OUT = ROOT / "assets/widdershins/game"

# name: (picture, does the HUD show its frame counter, crop box or None). website/ holds what was picked on 22 December 2026.
STILLS = {
    "legion": ("website/legion.jpg", False, None),
    "riders": ("website/riders.jpg", False, None),
    "town": ("website/town.jpg", False, None),
    "map": ("website/map.jpg", False, None),
    "outbreak": ("website/hole.png", False, None),
    "station": ("website/station.png", True, None),
    "winch": ("website/winch.png", True, None),
    "swarm": ("website/survivors_330.png", False, None),
    "storm": ("website/survivors_900.png", False, None),
    "beasts": ("website/burst.png", False, None),
    "city": ("website/soaked_town.png", False, None),
    "heart": ("website/heart.png", False, None),
}
# name: (input options, filter, quality, second the cover picture is taken from)
CLIPS = {
    "clip-legion": (["-i", "website/legion.mp4"], "scale=1440:-2:flags=lanczos", 24, 7),
    "clip-town": (["-i", "website/zoom.mp4"], "scale=1440:-2:flags=lanczos", 23, 3.5),
    "clip-snow": (["-t", "17", "-i", "website/snow.mp4"], "null", 25, 6.6),
    "clip-kegs": (["-t", "15", "-i", "website/kegs.mp4"], "null", 27, 1.5),
    "clip-city": (["-framerate", "10/3", "-i", "valley-taken1/film_town_%03d.png"],
                  "minterpolate=fps=30:mi_mode=blend,tpad=stop_mode=clone:stop_duration=1.2,scale=1600:-2:flags=lanczos", 22, 3.6),
    "clip-airbase": (["-t", "14", "-i", "valley-airport1/chinook_frames/chinook_out.mp4"], "crop=1440:810:240:60", 21, .5),
}

def save(picture, name):
    picture.save(OUT / f"{name}.webp", quality=84, method=4)
    small = picture.resize((900, round(900 * picture.height / picture.width)), Image.LANCZOS)
    small.save(OUT / f"{name}-s.webp", quality=80, method=4)


def still(item):
    name, (source, counter, box) = item
    picture = Image.open(GAME / source).convert("RGB")
    if counter:  # "57 FPS" near the right end of the top bar
        for x in range(1784, 1848, 8):
            picture.paste(picture.crop((1772, 14, 1780, 44)), (x, 14))
    save(picture.crop(box) if box else picture, name)


def clip(item):
    name, (source, how, quality, cover) = item
    film = OUT / f"{name}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *source, "-an", "-vf", how, "-c:v", "libx264", "-preset", "medium", "-crf", str(quality),
                    "-maxrate", "4500k", "-bufsize", "9M", "-pix_fmt", "yuv420p", "-g", "60", "-movflags", "+faststart", str(film)], cwd=GAME, check=True)
    frame = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(cover), "-i", str(film), "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"],
                           check=True, capture_output=True).stdout
    from io import BytesIO
    Image.open(BytesIO(frame)).convert("RGB").save(OUT / f"{name}.webp", quality=82, method=4)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(still, STILLS.items()))
        list(pool.map(clip, CLIPS.items()))
    for f in sorted(OUT.glob("*.mp4")):
        print(f.name, round(f.stat().st_size / 1e6, 1), "MB")
