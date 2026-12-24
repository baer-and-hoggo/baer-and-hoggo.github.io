"""Tags the stylesheets, scripts, pictures, clips and downloads the pages load with their content hash.

The CDN in front of GitHub Pages lets browsers keep files for hours, so an untagged
deploy shows visitors a new page on old styles and old pictures. Run after changing any of them, and
after tools/site/pages.py and tools/presskit/page.py, which write the pages untagged:
`python tools/stamp_assets.py`.
"""
from pathlib import Path
import hashlib
import re

ROOT = Path(__file__).resolve().parents[1]
PAGES = [ROOT / 'index.html', ROOT / 'farmion' / 'index.html', ROOT / 'eternal-tide' / 'index.html',
         ROOT / 'crown-and-coffer' / 'index.html', ROOT / 'press' / 'index.html',
         ROOT / 'farmion' / 'press' / 'index.html', ROOT / 'privacy' / 'index.html', ROOT / '404.html']
ASSET = re.compile(r'(href|src)="((?:/|(?:\.\./)*)(?:[\w-]+/)*[\w.-]+\.(?:css|js|pdf|zip|txt))(?:\?v=[0-9a-f]+)?"')


MEDIA = re.compile(r'\b(src|srcset|poster|data-full)="([^"]+)"')
PICTURE = re.compile(r'((?:/|(?:\.\./)*)(?:[\w-]+/)*[\w.-]+\.(?:webp|png|jpg|mp4))(?:\?v=[0-9a-f]+)?')


def stamp_page(page):
    def tagged(path):
        at = ROOT / path[1:] if path.startswith('/') else page.parent / path  # 404.html writes its paths from the root
        return f'{path}?v={hashlib.sha1(at.resolve().read_bytes()).hexdigest()[:10]}'

    html = ASSET.sub(lambda m: f'{m[1]}="{tagged(m[2])}"', page.read_text(encoding='utf-8'))
    html = MEDIA.sub(lambda m: f'{m[1]}="{PICTURE.sub(lambda p: tagged(p[1]), m[2])}"', html)
    page.write_text(html, encoding='utf-8')


for page in PAGES:
    stamp_page(page)
    print(f'Stamped {page.relative_to(ROOT).as_posix()}')
