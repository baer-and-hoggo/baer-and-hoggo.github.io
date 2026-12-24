"""The press pages: the studio's own page and one press kit per game. Needs only Pillow, so they can be rebuilt without the PDF tools.

Run `python tools/presskit/page.py` to rebuild press/index.html (the studio, from studio.json) and farmion/press/index.html
(Farmion's kit, from content.json); build.py also calls it. Every path here is written as seen from press/: `for_game` turns
them into paths from a game's own folder.
"""
from html import escape as E
from pathlib import Path
import hashlib
import json
import re

from PIL import Image

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[1] / 'press'


def asset(path):
    """A page-relative asset URL tagged with its content hash, so a deploy is never hidden behind a cached copy."""
    digest = hashlib.sha1((ROOT / path).read_bytes()).hexdigest()[:10]
    return f'{path}?v={digest}'


def icon(name):
    return f'<svg class="icon" aria-hidden="true"><use href="assets/ui-icons.svg#{name}"></use></svg>'


def shell(tag):
    """The site's own header or footer, read from the Farmion page so every page has the same one."""
    page = (ROOT.parent / 'farmion/index.html').read_text(encoding='utf-8')
    part = re.search(rf'<{tag} class="(?:top|foot)">.*?</{tag}>', page, re.S).group(0)
    return part.replace(' aria-current="page"', '').replace('<a href="../press/">Press</a>', '<a href="../press/" aria-current="page">Press</a>')


def for_game(html):
    """The same page two folders down, in <game>/press/: every address relative to press/ is turned into one from there."""
    up = lambda url: url if re.match(r'(?:[a-z]+:|#|$)', url) else '../' + url if url.startswith('../') else '../../press/' + url
    html = re.sub(r'\b(href|src|data-full)="([^"]*)"', lambda m: f'{m[1]}="{up(m[2])}"', html)
    return re.sub(r'\bsrcset="([^"]*)"', lambda m: 'srcset="' + ', '.join(up(part) for part in m[1].split(', ')) + '"', html)


LAZY = ' loading="lazy"'


def copy(text, label='Copy'):
    """A button that copies `text` as an editor would paste it."""
    return f'<button type="button" class="pk-copy" data-copy-text="{E(text)}">{label}</button>'


def size(path):
    n = (ROOT / path).stat().st_size
    return f'{n / 1e6:.1f} MB' if n > 1e6 else f'{max(1, round(n / 1e3))} KB'


def picture(src, alt, extra=''):
    w, h = Image.open((ROOT / src).resolve()).size
    return f'<img src="{src}" alt="{alt}" width="{w}" height="{h}"{extra}>'


