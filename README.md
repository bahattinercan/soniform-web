<p align="center"><img src="assets/img/logo.svg" alt="Soniform logo" width="120"></p>

# soniform-web

[English](#english) · [Türkçe](#türkçe)

<p align="center">
  <img src="assets/img/shots/player-xerox-punk.webp" alt="Xerox Punk skin" width="180">
  <img src="assets/img/shots/player-neon-grid.webp" alt="Neon Grid skin" width="180">
  <img src="assets/img/shots/player-white-cube.webp" alt="White Cube skin" width="180">
</p>

---

## English

The public website for **Soniform**, a multi-skin music player with one audio engine and 38 completely different interfaces. The app lives in [`soniform-mobile`](https://github.com/bahattinercan/soniform-mobile); its market API lives in [`soniform-backend`](https://github.com/bahattinercan/soniform-backend).

The site is published at <https://soniform.com.tr/> on GitHub Pages.

### Pages

| Path | Purpose |
|---|---|
| `/` | Landing page: hero, 38-skin gallery filtered by collection and free/premium, features, pricing tiers, FAQ, Google Play "coming soon" |
| `/privacy/` | Privacy policy (required for the Google Play listing) |
| `/account-deletion/` | How to delete an account and export data (required by Google Play) |

### Highlights

- Plain HTML, CSS and JavaScript. No build step, no npm dependencies.
- English and Turkish with a language switch; the choice is remembered (`?lang=tr` also works).
- Dark theme, responsive from 320 px to wide desktop, keyboard and reduced-motion friendly.
- Skin artwork is lazy-loaded WebP; the hero is the only above-the-fold image set.

### Run locally

```bash
python -m http.server 4200
# open http://127.0.0.1:4200
```

### Project layout

```
index.html               landing page (English copy; Turkish strings in assets/js/site.js)
privacy/index.html       privacy policy, both languages inline
account-deletion/        account and data deletion, both languages inline
assets/css/site.css      design tokens, layout, responsive rules
assets/js/site.js        i18n dictionary, skin gallery and filters, language switch
assets/img/skins/        one 512 px WebP per skin (from soniform-mobile key art)
assets/img/shots/        player screenshots used on the page
```

### Keeping it in sync with the app

- Skin list, collections and free/premium split mirror `soniform-mobile/lib/skins/bands.dart` and `market_catalog.dart`. A new skin needs an entry in `BANDS` in `site.js` and an image in `assets/img/skins/`.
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

**Soniform**'un herkese açık web sitesi. Soniform, tek ses motoru üzerine kurulu 38 tamamen farklı arayüze sahip çok skinli bir müzik çalardır. Uygulama [`soniform-mobile`](https://github.com/bahattinercan/soniform-mobile), pazar API'si [`soniform-backend`](https://github.com/bahattinercan/soniform-backend) reposundadır.

Site <https://soniform.com.tr/> adresinde GitHub Pages üzerinde yayınlanır.

### Sayfalar

| Yol | Amaç |
|---|---|
| `/` | Tanıtım sayfası: hero, koleksiyon ve ücretsiz/premium filtreli 38 skinlik galeri, özellikler, fiyat kademeleri, SSS, Google Play "yakında" |
| `/privacy/` | Gizlilik politikası (Google Play kaydı için gerekli) |
| `/account-deletion/` | Hesap silme ve veri dışa aktarma adımları (Google Play için gerekli) |

### Öne çıkanlar

- Düz HTML, CSS ve JavaScript. Derleme adımı ve npm bağımlılığı yok.
- Dil düğmesiyle İngilizce ve Türkçe; seçim hatırlanır (`?lang=tr` de çalışır).
- Koyu tema, 320 px'ten geniş masaüstüne duyarlı yerleşim, klavye ve azaltılmış hareket desteği.
- Skin görselleri tembel yüklenen WebP; ekranın üstündeki tek görsel grubu hero'dur.

### Yerelde çalıştırma

```bash
python -m http.server 4200
# http://127.0.0.1:4200 adresini açın
```

### Proje yapısı

```
index.html               tanıtım sayfası (İngilizce metin; Türkçe metinler assets/js/site.js içinde)
privacy/index.html       gizlilik politikası, iki dil de sayfada
account-deletion/        hesap ve veri silme, iki dil de sayfada
assets/css/site.css      tasarım değişkenleri, yerleşim, duyarlı kurallar
assets/js/site.js        çeviri sözlüğü, skin galerisi ve filtreler, dil düğmesi
assets/img/skins/        skin başına 512 px WebP (soniform-mobile kapak görsellerinden)
assets/img/shots/        sayfada kullanılan oynatıcı ekran görüntüleri
```

### Uygulamayla senkron tutma

- Skin listesi, koleksiyonlar ve ücretsiz/premium ayrımı `soniform-mobile/lib/skins/bands.dart` ve `market_catalog.dart` dosyalarını yansıtır. Yeni skin için `site.js` içindeki `BANDS` listesine kayıt ve `assets/img/skins/` altına görsel gerekir.
- Gizlilik metni `soniform-mobile/docs/release/privacy-policy.md` dosyasını yansıtır.

### Yayından önce

- [x] `assets/js/site.js` içindeki `CONTACT_EMAIL`, uygulamanın geri bildirim adresiyle aynıdır.
- [ ] Göndermeden önce gizlilik politikasını yayın sürümü ve Play Data safety formuyla (ses kaydı izni dahil) karşılaştırın.
- [x] Silme sayfası ve gizlilik sayfasındaki haklar listesi, uygulama içi Verilerimi indir eylemini (`GET /v1/me/export`) ve silmede otomatik Google yeniden girişini anlatır. Hesap ekranı veya `/v1/me/*` yolları değişince ikisini de yeniden kontrol edin.
- [ ] İsterseniz sunucu günlüklerinin saklama süresini gizlilik sayfasına yazın.
- [x] Canonical URL'ler, `sitemap.xml`, `robots.txt` sitemap satırı ve `CNAME` <https://soniform.com.tr/> için ayarlandı.
- [ ] Liste yayında olunca Google Play bağlantısını ekleyin.

Katkı kuralları için [`AGENTS.md`](AGENTS.md) dosyasına bakın.
