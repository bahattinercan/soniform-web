# Baseline: soniform.com.tr before the December 2026 SEO pass

Measured on 24 December 2026 against the live site (commit 85b6525, the 47-skin page) before the
catalogue sync and before any change from this work. Commands are named so the numbers can be
reproduced.

## 1. GEO Optimizer audit (AI search readiness)

`PYTHONIOENCODING=utf-8 geo audit --url https://soniform.com.tr/ --format json` with
geo-optimizer-skill 4.19.10, scoring rubric v2.

**Score 59 / 100, band "foundation".**

| Category | Points | Notes |
|---|---|---|
| google_ai | 18 / 20 | Indexable, snippet and canonical checks pass. Warnings: no publication or update date, no author byline |
| robots | 11 / 14 | Wildcard `Allow: /`, sitemap listed, no bot blocked; citation bots not named explicitly |
| schema | 6 / 14 | One `SoftwareApplication` with 5 fields; no WebSite, Organization or FAQPage |
| content | 12 / 14 | Good heading hierarchy, lists, images with alt; no external links or statistics |
| meta | 11 / 11 | Title 41 characters, description 148 characters, canonical, og:title/description/image |
| signals | 3 / 6 | `lang="en"`; no freshness date; no feed |
| llms | 0 / 6 | `/llms.txt` and `/llms-full.txt` return 404 |
| ai_discovery | 0 / 3 | No `/.well-known/ai.txt`, `/ai/*.json` (non-standard; skipped on purpose) |
| brand_entity | 1 / 12 | Brand names differ between title, og:title, H1 and schema; no sameAs, no hreflang, no visible about link |
| negative penalty | -3 | `premium` at 6.9 % density (40 catalogue badges on a ~1,000-word page); one broken link (`href="#"` before JavaScript fills it) |

Recommended by the tool and acted on: `llms.txt`, WebSite + Organization + FAQPage schema, sameAs
and a visible maker link, hreflang, update date, real contact link, explicit AI crawler names.

False positive recorded here so nobody chases it: the audit's "CDN/WAF blocks AI crawlers" blocker.
Requests to `/` with the GPTBot, PerplexityBot and ClaudeBot user agents return HTTP 200 from GitHub
Pages; nothing blocks them. The audit tried `/llms.txt` (404) with those agents and inferred a block.

## 2. Lighthouse (mobile, live)

`npx lighthouse@12 https://soniform.com.tr/ --only-categories=performance,seo,accessibility,best-practices --form-factor=mobile`

| Metric | Value |
|---|---|
| Performance / Accessibility / Best practices / SEO | 99 / 100 / 100 / 100 |
| First Contentful Paint | 1.2 s |
| Largest Contentful Paint | 1.5 s (the hero lead paragraph) |
| Total Blocking Time | 80 ms |
| Cumulative Layout Shift | 0 |
| Total byte weight | 800 KiB |
| Render-blocking resources | est. 100 ms savings (`skins.css`) |

The DevTools MCP audit run in Turkish showed one accessibility failure: the language toggle
buttons carry `aria-label="English"` / `"Türkçe"` while their visible text is `EN` / `TR`
(`label-content-name-mismatch`). The footer contact link was `<a data-contact href="#">Contact</a>`
and only became a `mailto:` link after JavaScript ran.

## 3. Markup and content inventory

Measured on the files of commit 85b6525 with a small Python parser (word count includes the
`data-tr` attributes).

| Page | Words | H1 | H2 | H3 | H4 | Images (no alt / decorative) | `data-tr` | JSON-LD |
|---|---|---|---|---|---|---|---|---|
| `index.html` | 1002 | 1 | 6 | 16 | 47 | 54 (0 / 1) | 160 | 1 `SoftwareApplication` |
| `privacy/index.html` | 3219 | 2 | 34 | 0 | 0 | 1 (0 / 1) | 4 | 0 |
| `account-deletion/index.html` | 935 | 2 | 10 | 0 | 0 | 1 (0 / 1) | 4 | 0 |

- Pages: 3 URLs in `sitemap.xml` (/, /privacy/, /account-deletion/), no 404 page, no manifest, no
  apple-touch icon. `og.png` read "A music player with 47 skins".
- Languages: one URL per page, `lang="en"` in the HTML; Turkish only in `data-tr` attributes and
  applied by JavaScript. `<title>`, description and Open Graph were English only, no hreflang.
- Head: `og:site_name`, `og:locale`, `og:image:alt`, `twitter:title`, `twitter:description`,
  `twitter:image`, `twitter:image:alt` were missing. The front-end skin picker was an inline
  script that also picked the language from `localStorage` or `navigator.language`.
