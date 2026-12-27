"""The home, Farmion, Eternal Tide, Crown & Coffer and "page not found" pages. Edit the text here, then run:

    python tools/site/pages.py
    python tools/stamp_assets.py
    python tools/presskit/page.py

A new game: add it to GAMES (it then appears in the menu, on the home page and in the footer) and give it a page
function like farmion(), eternal_tide() or crown_and_coffer(), with a page(...) line at the bottom. Its pictures join
the home page's background through WALL in tools/art/wall.py.
"""
from pathlib import Path
import re

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
STEAM = 'https://store.steampowered.com/app/2426390/Farmion/'; DISCORD = 'https://discord.gg/mbnb2mC4K5'
SOCIAL = [('steam', 'Steam', STEAM), ('discord', 'Discord', DISCORD), ('youtube', 'YouTube', 'https://www.youtube.com/@BaerAndHoggo'), ('x', 'X', 'https://x.com/BaerAndHoggo'),
          ('tiktok', 'TikTok', 'https://www.tiktok.com/@baerandhoggo'), ('instagram', 'Instagram', 'https://www.instagram.com/baerandhoggo.games/'), ('reddit', 'Reddit', 'https://www.reddit.com/r/farmion/')]
OUT = 'target="_blank" rel="noopener"'

# folder, name, the line under it in the menu, the menu picture
GAMES = [
    ('farmion', 'Farmion', 'Farming and life sim', 'assets/farmion/tractor-s.webp'),
    ('eternal-tide', 'Eternal Tide', 'Horde strategy', 'assets/eternal-tide/game/titan-s.webp'),
    ('crown-and-coffer', 'Crown &amp; Coffer', 'Medieval strategy', 'assets/crown-and-coffer/meadow-s.webp'),
]

def icon(r, n): return f'<svg class="icon" aria-hidden="true"><use href="{r}press/assets/ui-icons.svg#{n}"></use></svg>'
def img(r, src, alt, cls='', lazy=True, sizes='', small=True):
    w, h = Image.open(ROOT / src).size; s = src.replace('.webp', '-s.webp'); at = ''
    if small and (ROOT / s).exists(): at = f' srcset="{r}{s} {Image.open(ROOT / s).width}w, {r}{src} {w}w" sizes="{sizes or "100vw"}"'
    return f'<img src="{r}{src}"{at} alt="{alt}" width="{w}" height="{h}"' + (f' class="{cls}"' if cls else '') + (' loading="lazy"' if lazy else ' fetchpriority="high"') + '>'
def painting(r, scene, lazy=False):
    return (f'<div class="art">{img(r, f"assets/eternal-tide/game/{scene}.webp", "", lazy=lazy, sizes="(max-width: 899px) 240vw, 100vw")}</div>\n    <div class="shade"></div>')
def shot(r, name, alt, words, sizes, folder='farmion'):
    src = f'assets/{folder}/{name}.webp'
    return f'<button type="button" class="shot" data-full="{r}{src}" data-words="{words}" aria-label="Enlarge: {words}">{img(r, src, alt, sizes=sizes)}<span>{words}</span></button>'

def header(r, here):
    on = lambda n: ' aria-current="page"' if n == here else ''
    games = ''.join(f'<li><a href="{r}{k}/"{on(k)}>{img(r, p, "", small=False)}<span><strong>{n}</strong>{t}</span></a></li>' for k, n, t, p in GAMES)
    return f'''<a class="skip" href="#main">Skip to the page</a>
<header class="top">
  <div class="wrap top-row">
    <a class="top-logo" href="{r or './'}"><img src="{r}assets/brand/head-white.webp" alt="Baer &amp; Hoggo Games, home" width="{HEAD[0]}" height="{HEAD[1]}"></a>
    <button type="button" class="top-menu" aria-expanded="false" aria-controls="menu" aria-label="Menu"><span></span></button>
    <nav class="top-nav" id="menu" aria-label="Main">
      <div class="top-games"><button type="button" aria-expanded="false" aria-controls="games-list">Games</button><ul id="games-list">{games}</ul></div>
      <a href="{r}#studio">Studio</a>
      <a href="{r}press/"{on('press')}>Press</a>
      <a class="only-phone" href="{STEAM}" {OUT}>Wishlist Farmion</a>
    </nav>
    <a class="btn btn-main btn-steam btn-small" href="{STEAM}" {OUT}>{icon(r, 'steam')}Wishlist Farmion</a>
  </div>
</header>'''

