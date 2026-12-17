// Placeholder: replace with the real support address before publishing.
const CONTACT_EMAIL = 'contact@soniform.example';

const BANDS = [
  { id: 'originals', en: 'Originals', tr: 'Orijinaller', skins: [['brushed_steel', 'Brushed Steel'], ['blue_note', 'Blue Note'], ['xerox_punk', 'Xerox Punk'], ['neon_grid', 'Neon Grid'], ['wood_hifi', 'Wood Hi-Fi'], ['phosphor_crt', 'Phosphor CRT']] },
  { id: 'print', en: 'Print & Paper', tr: 'Baskı ve Kağıt', skins: [['broadsheet_press', 'Broadsheet Press'], ['bodoni_atelier', 'Bodoni Atelier'], ['white_cube', 'White Cube'], ['ticket_stub', 'Ticket Stub'], ['polaroid_stack', 'Polaroid Stack']] },
  { id: 'hardware', en: 'Hardware', tr: 'Donanım', skins: [['reel_to_reel', 'Reel to Reel'], ['cassette_kid', 'Cassette Kid'], ['minidisc_clear', 'MiniDisc Clear'], ['dat_rack', 'DAT Rack'], ['clock_radio', 'Clock Radio'], ['noel_radio', 'Noel Radio']] },
  { id: 'screens', en: 'Screens & Systems', tr: 'Ekranlar ve Sistemler', skins: [['tactical_hud', 'Tactical HUD'], ['mission_control', 'Mission Control'], ['apollo_control', 'Apollo Control'], ['git_terminal', 'Git Terminal'], ['dual_pane_commander', 'Dual Pane Commander'], ['grid_sheet', 'Grid Sheet']] },
  { id: 'signs', en: 'Signs & Posters', tr: 'Tabelalar ve Afişler', skins: [['billboard_anton', 'Billboard Anton'], ['motel_neon', 'Motel Neon'], ['constructivist', 'Constructivist'], ['hazard_industrial', 'Hazard Industrial'], ['swiss_metro', 'Swiss Metro']] },
  { id: 'retro', en: 'Playful & Retro', tr: 'Eğlenceli ve Retro', skins: [['arcade_cabinet', 'Arcade Cabinet'], ['palm_pda', 'Palm PDA'], ['holo_y2k', 'Holo Y2K'], ['vaporwave_sun', 'Vaporwave Sun'], ['aero_glass', 'Aero Glass'], ['leonida_fm', 'Leonida FM']] },
  { id: 'material', en: 'Material & Mono', tr: 'Malzeme ve Mono', skins: [['vitrine_glass', 'Vitrine Glass'], ['bauhaus_forms', 'Bauhaus Forms'], ['chalkboard', 'Chalkboard'], ['blueprint', 'Blueprint'], ['sumi_ink', 'Sumi Ink']] },
  { id: 'lights', en: 'Six Lights', tr: 'Altı Işık', skins: [['manifest_group', 'Six Lights']] },
];
const FREE = new Set(['brushed_steel', 'blue_note', 'xerox_punk', 'neon_grid', 'wood_hifi', 'phosphor_crt', 'manifest_group']);

