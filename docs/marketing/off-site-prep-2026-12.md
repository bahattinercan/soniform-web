# Off-site visibility prep pack (drafts only, December 2026)

Decision K6 was "on-site only until the Play listing exists". On 24 December 2026 the owner moved
the preparation forward (decision Q4): write the drafts, directories and plan now; **publish
nothing without the owner**. The first AI answer run ([`../seo/ai-visibility-2026-12-24.md`](../seo/ai-visibility-2026-12-24.md))
found 0 mentions of Soniform in 20 on-intent answers, and the brand prompts answered "no reliable
information". Answer engines reach for review/list sites (colaker.net, AT Player, NeoMusic,
Tamindir, Webtekno, Reddit, YouTube), so third-party presence is the missing piece.

## Ground rules

- Owner publishes everything; every post goes out from a real account with the maker disclosed
  ("I built this" / "geliştiricisiyim"). No invented reviews, ratings, user counts or awards.
- Read each community's own rules before posting (self-promotion limits differ per subreddit and
  forum; some have a weekly developer thread or an "Uygulama" category). One thread per place.
- No asking for upvotes, no duplicate text across subreddits, no link-dropping in unrelated
  threads. Disclose affiliation wherever you mention Soniform.
- The Play listing is still "coming soon": community posts should wait for the public link (or
  use the web preview explicitly and accept that "coming soon" draws scepticism). Press/directory
  submissions: only where a real store link is expected.
- Use the Turkish post as written (Turkish only); keep the English drafts for international places.
- Never add a fact that is not in the app or on the site; the approved facts are the site copy,
  `../seo/baseline-2026-12.md` and `../seo/keywords.md`.
- Language check, 24 December 2026: `detect_tr_ai.py --register kurumsal` on the Turkish drafts
  gave sentence-length CoV 0.54 for the launch post (in target), 0.38 for the forum thread
  (acceptable; target 0.40) and 0.48 for the press note, with 0 template signals on all three.

## Entity and sameAs checklist

| Place | What to add | When | Status |
|---|---|---|---|
| This site | `Organization.sameAs` `https://github.com/bahattinercan`, founder `@id` and `sameAs`, `/about/` + `/tr/hakkinda/` | done, commit `d39fb00` | live |
| Google Play listing | `installUrl` + `sameAs` on the MobileApplication node, footer "Get it on Google Play" and a landing CTA | the day the listing is public | waiting |
| Instagram `@ercanlabs` | launch post, bio link to `https://soniform.com.tr/` | owner publishes | draft below |
| LinkedIn (founder profile) | Turkish launch post (same text or a shorter cut) | owner publishes | draft below |
| YouTube | 30-60 s screen recording of skin switching and playback (no audio needed) | after Play listing | asset idea |
| Reddit (founder account) | one developer post in `r/androidapps`; answers to relevant "which local player" threads | after Play listing | draft below |
| Technopat Sosyal / Donanım Haber Forum | one thread each in the Android / app category, if the forum rules allow | after Play listing | draft below |
| AlternativeTo | product listing (alternative to Musicolet, Poweramp, Metro) | after Play listing | listing text below |
| Product Hunt | launch with GIF of the skin switch | after Play listing | idea |
| Tamindir / Webtekno / TeknoSeyir (TR) | short press note (English or Turkish) with real screenshots | after Play listing | pitch below |
| F-Droid, Wikipedia, Wikidata, Crunchbase | not now: not open source, not enough independent coverage; do not create empty profile shells | later only if real coverage appears | skipped |

## Turkish launch post (Instagram / LinkedIn)

```text
Soniform'u bir süredir geliştiriyorum: telefonundaki müziği çalan, reklamsız bir Android müzik
çalar. Asıl meselesi arayüz. Tek bir ekranı birkaç renge boyamak yerine 80 ayrı arayüz çizdim;
her biri çaları, kütüphaneyi ve çalma listelerini baştan kuruyor.

Yedisi ücretsiz: Brushed Steel, Blue Note, Xerox Punk, Neon Grid, Wood Hi-Fi, Phosphor CRT ve
Six Lights. Kalan 73 skin için tek tek ya da Soniform Premium ile ödeme yapılıyor. Uygulamanın
masrafını reklamlar değil bu isteğe bağlı satın alımlar karşılıyor.

Dinlemek için hesap açmak gerekmiyor. Müzikler, listeler ve ayarlar telefonda kalıyor; uygulama
müziğini hiçbir yere yüklemiyor. Çevrimdışı çalıyor, kilit ekranından yönetiliyor; uyku
zamanlayıcısı, 5 bantlı ekolayzer ve çoğu skinde ana ekran widget'ları var.

Google Play yayını yakında. Bu arada altı skini tarayıcıda deneyebileceğiniz önizleme sayfası
açık: soniform.com.tr. Şimdilik en çok merak ettiğim, hangi skinin öne çıktığı. Yorumlarda
yazarsan sevinirim.

#müzikçalar #android #uygulama #arayüztasarımı #yazılım
```

## English developer post (r/androidapps, after the Play listing)

Title: `Soniform: a local music player with 80 hand-built interfaces, no ads and no account`