def footer(r):
    li = lambda items: ''.join(f'<li><a href="{u}"{" " + OUT if u.startswith("http") else ""}>{t}</a></li>' for t, u in items)
    return f'''<footer class="foot">
  <div class="wrap">
    <div class="foot-row">
      <div><img src="{r}assets/brand/logo-white.webp" alt="Baer &amp; Hoggo" width="{LOGO[0]}" height="{LOGO[1]}" loading="lazy"></div>
      <div><h2>Games</h2><ul>{li([(n, f'{r}{k}/') for k, n, _, _ in GAMES])}</ul></div>
      <div><h2>Studio</h2><ul>{li([('About us', r + '#studio'), ('Press kit', r + 'press/'), ('Privacy', r + 'privacy/'), ('Email us', 'mailto:baerandhoggo@gmail.com')])}</ul></div>
      <div><h2>Follow</h2><ul>{li([(t, u) for _, t, u in SOCIAL if t in ('Steam', 'Discord', 'YouTube', 'X')])}</ul></div>
    </div>
    <div class="foot-end"><span>© 2026 Baer &amp; Hoggo OÜ</span><span>Farmion is published by PlayWay S.A.</span></div>
  </div>
</footer>'''

def follow(r, title, lead, level='h2'):
    links = ''.join(f'<a href="{u}" {OUT}>{icon(r, i)}{t}</a>' for i, t, u in SOCIAL)
    return f'''<section class="follow" aria-labelledby="follow-title">
  <div class="wrap">
    <div class="head"><{level} class="title" id="follow-title">{title}</{level}><p class="lead">{lead}</p></div>
    <div class="follow-row">{links}</div>
  </div>
</section>'''

def page(path, here, title, desc, body, og, theme, cls='', head=''):
    r = '../' if path else ''; url = f'https://baerandhoggo.com/{path}'
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="theme-color" content="{theme}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Baer &amp; Hoggo">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="https://baerandhoggo.com/assets/og/{og}.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" type="image/png" href="{r}assets/bh-icon.png">
{head}  <link rel="stylesheet" href="{r}css/site.css">
  <script>document.documentElement.classList.add('js')</script>
  <script type="module" src="{r}js/site.js"></script>
</head>
<body{f' class="{cls}"' if cls else ''}>
{header(r, here)}

<main id="main">
{body(r)}
</main>

{footer(r)}
</body>
</html>
'''
    out = ROOT / path / 'index.html'; out.parent.mkdir(exist_ok=True); out.write_text(html, encoding='utf-8', newline='\n')

def missing():
    """404.html, which GitHub Pages shows for any address with no page. It is shown at whatever address was asked for, however
    deep, so all it loads and links to is written from the root. Search engines leave it out (noindex)."""
    r = '/'
    (ROOT / '404.html').write_text(f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Page not found | Baer &amp; Hoggo</title>
  <meta name="robots" content="noindex">
  <meta name="theme-color" content="#150e1e">
  <link rel="icon" type="image/png" href="{r}assets/bh-icon.png">
{font(r, 'Rakkas', 'Nunito')}  <link rel="stylesheet" href="{r}css/site.css">
  <script>document.documentElement.classList.add('js')</script>
  <script type="module" src="{r}js/site.js"></script>
</head>
<body>
{header(r, '')}

<main id="main">
<section class="hero hero-lost">
    <div class="art"><picture><source media="(max-width: 899px)" srcset="{r}assets/farmion/maze-404-tall-s.webp 800w, {r}assets/farmion/maze-404-tall.webp 1080w" sizes="100vw">{img(r, 'assets/farmion/maze-404.webp', 'A corn maze at night, its paths cut in the shape of 404', lazy=False)}</picture></div>
    <div class="shade"></div>
    <div class="wrap">
      <div class="hero-text">
        <h1>Lost in the corn</h1>
        <p>Page not found.<br>It may have moved, or the link has a typo.</p>
        <div class="btns"><a class="btn btn-main" href="{r}">Back to the home page</a><a class="btn btn-line" href="{r}#games">Our games</a></div>
      </div>
    </div>
</section>
</main>

{footer(r)}
</body>
</html>
''', encoding='utf-8', newline='\n')

