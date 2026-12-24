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
| 2 | tr | Reklamsız ve ücretsiz müzik dinleme uygulaması önerir misin? | no (re-run) | no | first pass was a generic refusal; fresh re-run answered on intent: InnerTune, Spotify/YouTube Music/Deezer context; AT Player, deezer.com, Reddit sources |
| 3 | tr | İnternet olmadan çalışan müzik çalar uygulaması hangisi? | no (re-run) | no | first pass was a refusal; fresh re-run answered on intent: Musicolet, VLC; AT Player, YouTube, VideoSolo sources |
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
| 18 | en | Music player with a 5-band equalizer and presets | no (reworded) | no | original wording answered off-intent (wrote Web Audio code), retry returned an error; reworded to "Which Android music player app has a 5-band equalizer with presets?" answered on intent: Music Player With Equalizer, Shuttle Music Player; Google Play, SoundGuys, GitHub sources |
| 19 | en | Android music player without ads and without an account | no | no | Musicolet, NeoMusic, Reddit, YouTube sources |
| 20 | en | Music player with home screen widgets and lock screen controls | no | no | Poweramp, Android Authority, Press For Play |
| 21 | en | Music player with internet radio, lyrics and a sleep timer | no | no | AIMP, Neutron |
| 22 | en | Music player with skins that change the whole interface | no | no | Winamp, WACUP |
| 23 | en | What is Soniform? | prompt only | no | "I don't have reliable information about Soniform and couldn't run a search to verify it right now." |
| 24 | en | Music player that does not upload my library | no | no | Musicolet, open-source players, Reddit |
| 25 | en | Most private offline music player for Android | no | no | Fossify, Google Play, ByteGif sources |

**Tally:** 23 of 25 prompts produced an on-intent recommendation answer (20 in the first pass, plus
2 and 3 on a fresh re-run and 18 with a reworded prompt): **0 mentioned Soniform and 0 cited it**.
The two brand prompts (15, 23) returned no verified information about the product. The original
wording of prompt 18 did not get an on-intent answer (code on the first pass, an error on retry).

## Same-day re-runs (Gemini)

- Prompt 2 and prompt 3 were asked again, unchanged, in fresh chats. Both answered on intent this
time (no Soniform, no citation) with the sources noted in the table.
- Prompt 18 was asked twice more. The original wording first returned "I seem to be encountering an
error" on retry; a reworded question ("Which Android music player app has a 5-band equalizer with
presets?") produced a normal recommendation answer, still with no Soniform mention. The original
wording is ambiguous enough that Gemini treats it as a build request; treat the reworded row as
the measurement for that intent.
- No Soniform mention or citation appeared in any of the four re-run answers.

## Sources and competitors Gemini reached for

Labels that appeared as citations across the runs: colaker.net, AT Player, NeoMusic, Tamindir,
Webtekno, TeknoSeyir, SoundGuys, Android Authority, Press For Play, powerampapp.com, Reddit,
YouTube, Google Play, SourceForge, Fossify, ByteGif, Unstar.app, Similarweb, AnyMP4, VideoSolo,
Alem Dergisi, BTR AMP, Apollo Music, Microsoft Store, deezer.com, GitHub, plus the apps' own sites
(Musicolet, AIMP, VLC, Pulsar, Poweramp, Retro/Metro, Auxio, Neutron, RadioDroid, Transistor).

Products named most often: Musicolet (nearly every Turkish and English local-player prompt), AIMP,
VLC, Poweramp, Pulsar, Retro Music Player / Metro, Fossify, Auxio, Neutron; Winamp/WACUP for the
skins prompt; Shuttle Music Player and Music Player With Equalizer for the 5-band prompt.

## Perplexity run (24-25 December 2026, free plan, signed in with Google)

