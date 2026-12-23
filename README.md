<p align="center"><img src="assets/img/logo.svg" alt="Soniform logo" width="120"></p>

# soniform-web

[English](#english) · [Türkçe](#türkçe)

<p align="center">
  <img src="assets/img/screens/xerox_punk.webp" alt="Xerox Punk skin" width="180">
  <img src="assets/img/screens/neon_grid.webp" alt="Neon Grid skin" width="180">
  <img src="assets/img/screens/phosphor_crt.webp" alt="Phosphor CRT skin" width="180">
</p>

---

## English

The public website for **Soniform**, a multi-skin music player with one audio engine and 47 completely different interfaces. The app lives in [`soniform-mobile`](https://github.com/bahattinercan/soniform-mobile); its market API lives in [`soniform-backend`](https://github.com/bahattinercan/soniform-backend).

The site is published at <https://soniform.com.tr/> on GitHub Pages.

### Pages

| Path | Purpose |
|---|---|
| `/` | Landing page that can wear six of the app's skins: skin player, 47-skin catalogue with filters, features, Windows preview, pricing, FAQ |
| `/privacy/` | Privacy policy (required for the Google Play listing) |
| `/account-deletion/` | How to delete an account and export data (required by Google Play) |

### Highlights

- Plain HTML, CSS and JavaScript. No build step, no npm dependencies.
- English and Turkish with a language switch; the choice is remembered (`?lang=tr` also works).
- Six complete looks taken from the app: Brushed Steel, Xerox Punk, Neon Grid, Cassette Kid, Match Day and Phosphor CRT. `?skin=neon_grid` links to one.
- Responsive from 320 px to wide desktop, keyboard and reduced-motion friendly, readable without JavaScript.
- App screens are lazy-loaded WebP; fonts are self-hosted subsets, loaded only for the skin in use.

### Run locally

```bash
python -m http.server 4200
# open http://127.0.0.1:4200
```

### Project layout

```
index.html               landing page (English copy; Turkish beside it in data-tr attributes)
privacy/index.html       privacy policy, both languages inline
account-deletion/        account and data deletion, both languages inline
assets/css/site.css      structure and components
assets/css/skins.css     the six site skins: variables, materials, hero layouts
assets/js/site.js        language, skin switching, catalogue filters
assets/img/screens/      app screens, one player screen per skin (generated)
assets/img/art/          key art for the six site skins (generated)
assets/fonts/            WOFF2 subsets and their licenses (generated)
tools/sync_app_assets.py copies all of the above from ../soniform-mobile
```

### Keeping it in sync with the app

- Skin list, collections and free/premium split mirror `soniform-mobile/lib/skins/bands.dart` and `market_catalog.dart`. After a change in the app, run `python tools/sync_app_assets.py`; `--check` reports drift without changing anything.
- The privacy text mirrors `soniform-mobile/docs/release/privacy-policy.md`.

### Before publishing

- [x] `CONTACT_EMAIL` in `assets/js/site.js` matches the app's feedback address.
- [ ] Re-check the privacy policy against the release build and the Play Data safety form (including the record-audio permission) before submission.
- [x] The deletion page and the privacy rights list describe the in-app Download my data action (`GET /v1/me/export`) and the automatic Google re-authentication on delete. Re-check both when the account screen or `/v1/me/*` routes change.
- [ ] Optionally state the server-log retention period on the privacy page.
- [x] Canonical URLs, `sitemap.xml`, the sitemap line in `robots.txt` and `CNAME` are set for <https://soniform.com.tr/>.
- [ ] Add the Google Play link once the listing is live.

See [`AGENTS.md`](AGENTS.md) for contributor conventions.

---

## Türkçe

**Soniform**'un herkese açık web sitesi. Soniform, tek ses motoru üzerine kurulu 47 tamamen farklı arayüze sahip çok skinli bir müzik çalardır. Uygulama [`soniform-mobile`](https://github.com/bahattinercan/soniform-mobile), pazar API'si [`soniform-backend`](https://github.com/bahattinercan/soniform-backend) reposundadır.

Site <https://soniform.com.tr/> adresinde GitHub Pages üzerinde yayınlanır.

### Sayfalar

| Yol | Amaç |
|---|---|
| `/` | Uygulamanın altı skinine bürünebilen tanıtım sayfası: skin çalar, filtreli 47 skinlik katalog, özellikler, Windows önizlemesi, fiyatlar, SSS |
| `/privacy/` | Gizlilik politikası (Google Play kaydı için gerekli) |
| `/account-deletion/` | Hesap silme ve veri dışa aktarma adımları (Google Play için gerekli) |

### Öne çıkanlar

- Düz HTML, CSS ve JavaScript. Derleme adımı ve npm bağımlılığı yok.
- Dil düğmesiyle İngilizce ve Türkçe; seçim hatırlanır (`?lang=tr` de çalışır).
- Uygulamadan alınan altı eksiksiz görünüm: Brushed Steel, Xerox Punk, Neon Grid, Cassette Kid, Match Day ve Phosphor CRT. `?skin=neon_grid` ile birine bağlantı verilebilir.
- 320 px'ten geniş masaüstüne duyarlı yerleşim, klavye ve azaltılmış hareket desteği. JavaScript olmadan da okunur.
- Uygulama ekranları tembel yüklenen WebP. Fontlar sitede barınır ve yalnızca kullanılan skin için yüklenir.

### Yerelde çalıştırma

```bash
python -m http.server 4200
# http://127.0.0.1:4200 adresini açın
```

### Proje yapısı

```
index.html               tanıtım sayfası (İngilizce metin; Türkçesi data-tr özniteliklerinde)
privacy/index.html       gizlilik politikası, iki dil de sayfada
account-deletion/        hesap ve veri silme, iki dil de sayfada
assets/css/site.css      yapı ve bileşenler
assets/css/skins.css     altı site skini: değişkenler, malzeme, hero yerleşimi
assets/js/site.js        dil, skin değiştirme, katalog filtreleri
assets/img/screens/      uygulama ekranları, skin başına bir çalar ekranı (üretilir)
assets/img/art/          altı site skininin kapak görselleri (üretilir)
assets/fonts/            WOFF2 alt kümeleri ve lisansları (üretilir)
tools/sync_app_assets.py bunları ../soniform-mobile içinden kopyalar
```

### Uygulamayla senkron tutma

- Skin listesi, koleksiyonlar ve ücretsiz/premium ayrımı `soniform-mobile/lib/skins/bands.dart` ve `market_catalog.dart` dosyalarını yansıtır. Uygulama değişince `python tools/sync_app_assets.py` çalıştırın. `--check` hiçbir şeyi değiştirmeden farkları bildirir.
- Gizlilik metni `soniform-mobile/docs/release/privacy-policy.md` dosyasını yansıtır.

### Yayından önce

- [x] `assets/js/site.js` içindeki `CONTACT_EMAIL`, uygulamanın geri bildirim adresiyle aynıdır.
- [ ] Göndermeden önce gizlilik politikasını yayın sürümü ve Play Data safety formuyla (ses kaydı izni dahil) karşılaştırın.
- [x] Silme sayfası ve gizlilik sayfasındaki haklar listesi, uygulama içi Verilerimi indir eylemini (`GET /v1/me/export`) ve silmede otomatik Google yeniden girişini anlatır. Hesap ekranı veya `/v1/me/*` yolları değişince ikisini de yeniden kontrol edin.
- [ ] İsterseniz sunucu günlüklerinin saklama süresini gizlilik sayfasına yazın.
- [x] Canonical URL'ler, `sitemap.xml`, `robots.txt` sitemap satırı ve `CNAME` <https://soniform.com.tr/> için ayarlandı.
- [ ] Liste yayında olunca Google Play bağlantısını ekleyin.

Katkı kuralları için [`AGENTS.md`](AGENTS.md) dosyasına bakın.