def moved(old, new, name):
    """A page that sends its visitors on, for one whose address changed: links to the old address keep working."""
    url = f'https://baerandhoggo.com/{new}'; to = '../' * old.count('/') + new; out = ROOT / old / 'index.html'; out.parent.mkdir(exist_ok=True)
    out.write_text(f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{name}</title>
  <link rel="canonical" href="{url}">
  <meta http-equiv="refresh" content="0; url={to}">
  <script>location.replace('{to}' + location.search + location.hash)</script>
</head>
<body><p>This page is now at <a href="{to}">{url}</a>.</p></body>
</html>
''', encoding='utf-8', newline='\n')

LOGO = Image.open(ROOT / 'assets/brand/logo-white.webp').size
HEAD = Image.open(ROOT / 'assets/brand/head-white.webp').size
def font(r, *n):
    out = ''
    for f in n:
        ext, mime = ('ttf', 'font/ttf') if (ROOT / f'assets/fonts/{f}.ttf').exists() else ('woff', 'font/woff')
        out += f'  <link rel="preload" href="{r}assets/fonts/{f}.{ext}" as="font" type="{mime}" crossorigin>\n'
    return out

HOME = 'Two farmers with a red tractor, a cow, an alpaca, a sheep and small animals, beside long rows of flowers, a barn and a windmill'
GIANTS = 'A giant Roman with a golden wreath and a red banner fights a huge mammoth, a legion behind him and a purple horde all around'
LINEUP = 'The farmer with an alpaca, a cow, a sheep, a reindeer, a goat and a row of small animals'
def sky(): return '<div class="sky" aria-hidden="true"><i></i><i></i><i></i><i></i></div>'

VIEWER = '''<dialog id="viewer" aria-label="Picture viewer">
  <div class="dialog-bar"><p></p><div><button type="button" data-go="-1" aria-label="Previous picture">←</button><button type="button" data-go="1" aria-label="Next picture">→</button><button type="button" data-close>Close</button></div></div>
  <img src="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==" alt="">
</dialog>'''

def home(r):
    return f'''<section class="hero hero-wall">
    <div class="art"><picture><source media="(max-aspect-ratio: 1/1)" srcset="assets/home/wall-tall.webp"><img src="assets/home/wall.webp" alt="" width="2240" height="1260" fetchpriority="high"></picture></div>
    <div class="shade"></div>
    <div class="wrap">
      <img class="wall-logo" src="assets/brand/logo-white.webp" alt="Baer &amp; Hoggo Games" width="{LOGO[0]}" height="{LOGO[1]}" fetchpriority="high">
      <h1>We make games.</h1>
      <p>Independent developers, helping each other make games.</p>
      <div class="btns"><a class="btn btn-main" href="#games">Our games</a><a class="btn btn-line" href="{DISCORD}" {OUT}>{icon(r, 'discord')}Join our Discord</a></div>
    </div>
</section>

<div id="games">
<section class="band band-farmion farmion" id="farmion" aria-label="Farmion">
  <div class="art"><picture><source media="(max-width: 1023px)" srcset="{r}assets/farmion/home-tall.webp">{img(r, 'assets/farmion/home.webp', HOME, sizes='118vw')}</picture></div>
  <div class="shade"></div>
  <div class="wrap">
    <div class="band-text">
      <h2>{img(r, 'assets/farmion/logo.webp', 'Farmion', 'logo-farmion')}</h2>
      <p class="lead">Grow crops, raise animals and build a village. Play alone or with friends online.</p>
      <ul class="tags"><li>Windows PC on Steam</li><li>Planned for Q1 2027</li></ul>
      <div class="btns"><a class="btn btn-main" href="{STEAM}" {OUT}>{icon(r, 'steam')}Wishlist on Steam</a><a class="btn btn-line" href="farmion/">More about Farmion</a></div>
    </div>
  </div>
</section>

<section class="band band-eternal-tide eternal-tide" id="eternal-tide" aria-label="Eternal Tide">
    <div class="art">{img(r, 'assets/eternal-tide/home.webp', GIANTS, sizes='(max-width: 899px) 240vw, 134vw')}</div>
    <div class="shade"></div>
    <div class="wrap">
      <div class="band-text">
        <h2>{img(r, 'assets/eternal-tide/wordmark.webp', 'Eternal Tide', 'logo-eternal-tide')}</h2>
        <p class="lead">Command armies of up to 100,000 soldiers and fight the endless horde.</p>
        <ul class="tags"><li>Horde strategy game</li><li>In development</li></ul>
        <div class="btns"><a class="btn btn-main" href="eternal-tide/">More about Eternal Tide</a></div>
      </div>
    </div>
</section>

<section class="band band-crown-and-coffer crown-and-coffer" id="crown-and-coffer" aria-label="Crown &amp; Coffer">
    <div class="art">{img(r, 'assets/crown-and-coffer/meadow.webp', '', sizes='(max-width: 899px) 220vw, 100vw')}</div>
    <div class="shade"></div>
    <div class="wrap">
      <div class="band-text">
        <h2>{img(r, 'assets/crown-and-coffer/logo.webp', 'Crown &amp; Coffer', 'logo-crown-and-coffer')}</h2>
        <p class="lead">Build a medieval army and a small town, then watch your soldiers fight other players&#39; armies.</p>
        <ul class="tags"><li>Medieval strategy game</li><li>In development</li></ul>
        <div class="btns"><a class="btn btn-main" href="crown-and-coffer/">More about Crown &amp; Coffer</a></div>
      </div>
    </div>
</section>
</div>

<section class="studio" id="studio" aria-labelledby="studio-title">
  <div class="wrap">
    <h2 class="title" id="studio-title">The studio</h2>
    <p class="lead">Baer &amp; Hoggo is a few independent developers in Europe. Each of us leads our own game from the first idea to release, and the others help out along the way. Questions or ideas? Send us an email.</p>
    <div class="btns"><a class="btn btn-line" href="mailto:baerandhoggo@gmail.com">{icon(r, 'mail')}Email us</a><a class="btn btn-line" href="press/">Press kit</a></div>
  </div>
</section>

{follow(r, 'Follow us', 'News, pictures and clips from our games.')}'''

ORG = '''  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "Organization",
    "@id": "https://baerandhoggo.com/#organization",
    "name": "Baer & Hoggo OÜ",
    "url": "https://baerandhoggo.com/",
    "logo": "https://baerandhoggo.com/logo.png",
    "sameAs": [
      "https://x.com/BaerAndHoggo",
      "https://www.instagram.com/baerandhoggo.games/",
      "https://www.youtube.com/@BaerAndHoggo"
    ]
  }
  </script>
