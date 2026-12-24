# Keyword clusters and where each one lives

Evidence: `free-seo` autocomplete (`suggest`, 24 December 2026, `hl=tr gl=tr` and `hl=en gl=us`)
and question expansion (`expand_questions`). No Bing Webmaster key is configured, so
`estimate_volumes` returned no absolute numbers; treat the order inside each list as a rough
popularity hint from the autocomplete rank and nothing more. Re-run with a Bing key before betting
a new page on a number.

## Turkish clusters (primary market)

| Cluster | Phrases seen in autocomplete | Target page | Notes |
|---|---|---|---|
| Ad-free player | `reklamsız müzik çalar`, `reklamsız müzik çalar android`, `reklamsız müzik çalar programı`, `reklamsız müzik çalar ios`, `reklamsız müzik çalar uygulamaları`, `reklamsız müzik çalar hangisi`, `samsung reklamsız müzik çalar`, `android için reklamsız müzik çalar`, `reklamsız müzik dinleme uygulaması` | `/tr/ozellikler/reklamsiz-muzik-calar/` | Strongest modifier cluster; also the clearest product difference. Title and H1 lead with "Reklamsız müzik çalar" |
| Offline player | `çevrimdışı müzik çalar`, `internetsiz müzik çalar uygulaması`, `müzik dinleme uygulaması internetsiz`, `müzik çalar uygulaması` (seed) | `/tr/ozellikler/cevrimdisi-muzik-calar/` | "internetsiz" is the phrase people type; the page repeats it in the lead, sections and FAQ |
| Equalizer | `ekolayzer müzik çalar indir` only; `ekolayzerli müzik çalar` has no suggestions | `/tr/ozellikler/ekolayzerli-muzik-calar/` | Secondary angle in Turkish. Kept because the feature is real and the English cluster is strong |
| Android player | `android müzik çalar`, `android müzik çalar uygulaması`, `android müzik çalar tavsiye`, `android müzik çalar apk`, `android reklamsız müzik çalar`, `android için müzik çalar`, `ücretsiz android müzik çalar`, `en iyi ücretsiz müzik çalar uygulaması` | Landing, hub, feature pages | No dedicated "en iyi" listicle: those SERPs are recommendation lists fed by third-party reviews (off-site, phase K6) |
| Skins / catalogue | No autocomplete demand for "müzik çalar skin" yet | `/tr/skinler/`, landing | Built for brand queries ("Soniform skinleri") and AI extraction (an enumerable list of 80 interfaces) |
| How-to questions | `müzik çalar uygulamasına nasıl şarkı yüklenir`, `müzik çalar uygulamasına nasıl müzik indirilir`, `müzik çalar uygulaması nasıl kullanılır` | none yet | Informational; revisit with a short how-to page only if Search Console shows impressions |

## English clusters

| Cluster | Phrases seen in autocomplete / question expansion | Target page | Notes |
|---|---|---|---|
| Ad-free player | `ad free music player`, `ad free music player android`, `ad free music player offline`, `ad free music player ios`, "what is the best free music app without ads", "which music app has no ads", "best ad free music player for android" | `/features/ad-free-music-player/` | Strongest question intent of the three |
| Offline player | `offline music player`, `offline music player for android`, `offline music player app`, `offline music player mp3 free download`, "which is the best offline music player", "what is offline music player", "is offline music player free" | `/features/offline-music-player/` | Head term; also the widest list of variants |
| Equalizer | `music player with equalizer`, `music player with equalizer for android`, `... for windows 11`, `... apk`, `... for pc` | `/features/music-player-with-equalizer/` | The Windows variants are not targeted: the Windows version has no equalizer and no public download yet |
| Skins / catalogue | no autocomplete data | `/skins/` | AI extraction and brand queries |

## Page map (indexable URLs)

| Key | English | Turkish |
|---|---|---|
| Home | `/` | `/tr/` |
| Catalogue | `/skins/` | `/tr/skinler/` |
| Features hub | `/features/` | `/tr/ozellikler/` |
| Ad-free | `/features/ad-free-music-player/` | `/tr/ozellikler/reklamsiz-muzik-calar/` |
| Offline | `/features/offline-music-player/` | `/tr/ozellikler/cevrimdisi-muzik-calar/` |
| Equalizer | `/features/music-player-with-equalizer/` | `/tr/ozellikler/ekolayzerli-muzik-calar/` |
| Legal (one URL, both languages inline) | `/privacy/`, `/account-deletion/` | same URLs (`?lang=tr` opens Turkish) |

All six pairs declare `hreflang` en, tr and x-default; `sitemap.xml` carries the same alternates.
`404.html` is `noindex` and absent from the sitemap.
