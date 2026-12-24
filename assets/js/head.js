// Runs before first paint so a returning visitor never sees the default skin or a flash of the wrong fonts.
// Every page that can wear a skin loads this blocking script in <head>; the page's own <html lang> picks the language.
(() => {
  const fonts = { brushed_steel: ['syne', 'rajdhani-400'], xerox_punk: ['permanent-marker', 'special-elite'], neon_grid: ['orbitron', 'share-tech-mono'], cassette_kid: ['bungee', 'rajdhani-400'], match_day: ['anton', 'rajdhani-400'], phosphor_crt: ['vt323', 'share-tech-mono'] };
  const query = new URLSearchParams(location.search);
  const root = document.documentElement;
  const pick = (key, valid, fallback) => {
    if (valid(query.get(key))) return query.get(key);
    try {
      const saved = localStorage.getItem('soniform.' + key);
      if (valid(saved)) return saved;
    } catch { /* storage blocked: use the fallback */ }
    return fallback;
  };
  const id = pick('skin', (value) => Object.hasOwn(fonts, value), 'brushed_steel');
  root.dataset.skin = id;
  if (root.lang === 'tr') {
    // Permanent Marker, Orbitron and Share Tech Mono have no Turkish letters; skins.css swaps them.
    Object.assign(fonts, { xerox_punk: ['special-elite'], neon_grid: ['syne', 'space-mono-400'], phosphor_crt: ['vt323', 'space-mono-400'] });
  }
  // The default skin's fonts are preloaded statically in the page head; other skins inject theirs here.
  if (id === 'brushed_steel') return;
  for (const name of fonts[id]) {
    const link = document.createElement('link');
    Object.assign(link, { rel: 'preload', as: 'font', type: 'font/woff2', crossOrigin: '', href: '/assets/fonts/' + name + '.woff2' });
    document.head.append(link);
  }
})();