'''

def farmion(r):
    third, half, quarter = '(max-width: 899px) 100vw, 33vw', '(max-width: 899px) 100vw, 60vw', '(max-width: 899px) 50vw, 25vw'
    animals = [('cow', 'Cow'), ('duck', 'Duck'), ('alpaca', 'Alpaca'), ('corgi', 'Corgi'), ('sheep', 'Sheep'), ('hedgehog', 'Hedgehog'), ('pig', 'Pig'), ('peacock', 'Peacock'), ('goat', 'Goat'), ('frog', 'Frog'), ('reindeer', 'Reindeer'), ('chicken', 'Chicken'), ('yak', 'Yak'), ('rabbit', 'Rabbit'), ('goose', 'Goose')]
    herd = ''.join(f'<li>{img(r, f"assets/farmion/animal-{n}.webp", t)}</li>' for n, t in animals)
    fig = lambda n, alt, words, sizes: f'<div>{shot(r, n, alt, words, sizes)}</div>'
    more = [('Open businesses', 'Run a café, buffet, restaurant, grocery store or flower shop, each with its own skill tree.'),
            ('Make cheese', 'Turn six kinds of milk into 66 cheeses. Where you age a wheel decides what it becomes.'),
            ('Get help from robots', 'FarmBot drones tend your fields while you do something else.'),
            ('Progress while offline', 'Crops keep growing and markets keep selling when you are away.')]
    call = f'<a class="btn btn-main" href="{STEAM}" {OUT}>{icon(r, "steam")}Wishlist on Steam</a>'
    return f'''<section class="hero f-hero">
    <div class="art">{img(r, 'assets/farmion/farmer.webp', '', 'spill', lazy=False)}{img(r, 'assets/farmion/farmer.webp', 'A laughing farmer holding up a hoe between fields of tulips, with windmills behind', 'main', lazy=False)}</div>
    <div class="shade"></div>
    <div class="wrap">
      <div class="hero-text">
        <h1>{img(r, 'assets/farmion/logo.webp', 'Farmion', lazy=False)}</h1>
        <p>Build your own farm, grow a village around it and play with friends online.</p>
        <div class="btns">{call}<a class="btn btn-line" href="#trailer">Watch the trailer</a></div>
      </div>
    </div>
</section>

<section class="f-facts edge" aria-label="Quick facts">
  <div class="wrap"><dl>
    <div><dt>Platform</dt><dd>Windows PC on Steam</dd></div>
    <div><dt>Release</dt><dd>Planned for Q1 2027</dd></div>
    <div><dt>Players</dt><dd>Solo or online co-op</dd></div>
    <div><dt>Languages</dt><dd>14, English included</dd></div>
  </dl></div>
</section>

<section class="f-part f-film edge" id="trailer" aria-labelledby="trailer-title">
  <div class="wrap">
    <div class="head"><h2 class="pop" id="trailer-title">Watch the trailer</h2></div>
    <div class="clip"><video controls playsinline preload="none" poster="{r}assets/farmion/trailer.webp" src="{r}assets/farmion/trailer.mp4" width="1920" height="1080" aria-label="Farmion trailer"></video></div>
  </div>
</section>

<section class="f-part f-green edge" id="grow" aria-labelledby="grow-title">
  <div class="wrap">
    <div class="head"><h2 class="pop" id="grow-title">Grow crops</h2><p class="lead">Shape the land, plant your fields, water them and bring in the harvest.</p></div>
    <div class="chores">
      {fig('harvest', 'Two tractors with wide harvesters cutting a field of ripe wheat together', 'Harvest wheat', half)}
      {fig('plough', 'A red tractor pulling a long plough through golden grass', 'Plough your fields', third)}
      {fig('watering', 'A tractor spraying water over rows of young lettuce', 'Water your crops', third)}
    </div>
  </div>