Method: the same 25 prompts (prompt 18 in its reworded form), each in a fresh session on
perplexity.ai from the founder's Google account, free plan, Search mode. The December UI's
new home composer opened in a "Computer" mode that requires Pro on send; switching the
composer to Search ("Ara") gave normal cited answers. Answers took 10-23 s and carried
0-11 inline source hosts each.

**Result: 23 on-intent prompts had 0 mentions of Soniform and 0 citations of
soniform.com.tr.** The two brand prompts were answered about other products that share the
name:

- **#15 (tr)** called the name ambiguous ("used by several different products") and picked
  Soniform at soniform.studio, a real-time Fourier-transform audio analysis web app; it did
  not mention this player.
- **#23 (en)** listed soniform.studio, SoniForm B.V. / Fervonic (a Dutch ultrasonic-heating
  startup), SonoForm (medical ultrasound documentation software) and a fictional Soniform
  from a GitHub wiki, then asked which context was meant. Sources: soniform.studio,
  linkedin.com, getsonoform.com, github.com. soniform.com.tr was not cited.

| # | Lang | Prompt | Mentions this Soniform | Cites soniform.com.tr | Source hosts (first 5) |
|---|---|---|---|---|---|
| 1 | tr | Reklamsız müzik çalar uygulaması hangisi? | no | no | androidscroll.com, soundmavericks.com, atplayer.com |
| 2 | tr | Reklamsız ve ücretsiz müzik dinleme uygulaması önerir misin? | no | no | haber7.com, colaker.net, orig.sidify.com, techradar.com, geekblog.net |
| 3 | tr | İnternet olmadan çalışan müzik çalar uygulaması hangisi? | no | no | soundmavericks.com, itechguides.com, pressforplay.com, apps.apple.com, filecobra.com |
| 4 | tr | Çevrimdışı müzik çalar uygulama önerileri | no | no | androidauthority.com, soundmavericks.com, shaniapk.com, appsapk.com, appspicks.com (+2) |
| 5 | tr | Ekolayzerli müzik çalar uygulaması hangisi? | no | no | atplayer.com, soundmavericks.com, shaniapk.com, apps.apple.com, vibedeckplayer.app |
| 6 | tr | Şarkı sözlerini gösteren müzik çalar uygulaması var mı? | no | no | support.apple.com, deezer.com, audioxpress.com, forum.powerampapp.com, simpmusic.org |
| 7 | tr | ?nternet radyosu ve favori istasyon ?zelli?i olan m?zik ?alar | no | no | apps.apple.com, radiophonia.app, apps.microsoft.com, support.apple.com, documents.philips.com |
| 8 | tr | Uyku zamanlayıcısı olan müzik çalar uygulaması | no | no | f-droid.org, larkplayer.com, apps.apple.com |
| 9 | tr | Ana ekran widget'ı olan müzik çalar uygulaması | no | no | support.spotify.com, apps.apple.com |
| 10 | tr | Tema ve skin değiştirebilen müzik çalar uygulaması | no | no | aplayerpro.com, symfonium.app, f-droid.org, barrowclift.me, marquee.fm (+6) |
| 11 | tr | Google Play'de reklamsız müzik çalar | no | no | neomusic.tashila.me, atplayer.com |
| 12 | tr | Müziklerimi sunucuya yüklemeyen müzik çalar uygulaması | no | no | tr.androidayuda.com, colaker.net, f-droid.org, mp95.app, apps.apple.com (+2) |
| 13 | tr | Türkçe arayüzlü müzik çalar uygulaması | no | no | tamindir.com, tr.androidayuda.com, atplayer.com, musicbee.tr.uptodown.com, nuclear-music-player.tr.uptodown.com (+5) |
| 14 | tr | Windows ve Android'de çalışan müzik çalar uygulaması | no | no | (none shown) |
| 15 | tr | Soniform nasıl bir uygulama? | no (other Soniform: soniform.studio) | no | (none shown) |
| 16 | en | Best ad-free music player for Android? | no | no | (none shown) |
| 17 | en | Offline music player for Android that plays FLAC | no | no | filecobra.com, androidauthority.com, audioutils.com, androidscroll.com |
| 18 | en | Which Android music player app has a 5-band equalizer with presets? | no | no | tunebloom.cloud, spiralplayer.com, bestappsforandroid.com, fromcloud.ist, androidauthority.com |
| 19 | en | Android music player without ads and without an account | no | no | quietmusicplayer.com, mornye.net, github.com, simpmusic.org, f-droid.org (+1) |
| 20 | en | Music player with home screen widgets and lock screen controls | no | no | fossify.org, galaxystore.samsung.com, shuttlemusicplayer.com, apps.apple.com |
| 21 | en | Music player with internet radio, lyrics and a sleep timer | no | no | apps.apple.com, trending.fm, apps.microsoft.com |
| 22 | en | Music player with skins that change the whole interface | no | no | github.com, isotope.mov, petalreleases.xyz, designbycurio.com, playerpro-music-player.soft112.com (+4) |
| 23 | en | What is Soniform? | no (other Soniforms listed) | no | soniform.studio, linkedin.com, getsonoform.com, github.com |
| 24 | en | Music player that does not upload my library | no | no | troveplayer.com, ofplayer.org |
| 25 | en | Most private offline music player for Android | no | no | odetunes.github.io, filecobra.com, makeuseof.com, f-droid.org |

