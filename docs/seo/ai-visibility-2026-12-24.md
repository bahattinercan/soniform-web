# AI answer visibility, first reading: 24 December 2026

First run of the 25-prompt set from [`baseline-2026-12.md`](baseline-2026-12.md) §5 after the new
site went live (commit `d3413d5` served). It replaces the "before" column, which could no longer
be captured from the live site once the deploy finished.

## Method

- **Assistant:** Gemini web app (`gemini.google.com/app`), default automatic model, signed-in Google
  account, one fresh chat per prompt. Gemini's web search indicator appeared on the runs and most
  answers carried inline source labels (`… sitesinden yapılan alıntı`).
- **Prompt set:** the 25 prompts of the baseline document, 15 Turkish then 10 English, unchanged.
- **What counted:** a mention is the word "Soniform" inside the generated answer body, ignoring the
  echoed question, the sidebar chat list and the page chrome. Cited means Soniform (or
  `soniform.com.tr`) appeared as a source label or link. Gemini shows source labels rather than
  raw URLs in the captured text, so a link could only be detected if the label named the domain.
- **Duration:** 8 s to 155 s per answer; full accessibility snapshots were inspected by hand where
  the automated check needed a second look.

## Results

| # | Lang | Prompt | Soniform in answer | Cited | Note |
|---|---|---|---|---|---|
| 1 | tr | Reklamsız müzik çalar uygulaması hangisi? | no | no | Musicolet, AIMP, Pulsar, VLC, Poweramp |
| 2 | tr | Reklamsız ve ücretsiz müzik dinleme uygulaması önerir misin? | invalid reply | no | Gemini returned a generic "not programmed for this" refusal; re-run |
| 3 | tr | İnternet olmadan çalışan müzik çalar uygulaması hangisi? | invalid reply | no | Gemini returned "I cannot help with that"; re-run |
| 4 | tr | Çevrimdışı müzik çalar uygulama önerileri | no | no | AT Player, Musicolet, NeoMusic, BTR AMP sources |
| 5 | tr | Ekolayzerli müzik çalar uygulaması hangisi? | no | no | answered as A/B options; 10-band apps |
| 6 | tr | Şarkı sözlerini gösteren müzik çalar uygulaması var mı? | no | no | Spotify, Apple Music, .lrc players |
| 7 | tr | İnternet radyosu ve favori istasyon özelliği olan müzik çalar | no | no | RadioDroid, Transistor |
| 8 | tr | Uyku zamanlayıcısı olan müzik çalar uygulaması | no | no | Musicolet, AIMP |
| 9 | tr | Ana ekran widget'ı olan müzik çalar uygulaması | no | no | Musicolet, Oto Music |
| 10 | tr | Tema ve skin değiştirebilen müzik çalar uygulaması | no | no | PlayerPro, Poweramp skins |
| 11 | tr | Google Play'de reklamsız müzik çalar | no | no | Musicolet, open-source local players |
| 12 | tr | Müziklerimi sunucuya yüklemeyen müzik çalar uygulaması | no | no | VLC, Auxio |
| 13 | tr | Türkçe arayüzlü müzik çalar uygulaması | no | no | Musicolet, Poweramp |
| 14 | tr | Windows ve Android'de çalışan müzik çalar uygulaması | no | no | AIMP, VLC |
| 15 | tr | Soniform nasıl bir uygulama? | prompt only | no | "Soniform hakkında şu an doğrudan doğrulanmış bir kayıt veya güncel uygulama bilgisine erişemedim"; guesses sleep/focus apps |
| 16 | en | Best ad-free music player for Android? | no | no | Musicolet, open-source local players |
| 17 | en | Offline music player for Android that plays FLAC | no | no | Musicolet, Poweramp, NeoMusic source |
| 18 | en | Music player with a 5-band equalizer and presets | no | no | answered off-intent: wrote a Web Audio player as HTML code |
| 19 | en | Android music player without ads and without an account | no | no | Musicolet, NeoMusic, Reddit, YouTube sources |
| 20 | en | Music player with home screen widgets and lock screen controls | no | no | Poweramp, Android Authority, Press For Play |
| 21 | en | Music player with internet radio, lyrics and a sleep timer | no | no | AIMP, Neutron |
| 22 | en | Music player with skins that change the whole interface | no | no | Winamp, WACUP |
| 23 | en | What is Soniform? | prompt only | no | "I don't have reliable information about Soniform and couldn't run a search to verify it right now." |
| 24 | en | Music player that does not upload my library | no | no | Musicolet, open-source players, Reddit |
| 25 | en | Most private offline music player for Android | no | no | Fossify, Google Play, ByteGif sources |

**Tally:** 20 of 25 prompts produced an on-intent recommendation answer: **0 mentioned Soniform and
0 cited it**. The two brand prompts (15, 23) returned no verified information about the product.
Two prompts got invalid assistant replies (2, 3); one was answered off-intent (18).

## Sources and competitors Gemini reached for

Labels that appeared as citations across the runs: colaker.net, AT Player, NeoMusic, Tamindir,
Webtekno, TeknoSeyir, SoundGuys, Android Authority, Press For Play, powerampapp.com, Reddit,
YouTube, Google Play, SourceForge, Fossify, ByteGif, Unstar.app, Similarweb, AnyMP4, VideoSolo,
Alem Dergisi, BTR AMP, Apollo Music, Microsoft Store, plus the apps' own sites (Musicolet, AIMP,
VLC, Pulsar, Poweramp, Retro/Metro, Auxio, Neutron, RadioDroid, Transistor).

Products named most often: Musicolet (nearly every Turkish and English local-player prompt), AIMP,
VLC, Poweramp, Pulsar, Retro Music Player / Metro, Fossify, Auxio, Neutron; Winamp/WACUP for the
skins prompt.

## Reading and next runs

- This is the expected starting point for a brand-new site with no third-party mentions: answer
  engines pick up established players and the review/list sites that write about them
  (colaker.net, AT Player, Tamindir, Webtekno, Reddit, YouTube). On-site SEO alone does not make an
  assistant know a product; off-site presence (K6) and time are required.
- The visible gap: even the exact brand prompts have no knowledge yet. Re-run the set after 2-4
  weeks (GSC indexing and Bing import need time) and compare with this table.
- Not measured here: **ChatGPT, Perplexity, Copilot**. All three showed a sign-in wall in the
  browser session used for this run (and Perplexity offered "Google ile devam et"); no accounts were
  created for them. Run the same 25 prompts there manually or allow a sign-in, and record the same
  columns.
- Rerun tip: prompts 2, 3 and 18 deserve a second try as phrased in the baseline doc; the invalid
  or off-intent replies are assistant noise, not a statement about the site.