def page_html(C):
    facts = ''.join(f'<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>' for k, v in C['facts'])
    facts_text = '\n'.join(f'{k}: {v}' for k, v in C['facts'])
    features = ''.join(f'<div><h3>{E(t)}</h3><p>{E(b)}</p></div>' for t, b in C['features'])
    features_text = '\n\n'.join(f'{t}\n{b}' for t, b in C['features'])

    tiles = ''.join(
        f'<li><a href="downloads/{file}" download><span class="pk-tile {kind}">{art}</span>'
        f'<strong>{name}</strong><small>{what}, {size("downloads/" + file)}</small>{icon("download")}</a></li>'
        for file, name, what, kind, art in [
            ('Farmion-Press-Assets.zip', 'Everything', 'ZIP', 'is-sky', picture('../assets/farmion/lineup-s.webp', '')),
            ('Farmion-Screenshots.zip', 'Screenshots', 'ZIP', 'is-photo', picture('../assets/farmion/village-s.webp', '')),
            ('Farmion-Logos.zip', 'Logos', 'ZIP', 'is-grass', picture('../assets/farmion/logo.webp', '')),
            ('Farmion-Press-Kit.pdf', 'Press kit', 'PDF', 'is-page', picture('assets/pdf-cover.webp', '')),
        ])

    shots = ''
    for s in C['gallery']:
        src = f'assets/screenshots/farmion-{s["name"]}.jpg'
        big = s['name'] in ('tulip-canal', 'first-snow', 'orchard-terraces')
        small = f'../assets/farmion/{s["name"]}{"" if big else "-s"}.webp'
        title = E(s['title'])
        shots += (f'<li class="is-{s["name"]}"><button type="button" class="shot" data-full="{src}" data-words="{title}" aria-label="Enlarge: {title}">'
                  f'{picture(small, E(s["caption"]), LAZY)}<span>{title}</span></button>'
                  f'<a class="pk-get" href="{src}" download="farmion-{s["name"]}.jpg" aria-label="Download: {title}">{icon("download")}</a></li>')

    logos = ''.join(
        f'<li><a href="assets/brand/{file}" download><span class="pk-tile {kind}">{picture("assets/brand/" + file, "", LAZY)}</span><strong>{title}</strong><small>PNG, {size("assets/brand/" + file)}</small>{icon("download")}</a></li>'
        for file, title, kind in [
            ('farmion-logo.png', 'Farmion logo', 'is-grass'),
            ('chicken.png', 'Farmion chicken', 'is-sky'),
            ('studio-logo.png', 'Studio logo', 'is-paper'),
            ('studio-mascot.png', 'Studio mascots', 'is-plum'),
        ])

    links = [('steam', 'Steam', C['steam']), ('discord', 'Discord', C['discord'])] + [(x['icon'], x['name'], x['url']) for x in C['socials']]
    follow = ''.join(f'<a href="{E(u)}" target="_blank" rel="noopener">{icon(i)}{E(n)}</a>' for i, n, u in links)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Farmion Press Kit | Baer &amp; Hoggo OÜ</title>
  <meta name="description" content="The Farmion press kit: facts, screenshots, logos and contact details from Baer &amp; Hoggo OÜ.">
  <meta name="theme-color" content="#3d7ba9">
  <link rel="canonical" href="https://baerandhoggo.com/farmion/press/">
  <meta property="og:image" content="https://baerandhoggo.com/assets/og/farmion.jpg">
  <link rel="icon" type="image/png" href="../assets/bh-icon.png">
  <link rel="preload" href="../assets/fonts/Baloo2.woff" as="font" type="font/woff" crossorigin>
  <link rel="preload" href="../assets/fonts/Nunito.woff" as="font" type="font/woff" crossorigin>
  <link rel="stylesheet" href="{asset('../css/site.css')}">
  <link rel="stylesheet" href="{asset('styles.css')}">
  <script>document.documentElement.classList.add('js')</script>
  <script type="module" src="{asset('../js/site.js')}"></script>
  <script src="{asset('app.js')}" defer></script>
</head>
<body class="farmion press">
<a class="skip" href="#main">Skip to the press kit</a>
{shell('header')}

<main id="main">
<section class="pk-hero f-sky">
  <div class="sky" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
  <div class="wrap">
    <div class="pk-hero-text">
      <a class="pk-up" href="../farmion/">Farmion</a>
      <h1>{picture('../assets/farmion/logo.webp', 'Farmion')}<span class="pop">Press kit</span></h1>
      <p class="lead">Screenshots, logos, texts and facts about Farmion. Please credit Baer &amp; Hoggo OÜ.</p>
      <div class="btns"><a class="btn btn-main" href="downloads/Farmion-Press-Assets.zip" download>{icon('download')}Download everything</a><a class="btn btn-line" href="mailto:{C['contact']}">{icon('mail')}Email us</a></div>
    </div>
    <div class="pk-fan" aria-hidden="true">{picture('../assets/farmion/tulip-canal.webp', '')}{picture('../assets/farmion/village.webp', '')}{picture('../assets/farmion/farmer.webp', '')}</div>
  </div>
  <div class="grass" aria-hidden="true"></div>
</section>

<section class="pk-part pk-sun edge" id="downloads" aria-labelledby="downloads-title"><div class="wrap">
  <div class="pk-top"><h2 id="downloads-title">Downloads</h2></div>
  <ul class="pk-tiles">{tiles}</ul>
</div></section>