const T = {
  tr: {
    'nav.skins': 'Skinler', 'nav.features': 'Özellikler', 'nav.faq': 'SSS', 'nav.get': 'İndir',
    'hero.eyebrow': 'Çok skinli müzik çalar',
    'hero.title': 'Bir müzik çalar. Kırk ayrı arayüz.',
    'hero.lead': 'Soniform, Winamp ruhunda tek bir ses motoru üzerine kurulu 40 tamamen farklı arayüz sunar. Her skin kendi yerleşimine, yazı tipine, malzemesine ve çizimine sahiptir; skin değiştirmek renk değil uygulamayı değiştirir.',
    'hero.cta1': 'Skinlere göz at', 'hero.cta2': 'Google Play: yakında',
    'stat.skins': 'skin', 'stat.locales': 'dil', 'stat.eq': 'bantlı ekolayzır', 'stat.ads': 'reklam',
    'skins.title': '40 arayüz, 8 koleksiyon', 'skins.lead': 'Her biri tam bir arayüz: kendi oynatıcısı, kütüphanesi, çalma listesi ve ekolayzır ekranı. Ücretsiz skinler dahildir, diğerleri tek tek alınır.',
    'skins.all': 'Tümü', 'skins.free': 'Ücretsiz', 'skins.premium': 'Premium', 'skins.shown': 'skin gösteriliyor',
    'feat.title': 'Tek motor, her şey yerinde', 'feat.lead': 'Skin ne olursa olsun aynı güçlü çalar çalışır.',
    'f1.t': 'Çevrimdışı ve girişsiz', 'f1.d': 'Müzik çalmak için hesap gerekmez. Dosyalarınız cihazınızda kalır, sunucuya yüklenmez.',
    'f2.t': 'Arka planda çalma', 'f2.d': 'Bildirim ve kilit ekranı kontrolleriyle arka planda kesintisiz çalma.',
    'f3.t': '5 bantlı ekolayzır', 'f3.d': 'Hazır ve kayıtlı ön ayarlarla Android ekolayzırı. Her skinin kendi ses ekranı vardır.',
    'f4.t': 'Kütüphane ve çalma listeleri', 'f4.d': 'Başlık, sanatçı ve albüme göre arama, kaynak filtreleri, dört sıralama, favoriler ve çalma listeleri.',
    'f5.t': 'Uyku zamanlayıcısı', 'f5.d': 'Dinlerken uykuya dalın; zamanlayıcı müziği sizin yerinize kapatsın.',
    'f6.t': 'Ana ekran widget\'ları', 'f6.d': 'Android için Şerit ve Kart widget\'ları, aktif skininizin görünümünü ana ekrana taşır.',
    'f7.t': '9 dil', 'f7.d': 'Almanca, İngilizce, İspanyolca, Fransızca, Japonca, Korece, Portekizce (iki varyant) ve Türkçe.',
    'f8.t': 'Reklamsız, izlemesiz', 'f8.d': 'Reklam, analitik veya çökme raporlama SDK\'sı yok.',
    'shots.player': 'Oynatıcı: Brushed Steel', 'shots.blue': 'Oynatıcı: Blue Note', 'shots.crt': 'Oynatıcı: Phosphor CRT', 'shots.picker': 'Skin seçici', 'shots.eq': 'Ekolayzır',
    'price.title': 'Adil fiyatlandırma', 'price.lead': 'Çalma hiçbir zaman kilitli değildir. Skinler yalnızca görünümdür.',
    'price.free': 'Ücretsiz skin', 'price.freeD': 'Orijinal altı arayüz ve Six Lights, hesap olmadan kullanılır.',
    'price.each': 'Premium skin', 'price.eachD': 'Her biri Google Play\'den tek seferlik satın alınır. Fiyatlar bölgenize göre Play\'de gösterilir.',
    'price.sign': 'Satın almak için giriş gerekir', 'price.signD': 'Yalnızca satın alma için Google ile giriş yapılır. Ödemeyi Google Play doğrular.',
    'faq.title': 'Sık sorulan sorular',
    'q1': 'Müzik çalmak için hesap gerekir mi?', 'a1': 'Hayır. Çalma, kütüphane ve ücretsiz skinler giriş gerektirmez ve çevrimdışı çalışır. Giriş yalnızca skin satın almak içindir.',
    'q2': 'Müziğim sunucuya yükleniyor mu?', 'a2': 'Hayır. Soniform müziğinizi, kütüphanenizi, çalma listelerinizi veya dosya yollarını Soniform sunucularına göndermez.',
    'q3': 'Hangi platformlar destekleniyor?', 'a3': 'İlk sürüm Google Play üzerinden Android içindir. iOS için bir duyuru henüz yok.',
    'q4': 'Satın aldıklarımı yeni cihazda geri alabilir miyim?', 'a4': 'Evet. Aynı Google hesabıyla uygulamadaki geri yükleme eylemini kullanın.',
    'q5': 'Hesabımı ve verilerimi nasıl silerim?', 'a5': 'Uygulamadaki hesap ekranından silebilirsiniz. Ayrıntılar için hesap silme sayfasına bakın.',
    'get.title': 'Yakında Google Play\'de', 'get.lead': 'Soniform, Android için Google Play üzerinden yayınlanacak.', 'get.btn': 'Google Play: yakında', 'get.note': 'Yayın bağlantısı hazır olduğunda burada olacak.',
    'foot.privacy': 'Gizlilik politikası', 'foot.delete': 'Hesap ve veri silme', 'foot.contact': 'İletişim',
    'foot.copy': '© 2026 Soniform',
  },
};