</section>

<section class="f-part f-sky edge" id="animals" aria-labelledby="animals-title">
  {sky()}
  <div class="wrap"><div class="head"><h2 class="pop" id="animals-title">Raise animals</h2><p class="lead">Keep livestock, adopt pets and spot the wildlife that visits your farm.</p></div></div>
  <div class="wrap"><ul class="herd">{herd}</ul></div>
  <div class="grass" aria-hidden="true"></div>
</section>

<section class="f-full" id="village" aria-labelledby="village-title">
    <div class="art">{img(r, 'assets/farmion/village.webp', 'A village from above, with houses, a town hall, a supermarket and a fountain on the square')}</div>
    <div class="shade"></div>
    <div class="wrap"><h2 class="pop" id="village-title">Build a village</h2><p class="lead">Welcome families, upgrade their homes and unlock landmarks. Buses, hot air balloons and a steam train bring visitors to your shops.</p></div>
</section>

<section class="f-full f-seasons" id="seasons" aria-labelledby="seasons-title" data-seasons>
    <div class="seasons">{img(r, 'assets/farmion/tulip-canal.webp', 'Tulip fields along a canal in spring, with a windmill', 'is-on')}{img(r, 'assets/farmion/summer.webp', 'Rows of sunflowers in summer, with tractors harvesting wheat behind them')}{img(r, 'assets/farmion/autumn.webp', 'Fields on a hillside in autumn, with orange trees along a stream')}{img(r, 'assets/farmion/first-snow.webp', 'Snow falling on a red barn, a greenhouse and a pond')}</div>
    <div class="shade"></div>
    <div class="wrap"><h2 class="pop" id="seasons-title">Farm through the seasons</h2><p class="lead">Spring flowers, summer harvests, autumn colours and winter snow change the farm through the year. Greenhouses let you grow in any season.</p>
      <div class="pick" role="group" aria-label="Choose the season"><button type="button" aria-pressed="true">Spring</button><button type="button" aria-pressed="false">Summer</button><button type="button" aria-pressed="false">Autumn</button><button type="button" aria-pressed="false">Winter</button></div></div>
</section>

<section class="f-part f-rose edge" id="style" aria-labelledby="style-title">
  <div class="wrap">
    <div class="head"><h2 class="pop" id="style-title">Ride and dress up</h2><p class="lead">Drive tractors, drills, boats and flying machines, and pick your favourite hat.</p></div>
    <div class="four">
      {shot(r, 'tractor', 'A laughing farmer waving from a red tractor in front of flower fields', 'Tractor', quarter)}
      {shot(r, 'harvester', 'A small green tractor cutting a field of corn with a wide harvester', 'Harvester', quarter)}
      {shot(r, 'flight', 'The farmer flying over the crops on a red machine with four propellers', 'Flying machine', quarter)}
      {shot(r, 'boat', 'The farmer steering a small motor boat across a lake', 'Boat', quarter)}
      {shot(r, 'hat-fox', 'The farmer in an orange cat hat', 'Cat hat', quarter)}
      {shot(r, 'hat-frog', 'The farmer in a green frog hat', 'Frog hat', quarter)}
      {shot(r, 'hat-mouse', 'The farmer in a grey mouse hat', 'Mouse hat', quarter)}
      {shot(r, 'hat-shades', 'The farmer in a patched hat and heart-shaped sunglasses', 'Heart sunglasses', quarter)}
    </div>
  </div>
</section>

<section class="f-more edge" id="more" aria-labelledby="more-title">
  <div class="f-more-art">{img(r, 'assets/farmion/restaurant.webp', 'The farmer serving two guests at a table in the restaurant', sizes='(max-width: 899px) 100vw, 50vw')}</div>
  <div class="f-more-text"><h2 class="pop" id="more-title">Run your farm</h2>
    <dl>{''.join(f'<div><dt>{t}</dt><dd>{b}</dd></div>' for t, b in more)}</dl></div>
</section>

<section class="f-call f-sky edge" aria-labelledby="call-title">
    {sky()}
    <div class="wrap">
      <h2 class="pop" id="call-title">Wishlist Farmion</h2>
      <p class="lead">Steam will let you know when it's out.</p>
      <div class="btns">{call}<a class="btn btn-line" href="{DISCORD}" {OUT}>{icon(r, 'discord')}Join our Discord</a><a class="btn btn-line" href="press/">Press kit</a></div>
      <div class="lineup">{img(r, 'assets/farmion/lineup.webp', LINEUP, sizes='(max-width: 899px) 100vw, 60vw')}</div>
    </div>
    <div class="grass" aria-hidden="true"></div>
</section>

