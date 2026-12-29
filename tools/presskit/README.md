# Press pages

`press/` is the studio's own press page and belongs to no single game: studio logos, facts, contact, and a card for each game that has a press kit. Farmion is the only one so far; its kit is `farmion/press/`, linked from the Farmion page. They are static pages with no build step required by GitHub Pages. They use the site's shared header, footer and styles, so they look like every other page.

## Editing

Do not use em dashes in promotional or press kit copy, including page titles and PDF metadata.

- `studio.json`: everything on the studio's press page. To give another game a kit, add a page for it in `page.py` and an entry to `kits`.
- `content.json`: Farmion's facts, descriptions, contact email. `gallery` lists the pictures on the press page, in the PDF and in the ZIPs (exported by `../art/farmion.py`); `screenshots` describes the older Steam pictures, which nothing uses now. The price is the `Price` fact row and stays TBD until it is announced.
- `page.py`: the templates of both pages. `python tools/presskit/page.py` rebuilds `press/index.html` and `farmion/press/index.html` with only Pillow installed.
- `build.py`: builds the text copy, the manifest, the five-page PDF, Farmion's three ZIPs, the studio logos ZIP and then both pages, whose download sizes come from those files.
- `../../press/styles.css` and `../../press/app.js`: press page presentation and interactions.
- `../../css/site.css` and `../../js/site.js`: the look, menu and picture viewer shared by every page.
- `../../press/assets/ui-icons.svg`: shared navigation/social icons. Icon buttons have accessible names and hover/focus labels.
- `../site/pages.py`: writes the home page and the game pages (`index.html`, `farmion/`, `eternal-tide/`) and the menu and footer of the privacy page. New games are added to its `GAMES` list. `page.py` copies the header and footer from the Farmion page, so rebuild the press pages after changing them there. It also writes `press/farmion/`, the kit's first address, which sends visitors on to `farmion/press/`.
- `../art/farmion.py` and `../art/gameplay.py`: export the pictures and clips from the two game projects. Farmion's sources (trailer frames, Steam screenshots) are not in git, so the script keeps its own copies in `../art/farmion/` and here in `press/assets/screenshots/`, and works from those on a computer without them.
- `../art/eternal_tide_logo.py`: exports Eternal Tide's logo from the game's master (`Art/Bellfoundry/01 Masters`).

After editing the site's CSS or JS, exporting pictures or rebuilding any page, run `python tools/stamp_assets.py` last, so browsers fetch the new files.

Run `python tools/presskit/build.py` from the repo root with Python and Pillow installed. The PDF is an HTML page printed by Edge or Chrome, so one of them must be on the machine; the build stops if a text no longer fits its page. Run `python -m http.server 8766 --bind 127.0.0.1` from the repo root to preview the whole site.

Both pages and the PDF use Farmion's in-game fonts: Baloo 2 at weight 800 for headings and Nunito for body text. The unmodified variable font files in `press/assets/fonts/` come from `Content/VoxelFarm/UI/Fonts/` in the game project. Their SIL Open Font License is included in `OFL.txt`; `fonts.css` serves the PDF tools; the web pages load smaller copies from `assets/fonts/`, together with Rakkas (studio) and Cinzel (Eternal Tide), both under the same license.

The release window also appears in `index.html` and `farmion/index.html`; keep both in step with the `Planned release` fact.

## Sources

Game facts and screenshots were checked on September 24, 2026 against the [Steam page](https://store.steampowered.com/app/2426390/Farmion/) and [studio site](https://baerandhoggo.com/#farmion). `steam-source.json` preserves the Steam metadata used to build the image source manifest. All 21 original screenshot files are 1920 pixels wide; heights vary and original aspect ratios are preserved in downloads. The logo and mascot PNGs are unchanged originals from the studio website.

The studio confirmed `baerandhoggo@gmail.com` as the press email. The price reads TBD on every page and download until it is announced. The Steam release window remains planned Q1 2027.

Progression: farm progress belongs to each save. Character progress belongs to each player and includes cosmetics and small gameplay unlocks, such as harvesting larger areas.

The site, the press page, the PDF and the text copy name no people: Baer & Hoggo is an independent European game studio. The words are in `studio.json`, `content.json` (`studio_copy`) and `../site/pages.py`.

The information structure follows [presskit()](https://dopresskit.com/): clear facts, reusable descriptions, separate screenshot/logo archives, and direct contact. This is an independent static implementation, not an installation of its PHP software.

## Publishing

Only the `public` branch goes live: the Pages workflow deploys pushes to it. Pushes to `main` publish nothing. Once the changes on `main` are reviewed and approved, publish with `git push origin main:public`.

The press URLs are `https://baerandhoggo.com/press/` (studio) and `https://baerandhoggo.com/farmion/press/`.

The October 8, 2026 feature refresh was approved after review against the game devlogs, commits and village/Cheesery task records. It adds village progression, resident families, visitor transport and Cheesery to the press copy. Feature cards continue onto another PDF page when needed.