const EN = { 'skins.all': 'All', 'skins.free': 'Free', 'skins.premium': 'Premium', 'skins.shown': 'skins shown' };
const SKIN_WORD = { en: { free: 'Free', premium: 'Premium' }, tr: { free: 'Ücretsiz', premium: 'Premium' } };

function storedLang() {
  const q = new URLSearchParams(location.search).get('lang');
  if (q === 'en' || q === 'tr') return q;
  try {
    const s = localStorage.getItem('soniform.lang');
    if (s === 'en' || s === 'tr') return s;
  } catch { /* storage unavailable: fall through to browser language */ }
  return navigator.language && navigator.language.toLowerCase().startsWith('tr') ? 'tr' : 'en';
}

let lang = storedLang();
let filter = 'all';

function applyLang() {
  document.documentElement.lang = lang;
  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const k = el.dataset.i18n;
    if (!(k in EN)) EN[k] = el.textContent;
    el.textContent = lang === 'tr' && T.tr[k] ? T.tr[k] : EN[k];
  });
  document.querySelectorAll('.lang button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.lang === lang)));
  renderFilters();
  renderGallery();
}

function t(key) { return lang === 'tr' && T.tr[key] ? T.tr[key] : (EN[key] ?? key); }

function renderFilters() {
  const box = document.getElementById('filters');
  if (!box) return;
  const items = [['all', t('skins.all')], ['free', t('skins.free')], ['premium', t('skins.premium')], ...BANDS.map((b) => [b.id, b[lang]])];
  box.replaceChildren(...items.map(([id, label]) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = label;
    b.setAttribute('aria-pressed', String(filter === id));
    b.addEventListener('click', () => { filter = id; renderFilters(); renderGallery(); });
    return b;
  }));
}

function renderGallery() {
  const list = document.getElementById('gallery');
  if (!list) return;
  const rows = [];
  for (const band of BANDS) {
    for (const [id, name] of band.skins) {
      const free = FREE.has(id);
      const show = filter === 'all' || filter === band.id || (filter === 'free' && free) || (filter === 'premium' && !free);
      if (show) rows.push({ band, id, name, free });
    }
  }
  list.replaceChildren(...rows.map(({ band, id, name, free }) => {
    const li = document.createElement('li');
    li.className = 'skin';
    const img = document.createElement('img');
    img.src = `assets/img/skins/${id}.webp`;
    img.alt = `${name} skin artwork`;
    img.width = 512;
    img.height = id === 'leonida_fm' ? 410 : 512;
    img.loading = 'lazy';
    const info = document.createElement('div');
    info.className = 'skin-info';
    const strong = document.createElement('strong');
    strong.textContent = name;
    const tag = document.createElement('span');
    tag.className = free ? 'tag free' : 'tag';
    tag.textContent = `${band[lang]} · ${SKIN_WORD[lang][free ? 'free' : 'premium']}`;
    info.append(strong, tag);
    li.append(img, info);
    return li;
  }));
  const count = document.getElementById('count');
  if (count) count.textContent = `${rows.length} ${t('skins.shown')}`;
}

document.querySelectorAll('.lang button').forEach((b) => b.addEventListener('click', () => {
  lang = b.dataset.lang;
  try { localStorage.setItem('soniform.lang', lang); } catch { /* storage unavailable: choice lasts for this visit only */ }
  applyLang();
}));

document.querySelectorAll('[data-contact]').forEach((a) => {
  a.href = `mailto:${CONTACT_EMAIL}`;
  a.textContent = CONTACT_EMAIL;
});

applyLang();