{VIEWER}'''

# In-game clips and pictures, exported by tools/art/gameplay.py: name, words, and for pictures what they show.
CLIPS = [('titan', 'Cave Clans rush a titan'), ('landing', 'Longships land on the beach'), ('siege', 'A legion storms a Viking town at night'), ('burn', 'Flame tanks hold off the horde'),
         ('rome', 'A year in Rome'), ('wake', "The Nomads' walking city, hunted across the dunes"), ('tanks', 'Rome against tanks'), ('legion', 'A legion holds the line against the horde'),
         ('snow', 'One commander against an army in the snow'), ('town', 'From the battlefield to the whole map')]
SHOTS = [('legion', 'Hold the line', 'Rows of Roman legionaries and archers holding back thousands of dark creatures in bursts of purple'),
         ('titan', 'Wake a titan', 'A giant Roman in a red cape and a golden wreath, with a golden army rushing at one side and the purple horde at the other'),
         ('siege', 'Storm the walls', 'A Viking town at night, its roofs on fire, with arrows flying over the wooden wall and its gate'),
         ('riders', 'Send in the cavalry', 'Hundreds of Roman riders in red charging into the back of the horde'),
         ('wake', 'Live on the move', 'A huge walking city on many legs, with striped roofs and red sails, chased by a pack of giant insects'),
         ('rome', 'Build Rome', 'A Roman city with an arena, a domed temple, a round market and golden domes between stone streets'),
         ('map', 'The whole map', 'The world map, with snowy mountains, a Roman town in red borders and the horde in a purple ring beside it'),
         ('station', 'Deep underground', 'Four soldiers firing in the dark halls of an underground pump station, with purple creatures all around them')]

def eternal_tide(r):
    G = 'assets/eternal-tide/game'
    nations = [('spqr', 'SPQR', '#7b1618', '#e5bd52'), ('napoleon', 'Napoleon', '#1f3c8c', '#e3c15c'), ('nomads', 'The Nomads', '#1e5c58', '#e8bd5c'), ('baer', 'Baer Corp', '#1b2a63', '#d8dce6'), ('', 'The Widdershin', '#512670', '#d8b8fa')]
    size = lambda n: 'width="{}" height="{}"'.format(*Image.open(ROOT / f'{G}/clip-{n}.webp').size)
    clips = ''.join(f'''<figure class="clip"><video controls muted playsinline preload="none" poster="{r}{G}/clip-{n}.webp" src="{r}{G}/clip-{n}.mp4" {size(n)} aria-label="{t}"></video><figcaption>{t}</figcaption></figure>''' for n, t in CLIPS)
    shots = ''.join(shot(r, n, alt, t, '(max-width: 899px) 100vw, 60vw' if n == 'legion' else '(max-width: 899px) 50vw, 45vw', 'eternal-tide/game') for n, t, alt in SHOTS)
    return f'''<section class="hero hero-city">
    {painting(r, 'landing')}
    <div class="wrap">
      <div class="hero-text">
        <h1>{img(r, 'assets/eternal-tide/wordmark.webp', 'Eternal Tide', lazy=False)}</h1>
        <p>Command an army of up to 100,000 soldiers and fight the endless horde.</p>
        <div class="btns"><a class="btn btn-main" href="#clips">Watch gameplay</a><a class="btn btn-line" href="{DISCORD}" {OUT}>{icon(r, 'discord')}Join our Discord</a></div>
      </div>
    </div>
</section>

<section class="part" id="clips" aria-labelledby="clips-title">
  <div class="wrap">
    <div class="head"><h2 class="title" id="clips-title">Gameplay</h2><p class="lead">Lead up to 100,000 soldiers in one army, in bands of up to 500. These clips are from the game in development.</p></div>
    <div class="clips">{clips}</div>
  </div>
</section>

<section class="part part-shots" id="screenshots" aria-labelledby="shots-title">
  <div class="wrap">
    <div class="head"><h2 class="title" id="shots-title">Screenshots</h2></div>
    <div class="w-shots">{shots}</div>
  </div>
</section>

<section class="part part-modes" id="modes" aria-labelledby="modes-title">
  <div class="wrap">
    <h2 class="title" id="modes-title">Multiple game modes</h2>
    <p class="lead">Play alone, team up with friends or fight each other.</p>
  </div>
</section>

<section class="part part-nations" id="nations" aria-labelledby="nations-title">
  <div class="wrap">
    <div class="head"><h2 class="title" id="nations-title">Choose your nation</h2><p class="lead">Play as Rome, Napoleon, the Nomads, Baer Corp or the horde.</p></div>
    <ul class="nations">{''.join(f'<li style="--field:{f};--trim:{c}">' + (img(r, f'assets/eternal-tide/emblem-{k}.webp', '') if k else '<span class="eyes" aria-hidden="true"></span>') + f'{n}</li>' for k, n, f, c in nations)}</ul>
  </div>
</section>

