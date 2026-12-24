"""Build the press page and its downloads: PDF, texts, three ZIPs and the source manifest.

Run `python tools/presskit/build.py` with Pillow installed. The PDF is an HTML page printed by Edge or Chrome,
so one of them must be on the machine. Pictures and logos go into the ZIPs unchanged.
"""
from html import escape as E
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import time
import zipfile

from PIL import Image

from page import page_html

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[1] / 'press'
C = json.loads((SOURCE / 'content.json').read_text(encoding='utf-8'))
DOWNLOADS = ROOT / 'downloads'
STEAM = C['steam']
SHOTS = [ROOT / f'assets/screenshots/farmion-{s["name"]}.jpg' for s in C['gallery']]
BRAND = [ROOT / 'assets/brand' / n for n in ('farmion-logo.png', 'chicken.png', 'studio-logo.png', 'studio-mascot.png')]


def browser():
    names = ['msedge', 'google-chrome', 'chromium', 'chrome']
    places = [r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe', r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
              r'C:\Program Files\Google\Chrome\Application\chrome.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome']
    found = next((shutil.which(n) for n in names if shutil.which(n)), None) or next((p for p in places if Path(p).exists()), None)
    if not found:
        raise SystemExit('The PDF needs Edge or Chrome on this machine.')
    return found


CSS = """
@font-face { font-family: Baloo; src: url(../assets/fonts/Baloo2.woff); font-weight: 400 800; }
@font-face { font-family: Nunito; src: url(../assets/fonts/Nunito.woff); font-weight: 200 1000; }
@page { size: 210mm 297mm; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font: 500 10.6pt/1.5 Nunito; color: #16283a; -webkit-print-color-adjust: exact; }
section { position: relative; width: 210mm; height: 297mm; padding: 17mm 17mm 20mm; overflow: hidden; break-after: page; }
section:last-child { break-after: auto; }
h1, h2, h3, dt.big { font-family: Baloo; font-weight: 800; line-height: 1.1; }
h2 { font-size: 30pt; margin-bottom: 7mm; }
h3 { font-size: 14pt; margin-bottom: 1.5mm; }
p + p { margin-top: 3mm; }
a { color: inherit; font-weight: 800; }
img { display: block; }
.foot { position: absolute; left: 17mm; right: 17mm; bottom: 9mm; display: flex; justify-content: space-between; font-size: 8.5pt; font-weight: 700; opacity: .8; }
.cover { padding: 0; background: #1273c4; color: #fff; text-align: center; }
.cover .logo { width: 128mm; margin: 24mm auto 0; }
.cover h1 { font-size: 35pt; margin-top: 7mm; }
.cover .line { font-weight: 700; font-size: 13pt; margin: 3mm 30mm 0; }
.cover .cast { position: absolute; left: 6mm; bottom: 47mm; width: 198mm; }
.cover .ground { position: absolute; inset: auto 0 0; height: 97mm; background: url(../assets/farmion/grass.png) 50% 0 / 270mm auto repeat-x; image-rendering: pixelated; }
.cover .cloud { position: absolute; image-rendering: pixelated; opacity: .92; }
.cover dl { position: absolute; inset: auto 0 0; display: grid; grid-template-columns: repeat(3, 1fr); padding: 7mm 17mm 9mm; background: #ffcb2e; color: #3b2100; text-align: left; }
.cover dt { font-weight: 700; font-size: 9.5pt; }
.cover dd { font: 800 14pt/1.2 Baloo; }
.two { display: grid; grid-template-columns: 62mm 1fr; gap: 12mm; }
.facts { padding: 5mm 6mm; border-radius: 5mm; background: #eaf5fd; }
.facts div { padding: 2.1mm 0; border-top: .5mm solid #cfe4f4; }
.facts div:first-child { border: 0; }
.facts dt { font-size: 8.6pt; color: #43566a; }
.facts dd { font-weight: 800; font-size: 10pt; line-height: 1.35; }
.short { font-size: 12.4pt; font-weight: 700; margin-bottom: 7mm; }
.wide { width: 100%; height: 66mm; object-fit: cover; border-radius: 5mm; margin-top: 9mm; }
.green { background: #2c7717; color: #fff; }
.features { display: grid; grid-template-columns: 1fr 1fr; gap: 8mm 10mm; }
.features h3 { color: #ffd84f; }
.shots { display: grid; grid-template-columns: repeat(3, 1fr); gap: 7mm 5mm; }
.shots img { width: 100%; height: 31mm; object-fit: cover; border: 1.2mm solid #fff; border-radius: 4mm; }
.shots figcaption { font-weight: 800; margin-top: 1.5mm; }
.rose { background: #c4325c; color: #fff; }
.studio { background: #150e1e; color: #fbf1e1; }
.logos { display: grid; grid-template-columns: repeat(4, 1fr); gap: 5mm; margin-bottom: 14mm; }
.logos div { height: 38mm; padding: 4mm; border-radius: 4mm; }
.logos img { width: 100%; height: 100%; object-fit: contain; }
.logos figcaption { font-weight: 800; font-size: 9.5pt; margin-top: 2mm; }
.team { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; margin: 6mm 0 14mm; }
.team div { padding: 5mm 6mm; border-radius: 4mm; background: #251a37; }
.mail { display: block; font: 800 21pt/1.2 Baloo; color: #ff9d42; margin-bottom: 9mm; }
.links { display: grid; grid-template-columns: 96mm 1fr; gap: 2.5mm 4mm; font-size: 10pt; }
.links div { display: flex; }
.links span { flex: none; width: 21mm; opacity: .8; }
"""


