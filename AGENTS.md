# AGENTS.md - soniform-web

Static marketing site for Soniform (landing, privacy policy, account/data deletion). Plain HTML/CSS/JS, no build step, no npm dependencies. Do not add one without asking.

## Layout
- `index.html`: landing. Copy is English in HTML; Turkish strings live in `assets/js/site.js` (`T.tr`, keyed by `data-i18n`).
- `privacy/`, `account-deletion/`: both languages are inline (`<div lang="en">` / `<div lang="tr">`), toggled by CSS. Privacy text mirrors `../soniform-mobile/docs/release/privacy-policy.md`; keep them in sync.
- `assets/img/skins/<id>.webp`: copied from `soniform-mobile/assets/key_art/<id>/cover.webp` (512 px). A new skin needs an entry in `BANDS` in `site.js` and an image.
- Skin bands and free/premium sets mirror `soniform-mobile/lib/skins/bands.dart` and `market_catalog.dart`.

## Before publishing
- Replace `CONTACT_EMAIL` in `assets/js/site.js` (currently a placeholder).
- Add the Play listing link, canonical URL and `sitemap.xml` once the domain is known.
- Re-check the market backend host named in the privacy page.

## Gate
Serve locally (`python -m http.server 4200`) and check at 320/390/768/1440 px for overflow, contrast and focus; test the language switch and band filters.
