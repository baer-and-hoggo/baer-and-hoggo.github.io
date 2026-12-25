// Menu, weather picker, in-game clips and the picture viewer. Nothing on the pages moves by itself.
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const top_ = $('.top'), menu = $('.top-menu'), nav = $('.top-nav'), games = $('.top-games'), gamesButton = $('button', games);
const solid = () => top_.classList.toggle('is-solid', scrollY > 24 || nav.classList.contains('is-open'));
addEventListener('scroll', solid, {passive: true}); solid();
const open = on => { nav.classList.toggle('is-open', on); menu.setAttribute('aria-expanded', on); document.body.style.overflow = on ? 'hidden' : ''; solid(); };
menu.addEventListener('click', () => open(!nav.classList.contains('is-open')));
nav.addEventListener('click', e => e.target.closest('a') && open(false));
addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('is-open')) { open(false); menu.focus(); } });
matchMedia('(min-width: 900px)').addEventListener('change', () => open(false));

// The games list opens on a click, a tap or the mouse resting on it.
const list = on => { games.classList.toggle('is-open', on); gamesButton.setAttribute('aria-expanded', on); };
gamesButton.addEventListener('click', e => list(e.detail && games.matches(':hover') && matchMedia('(hover: hover)').matches ? true : !games.classList.contains('is-open')));
games.addEventListener('pointerenter', e => e.pointerType === 'mouse' && list(true));
games.addEventListener('pointerleave', e => e.pointerType === 'mouse' && list(false));
games.addEventListener('focusout', e => games.contains(e.relatedTarget) || list(false));
games.addEventListener('keydown', e => { if (e.key === 'Escape' && games.classList.contains('is-open')) { list(false); gamesButton.focus(); } });
addEventListener('pointerdown', e => games.contains(e.target) || list(false));

// Farmion's seasons: a picture for each button.
for (const box of $$('[data-seasons]')) {
  const pictures = $$('.seasons img', box), buttons = $$('.pick button', box);
  buttons.forEach((b, i) => b.addEventListener('click', () => { pictures.forEach((p, k) => p.classList.toggle('is-on', k === i)); buttons.forEach((o, k) => o.setAttribute('aria-pressed', k === i)); }));
}

// Clips and the trailer: a play button over the picture. Only one plays at a time, and nothing loads until it is asked for.
for (const box of $$('.clip')) {
  const film = $('video', box), play = document.createElement('button');
  play.type = 'button'; play.className = 'clip-play'; play.setAttribute('aria-label', `Play: ${film.getAttribute('aria-label')}`);
  film.controls = false; box.append(play);
  play.addEventListener('click', () => { play.hidden = true; film.controls = true; film.play(); film.focus(); });
  film.addEventListener('play', () => $$('.clip video').forEach(o => o !== film && o.pause()));
  film.addEventListener('ended', () => { film.controls = false; film.load(); play.hidden = false; });
}

const viewer = $('#viewer');
if (viewer) {
  const shots = $$('.shot'), picture = $('img', viewer), words = $('p', viewer), get = $('a[download]', viewer); let at = 0;
  const show = i => { at = (i + shots.length) % shots.length; const s = shots[at], img = $('img', s); picture.src = s.dataset.full || img.currentSrc || img.src; picture.alt = img.alt; words.textContent = s.dataset.words || img.alt; if (get) get.href = picture.src; };
  shots.forEach((s, i) => s.addEventListener('click', () => { show(i); viewer.showModal(); }));
  viewer.addEventListener('click', e => { const go = e.target.dataset?.go; if (go) show(at + +go); else if (e.target === viewer || 'close' in (e.target.dataset || {})) viewer.close(); });
  viewer.addEventListener('keydown', e => { if (e.key === 'ArrowRight') show(at + 1); if (e.key === 'ArrowLeft') show(at - 1); });
}