```text
I'm the developer. Soniform is an ad-free Android music player for the files already on your
phone, and its main idea is that a skin should be a whole interface instead of a colour swap.

Each of the 80 skins redraws the player, the library and the playlists; the equalizer is one
shared screen that takes its colours from the active skin. Six originals came first, then 73
premium skins and the free Six Lights group skin, across 15 collections.

- Free to play; 7 skins are free, 73 are paid (one at a time or through Soniform Premium).
- No ads, no account needed to listen, no analytics or crash-reporting SDKs.
- Offline playback of MP3, FLAC, M4A and Ogg files with tags and cover art.
- Library search, four sort orders, playlists, favourites, smart lists; internet radio search;
  lyrics from a .lrc or .txt file next to the song; sleep timer; 0.75x-2x speed.
- 5-band equalizer on Android with 17 built-in presets and saved presets.
- Strip and card home screen widgets for most skins.

Google Play: <link>
Site (six skins previewable in the browser): https://soniform.com.tr/

I would like feedback on two things: whether the premium model (paying for skins, never for
playback) reads as fair, and which skin you would actually keep on your home screen. I will
answer questions here.
```

## English forum / directory blurb (XDA, AlternativeTo, press notes)

```text
Soniform is an ad-free, offline Android music player with 80 hand-built interfaces. Each skin
redraws the player, library and playlists in its own style over one audio engine; the equalizer
is shared and takes its colours from the active skin. Seven skins are free (six originals and
the Six Lights group skin); 73 premium skins are bought one at a time or through the Soniform
Premium subscription. Listening needs no account, music stays on the device, and the app
bundles no analytics or crash-reporting SDKs. Made by Ercan Labs (Bahattin Ercan).
Site: https://soniform.com.tr/ · Google Play: <link>
```

## Turkish forum thread (Technopat / Donanım Haber, after the Play listing)

```text
Başlık: Soniform: 80 arayüzlü, reklamsız çevrimdışı müzik çalar (geliştiricisiyim)

Merhaba. Kendi geliştirdiğim Android müzik çaları paylaşıp geri bildirim almak istiyorum.
Soniform telefonunuzdaki müzik dosyalarını çalıyor; reklam göstermiyor, dinlemek için hesap
istemiyor ve müzikleri hiçbir yere yüklemiyor.

En çok uğraştığım kısım arayüz oldu. Tek bir ekranı birkaç renge boyamak yerine 80 ayrı arayüz
çizdim. Her biri çaları, kütüphaneyi ve çalma listelerini kendi üslubuyla yeniden kuruyor.
Yedisi ücretsiz: altı orijinal arayüz ve Six Lights. Kalan 73 skin tek tek ya da Soniform
Premium aboneliğiyle açılıyor.

Çevrimdışı çalma, 5 bantlı ekolayzer, internet radyosu araması, şarkının yanındaki .lrc
dosyasından şarkı sözleri, uyku zamanlayıcısı ve çoğu skinde ana ekran widget'ları var.
Google Play: <link> · Site: https://soniform.com.tr/

Moderatörlerin uygun gördüğü yerde paylaşıyorum; reklam değil, geliştirici geri bildirimi.
Hangi skini denediğinizi ve neyin eksik geldiğini yazarsanız sevinirim.
```

## Press / review note (short pitch, TR or EN)

Subject (TR): `Soniform: 80 arayüzlü, reklamsız Android müzik çalar`
Subject (EN): `Soniform: an ad-free Android music player with 80 hand-built skins`

```text
Merhaba, Ercan Labs olarak Soniform adında bir Android müzik çalar yayınladık. Reklamsız ve
çevrimdışı çalıyor. Dinlemek için hesap istemiyor; müzikleri cihazdan dışarı göndermiyor ve
içinde analitik SDK'sı taşımıyor.

Ayrıştığı nokta arayüz. 80 skinin her biri çalar, kütüphane ve çalma listelerini baştan
çiziyor; ekolayzer tek ortak ekran olarak kalıyor. İncelemeniz için ekran görüntüleri ve deneme
erişimi gönderebilirim. Basın kiti: https://soniform.com.tr/ (ekran görüntüleri:
/assets/img/screens/, lansman sayfası: /about/) · Google Play: <link>
```

## Three-week plan after the Play listing goes live

| Week | Action | Output to watch |
|---|---|---|
| 0 | Play listing public: add Play link, `installUrl`/`sameAs` on the site (commit + push); Instagram + LinkedIn launch post | store installs, GSC impressions for "Soniform" |
| 0-1 | Send press note to 3-5 Turkish tech sites (Tamindir app submission, Webtekno tip line, TeknoSeyir); submit AlternativeTo listing | one or two published mentions with a link |
| 1 | r/androidapps developer post (read the rules that day); answer 2-3 relevant local-player threads without link-dropping | referrals in GSC, comments |
| 1-2 | Technopat and Donanım Haber thread where allowed; 30-60 s skin-switch video on YouTube/Instagram | referrals, video cited by AI answers |
| 2-3 | Follow-ups, Product Hunt launch, apply to one "best Android music players" roundup with the free tier facts | first third-party list with Soniform |

## How the off-site work is measured

- Re-run the 25-prompt AI set on all four assistants (the scheduled job on 7 January 2027 checks
  Gemini, ChatGPT, Perplexity and Copilot): target is brand prompts answering with the real
  product and at least one on-intent answer citing `soniform.com.tr` or a mention on a cited
  third-party page.
- Search Console links report and Performance queries; Bing Webmaster Tools backlinks; referral
  traffic to `/`, `/skins/` and `/about/`.
- Do not count your own social posts as AI citations; the signal is a mention on a page an
  assistant already cites (e.g. colaker.net, Tamindir, Reddit threads).