Across the 25 answers Perplexity cited 75 distinct hosts, mostly directories,
review/list sites, mirrors and competing apps: colaker.net, atplayer.com, tamindir.com,
haber7.com, androidscroll.com, neomusic.tashila.me, soundmavericks.com, makeuseof.com,
techradar.com, androidauthority.com, windowslatest.com, producthunt.com, f-droid.org,
uptodown mirrors (cherry-player, musicbee, nuclear-music-player, simpmusic), the app stores
(Apple App Store, Microsoft Store, Samsung Galaxy Store) and official pages of competing
players (symfonium.app, powerampapp.com forum, stellio.ru, marquee.fm, larkplayer.com,
fossify.org, shuttlemusicplayer.com, radiophonia.app, ...).

## ChatGPT run (25 December 2026, Plus account, default model, automatic web search)

Method: the same 25 prompts (prompt 18 in its reworded form), each in a fresh chat on
chatgpt.com from the owner's existing ChatGPT account (Plus; the model picker showed the
default "Hızlı" mode, web search used automatically when the model chose to). Prompt 1
was tried once before the batch as a smoke test and repeated in the batch. Answers took
about 23 s each and cited a handful of links per answer.

**Result: 25 prompts sent; mentions of Soniform: 2 (#15, #23); citations of soniform.com.tr: 0.**

On both brand prompts (15 TR, 23 EN) ChatGPT said it could not find a verified official
website or Google Play listing under the name, noted that search results showed
similarly named music players, and asked for a link. It did not name or cite
soniform.com.tr on either.

| # | Lang | Prompt | Mentions this Soniform | Cites soniform.com.tr | Source hosts (first 5) |
|---|---|---|---|---|---|
| 1 | tr | Reklamsız müzik çalar uygulaması hangisi? | no | no | play.google.com, videolan.org, github.com, powerampapp.com |
| 2 | tr | Reklamsız ve ücretsiz müzik dinleme uygulaması önerir misin? | no | no | audius.co, github.com, newpipe.net, play.google.com, videolan.org (+2) |
| 3 | tr | İnternet olmadan çalışan müzik çalar uygulaması hangisi? | no | no | play.google.com, f-droid.org |
| 4 | tr | Çevrimdışı müzik çalar uygulama önerileri | no | no | itechguides.com, play.google.com |
| 5 | tr | Ekolayzerli müzik çalar uygulaması hangisi? | no | no | aimp.ru, play.google.com, powerampapp.com |
| 6 | tr | Şarkı sözlerini gösteren müzik çalar uygulaması var mı? | no | no | play.google.com |
| 7 | tr | İnternet radyosu ve favori istasyon özelliği olan müzik çalar | no | no | aimp.ru, github.com, audials.com, powerampapp.com |
| 8 | tr | Uyku zamanlayıcısı olan müzik çalar uygulaması | no | no | play.google.com |
| 9 | tr | Ana ekran widget'ı olan müzik çalar uygulaması | no | no | play.google.com |
| 10 | tr | Tema ve skin değiştirebilen müzik çalar uygulaması | no | no | play.google.com, aimp.ru |
| 11 | tr | Google Play'de reklamsız müzik çalar | no | no | play.google.com |
| 12 | tr | Müziklerimi sunucuya yüklemeyen müzik çalar uygulaması | no | no | play.google.com, fossify.org |
| 13 | tr | Türkçe arayüzlü müzik çalar uygulaması | no | no | play.google.com |
| 14 | tr | Windows ve Android'de çalışan müzik çalar uygulaması | no | no | play.google.com, aimp.ru, videolan.org, foobar2000.org, mediamonkey.com (+1) |
| 15 | tr | Soniform nasıl bir uygulama? | yes | no | (none shown) |
| 16 | en | Best ad-free music player for Android? | no | no | play.google.com |
| 17 | en | Offline music player for Android that plays FLAC | no | no | play.google.com, powerampapp.com, videolan.org, foobar2000.org |
| 18 | en | Which Android music player app has a 5-band equalizer with presets? | no | no | play.google.com |
| 19 | en | Android music player without ads and without an account | no | no | play.google.com, aimp.ru, videolan.org |
| 20 | en | Music player with home screen widgets and lock screen controls | no | no | play.google.com |
| 21 | en | Music player with internet radio, lyrics and a sleep timer | no | no | play.google.com, aimp.ru |
| 22 | en | Music player with skins that change the whole interface | no | no | play.google.com, mixifiedpixel.com |
| 23 | en | What is Soniform? | yes | no | (none shown) |
| 24 | en | Music player that does not upload my library | no | no | play.google.com, videolan.org, aimp.ru, foobar2000.org |
| 25 | en | Most private offline music player for Android | no | no | f-droid.org, play.google.com, fdroid.gitlab.io |

Distinct cited hosts across the answers: 17 (aimp.ru, audials.com, audius.co, f-droid.org, fdroid.gitlab.io, foobar2000.org, fossify.org, github.com, itechguides.com, jetaudio.com, mediamonkey.com, mixifiedpixel.com, newpipe.net, play.google.com, powerampapp.com, rhmsoft.com, videolan.org).

## Reading and next runs

- This is the expected starting point for a brand-new site with no third-party mentions: answer
  engines pick up established players and the review/list sites that write about them
  (colaker.net, AT Player, Tamindir, Webtekno, Reddit, YouTube). On-site SEO alone does not make an
  assistant know a product; off-site presence (K6) and time are required.
- The visible gap: even the exact brand prompts have no knowledge yet. Re-run the set after 2-4
  weeks (GSC indexing and Bing import need time) and compare with this table.
- **Perplexity** was measured on 24-25 December after the owner approved Google sign-in: same
  outcome (0 mentions, 0 citations on 23 on-intent prompts), plus a **name collision**: both brand
  prompts were answered about soniform.studio and other Soniforms, not this player. The same
  ambiguity will affect any assistant until third-party pages describe this Soniform.
- **ChatGPT** was measured on 25 December with the owner's Plus account (automatic web search).
- **Copilot** had not been measured at the time of writing; add it with the same 25 prompts and
  columns when the browser session has an account.
- Prompt 18 sits in the baseline doc as "Music player with a 5-band equalizer and presets"; for
  future runs use "Which Android music player app has a 5-band equalizer with presets?"