def pdf_html():
    """The press kit as five A4 pages. Paths are relative to press/, where the page is written while printing."""
    fact = dict(C['facts'])
    img = lambda src, cls='': f'<img src="{src}" alt=""' + (f' class="{cls}"' if cls else '') + '>'
    foot = lambda n: f'<div class="foot"><span>Farmion press kit, {E(C["edition"])}</span><span>{n} / 5</span></div>'
    rows = ''.join(f'<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>' for k, v in C['facts'])
    features = ''.join(f'<div><h3>{E(t)}</h3><p>{E(b)}</p></div>' for t, b in C['features'])
    shots = ''.join(f'<figure>{img(p.relative_to(ROOT).as_posix())}<figcaption>{E(s["title"])}</figcaption></figure>' for p, s in zip(SHOTS, C['gallery']))
    logos = ''.join(f'<figure><div style="background:{c}">{img("assets/brand/" + f)}</div><figcaption>{t}</figcaption></figure>' for f, t, c in [
        ('farmion-logo.png', 'Farmion logo', '#2c7717'), ('chicken.png', 'Farmion chicken', '#2f9bea'), ('studio-logo.png', 'Studio logo', '#fff'), ('studio-mascot.png', 'Studio mascots', '#3a2a52')])
    team = ''.join(f'<div><h3>{E(p["name"])}</h3><p>{E(p["role"])}, {E(p["country"])}</p>' + (f'<a href="{E(p["linkedin"])}">LinkedIn</a>' if 'linkedin' in p else '') + '</div>' for p in C['team'])
    short = lambda u: E(u.replace('https://', '').replace('www.', '').rstrip('/'))
    links = ''.join(f'<div><span>{E(n)}</span><a href="{E(u)}">{short(u)}</a></div>' for n, u in
                    [('Website', 'https://baerandhoggo.com/'), ('Discord', C['discord'])] + [(x['name'], x['url']) for x in C['socials']])
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Farmion Press Kit | {E(C['studio'])}</title><style>{CSS}</style></head><body>
<section class="cover">{img('../assets/farmion/cloud1.png', 'cloud" style="left:9mm;top:62mm;width:48mm')}{img('../assets/farmion/cloud2.png', 'cloud" style="right:-8mm;top:16mm;width:42mm')}{img('../assets/farmion/cloud1.png', 'cloud" style="right:20mm;top:96mm;width:38mm')}
  {img('../assets/farmion/logo.webp', 'logo')}<h1>Press kit</h1><p class="line">A cozy voxel farming and life sim. Grow crops, build a village and play with friends.</p>
  <div class="ground"></div>{img('../assets/farmion/lineup.webp', 'cast')}
  <dl><div><dt>Planned release</dt><dd>{E(fact['Planned release'])}</dd></div><div><dt>Platform</dt><dd>Windows PC on Steam</dd></div><div><dt>Players</dt><dd>Solo or online co-op</dd></div></dl></section>
