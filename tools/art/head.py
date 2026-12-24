"""Cut the head out of the studio's white logo, for the menu's top left corner.

    python tools/art/head.py

Writes assets/brand/head-white.webp from assets/brand/logo-white.webp. The chin hangs between the letters, so each loose
shape is kept or dropped as a whole: the letters all have their middle in the lower part. Needs Pillow, numpy and scipy.
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

BRAND = Path(__file__).resolve().parents[2] / "assets/brand"
logo = Image.open(BRAND / "logo-white.webp").convert("RGBA")
pixels = np.array(logo)
shapes, count = nd.label(pixels[..., 3] > 40, structure=np.ones((3, 3)))
middles = nd.center_of_mass(shapes > 0, shapes, range(1, count + 1))
head = np.isin(shapes, [n for n, (y, _) in enumerate(middles, 1) if y < logo.height * .62])
pixels[..., 3] = np.where(nd.binary_dilation(head, iterations=2) & ((shapes == 0) | head), pixels[..., 3], 0)
rows, columns = np.where(pixels[..., 3] > 8)
Image.fromarray(pixels).crop((columns.min(), rows.min(), columns.max() + 1, rows.max() + 1)).save(BRAND / "head-white.webp", lossless=True)