<section class="call night" aria-labelledby="call-title">
    <div class="art">{img(r, f'{G}/siege.webp', '')}</div>
    <div class="shade"></div>
    <div class="wrap">
      <h2 class="title" id="call-title">Follow Eternal Tide</h2>
      <p class="lead">The game is in development. Join our Discord for news and pictures.</p>
      <div class="btns"><a class="btn btn-main" href="{DISCORD}" {OUT}>{icon(r, 'discord')}Join our Discord</a><a class="btn btn-line" href="https://www.youtube.com/@BaerAndHoggo" {OUT}>{icon(r, 'youtube')}YouTube</a></div>
    </div>
</section>

{VIEWER}'''

CC_SHOTS = [
    ('market', 'Buy and place your army', 'The shop screen with units for sale at the top, your army board in the middle, your town on the left and the map on the right'),
    ('combos', 'Make units work together', 'A unit picked on the army board, with lines showing which nearby units it helps and its card below'),
    ('town', 'Build your town', 'Placing a Blacksmith in the town next to the keep, with a full army and a trebuchet on the board'),
    ('map', 'Pick your path', 'The campaign map between big battles, showing raids, events and the road ahead'),
    ('duel', 'Face other lords', 'The match screen before a battle between the Mongols and the Holy Roman Empire, showing both armies'),
    ('desert', 'Watch the fight', 'Red riders charging into blue foot soldiers in the desert, with unit health bars at the top and bottom'),
    ('bolts', 'Fire arrows', 'Flaming bolts flying across a green field into red foot soldiers behind tall shields'),
    ('meadow', 'Spears against riders', 'Red pikemen holding long spears against charging blue riders in a green field'),
    ('mountains', 'Fight in the mountains', 'Two medieval armies clashing on a rocky mountain pass'),
]

CC_PILLARS = [
    ('Buy and upgrade units', 'Spend gold, wood and stone in the shop with no timer. Buy extra copies of a unit or building to make it stronger. There are 91 medieval units to find.'),
    ('Place your army', 'Put soldiers, heroes and siege weapons on the board. Where units stand matters: units next to each other can help each other and set off strong combos in battle.'),
    ('Build your town', 'Add buildings next to your keep to earn more gold and make your army stronger. Upgrade your keep to get better units, and build walls to protect it when you lose a battle.'),
    ('Pick your path', 'Between big battles, choose where to go on the map: fight raids for loot, take event rewards or hire free soldiers. Every fourth round, your army fights a rival or another player&#39;s saved army.'),
]

CC_NATIONS = [
    ('england', 'England', '#b23a3a', '#fff6e6', '#f5d887', 'Behind the stakes', 'Archers behind foot soldiers deal more damage.'),
    ('france', 'France', '#2f4f9a', '#fff6e6', '#f5d887', 'En haie', 'Riders lined up side by side charge harder together.'),
    ('holy-roman-empire', 'Holy Roman Empire', '#c9a52e', '#2b1f14', '#5b1b14', 'Pike square', 'Foot soldiers standing together share the damage they take.'),
    ('mongols', 'Mongols', '#4f7a8a', '#fff6e6', '#f5d887', 'Feigned retreat', 'Horse archers fall back when enemies get close, then ride back in.'),
    ('ayyubids', 'Ayyubids', '#2f6b3f', '#fff6e6', '#f5d887', 'Heat of Hattin', 'Front units on the sides slow enemies down while they stay alive.'),
    ('byzantium', 'Byzantium', '#6b2d5c', '#fff6e6', '#f5d887', 'The City endures', 'The second row fights harder once your army drops below half health.'),
]

def crown_and_coffer(r):
    shots = ''.join(shot(r, n, alt, t, '(max-width: 899px) 100vw, 64vw' if n == 'market' else '(max-width: 899px) 50vw, 33vw', 'crown-and-coffer') for n, t, alt in CC_SHOTS)
    pillars = ''.join(f'<li><h3>{t}</h3><p>{b}</p></li>' for t, b in CC_PILLARS)
    nations = ''.join(
        f'<li style="--field:{field};--ink-on:{ink};--gold-on:{gold}">'
        f'<span class="cc-crest"><img src="{r}assets/crown-and-coffer/emblem-{k}.svg" alt="" width="84" height="84" loading="lazy"></span>'
        f'<h3>{name}</h3><span class="cc-passive">{passive}</span><p>{desc}</p></li>'
        for k, name, field, ink, gold, passive, desc in CC_NATIONS
    )
    return f'''<section class="hero cc-hero">
    <div class="art">{img(r, 'assets/crown-and-coffer/field-of-crowns.webp', '', lazy=False, sizes='(max-width: 899px) 220vw, 100vw')}</div>
    <div class="shade"></div>
    <div class="wrap">
      <div class="hero-text">
        <h1>{img(r, 'assets/crown-and-coffer/logo.webp', 'Crown &amp; Coffer', lazy=False)}</h1>
        <p>Buy soldiers and buildings, place your army on the board and win five battles before your keep falls.</p>
        <div class="btns"><a class="btn btn-main" href="#screenshots">See the game</a><a class="btn btn-line" href="{DISCORD}" {OUT}>{icon(r, 'discord')}Join our Discord</a></div>
      </div>
    </div>