<section><h2>About Farmion</h2><div class="two"><dl class="facts">{rows}</dl><div><p class="short">{E(C['short'])}</p>{''.join(f'<p>{E(p)}</p>' for p in C['long'].split(chr(10) * 2))}</div></div>{img(SHOTS[1].relative_to(ROOT).as_posix(), 'wide')}{foot(2)}</section>
<section class="green"><h2>Features</h2><div class="features">{features}</div>{foot(3)}</section>
<section class="rose"><h2>Screenshots</h2><div class="shots">{shots}</div>{foot(4)}</section>
<section class="studio"><h2>Logos</h2><div class="logos">{logos}</div><h2>The studio</h2><p>{E(C['studio_copy'])}</p><div class="team">{team}</div><h2>Press contact</h2><a class="mail" href="mailto:{C['contact']}">{C['contact']}</a><div class="links"><div><span>Steam</span><a href="{E(STEAM)}">{short(STEAM)}</a></div>{links}</div>{foot(5)}</section>
</body></html>"""


def make_pdf():
    """Print the pages, and keep a small picture of the cover for the press page."""
    page = ROOT / 'pdf-print.html'
    page.write_text(pdf_html(), encoding='utf-8')
    exe = browser()
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            def run(name, out, *more):
                subprocess.run([exe, '--headless=new', '--disable-gpu', '--no-first-run', '--allow-file-access-from-files', f'--user-data-dir={Path(tmp, name)}', *more, page.as_uri()],
                               check=True, timeout=90, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                # On Windows the browser hands over to a second process and returns at once, so wait for the finished file.
                size, end = -1, time.time() + 60
                while time.time() < end:
                    now = Path(out).stat().st_size if Path(out).exists() else -1
                    if now > 0 and now == size:
                        return
                    size = now
                    time.sleep(.7)
                raise SystemExit(f'The browser did not write {out}.')
            run('pdf', f'{tmp}/kit.pdf', '--no-pdf-header-footer', f'--print-to-pdf={Path(tmp, "kit.pdf")}')
            run('cover', f'{tmp}/cover.png', '--hide-scrollbars', '--window-size=794,1123', f'--screenshot={Path(tmp, "cover.png")}')
            shutil.copyfile(f'{tmp}/kit.pdf', DOWNLOADS / 'Farmion-Press-Kit.pdf')
            with Image.open(f'{tmp}/cover.png') as cover:
                cover.convert('RGB').resize((520, 735), Image.LANCZOS).save(ROOT / 'assets/pdf-cover.webp', quality=82, method=6)
    finally:
        page.unlink()
    pages = len(re.findall(rb'/Type\s*/Page[^s]', (DOWNLOADS / 'Farmion-Press-Kit.pdf').read_bytes()))
    if pages != 5:
        raise SystemExit(f'The PDF has {pages} pages instead of 5: some text no longer fits its page.')


def text_copy():
    lines=['FARMION | PRESS COPY', 'Baer & Hoggo OÜ', 'Facts checked: '+C['verified'],'','FACT SHEET']
    lines += [f'{k}: {v}' for k,v in C['facts']]
    lines += ['', 'SHORT DESCRIPTION', C['short'], '', 'FULL DESCRIPTION', C['long'], '', 'IN THE GAME', ', '.join(C['in_game']), '', 'FEATURES']
    lines += [f'{title}\n{body}\n' for title,body in C['features']]
    lines += ['', 'ABOUT THE STUDIO', C['studio_copy'], '', 'TEAM']
    for person in C['team']:
        lines += [f"{person['name']} - {person['role']} - {person['country']}"]
        if 'linkedin' in person: lines += [person['linkedin']]
    lines += ['','PRESS CONTACT',C['contact'],'','OFFICIAL LINKS',STEAM,C['website'],C['discord'],*[x['name']+': '+x['url'] for x in C['socials']],'','DEVELOPMENT STATUS','Farmion is in development and planned to release on Steam in Q1 2027. Features and visuals may change. Community creation tools are planned; Steam Workshop support is not confirmed.','', 'IMAGE CREDIT','Farmion / Baer & Hoggo OÜ.']
    return '\n'.join(lines)+'\n'


def package():
    screenshots = f'{len(SHOTS)} pictures from the game in development.\nCredit: Farmion / Baer & Hoggo OÜ.\n'
    logos = 'Transparent PNG artwork. Please keep the proportions and colors.\nCredit: Farmion / Baer & Hoggo OÜ.\n'
    everything = (f'FARMION / PRESS ASSETS\n{C["edition"]}\n\n{len(SHOTS)} pictures from the game, the logos, a five-page PDF and the press texts.\n\n'
                  f'Credit: Farmion / Baer & Hoggo OÜ.\nContact: {C["contact"]}\nSteam: {STEAM}\n\nThe game is in development. Features and visuals may change.\n')
    inside = lambda files: [(p, p.relative_to(ROOT / 'assets').as_posix()) for p in files]
    extra = [(DOWNLOADS / n, n) for n in ('Farmion-Press-Kit.pdf', 'Farmion-Press-Copy.txt')] + [(ROOT / 'asset-manifest.json', 'asset-manifest.json')]
    for name, files, readme in [('Farmion-Screenshots', [(p, p.name) for p in SHOTS], screenshots),
                                ('Farmion-Logos', [(p, p.name) for p in BRAND], logos),
                                ('Farmion-Press-Assets', inside(SHOTS + BRAND) + extra, everything)]:
        with zipfile.ZipFile(DOWNLOADS / f'{name}.zip', 'w', zipfile.ZIP_DEFLATED) as z:
            for path, place in files:
                z.write(path, f'{name}/{place}')
            z.writestr(f'{name}/README.txt', readme)


def manifest():
    captions = {f'farmion-{s["name"]}.jpg': s['caption'] for s in C['gallery']}
    assets = []
    for p in SHOTS + BRAND:
        with Image.open(p) as im:
            record = {'file': p.relative_to(ROOT).as_posix(), 'size': im.size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest(),
                      'kind': 'picture from the game' if p in SHOTS else 'brand artwork'}
        if p.name in captions:
            record['caption'] = captions[p.name]
        assets.append(record)
    data = {'game': 'Farmion', 'credit': C['studio'], 'verified': C['verified'], 'fact_sources': [STEAM, C['website']], 'assets': assets}
    (ROOT / 'asset-manifest.json').write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    DOWNLOADS.mkdir(exist_ok=True)
    (DOWNLOADS / 'Farmion-Press-Copy.txt').write_text(text_copy(), encoding='utf-8')
    manifest()
    make_pdf()
    package()
    (ROOT / 'index.html').write_text(page_html(C), encoding='utf-8')
    print('Built the press page, a five-page PDF, the texts, the manifest and three ZIPs.')
