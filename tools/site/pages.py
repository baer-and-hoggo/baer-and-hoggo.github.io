"""The home, Farmion and Eternal Tide pages. Edit the text here, then run:

    python tools/site/pages.py
    python tools/stamp_assets.py
    python tools/presskit/page.py

A new game: add it to GAMES (it then appears in the menu, on the home page and in the footer) and give it a page
function like farmion() or eternal_tide(), with a page(...) line at the bottom. Its pictures join the home page's
background through WALL in tools/art/wall.py.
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
    <a class="top-logo" href="{r or './'}"><img src="{r}assets/brand/logo-white.webp" alt="Baer &amp; Hoggo Games, home" width="{LOGO[0]}" height="{LOGO[1]}"></a>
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

def moved(old, new, name):
    """A page that sends its visitors on, for a game that was renamed: links to the old address keep working."""
    url = f'https://baerandhoggo.com/{new}'; out = ROOT / old / 'index.html'; out.parent.mkdir(exist_ok=True)
    out.write_text(f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{name}</title>
  <link rel="canonical" href="{url}">
  <meta http-equiv="refresh" content="0; url=../{new}">
  <script>location.replace('../{new}' + location.search + location.hash)</script>
</head>
<body><p>This page is now at <a href="../{new}">{url}</a>.</p></body>
</html>
''', encoding='utf-8', newline='\n')

LOGO = Image.open(ROOT / 'assets/brand/logo-white.webp').size
font = lambda r, *n: ''.join(f'  <link rel="preload" href="{r}assets/fonts/{f}.woff" as="font" type="font/woff" crossorigin>\n' for f in n)

LINEUP = 'The farmer with an alpaca, a cow, a sheep, a reindeer, a goat and a row of small animals'
def sky(): return '<div class="sky" aria-hidden="true"><i></i><i></i><i></i><i></i></div>'

VIEWER = '''<dialog id="viewer" aria-label="Picture viewer">
  <div class="dialog-bar"><p></p><div><button type="button" data-go="-1" aria-label="Previous picture">←</button><button type="button" data-go="1" aria-label="Next picture">→</button><button type="button" data-close>Close</button></div></div>
  <img src="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==" alt="">
</dialog>'''

def home(r):
    flag = lambda n, c: f'<svg class="flag" role="img" aria-label="{c}" viewBox="0 0 16 11"><use href="press/assets/ui-icons.svg#{n}"></use></svg>'
    return f'''<section class="hero hero-wall">
    <div class="art"><picture><source media="(max-aspect-ratio: 1/1)" srcset="assets/home/wall-tall.webp"><img src="assets/home/wall.webp" alt="" width="2240" height="1260" fetchpriority="high"></picture></div>
    <div class="shade"></div>
    <div class="wrap">
      <img class="wall-logo" src="assets/brand/logo-white.webp" alt="Baer &amp; Hoggo Games" width="{LOGO[0]}" height="{LOGO[1]}" fetchpriority="high">
      <h1>We make games.</h1>
      <p>Baer &amp; Hoggo is an independent game studio from the Netherlands and Estonia.</p>
      <div class="btns"><a class="btn btn-main" href="#games">Our games</a><a class="btn btn-line" href="{DISCORD}" {OUT}>{icon(r, 'discord')}Join our Discord</a></div>
    </div>
</section>

<div id="games">
<section class="band band-farmion farmion edge" id="farmion" aria-label="Farmion">
  {sky()}
  <div class="wrap band-row">
    <div class="band-text">
      <h2>{img(r, 'assets/farmion/logo.webp', 'Farmion', 'logo-farmion')}</h2>
      <p class="lead">Grow crops, raise animals and build a village. Play alone or with friends online.</p>
      <ul class="tags"><li>Windows PC on Steam</li><li>Planned for Q1 2027</li></ul>
      <div class="btns"><a class="btn btn-main" href="{STEAM}" {OUT}>{icon(r, 'steam')}Wishlist on Steam</a><a class="btn btn-line" href="farmion/">More about Farmion</a></div>
    </div>
    <div class="lineup">{img(r, 'assets/farmion/lineup.webp', LINEUP, sizes='(max-width: 899px) 100vw, 60vw')}</div>
  </div>
  <div class="grass" aria-hidden="true"></div>
</section>

<section class="band band-eternal-tide eternal-tide" id="eternal-tide" aria-label="Eternal Tide">
    {painting(r, 'titan', True)}
    <div class="wrap">
      <div class="band-text">
        <h2>{img(r, 'assets/eternal-tide/wordmark.webp', 'Eternal Tide', 'logo-eternal-tide')}</h2>
        <p class="lead">Command armies of up to 100,000 soldiers and fight the endless horde.</p>
        <ul class="tags"><li>Horde strategy game</li><li>In development</li></ul>
        <div class="btns"><a class="btn btn-main" href="eternal-tide/">More about Eternal Tide</a></div>
      </div>
    </div>
</section>
</div>

<section class="studio" id="studio" aria-labelledby="studio-title">
  <div class="wrap studio-row">
    <div class="copy">
      <h2 class="title" id="studio-title">The studio</h2>
      <p class="lead">Baer &amp; Hoggo is a small independent studio in the European Union, run by Jesse and Kristo. Questions or ideas? Send us an email.</p>
      <div class="btns"><a class="btn btn-line" href="mailto:baerandhoggo@gmail.com">{icon(r, 'mail')}Email us</a><a class="btn btn-line" href="press/">Press kit</a></div>
    </div>
    <div class="people">
      <div class="person">{flag('nl', 'Netherlands')}<div><h3>Jesse van Vliet</h3><p>Game developer</p></div><a href="https://www.linkedin.com/in/jesse-j-van-vliet/" {OUT}>LinkedIn</a></div>
      <div class="person">{flag('ee', 'Estonia')}<div><h3>Kristo Hõrrak</h3><p>Game developer</p></div></div>
    </div>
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
        <div class="btns">{call}<a class="btn btn-line" href="#grow">See the game</a></div>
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
    <div class="seasons">{img(r, 'assets/farmion/tulip-canal.webp', 'Tulip fields along a canal in spring, with a windmill', 'is-on')}{img(r, 'assets/farmion/autumn.webp', 'Fields on a hillside in autumn, with orange trees along a stream')}{img(r, 'assets/farmion/first-snow.webp', 'Snow falling on a red barn, a greenhouse and a pond')}</div>
    <div class="shade"></div>
    <div class="wrap"><h2 class="pop" id="seasons-title">Farm through the seasons</h2><p class="lead">Spring flowers, autumn colours and winter snow change the farm through the year. Greenhouses let you grow in any season.</p>
      <div class="pick" role="group" aria-label="Choose the season"><button type="button" aria-pressed="true">Spring</button><button type="button" aria-pressed="false">Autumn</button><button type="button" aria-pressed="false">Winter</button></div></div>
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
      <div class="btns">{call}<a class="btn btn-line" href="{DISCORD}" {OUT}>{icon(r, 'discord')}Join our Discord</a></div>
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

if __name__ == '__main__':
    page('', 'home', 'Baer &amp; Hoggo | Independent game studio', 'Baer &amp; Hoggo is an independent game studio from the Netherlands and Estonia, working on Farmion and Eternal Tide.', home, 'home', '#150e1e', 'home', head=font('', 'Rakkas', 'Nunito') + ORG)
    page('farmion/', 'farmion', 'Farmion | Cozy farming and life sim', 'Grow crops, raise animals and build a village, alone or with friends in online co-op. Farmion is planned for Windows PC on Steam in Q1 2027.', farmion, 'farmion', '#1c5a12', 'farmion', font('../', 'Baloo2', 'Nunito'))
    page('eternal-tide/', 'eternal-tide', 'Eternal Tide | Horde strategy game', 'Raise armies of up to 100,000 soldiers and fight the endless horde. Eternal Tide is a strategy game in development at Baer &amp; Hoggo.', eternal_tide, 'eternal-tide', '#0e0f22', 'eternal-tide', font('../', 'Cinzel', 'Nunito'))
    moved('widdershins/', 'eternal-tide/', 'Eternal Tide')  # its name until 23 December 2026
    # The privacy page is written by hand; only its menu and footer come from here.
    privacy = ROOT / 'privacy/index.html'; text = privacy.read_text(encoding='utf-8')
    text = re.sub(r'<header class="top">.*?</header>', lambda _: header('../', 'privacy').split('\n', 1)[1], text, flags=re.S)
    privacy.write_text(re.sub(r'<footer class="foot">.*?</footer>', lambda _: footer('../'), text, flags=re.S), encoding='utf-8', newline='\n')
    print('pages written')
