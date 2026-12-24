"""Export Eternal Tide's in-game pictures and clips for the website.

    python tools/art/gameplay.py [path to the game's checkout] [name ...]

FILMED are the game's own films (its Tools/film: `python Tools/film/film.py <film> --cut wide --rate 30`), read from
Tools/out/film/<film>/. STILLS and CLIPS are older pictures and recordings, kept in Tools/out/website. Neither is in git:
what this computer has no source of is left as it is here, and said. With names after the path, only those are made.
Writes assets/eternal-tide/game/<name>.webp, <name>-s.webp and <name>.mp4. Needs Pillow and ffmpeg.
The frame counter in the HUD is painted over with the bar beside it. Nothing else in a picture is touched.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
GAME = (Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "WiddershinsGame") / "Tools/out"
OUT = ROOT / "assets/eternal-tide/game"
FILM = "film/{0}/{0}_wide_1440p.mp4".format

# A clip of a film. name: (film, from, seconds, quality, second of the clip its cover is taken from)
FILMED = {
    "clip-titan": ("trailer_titan", 0, 10.5, 25, 5.5),
    "clip-landing": ("trailer_landing", 0, 10.2, 25, 6.4),
    "clip-siege": ("trailer_siege_night", 0, 10.1, 25, 10),
    "clip-rome": ("trailer_year_in_rome", 0, 7.3, 24, .3),
    "clip-burn": ("clip_burn", 0, 7.5, 26, 2.8),
    "clip-tanks": ("trailer_rome_vs_tanks", 0, 10.8, 26, 5),
    "clip-wake": ("trailer_wake", 0, 9.5, 25, 3.4),
}
# A picture out of a film. name: (film, second)
FRAMES = {
    "titan": ("trailer_titan", 5.8),
    "siege": ("trailer_siege_night", 10.05),
    "rome": ("trailer_year_in_rome", .3),
    "wake": ("trailer_wake", 3.4),
}
# name: (picture, does the HUD show its frame counter, crop box or None). website/ holds what was picked on 22 December 2026.
STILLS = {
    "landing": ("website/landing.png", False, None),  # trailer_landing as it was at first (c13de4efd): open sea at the left, for the logo
    "legion": ("website/legion.jpg", False, None),
    "riders": ("website/riders.jpg", False, None),
    "town": ("website/town.jpg", False, None),
    "map": ("website/map.jpg", False, None),
    "station": ("website/station.png", True, None),
    "winch": ("website/winch.png", True, None),
    "swarm": ("website/survivors_330.png", False, None),
    "storm": ("website/survivors_900.png", False, None),
    "city": ("website/soaked_town.png", False, None),
    "heart": ("website/heart.png", False, None),
}
# name: (source, input options, filter, quality, second the cover picture is taken from)
CLIPS = {
    "clip-legion": ("website/legion.mp4", [], "scale=1440:-2:flags=lanczos", 24, 7),
    "clip-town": ("website/zoom.mp4", [], "scale=1440:-2:flags=lanczos", 23, 3.5),
    "clip-snow": ("website/snow.mp4", ["-t", "17"], "null", 25, 6.6),
}
FULL = 1920  # a picture's width; its small one is 900


def save(picture, name):
    if picture.width > FULL:
        picture = picture.resize((FULL, round(FULL * picture.height / picture.width)), Image.LANCZOS)
    picture.save(OUT / f"{name}.webp", quality=84, method=4)
    small = picture.resize((900, round(900 * picture.height / picture.width)), Image.LANCZOS)
    small.save(OUT / f"{name}-s.webp", quality=80, method=4)


def frame(film, second):
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(second), "-i", str(film), "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"],
                         check=True, capture_output=True).stdout
    return Image.open(BytesIO(png)).convert("RGB")


def still(name):
    source, counter, box = STILLS[name]
    picture = Image.open(GAME / source).convert("RGB")
    if counter:  # "57 FPS" near the right end of the top bar
        for x in range(1784, 1848, 8):
            picture.paste(picture.crop((1772, 14, 1780, 44)), (x, 14))
    save(picture.crop(box) if box else picture, name)


def clip(name):
    if name in FILMED:
        film, start, seconds, quality, cover = FILMED[name]
        source, options, how = FILM(film), ["-ss", str(start), "-t", str(seconds)], "scale=1440:-2:flags=lanczos"
    else:
        source, options, how, quality, cover = CLIPS[name]
    out = OUT / f"{name}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *options, "-i", source, "-an", "-vf", how, "-c:v", "libx264", "-preset", "slow", "-crf", str(quality),
                    "-maxrate", "4500k", "-bufsize", "9M", "-pix_fmt", "yuv420p", "-g", "60", "-movflags", "+faststart", str(out)], cwd=GAME, check=True)
    frame(out, cover).save(OUT / f"{name}.webp", quality=82, method=4)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    sources = {**{n: FILM(v[0]) for n, v in {**FILMED, **FRAMES}.items()}, **{n: v[0] for n, v in {**STILLS, **CLIPS}.items()}}
    asked = sys.argv[2:] or list(sources)
    here = [n for n in asked if (GAME / sources[n]).exists()]
    for n in asked:
        if n not in here:
            print(f"{n}: left as it is, no {GAME / sources[n]}")
    make = lambda n: still(n) if n in STILLS else save(frame(GAME / FILM(FRAMES[n][0]), FRAMES[n][1]), n) if n in FRAMES else clip(n)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(make, here))
    for n in here:
        f = OUT / f"{n}.mp4" if n.startswith("clip-") else OUT / f"{n}.webp"
        print(f.name, round(f.stat().st_size / 1e6, 2), "MB")