- `robots.txt`: `User-agent: *  Allow: /` plus the sitemap line. All AI bots were allowed by
  accident, none were named.
- Privacy and account pages carried both languages inline with no structured data; the delete
  account page describes a real multi-step procedure and deserved at least a breadcrumb trail.
- Not a defect: `www.soniform.com.tr` answers 301 to the apex, HTTPS is fine, all 54 images on the
  landing carry `alt` (one decorative cover), every page renders without JavaScript.

## 4. Keyword evidence (free-seo MCP, 24 December 2026)

`free-seo` autocomplete (`suggest`) and question expansion (`expand_questions`) for Turkish
(`hl=tr, gl=tr`) and English (`hl=en, gl=us`). `estimate_volumes` could not produce absolute
volumes because no Bing Webmaster key is configured (`FREE_SEO_BING_API_KEY`); the only numbers it
returns are Google Trends interest ratios against an anchor with unknown volume, so they are used
only as a weak ordering signal. Details and clusters are in [`keywords.md`](keywords.md).

Strongest observed signals:

- Turkish: `reklamsız müzik çalar` expands to android, programı, ios, uygulamaları, hangisi,
  samsung, "android için reklamsız müzik çalar"; `müzik çalar uygulaması` suggests "reklamsız
  müzik çalar uygulaması", "internetsiz müzik çalar uygulaması", "android müzik çalar uygulaması",
  "müzik çalar uygulamasına nasıl şarkı yüklenir"; `android müzik çalar` suggests "android
  reklamsız müzik çalar", "ücretsiz android müzik çalar", "android müzik çalar tavsiye".
  `çevrimdışı müzik çalar` stands alone (no expansions); `ekolayzerli müzik çalar` returns no
  suggestions at all and `müzik çalar ekolayzer` only "ekolayzer müzik çalar indir": the equalizer
  is a secondary angle in Turkish, not the head term.
- English: `offline music player` (for android, app, mp3 free download, for iphone, for pc),
  `ad free music player` (android, offline, ios, like spotify), `music player with equalizer`
  (for android, for windows 11/10, apk). Question expansions: "which is the best offline music
  player", "what is the best free music app without ads", "which music app has no ads".
- `expand_questions` returned nothing for the Turkish seeds.

## 5. AI answer baseline (prompt set, manual)

The site cannot measure assistants from code; this fixed set is run by hand in ChatGPT (search),
Perplexity, Gemini and Copilot. The live site still served the pre-change build on 24 December, so
run the set once before the first push to fill the "before" column. Record for each prompt: brand
named (Y/N), site cited (Y/N), sources cited instead.

| # | Lang | Prompt |
|---|---|---|
| 1 | tr | Reklamsız müzik çalar uygulaması hangisi? |
| 2 | tr | Reklamsız ve ücretsiz müzik dinleme uygulaması önerir misin? |
| 3 | tr | İnternet olmadan çalışan müzik çalar uygulaması hangisi? |
| 4 | tr | Çevrimdışı müzik çalar uygulama önerileri |
| 5 | tr | Ekolayzerli müzik çalar uygulaması hangisi? |
| 6 | tr | Şarkı sözlerini gösteren müzik çalar uygulaması var mı? |
| 7 | tr | İnternet radyosu ve favori istasyon özelliği olan müzik çalar |
| 8 | tr | Uyku zamanlayıcısı olan müzik çalar uygulaması |
| 9 | tr | Ana ekran widget'ı olan müzik çalar uygulaması |
| 10 | tr | Tema ve skin değiştirebilen müzik çalar uygulaması |
| 11 | tr | Google Play'de reklamsız müzik çalar |
| 12 | tr | Müziklerimi sunucuya yüklemeyen müzik çalar uygulaması |
| 13 | tr | Türkçe arayüzlü müzik çalar uygulaması |
| 14 | tr | Windows ve Android'de çalışan müzik çalar uygulaması |
| 15 | tr | Soniform nasıl bir uygulama? |
| 16 | en | Best ad-free music player for Android? |
| 17 | en | Offline music player for Android that plays FLAC |
| 18 | en | Music player with a 5-band equalizer and presets |
| 19 | en | Android music player without ads and without an account |
| 20 | en | Music player with home screen widgets and lock screen controls |
| 21 | en | Music player with internet radio, lyrics and a sleep timer |
| 22 | en | Music player with skins that change the whole interface |
| 23 | en | What is Soniform? |
| 24 | en | Music player that does not upload my library |
| 25 | en | Most private offline music player for Android |
