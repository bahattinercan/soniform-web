# Search and AI visibility for soniform.com.tr

Working notes for classic search engines and AI answer engines (ChatGPT Search, Perplexity, Gemini,
Copilot, AI Overviews). Scope: the public site in this repository only (decision K1, 24 December 2026).

| File | What it holds |
|---|---|
| [`baseline-2026-12.md`](baseline-2026-12.md) | Measurements on the live site before the change: geo audit score, Lighthouse, markup inventory, AI prompt set |
| [`keywords.md`](keywords.md) | Keyword clusters (Turkish and English), the evidence behind each and the page that targets it |
| [`results-2026-12-24.md`](results-2026-12-24.md) | What changed, how it was verified, what still needs a human (Search Console, Bing, post-deploy audit) |
| [`ai-visibility-2026-12-24.md`](ai-visibility-2026-12-24.md) | First Gemini run of the 25-prompt AI visibility set: 0 mentions, 0 citations; method, table and limits |
| [`../marketing/off-site-prep-2026-12.md`](../marketing/off-site-prep-2026-12.md) | Off-site prep pack (drafts, directory and sameAs checklist, three-week plan, Turkish post drafts; owner publishes) |

## Locked decisions (owner, 24 December 2026)

| # | Decision |
|---|---|
| K1 | Scope is soniform.com.tr only |
| K2 | English stays at `/`, Turkish is a static `/tr/` tree; `hreflang` en, tr, x-default on every paired page; the language switch is a real link |
| K3 | Full catalogue pages (`/skins/`, `/tr/skinler/`), a features hub and three feature pages (ad-free, offline, equalizer) in both languages; no per-skin pages for now (thin-content risk) |
| K4 | `robots.txt`: search and AI answer engines explicitly allowed; training-only crawlers disallowed |
| K5 | Google Search Console + Bing Webmaster Tools, no analytics on the site (the "no analytics" promise stays true) |
| K6 | On-site only for now; off-site work (launch posts, third-party mentions) is a separate phase after the Play listing exists |

## How the site is generated

- `tools/sync_app_assets.py` mirrors the app catalogue (names, taglines, free/premium, bands) and
  skin screens into `index.html` and `assets/img/screens/`. `--check` reports drift; `--cards` and
  `--screens` skip the font toolchain.
- `tools/build_pages.py` builds every translated or generated page from one source: the Turkish
  landing from `index.html` (its `data-tr`, `data-tr-alt`, `data-tr-label`, `data-tr-content` and
  `data-tr-href` attributes), the catalogue pages from the app catalogue, the features hub and the
  feature pages, `404.html`, `sitemap.xml`, `llms.txt`, `llms-full.txt`, and the JSON-LD block in
  the `seo:schema` markers of `index.html`, `privacy/index.html` and `account-deletion/index.html`.
- `tools/seo_gate.py` is the gate: meta, canonical, hreflang symmetry with the sitemap, Open Graph,
  JSON-LD types, FAQ parity with the visible text, internal links and assets, robots groups,
  llms files, manifest.

```bash
python tools/sync_app_assets.py --check   # catalogue mirror matches ../soniform-mobile
python tools/build_pages.py --check       # every generated page is up to date
python tools/seo_gate.py                  # ~2400 deterministic checks
```

Edit copy in `tools/build_pages.py` (new pages, feature text, catalogue wording) or in `index.html`
(the English landing, with `data-tr*` beside each string), then run `build_pages.py`. Never edit the
generated files by hand. After any content change, bump `LAST_UPDATED` in `tools/build_pages.py`
and the visible dates in the footers (`index.html`, `privacy/`, `account-deletion/` and the
`footer_html` strings) so the sitemap `lastmod` and schema `dateModified` stay truthful.

## Crawler policy

`robots.txt` allows `Googlebot`, `Bingbot`, `Applebot`, `DuckAssistBot`, `OAI-SearchBot`,
`ChatGPT-User`, `Claude-SearchBot`, `Claude-User`, `PerplexityBot` and `Perplexity-User`, and blocks
training-only crawlers (`GPTBot`, `ClaudeBot`, `Google-Extended`, `CCBot`, `Applebot-Extended`,
`Bytespider`, `meta-externalagent`, `cohere-ai`, `AI2Bot`, `AI2Bot-Dolma`). This is a policy choice:
expect the `robots` sub-score of `geo audit` to stay below the maximum, and do not reverse the policy
to raise it.

Google-Extended does not affect AI Overviews (they use Googlebot); blocking it only opts out of
Gemini training and grounding. `llms.txt` is an organisational signal, not a proven ranking factor;
it is cheap to keep in sync, so `build_pages.py` regenerates it.

## Not done on purpose

- No analytics or tag manager; Search Console and Bing Webmaster Tools are the measurement surfaces.
- No `/.well-known/ai.txt` or `/ai/*.json`: no major assistant reads them today.
- No build step or npm dependency; everything is Python standard library.
- No per-skin pages and no blog; GSC impressions will decide whether a cluster deserves a page.
- No invented ratings, review counts or prices in structured data.

## Search Console and Bing

The URL-prefix property `https://soniform.com.tr/` is verified through the `google-site-verification`
meta tag in the head of `index.html`; keep that tag and run `build_pages.py` after any head edit so
`tr/index.html` carries it too. `sitemap.xml` is submitted and `/` and `/tr/` were sent for indexing
(24 December 2026). Bing Webmaster Tools was imported from Search Console. Steps, statuses and the
AI visibility measurement live in [`results-2026-12-24.md`](results-2026-12-24.md) and
[`ai-visibility-2026-12-24.md`](ai-visibility-2026-12-24.md).