<section class="pk-part f-green edge" id="screenshots" aria-labelledby="screenshots-title"><div class="wrap">
  <div class="pk-top"><h2 class="pop" id="screenshots-title">Screenshots</h2><a class="btn btn-line btn-small" href="downloads/Farmion-Screenshots.zip" download>{icon('download')}All screenshots</a></div>
  <ul class="pk-shots">{shots}</ul>
</div></section>

<section class="pk-part f-rose edge" id="logos" aria-labelledby="logos-title"><div class="wrap">
  <div class="pk-top"><h2 class="pop" id="logos-title">Logos</h2><a class="btn btn-line btn-small" href="downloads/Farmion-Logos.zip" download>{icon('download')}All logos</a></div>
  <ul class="pk-tiles">{logos}</ul>
</div></section>

<section class="pk-part pk-read paper edge" id="about" aria-labelledby="about-title"><div class="wrap">
  <div class="pk-top"><h2 class="title" id="about-title">About Farmion</h2><a class="btn btn-main btn-small" href="downloads/Farmion-Press-Copy.txt" download>{icon('download')}All texts</a></div>
  <div class="pk-about">
    <div class="pk-facts"><div class="pk-head"><h3>Facts</h3>{copy(facts_text)}</div><dl>{facts}</dl></div>
    <div class="pk-texts">
      <div><div class="pk-head"><h3>In short</h3>{copy(C['short'])}</div><p class="pk-big">{E(C['short'])}</p></div>
      <div><div class="pk-head"><h3>In full</h3>{copy(C['long'])}</div>{''.join(f'<p>{E(p)}</p>' for p in C['long'].split(chr(10) * 2))}</div>
    </div>
  </div>
  <div class="pk-head pk-line"><h3>Features</h3>{copy(features_text)}</div>
  <div class="pk-features">{features}</div>
</div></section>

<section class="pk-part pk-studio edge" id="contact" aria-labelledby="contact-title"><div class="wrap">
  <div class="pk-contact">
    <div>
      <h2 class="title" id="contact-title">Press contact</h2>
      <a class="pk-mail" href="mailto:{C['contact']}">{C['contact']}</a>
      <p>{E(C['studio_copy'])}</p>
    </div>
  </div>
  <div class="follow-row">{follow}</div>
</div></section>
</main>

{shell('footer')}

<dialog id="viewer" aria-label="Screenshot viewer">
  <div class="dialog-bar"><p></p><div><a download>Download</a><button type="button" data-go="-1" aria-label="Previous screenshot">←</button><button type="button" data-go="1" aria-label="Next screenshot">→</button><button type="button" data-close>Close</button></div></div>
  <img src="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==" alt="">
