// Same address the app's feedback channel uses (soniform-mobile lib/core/feedback/feedback_config.dart).
const CONTACT_EMAIL = 'bahattin.ercan.job@gmail.com';

// Browser chrome color per site skin. Keep the ids in step with SITE_SKINS in tools/sync_app_assets.py.
const SITE_SKINS = {
  brushed_steel: '#f2ead8',
  xerox_punk: '#f2f0ea',
  neon_grid: '#05060e',
  cassette_kid: '#f4ebdd',
  match_day: '#07141f',
  phosphor_crt: '#050a06',
};

const root = document.documentElement;
const tr = () => root.lang === 'tr';

function readSaved(key) {
  try {
    return localStorage.getItem(`soniform.${key}`);
  } catch {
    return null; // storage blocked: the caller falls back to its default
  }
}

function save(key, value) {
  try {
    localStorage.setItem(`soniform.${key}`, value);
  } catch { /* storage blocked: the choice lasts for this visit only */ }
}

// Language. English lives in the HTML; Turkish sits beside it in data-tr, data-tr-alt and data-tr-label.
const TRANSLATED = [
  ['tr', (el) => el.textContent, (el, text) => { el.textContent = text; }],
  ['trAlt', (el) => el.alt, (el, text) => { el.alt = text; }],
  ['trLabel', (el) => el.getAttribute('aria-label'), (el, text) => el.setAttribute('aria-label', text)],
];
const english = new Map();

function applyLang() {
  for (const [key, read, write] of TRANSLATED) {
    const attribute = `data-${key.replace(/[A-Z]/g, (c) => `-${c.toLowerCase()}`)}`;
    for (const el of document.querySelectorAll(`[${attribute}]`)) {
      if (!english.has(el)) english.set(el, {});
      const source = english.get(el);
      source[key] ??= read(el);
      write(el, tr() ? el.dataset[key] : source[key]);
    }
  }
  for (const button of document.querySelectorAll('.lang button')) {
    button.setAttribute('aria-pressed', String(button.dataset.lang === root.lang));
  }
}

const queue = [...document.querySelectorAll('.queue button')];

function setupLang(onChange) {
  // Generated and landing pages carry one static language per URL; only the legal pages hold both
  // languages inline and pick one here (from ?lang=, the saved choice or the browser).
  const toggleButtons = document.querySelectorAll('.lang button');
  if (toggleButtons.length) {
    const wanted = new URLSearchParams(location.search).get('lang') ?? readSaved('lang');
    root.lang = wanted === 'en' || wanted === 'tr' ? wanted : /^tr/i.test(navigator.language) ? 'tr' : 'en';
  }
  for (const button of toggleButtons) {
    button.addEventListener('click', () => {
      root.lang = button.dataset.lang;
      save('lang', root.lang);
      applyLang();
      onChange();
    });
  }
  // Language links navigate to the other language's URL; remember the choice for the legal pages.
  for (const link of document.querySelectorAll('.lang a[data-lang]')) {
    link.addEventListener('click', () => save('lang', link.dataset.lang));
  }
  applyLang();
}

// Skins
const SCREEN_NAMES = {
  player: ['player', 'çalar'],
  library: ['library', 'kütüphane'],
  playlists: ['playlists', 'çalma listeleri'],
  equalizer: ['equalizer', 'ekolayzır'],
};

function showSkin() {
  const index = queue.findIndex((button) => button.dataset.skinId === root.dataset.skin);
  const current = queue[index];
  const id = current.dataset.skinId;
  const name = current.querySelector('.q-name').textContent;
  for (const button of queue) button.setAttribute('aria-pressed', String(button === current));
  document.getElementById('deck-name').textContent = name;
  document.getElementById('deck-tagline').textContent = current.dataset.tagline;
  document.getElementById('deck-count').textContent = `0${index + 1} / 0${queue.length}`;
  document.getElementById('deck-cover').src = `/assets/img/art/${id}-cover.webp`;
  document.querySelector('meta[name="theme-color"]').content = SITE_SKINS[id];
  for (const img of document.querySelectorAll('[data-screen]')) {
    const screen = img.dataset.screen;
    img.src = `/assets/img/screens/${id}${screen === 'player' ? '' : `-${screen}`}.webp`;
    img.alt = tr() ? `${name} ${SCREEN_NAMES[screen][1]} ekranı` : `${name} ${SCREEN_NAMES[screen][0]} screen`;
  }
  for (const button of document.querySelectorAll('[data-wear]')) {
    button.setAttribute('aria-pressed', String(button.dataset.wear === id));
  }
  return name;
}

function wear(id, anchor) {
  if (id === root.dataset.skin) return;
  save('skin', id);
  const update = () => {
    // Skins change section heights, so keep the control the visitor pressed where it was.
    const before = anchor.getBoundingClientRect().top;
    root.dataset.skin = id;
    const name = showSkin();
    window.scrollBy({ top: anchor.getBoundingClientRect().top - before, behavior: 'instant' });
    document.getElementById('announce').textContent = tr() ? `Sayfa ${name} skinine geçti` : `The page now wears ${name}`;
  };
  if (document.startViewTransition && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    document.startViewTransition(update);
  } else {
    update();
  }
}

function step(offset, anchor) {
  const index = queue.findIndex((button) => button.dataset.skinId === root.dataset.skin);
  wear(queue[(index + offset + queue.length) % queue.length].dataset.skinId, anchor);
}

// Catalogue filters
const bandFilter = document.getElementById('band-filter');
let access = 'all';

function applyFilters() {
  let shown = 0;
  for (const band of document.querySelectorAll('.band')) {
    const inBand = bandFilter.value === 'all' || bandFilter.value === band.dataset.band;
    let any = false;
    for (const card of band.querySelectorAll('.card')) {
      card.hidden = !inBand || (access !== 'all' && access !== card.dataset.access);
      if (!card.hidden) {
        any = true;
        shown += 1;
      }
    }
    band.hidden = !any;
  }
  document.getElementById('no-match').hidden = shown > 0;
  document.getElementById('count').textContent = tr() ? `${shown} skin` : `${shown} ${shown === 1 ? 'skin' : 'skins'}`;
}

for (const link of document.querySelectorAll('[data-contact]')) {
  link.href = `mailto:${CONTACT_EMAIL}`;
  link.textContent = CONTACT_EMAIL;
}

if (queue.length) {
  setupLang(() => {
    showSkin();
    applyFilters();
  });
  showSkin();
  for (const button of queue) button.addEventListener('click', () => wear(button.dataset.skinId, button));
  for (const button of document.querySelectorAll('[data-wear]')) button.addEventListener('click', () => wear(button.dataset.wear, button));
  for (const [id, offset] of [['prev', -1], ['next', 1]]) {
    const button = document.getElementById(id);
    button.addEventListener('click', () => step(offset, button));
  }
  const chips = document.querySelectorAll('[data-filter]');
  for (const chip of chips) {
    chip.addEventListener('click', () => {
      access = chip.dataset.filter;
      for (const other of chips) other.setAttribute('aria-pressed', String(other === chip));
      applyFilters();
    });
  }
  bandFilter.addEventListener('change', applyFilters);
  document.getElementById('filters').hidden = false;
  applyFilters();
} else {
  setupLang(() => {});
}