</section>

<section class="cc-facts" aria-label="Quick facts">
  <div class="wrap"><dl>
    <div><dt>Genre</dt><dd>Medieval strategy</dd></div>
    <div><dt>Status</dt><dd>In development</dd></div>
    <div><dt>Match length</dt><dd>25–40 minutes</dd></div>
    <div><dt>Battles</dt><dd>Bots &amp; players&#39; armies</dd></div>
  </dl></div>
</section>

<section class="part" id="screenshots" aria-labelledby="shots-title">
  <div class="wrap">
    <div class="head"><h2 class="title" id="shots-title">Screenshots</h2><p class="lead">From the shop and the map to the battlefield.</p></div>
    <div class="cc-shots">{shots}</div>
  </div>
</section>

<section class="part cc-alt" id="features" aria-labelledby="features-title">
  <div class="wrap">
    <div class="head"><h2 class="title" id="features-title">How it plays</h2><p class="lead">Real medieval nations and weapons. No magic or monsters.</p></div>
    <ul class="cc-pillars">{pillars}</ul>
  </div>
</section>

<section class="part" id="nations" aria-labelledby="nations-title">
  <div class="wrap">
    <div class="head"><h2 class="title" id="nations-title">Choose your nation</h2><p class="lead">Play as one of six nations. Each has its own special rule, three unique units and its own building.</p></div>
    <ul class="cc-nations">{nations}</ul>
  </div>
</section>

<section class="call cc-call" aria-labelledby="call-title">
    <div class="art">{img(r, 'assets/crown-and-coffer/meadow.webp', '')}</div>
    <div class="shade"></div>
    <div class="wrap">
      <h2 class="title" id="call-title">Follow Crown &amp; Coffer</h2>
      <p class="lead">The game is in development. Join our Discord or YouTube for news and playtests.</p>
      <div class="btns"><a class="btn btn-main" href="{DISCORD}" {OUT}>{icon(r, 'discord')}Join our Discord</a><a class="btn btn-line" href="https://www.youtube.com/@BaerAndHoggo" {OUT}>{icon(r, 'youtube')}YouTube</a></div>
    </div>
</section>

{VIEWER}'''

if __name__ == '__main__':
    page('', 'home', 'Baer &amp; Hoggo | Independent European game studio', 'Baer &amp; Hoggo is an independent European game studio, working on Farmion, Eternal Tide and Crown &amp; Coffer.', home, 'home', '#150e1e', 'home', head=font('', 'Rakkas', 'Nunito') + ORG)
    page('farmion/', 'farmion', 'Farmion | Cozy farming and life sim', 'Grow crops, raise animals and build a village, alone or with friends in online co-op. Farmion is planned for Windows PC on Steam in Q1 2027.', farmion, 'farmion', '#385b23', 'farmion', font('../', 'Baloo2', 'Nunito'))
    page('eternal-tide/', 'eternal-tide', 'Eternal Tide | Horde strategy game', 'Raise armies of up to 100,000 soldiers and fight the endless horde. Eternal Tide is a strategy game in development at Baer &amp; Hoggo.', eternal_tide, 'eternal-tide', '#0e0f22', 'eternal-tide', font('../', 'Cinzel', 'Nunito'))
    page('crown-and-coffer/', 'crown-and-coffer', 'Crown &amp; Coffer | Medieval strategy game', 'Lead a medieval nation, buy soldiers and buildings, place your army on the board and watch battles play out against other players&#39; armies.', crown_and_coffer, 'crown-and-coffer', '#efe4cb', 'crown-and-coffer', font('../', 'Fondamento', 'Nunito'))
    moved('widdershins/', 'eternal-tide/', 'Eternal Tide')  # its name until 23 December 2026
    missing()
    moved('press/farmion/', 'farmion/press/', 'Farmion Press Kit')
    # The privacy page is written by hand; only its menu and footer come from here.
    privacy = ROOT / 'privacy/index.html'; text = privacy.read_text(encoding='utf-8')
    text = re.sub(r'<header class="top">.*?</header>', lambda _: header('../', 'privacy').split('\n', 1)[1], text, flags=re.S)
    privacy.write_text(re.sub(r'<footer class="foot">.*?</footer>', lambda _: footer('../'), text, flags=re.S), encoding='utf-8', newline='\n')
    print('pages written')