</dialog>
</body>
</html>
"""


def studio_html(S):
    """The studio's page. It belongs to no single game: each game with a press kit is one entry in studio.json's `kits`."""
    facts = ''.join(f'<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>' for k, v in S['facts'])
    facts_text = '\n'.join(f'{k}: {v}' for k, v in S['facts'])
    kits = ''.join(f"""
    <article class="pk-kit">
      {picture(k['picture'], '', LAZY)}
      <div><h3>{picture(k['logo'], E(k['name']), LAZY)}</h3><p>{E(k['line'])}</p>
      <div class="btns"><a class="btn btn-main" href="{k['path']}">Open the {E(k['name'])} kit</a><a class="btn btn-line" href="{k['download']}" download>{icon('download')}Download all, {size(k['download'])}</a></div></div>
    </article>""" for k in S['kits'])
    logos = ''.join(
        f'<li><a href="assets/brand/{x["file"]}" download><span class="pk-tile {x["back"]}">{picture("assets/brand/" + x["file"], "", LAZY)}</span><strong>{E(x["title"])}</strong><small>PNG, {size("assets/brand/" + x["file"])}</small>{icon("download")}</a></li>'
        for x in S['logos'])
    follow = ''.join(f'<a href="{E(u)}" target="_blank" rel="noopener">{icon(i)}{E(n)}</a>' for i, n, u in S['socials'])
    title, about = 'Press | Baer &amp; Hoggo', 'Press kits, studio logos, facts and contact details from Baer &amp; Hoggo.'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{about}">
  <meta name="theme-color" content="#150e1e">
  <link rel="canonical" href="https://baerandhoggo.com/press/">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{about}">
  <meta property="og:url" content="https://baerandhoggo.com/press/">
  <meta property="og:image" content="https://baerandhoggo.com/assets/og/home.jpg">
  <link rel="icon" type="image/png" href="../assets/bh-icon.png">
  <link rel="preload" href="../assets/fonts/Rakkas.woff" as="font" type="font/woff" crossorigin>
  <link rel="preload" href="../assets/fonts/Nunito.woff" as="font" type="font/woff" crossorigin>
  <link rel="stylesheet" href="{asset('../css/site.css')}">
  <link rel="stylesheet" href="{asset('styles.css')}">
  <script>document.documentElement.classList.add('js')</script>
  <script type="module" src="{asset('../js/site.js')}"></script>
  <script src="{asset('app.js')}" defer></script>
</head>
<body class="press">
<a class="skip" href="#main">Skip to the press page</a>
{shell('header')}

<main id="main">
<section class="hero hero-wall pk-open">
  <div class="art"><picture><source media="(max-aspect-ratio: 1/1)" srcset="../assets/home/wall-tall.webp"><img src="../assets/home/wall.webp" alt="" width="2240" height="1260" fetchpriority="high"></picture></div>
  <div class="shade"></div>
  <div class="wrap">
    <h1>Press</h1>
    <p>Press kits for our games, and logos and facts about the studio. Please credit Baer &amp; Hoggo OÜ.</p>
    <div class="btns"><a class="btn btn-main" href="mailto:{S['contact']}">{icon('mail')}Email us</a><a class="btn btn-line" href="downloads/Baer-Hoggo-Logos.zip" download>{icon('download')}Studio logos</a></div>
  </div>
</section>

<section class="pk-part pk-dark" id="kits" aria-labelledby="kits-title"><div class="wrap">
  <div class="pk-top"><h2 class="title" id="kits-title">Game press kits</h2></div>{kits}
</div></section>

<section class="pk-part pk-dark pk-lift" id="logos" aria-labelledby="logos-title"><div class="wrap">
  <div class="pk-top"><h2 class="title" id="logos-title">Studio logos</h2><a class="btn btn-line btn-small" href="downloads/Baer-Hoggo-Logos.zip" download>{icon('download')}All studio logos</a></div>
  <ul class="pk-tiles">{logos}</ul>
</div></section>

<section class="pk-part pk-dark" id="about" aria-labelledby="about-title"><div class="wrap">
  <div class="pk-top"><h2 class="title" id="about-title">About the studio</h2></div>
  <div class="pk-about">
    <div class="pk-facts"><div class="pk-head"><h3>Facts</h3>{copy(facts_text)}</div><dl>{facts}</dl></div>
    <div class="pk-texts"><div><div class="pk-head"><h3>In short</h3>{copy(S['short'])}</div><p class="pk-big">{E(S['short'])}</p></div></div>
  </div>
</div></section>

<section class="pk-part pk-dark pk-lift" id="contact" aria-labelledby="contact-title"><div class="wrap">
  <div class="pk-contact">
    <h2 class="title" id="contact-title">Press contact</h2>
    <a class="pk-mail" href="mailto:{S['contact']}">{S['contact']}</a>
  </div>
  <div class="follow-row">{follow}</div>
</div></section>
</main>

{shell('footer')}
</body>
</html>
"""


def write_pages():
    read = lambda name: json.loads((SOURCE / name).read_text(encoding='utf-8'))
    (ROOT / 'index.html').write_text(studio_html(read('studio.json')), encoding='utf-8')
    kit = ROOT.parent / 'farmion/press'
    kit.mkdir(exist_ok=True)
    (kit / 'index.html').write_text(for_game(page_html(read('content.json'))), encoding='utf-8')


if __name__ == '__main__':
    write_pages()
    print('Built press/index.html and farmion/press/index.html')
