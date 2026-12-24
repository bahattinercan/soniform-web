#!/usr/bin/env python3
"""Build the translated landing, catalogue and feature pages plus the search and AI files.

    python tools/build_pages.py            # write every generated page and file
    python tools/build_pages.py --check    # change nothing, exit 1 on drift
    python tools/build_pages.py --app PATH # read the skin catalogue from another checkout

Standard library only, plus the catalogue reader in sync_app_assets.py. Edit the copy in this file
or the English landing in index.html and run again. Never edit the generated files by hand:
tr/index.html, skins/, tr/skinler/, features/, tr/ozellikler/, 404.html, sitemap.xml, llms.txt,
llms-full.txt and the seo:schema blocks in index.html, privacy/ and account-deletion/.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

from sync_app_assets import BANDS, ROOT, SITE_SKINS, read_catalogue

SITE = "https://soniform.com.tr"
CONTACT = "bahattin.ercan.job@gmail.com"
OG_IMAGE = SITE + "/assets/img/og.png"
LAST_UPDATED = "2026-12-24"
UPDATED_LONG = {"en": "24 December 2026", "tr": "24 Aralık 2026"}
SCHEMA_START, SCHEMA_END = "<!-- seo:schema:start -->", "<!-- seo:schema:end -->"
SCHEMA_BLOCK = re.compile(re.escape(SCHEMA_START) + r".*?" + re.escape(SCHEMA_END), re.S)

LANG_ATTR = {"en": "en", "tr": "tr"}
OG_LOCALE = {"en": "en_US", "tr": "tr_TR"}
OG_LOCALE_ALT = {"en": "tr_TR", "tr": "en_US"}

# Logical page -> URL per language. Pairs share one hreflang group; the order here is the sitemap order.
PATHS = {
    "home": {"en": "/", "tr": "/tr/"},
    "skins": {"en": "/skins/", "tr": "/tr/skinler/"},
    "hub": {"en": "/features/", "tr": "/tr/ozellikler/"},
    "adfree": {"en": "/features/ad-free-music-player/", "tr": "/tr/ozellikler/reklamsiz-muzik-calar/"},
    "offline": {"en": "/features/offline-music-player/", "tr": "/tr/ozellikler/cevrimdisi-muzik-calar/"},
    "equalizer": {"en": "/features/music-player-with-equalizer/", "tr": "/tr/ozellikler/ekolayzerli-muzik-calar/"},
    "about": {"en": "/about/", "tr": "/tr/hakkinda/"},
}
LEGAL = {
    "privacy": {
        "file": "privacy/index.html", "path": "/privacy/",
        "title": "Privacy policy | Soniform",
        "description": "How Soniform handles your information: on-device data, optional Google sign-in, purchases, permissions, retention and your rights.",
        "crumb": "Privacy policy",
    },
    "account": {
        "file": "account-deletion/index.html", "path": "/account-deletion/",
        "title": "Account and data deletion | Soniform",
        "description": "How to delete your Soniform account, what is kept, and how to download a copy of your data.",
        "crumb": "Account and data deletion",
    },
}

UI = {
    "en": {
        "skip": "Skip to content",
        "nav_label": "Main",
        "lang_label": "Language",
        "nav": {"skins": "Skins", "features": "Features", "desktop": "Desktop", "faq": "FAQ"},
        "home": "Home",
        "crumbs_label": "Breadcrumb",
        "status": "Coming soon to Google Play",
        "faq_title": "Frequently asked questions",
        "related_title": "More about Soniform",
        "shots_label": "Screens from the app",
        "cta_skins": "See all 80 skins",
        "updated": "Last updated: " + UPDATED_LONG["en"],
        "footer_nav_label": "Site links",
        "foot": {"home": "Home", "skins": "All skins", "hub": "Features", "about": "About", "adfree": "Ad-free player",
                 "offline": "Offline player", "equalizer": "Equalizer", "privacy": "Privacy policy",
                 "account": "Account and data deletion", "contact": "Contact"},
        "by": "By", "updated_label": "Last updated",
    },
    "tr": {
        "skip": "İçeriğe geç",
        "nav_label": "Ana menü",
        "lang_label": "Dil",
        "nav": {"skins": "Skinler", "features": "Özellikler", "desktop": "Masaüstü", "faq": "SSS"},
        "home": "Ana sayfa",
        "crumbs_label": "Sayfa yolu",
        "status": "Yakında Google Play'de",
        "faq_title": "Sık sorulan sorular",
        "related_title": "Soniform hakkında daha fazlası",
        "shots_label": "Uygulamadan ekranlar",
        "cta_skins": "80 skini gör",
        "updated": "Son güncelleme: " + UPDATED_LONG["tr"],
        "footer_nav_label": "Site bağlantıları",
        "foot": {"home": "Ana sayfa", "skins": "Tüm skinler", "hub": "Özellikler", "about": "Hakkında", "adfree": "Reklamsız çalar",
                 "offline": "Çevrimdışı çalar", "equalizer": "Ekolayzer", "privacy": "Gizlilik politikası",
                 "account": "Hesap ve veri silme", "contact": "İletişim"},
        "by": "Yazan", "updated_label": "Son güncelleme",
    },
}

TEASERS = {
    "hub": {"en": ("Features", "What the player does under the skins."), "tr": ("Özellikler", "Skinlerin altındaki çaların yaptıkları.")},
    "skins": {"en": ("All 80 skins", "The full catalogue in 15 collections."), "tr": ("Tüm skinler", "15 koleksiyonda tam katalog.")},
    "adfree": {"en": ("Ad-free music player", "No ads on any screen."), "tr": ("Reklamsız müzik çalar", "Hiçbir ekranda reklam yok.")},
    "offline": {"en": ("Offline music player", "Your own music, no connection needed."), "tr": ("Çevrimdışı müzik çalar", "Kendi müziğiniz, bağlantı gerekmez.")},
    "equalizer": {"en": ("Music player with equalizer", "5 bands, 17 presets."), "tr": ("Ekolayzerli müzik çalar", "5 bant, 17 hazır ayar.")},
    "about": {"en": ("About Soniform", "Who makes it and how it is funded."), "tr": ("Soniform hakkında", "Kimin yaptığı ve nasıl ayakta durduğu.")},
}
RELATED = {
    "home": ["about", "hub", "adfree", "equalizer"],
    "hub": ["adfree", "offline", "equalizer", "skins"],
    "adfree": ["offline", "equalizer", "skins", "about"],
    "offline": ["adfree", "equalizer", "skins", "about"],
    "equalizer": ["adfree", "offline", "skins", "about"],
    "skins": ["hub", "adfree", "offline", "equalizer"],
    "about": ["hub", "skins", "adfree", "equalizer"],
}

CATALOGUE = {
    "en": {
        "title": "All 80 Soniform skins and 15 collections",
        "description": "The full Soniform skin catalogue: 80 hand-built interfaces in 15 collections, 7 free and 73 premium, with a screenshot and tagline for every skin.",
        "og_alt": "All 80 Soniform skins in their 15 collections",
        "h1": "All 80 Soniform skins",
        "lead": "Every interface in the app, grouped into its 15 collections. Each skin redraws the player, the library and the playlists in its own style; the equalizer stays shared. Seven skins are free and 73 are premium.",
        "crumb": "Skins",
        "free": "Free", "premium": "Premium", "evidence": "skins",
        "try_label": "Try it on the home page",
        "band_count": "{n} skins",
        "after_title": "Free, premium and how to try them",
        "after": [
            "<p>The seven free skins are the six originals (Brushed Steel, Blue Note, Xerox Punk, Neon Grid, Wood Hi-Fi and Phosphor CRT) and the Six Lights group skin. The other 73 are premium: buy one on its own in the app, or subscribe to Soniform Premium to open every premium skin while the subscription is active. Google Play shows prices and handles payment in your currency.</p>",
            "<p>Six of the skins (Brushed Steel, Xerox Punk, Neon Grid, Cassette Kid, Match Day and Phosphor CRT) can be worn on this website before you install anything: the cards with a link above open the home page in that skin. The app carries all 80, each with colour variants, its own emblem in the skin picker and, for most skins, strip and card home screen widgets.</p>",
            "<p>The player underneath is the same in every collection: <a href=\"/features/ad-free-music-player/\">no ads on any screen</a>, <a href=\"/features/offline-music-player/\">offline playback of your own files</a> and a <a href=\"/features/music-player-with-equalizer/\">5-band equalizer</a> on Android.</p>",
        ],
    },
    "tr": {
        "title": "Bütün Soniform skinleri ve 15 koleksiyon",
        "description": "Soniform skin kataloğunun tamamı: 15 koleksiyonda 80 elle çizilmiş arayüz, 7 ücretsiz ve 73 premium skin; her biri ekran görüntüsü ve sloganıyla.",
        "og_alt": "15 koleksiyonda 80 Soniform skini",
        "h1": "Bütün Soniform skinleri",
        "lead": "Uygulamadaki bütün arayüzler, 15 koleksiyon halinde. Her skin çaları, kütüphaneyi ve çalma listelerini kendi üslubuyla yeniden çizer; ekolayzer ortak kalır. Yedi skin ücretsiz, 73 skin premium.",
        "crumb": "Skinler",
        "free": "Ücretsiz", "premium": "Premium", "evidence": "skin",
        "try_label": "Ana sayfada dene",
        "band_count": "{n} skin",
        "after_title": "Ücretsiz, premium ve deneme",
        "after": [
            "<p>Ücretsiz yedi skin, altı orijinal arayüz (Brushed Steel, Blue Note, Xerox Punk, Neon Grid, Wood Hi-Fi ve Phosphor CRT) ile Six Lights grup skininden oluşur. Kalan 73 skin premium: uygulamada tek tek satın alabilir ya da Soniform Premium'a abone olarak abonelik sürdükçe bütün premium skinleri açabilirsiniz. Fiyatları ve ödemeyi Google Play kendi para biriminizde gösterir.</p>",
            "<p>Yukarıda bağlantısı olan altı skini (Brushed Steel, Xerox Punk, Neon Grid, Cassette Kid, Match Day ve Phosphor CRT) kurulum yapmadan bu sitede deneyebilirsiniz: bağlantılı kartlar ana sayfayı o skinle açar. Uygulamada 80 skinin tamamı bulunur; her birinin renk varyantları ve seçicide kendi amblemi vardır, çoğunda şerit ve kart ana ekran widget'ları da gelir.</p>",
            "<p>Koleksiyonların hepsinin altında aynı çalar var: <a href=\"/tr/ozellikler/reklamsiz-muzik-calar/\">hiçbir ekranda reklam yok</a>, <a href=\"/tr/ozellikler/cevrimdisi-muzik-calar/\">kendi dosyalarınızı çevrimdışı çalma</a> ve Android'de <a href=\"/tr/ozellikler/ekolayzerli-muzik-calar/\">5 bantlı ekolayzer</a>.</p>",
        ],
    },
}

HUB = {
    "en": {
        "title": "Soniform features: ad-free, offline, equalizer",
        "description": "The three things that set the Soniform player apart: no ads on any screen, offline playback of your own files, and a 5-band equalizer on Android.",
        "og_alt": "Soniform features: ad-free player, offline playback and equalizer",
        "h1": "What the Soniform player does",
        "lead": "All 80 skins sit over the same player. These are the parts you use every day, and the choices behind them.",
        "crumb": "Features",
        "sections": [
            ("One player under every skin",
             "<p>Skins change how the player, the library, the playlists and the mini player look and feel. Beneath them is a single audio engine with one library, one set of playlists and one equalizer, so a track you queue in one skin is still there in the next.</p>"
             "<ul>"
             "<li>Offline playback of the audio files on the device, with no account needed.</li>"
             "<li>Library search by title, artist and album, four sort orders and source filters.</li>"
             "<li>Playlists, favourites and smart lists for most played, recently played and recently added tracks.</li>"
             "<li>Internet radio search and favourite stations, playing HTTPS streams.</li>"
             "<li>Lyrics read from a <code>.lrc</code> or <code>.txt</code> file saved next to the song.</li>"
             "<li>Sleep timer and playback speed from 0.75x to 2x.</li>"
             "<li>Strip and card home screen widgets for most skins.</li>"
             "<li>Nine languages, including English and Turkish.</li>"
             "</ul>"),
            ("Built to be quiet, and private",
             "<p>The player is free and carries no ads. Soniform is paid for by the optional skins and the Soniform Premium subscription, not by advertising. The app bundles no analytics or crash-reporting SDKs, and your music, playlists and file paths stay on your phone.</p>"
             "<p>There is more on each choice below: the <a href=\"/features/ad-free-music-player/\">ad-free player</a>, the <a href=\"/features/offline-music-player/\">offline player</a> and the <a href=\"/features/music-player-with-equalizer/\">5-band equalizer</a>.</p>"),
        ],
    },
    "tr": {
        "title": "Soniform özellikleri: reklamsız, çevrimdışı, ekolayzer",
        "description": "Soniform çaları ayıran üç şey: hiçbir ekranda reklam yok, kendi dosyalarınızı çevrimdışı çalma ve Android'de 5 bantlı ekolayzer.",
        "og_alt": "Soniform özellikleri: reklamsız çalar, çevrimdışı çalma ve ekolayzer",
        "h1": "Soniform çalar neler yapıyor?",
        "lead": "80 skinin hepsi aynı çaların üzerinde durur. Bunlar her gün kullandığınız parçalar ve arkalarındaki tercihler.",
        "crumb": "Özellikler",
        "sections": [
            ("Bütün skinlerin altında tek çalar",
             "<p>Skinler çaların, kütüphanenin, çalma listelerinin ve mini oynatıcının görünüşünü değiştirir. Altlarında ise tek bir ses motoru, tek kütüphane, tek çalma listesi kümesi ve tek ekolayzer vardır; bir skinde kuyruğa aldığınız parça ötekinde de sırasını korur.</p>"
             "<ul>"
             "<li>Cihazdaki ses dosyalarından çevrimdışı çalma, hesap gerekmez.</li>"
             "<li>Başlık, sanatçı ve albüme göre kütüphane araması; dört sıralama ve kaynak filtreleri.</li>"
             "<li>Çalma listeleri, favoriler ve en çok çalınan, son çalınan ve son eklenenler için akıllı listeler.</li>"
             "<li>İnternet radyosu araması ve favori istasyonlar; yayınlar HTTPS üzerinden çalar.</li>"
             "<li>Şarkının yanına kaydedilen <code>.lrc</code> veya <code>.txt</code> dosyasından okunan şarkı sözleri.</li>"
             "<li>Uyku zamanlayıcısı ve 0,75x ile 2x arası oynatma hızı.</li>"
             "<li>Çoğu skinde şerit ve kart düzeninde ana ekran widget'ları.</li>"
             "<li>İngilizce ve Türkçe dahil dokuz dil.</li>"
             "</ul>"),
            ("Sessiz ve gizli çalışmak üzere",
             "<p>Çalar ücretsizdir ve hiçbir ekranında reklam yoktur. Soniform'un masrafını reklamlar değil, isteğe bağlı skinler ve Soniform Premium aboneliği karşılar. Uygulamada analitik ya da çökme raporlama SDK'sı bulunmaz; müzikleriniz, çalma listeleriniz ve dosya yollarınız telefonunuzda kalır.</p>"
             "<p>Aşağıda her tercihin ayrıntısı var: <a href=\"/tr/ozellikler/reklamsiz-muzik-calar/\">reklamsız çalar</a>, <a href=\"/tr/ozellikler/cevrimdisi-muzik-calar/\">çevrimdışı çalar</a> ve <a href=\"/tr/ozellikler/ekolayzerli-muzik-calar/\">5 bantlı ekolayzer</a>.</p>"),
        ],
    },
}

ABOUT = {
    "en": {
        "title": "About Soniform and Ercan Labs",
        "description": "Who makes Soniform, why the player has 80 skins, how Android purchases and this website are handled, and how to reach Ercan Labs.",
        "og_alt": "About Soniform and Ercan Labs",
        "h1": "About Soniform",
        "lead": "Soniform is a music player made by Ercan Labs, the software studio of Bahattin Ercan. This page says who is behind it, how it is funded and how to get in touch.",
        "crumb": "About",
        "sections": [
            ("Who makes Soniform",
             "<p>Soniform is designed and built by <strong>Ercan Labs</strong>, the software studio of Bahattin Ercan. The app, the market server that verifies Google Play purchases and this website are developed together; public project pages are at <a href=\"https://github.com/bahattinercan\" rel=\"me\">github.com/bahattinercan</a>.</p>"),
            ("Why 80 skins",
             "<p>Soniform started from one question: what if a music player did not settle on one look with a few colour themes, but offered a different interface for every mood? Each of the 80 skins has its own layout, typography, palette, emblem and artwork drawn in code, all over a single audio engine. The six original interfaces came first; 73 paid premium skins and the free Six Lights group skin followed, in 15 collections.</p>"
             "<p>Every skin redraws the player, the library and the playlists in its own style. The equalizer stays one shared screen that takes its colours from the active skin.</p>"),
            ("Free to play, paid to customise",
             "<p>Soniform shows no ads and charges nothing to play music. It is funded by optional purchases: the 73 premium skins, sold one at a time, and the Soniform Premium subscription, which opens every premium skin while it is active. Google Play handles payment and shows prices in your currency; the Soniform server verifies each purchase so your skins can be restored on a new device.</p>"
             "<p>Listening needs no account, and the app bundles no analytics or crash-reporting SDKs. Your music, playlists, favourites and file paths stay on your phone.</p>"),
            ("How this website works",
             "<p>This site is plain HTML, CSS and JavaScript served by GitHub Pages. There is no build step at runtime, and no cookie banner because there are no cookies or analytics scripts. The catalogue of 80 skins is generated from the app's own catalogue data, so names, taglines, tiers and counts stay in step with the app. Each URL has one fixed language: English at the root and Turkish under /tr/.</p>"),
            ("Status and contact",
             "<p>As of 24 December 2026 the Android release is being prepared for Google Play and has no public listing yet. A Windows version with a wide-window interface is in development, and there is no iOS announcement. For questions, corrections, press or review requests, write to <a href=\"mailto:bahattin.ercan.job@gmail.com\">bahattin.ercan.job@gmail.com</a>.</p>"),
        ],
    },
    "tr": {
        "title": "Soniform ve Ercan Labs hakkında",
        "description": "Soniform'u kimin yaptığı, oyuncunun neden 80 skini olduğu, Android satın alımlarının ve bu sitenin nasıl yürüdüğü ve Ercan Labs'e nasıl ulaşılacağı.",
        "og_alt": "Soniform ve Ercan Labs hakkında",
        "h1": "Soniform hakkında",
        "lead": "Soniform, Bahattin Ercan'ın yazılım stüdyosu Ercan Labs tarafından yapılan bir müzik çalar. Bu sayfa arkasında kimin olduğunu, uygulamanın nasıl ayakta durduğunu ve nasıl iletişim kuracağınızı anlatır.",
        "crumb": "Hakkında",
        "sections": [
            ("Soniform'u kim yapıyor?",
             "<p>Soniform'u <strong>Ercan Labs</strong>, yani Bahattin Ercan'ın yazılım stüdyosu tasarlayıp geliştiriyor. Uygulama, Google Play satın alımlarını doğrulayan pazar sunucusu ve bu web sitesi birlikte geliştiriliyor; herkese açık proje sayfaları <a href=\"https://github.com/bahattinercan\" rel=\"me\">github.com/bahattinercan</a> adresinde.</p>"),
            ("Neden 80 skin?",
             "<p>Soniform tek bir görünüşe ve birkaç renk temasına razı olmak yerine her ruh haline ayrı bir arayüz verme fikriyle başladı. 80 skinin her birinin kendi yerleşimi, yazı tipi, paleti, amblemi ve kodla çizilmiş görsel dili var; hepsi tek bir ses motorunun üzerinde duruyor. Önce altı orijinal arayüz çıktı; ardından 15 koleksiyonda 73 ücretli premium skin ile ücretsiz Six Lights grup skini geldi.</p>"
             "<p>Her skin çaları, kütüphaneyi ve çalma listelerini kendi üslubuyla yeniden çizer. Ekolayzer ise renklerini aktif skinden alan tek bir ortak ekran olarak kalır.</p>"),
            ("Dinlemek ücretsiz, süslemek ücretli",
             "<p>Soniform reklam göstermez ve müzik dinlemek için ücret istemez. Masrafını isteğe bağlı satın alımlar karşılar: tek tek satılan 73 premium skin ile abonelik sürdükçe bütün premium skinleri açan Soniform Premium. Ödemeyi Google Play alır, fiyatları kendi para biriminizde gösterir; Soniform sunucusu her satın alımı doğrular, böylece skinleriniz yeni bir cihazda geri yüklenebilir.</p>"
             "<p>Dinlemek için hesap gerekmez; uygulamada analitik ya da çökme raporlama SDK'sı yoktur. Müzikleriniz, çalma listeleriniz, favorileriniz ve dosya yollarınız telefonunuzda kalır.</p>"),
            ("Bu web sitesi nasıl çalışır?",
             "<p>Site düz HTML, CSS ve JavaScript ile yazıldı ve GitHub Pages üzerinde yayınlanıyor. Çalışma anında derleme adımı yok; çerez ya da analitik betiği olmadığı için çerez bildirimi de yok. 80 skinlik katalog uygulamanın kendi katalog verisinden üretilir; adlar, sloganlar, ücretsiz/premium ayrımı ve sayılar uygulamayla aynı kalır. Her adresin tek bir sabit dili vardır: İngilizce kökte, Türkçe /tr/ altında.</p>"),
            ("Durum ve iletişim",
             "<p>24 Aralık 2026 itibarıyla Android sürümü Google Play için hazırlanıyor ve henüz herkese açık bir ilan yok. Geniş pencereli bir arayüz sunan Windows sürümü geliştiriliyor; iOS için bir duyuru bulunmuyor. Soru, düzeltme, basın veya inceleme talepleri için <a href=\"mailto:bahattin.ercan.job@gmail.com\">bahattin.ercan.job@gmail.com</a> adresine yazabilirsiniz.</p>"),
        ],
    },
}

FEATURES = {
    "adfree": {
        "en": {
            "title": "Ad-free music player for Android | Soniform",
            "description": "A music player with no ads on any screen: no banners, no audio spots, no sponsored playlists. Soniform plays offline and needs no account.",
            "og_alt": "Soniform ad-free music player for Android",
            "h1": "An ad-free music player for Android",
            "crumb": "Ad-free music player",
            "lead": "No banners over the library, no audio ads between tracks, no sponsored playlists. Soniform is paid for by optional skins, not by your attention.",
            "shots": [
                ("brushed_steel", "Soniform player in Brushed Steel", "The player screen in Brushed Steel: no banner, no ad slot, no upsell."),
                ("brushed_steel-library", "Soniform library in Brushed Steel", "The library shows your own files; the whole screen belongs to your music."),
                ("xerox_punk", "Soniform player in Xerox Punk", "Xerox Punk redraws the player. Every skin stays free of ads."),
                ("brushed_steel-equalizer", "Soniform equalizer in Brushed Steel colours", "The shared equalizer takes its colours from the active skin."),
            ],
            "sections": [
                ("What no ads means in Soniform",
                 "<p>Advertising is not part of the business model, so there is nothing to interrupt playback. The player screen, the library, the equalizer and the lyrics view are free of banners, pop-ups and autoplay video.</p>"
                 "<ul>"
                 "<li>No audio or video ads before, during or between tracks.</li>"
                 "<li>No banners on the player, library, playlists or equalizer.</li>"
                 "<li>No sponsored skins and no “recommended for you” rows.</li>"
                 "<li>No analytics or crash-reporting SDKs bundled with the app.</li>"
                 "<li>No account needed to listen, so there is no profile to advertise against.</li>"
                 "</ul>"),
                ("How the app is paid for",
                 "<p>Soniform is free to listen to. Seven skins ship free, the six original interfaces and the Six Lights group skin. The other 73 skins are paid, either one at a time or through the Soniform Premium subscription, which opens every premium skin while it is active. Those optional purchases are what keep the player free of ads. Google Play handles payment and shows prices in your currency; Soniform never sees your card details.</p>"),
                ("What stays on your phone",
                 "<p>Your music, playlists and favourites stay on the device. Soniform does not upload your library or file paths anywhere. You sign in with Google only when you want to buy a skin or Premium, so purchases survive a new phone. Playback, the library and the free skins work with the account signed out and the phone in airplane mode.</p>"
                 "<p>Most free players choose between charging for the app and showing ads. Soniform takes a third route: the player is free, and the things you can pay for are visual. If you never buy a skin, you still get the full player, the equalizer, radio, lyrics and the widgets with no ad ever shown.</p>"),
            ],
            "faqs": [
                ("Is Soniform really ad-free?",
                 "Yes. Soniform shows no ads: no banners, no audio spots, no video ads and no sponsored playlists. The app is funded by optional skin purchases and the Soniform Premium subscription."),
                ("Does the free version have ads?",
                 "No. The free skins, the player, the library and the equalizer are the same ad-free experience. Buying a skin or Premium never removes ads because there are none to remove."),
                ("Does Soniform track what I listen to?",
                 "No. The app bundles no analytics or crash-reporting SDKs, and your music and playlists stay on your device. Data reaches the Soniform server only when you sign in to buy skins, when a purchase is verified, when you send a feedback report or when you ask for support."),
                ("Do I need an account to listen?",
                 "No. Playback, the library and the free skins need no sign-in. Signing in with Google is only needed to buy a skin or Soniform Premium."),
                ("Which platforms is the ad-free player on?",
                 "Android first, through Google Play. A Windows version is in development and has no public download yet; there is no iOS announcement."),
            ],
        },
        "tr": {
            "title": "Reklamsız müzik çalar | Soniform",
            "description": "Hiçbir ekranında reklam yok: banner yok, sesli reklam yok, sponsorlu liste yok. Soniform çevrimdışı çalar ve dinlemek için hesap istemez.",
            "og_alt": "Soniform reklamsız müzik çalar",
            "h1": "Reklamsız müzik çalar: kesintisiz dinleme",
            "crumb": "Reklamsız müzik çalar",
            "lead": "Kütüphanenin üstünde banner yok, şarkı arasında reklam yok, sponsorlu çalma listesi yok. Soniform'u isteğe bağlı skin satın alımları ayakta tutuyor, dikkatiniz değil.",
            "shots": [
                ("brushed_steel", "Brushed Steel için Soniform çalar ekranı", "Brushed Steel çalar ekranı: banner yok, reklam alanı yok, satış çağrısı yok."),
                ("brushed_steel-library", "Brushed Steel için Soniform kütüphanesi", "Kütüphane kendi dosyalarınızı gösterir; ekranın tamamı müziğinize ait."),
                ("xerox_punk", "Xerox Punk için Soniform çalar ekranı", "Xerox Punk çaları baştan çizer. Bütün skinler reklamsız kalır."),
                ("brushed_steel-equalizer", "Brushed Steel renkleriyle Soniform ekolayzeri", "Ortak ekolayzer renklerini aktif skinden alır."),
            ],
            "sections": [
                ("Soniform'da reklamsızlık ne demek?",
                 "<p>Uygulamanın gelir modelinde reklam yok; dolayısıyla çalmanın akışını kesecek bir şey de yok. Çalar ekranı, kütüphane, ekolayzer ve şarkı sözü görünümünde banner, açılır pencere veya kendiliğinden başlayan video bulunmaz.</p>"
                 "<ul>"
                 "<li>Şarkı öncesinde, arasında veya sonrasında sesli ya da görüntülü reklam yok.</li>"
                 "<li>Çalar, kütüphane, çalma listeleri ve ekolayzerde banner yok.</li>"
                 "<li>Sponsorlu skin ya da “senin için seçtik” satırları yok.</li>"
                 "<li>Uygulamayla birlikte gelen analitik ya da çökme raporlama SDK'sı yok.</li>"
                 "<li>Dinlemek için hesap gerekmediğinden reklam hedefi olacak bir profil de oluşmuyor.</li>"
                 "</ul>"),
                ("Uygulamanın masrafını kim karşılıyor?",
                 "<p>Soniform'da müzik dinlemek ücretsiz. Altı orijinal arayüz ile Six Lights grup skininden oluşan yedi skin ücretsiz gelir. Kalan 73 skin tek tek alınır ya da abonelik sürdükçe bütün premium skinleri açan Soniform Premium ile kullanılır. Reklamsız oynatıcıyı ayakta tutan bu isteğe bağlı satın alımlar. Ödemeyi Google Play alır ve fiyatları kendi para biriminizde gösterir; Soniform kart bilgilerinizi hiçbir zaman görmez.</p>"),
                ("Telefonunuzda kalanlar",
                 "<p>Müzikleriniz, çalma listeleriniz ve favorileriniz cihazınızda kalır. Soniform kütüphanenizi ya da dosya yollarınızı hiçbir yere yüklemez. Google ile giriş yalnızca bir skin veya Premium almak istediğinizde devreye girer, böylece satın aldıklarınız yeni telefonda da sizi izler. Çalma, kütüphane ve ücretsiz skinler hesap kapalıyken de, uçak modunda da çalışır.</p>"
                 "<p>Ücretsiz çalarlar genelde ya uygulama bedelini ister ya da reklam gösterir. Soniform üçüncü bir yol seçiyor: çalar ücretsiz, satın alabileceğiniz şeyler ise görsel. Hiç skin almazsanız bile çaların tamamı, ekolayzer, radyo, şarkı sözleri ve widget'lar reklamsız çalışır.</p>"),
            ],
            "faqs": [
                ("Soniform gerçekten reklamsız mı?",
                 "Evet. Soniform hiçbir ekranda reklam göstermez: banner, sesli reklam, video reklam ve sponsorlu çalma listesi yoktur. Uygulamanın masrafını isteğe bağlı skin satın alımları ve Soniform Premium aboneliği karşılar."),
                ("Ücretsiz sürümde reklam var mı?",
                 "Hayır. Ücretsiz skinler, çalar, kütüphane ve ekolayzer aynı reklamsız deneyimin parçası. Skin veya Premium almak reklam kaldırmaz, çünkü zaten reklam yok."),
                ("Soniform ne dinlediğimi takip ediyor mu?",
                 "Hayır. Uygulamada analitik veya çökme raporlama SDK'sı yoktur; müzikleriniz ve çalma listeleriniz cihazınızda kalır. Sunucuya veri yalnızca skin almak için giriş yaptığınızda, satın alım doğrulandığında, geri bildirim gönderdiğinizde veya destek istediğinizde ulaşır."),
                ("Dinlemek için hesap açmam gerekir mi?",
                 "Hayır. Çalma, kütüphane ve ücretsiz skinler için giriş gerekmez. Google ile giriş yalnızca skin veya Soniform Premium satın alırken istenir."),
                ("Reklamsız çalar hangi platformlarda var?",
                 "Önce Android'de, Google Play üzerinden. Windows sürümü geliştiriliyor ve henüz herkese açık bir indirmesi yok; iOS için bir duyuru bulunmuyor."),
            ],
        },
    },
    "offline": {
        "en": {
            "title": "Offline music player for Android | Soniform",
            "description": "Soniform plays the music stored on your phone with no internet connection: MP3, FLAC, M4A and Ogg files, playlists offline, no account needed.",
            "og_alt": "Soniform offline music player for Android",
            "h1": "An offline music player for your own files",
            "crumb": "Offline music player",
            "lead": "Soniform plays the music already on your phone. Library, playlists, lyrics and the free skins work in airplane mode; nothing is uploaded.",
            "shots": [
                ("brushed_steel-library", "Soniform library in Brushed Steel", "The library is built from the files on the phone."),
                ("cassette_kid-playlists", "Soniform playlists in Cassette Kid", "Playlists and favourites work without a connection."),
                ("neon_grid", "Soniform player in Neon Grid", "Playback runs from the local file, with or without a network."),
                ("match_day-library", "Soniform library in Match Day", "Match Day library: search, sort orders and source filters."),
            ],
            "sections": [
                ("Made for the music on your phone",
                 "<p>Soniform builds a library from the audio files stored on your device and reads their tags and cover art. MP3, FLAC, M4A and Ogg files carry their title, artist, album and embedded artwork into the library, so it looks like your collection, not like a folder tree.</p>"
                 "<ul>"
                 "<li>Search by title, artist and album.</li>"
                 "<li>Four sort orders and source filters to narrow a large library.</li>"
                 "<li>Playlists and favourites for the tracks you come back to.</li>"
                 "<li>Browse grouped by artist, album or parent folder.</li>"
                 "</ul>"),
                ("What works with no connection",
                 "<p>Playback runs from the local file, so the phone can stay offline. The library, playlists, favourites, the sleep timer, playback speed from 0.75x to 2x, lyrics files saved next to a song and the equalizer on Android all work without a network.</p>"
                 "<p>Only two things ask for a connection, and both are optional: internet radio search and streams, and the store or account screens when you sign in to buy or restore skins.</p>"),
                ("Your music is not uploaded",
                 "<p>Soniform does not send your music, library, playlists or file paths to a server. Files are decoded on the device, and there is no analytics SDK counting what you play. Playback continues with the screen off and is controlled from the lock screen and the notification shade.</p>"
                 "<p>Place a <code>.lrc</code> or <code>.txt</code> file with the same name as the song in the same folder and Soniform shows the lyrics from it. Most skins ship two home screen widgets, a strip and a card, drawn in the skin’s own style.</p>"),
            ],
            "faqs": [
                ("Does Soniform work without internet?",
                 "Yes. Playback, the library, playlists, favourites, the free skins, lyrics from local files, the sleep timer and the equalizer on Android all work offline. Only internet radio and buying or restoring skins need a connection."),
                ("Where does Soniform find my music?",
                 "It builds its library from the audio files stored on your device and reads their tags and cover art. You can refresh the library at any time from the library page."),
                ("Is my music uploaded to a server?",
                 "No. Soniform does not send your music, library, playlists or file paths to its servers; files are played from the device."),
                ("Which audio formats does it play?",
                 "Soniform reads tags and cover art from MP3, FLAC, M4A and Ogg files and plays them on Android."),
                ("Can I use it in airplane mode?",
                 "Yes. Turn on airplane mode and the library, playlists and free skins keep working. Radio and the store pages are the only parts that need a connection."),
            ],
        },
        "tr": {
            "title": "Çevrimdışı müzik çalar | Soniform",
            "description": "Soniform telefonunuzdaki müziği internetsiz çalar: MP3, FLAC, M4A ve Ogg dosyaları, çevrimdışı çalma listeleri, hesap gerekmez.",
            "og_alt": "Soniform çevrimdışı müzik çalar",
            "h1": "Çevrimdışı müzik çalar: kendi müziğiniz, internetsiz",
            "crumb": "Çevrimdışı müzik çalar",
            "lead": "Soniform telefonunuzda duran müziği çalar. Kütüphane, çalma listeleri, şarkı sözleri ve ücretsiz skinler uçak modunda da çalışır; hiçbir dosya yüklenmez.",
            "shots": [
                ("brushed_steel-library", "Brushed Steel için Soniform kütüphanesi", "Kütüphane telefondaki dosyalardan kurulur."),
                ("cassette_kid-playlists", "Cassette Kid için Soniform çalma listeleri", "Çalma listeleri ve favoriler bağlantı olmadan çalışır."),
                ("neon_grid", "Neon Grid için Soniform çalar ekranı", "Çalma yerel dosyadan yürür; ağ olsa da olmasa da."),
                ("match_day-library", "Match Day için Soniform kütüphanesi", "Match Day kütüphanesi: arama, sıralama ve kaynak filtreleri."),
            ],
            "sections": [
                ("Telefonunuzdaki müzik için",
                 "<p>Soniform cihazınızdaki ses dosyalarından etiketlerini ve kapak resimlerini okuyarak bir kütüphane kurar. MP3, FLAC, M4A ve Ogg dosyalarındaki şarkı adı, sanatçı, albüm ve gömülü kapak kütüphaneye taşınır; kütüphane klasör yığını gibi değil, sizin koleksiyonunuz gibi görünür.</p>"
                 "<ul>"
                 "<li>Başlık, sanatçı ve albüme göre arama.</li>"
                 "<li>Büyük kütüphanede gezinmek için dört sıralama ve kaynak filtreleri.</li>"
                 "<li>Sık dönüp dinlediğiniz parçalar için çalma listeleri ve favoriler.</li>"
                 "<li>Sanatçı, albüm veya üst klasöre göre gruplayarak göz atma.</li>"
                 "</ul>"),
                ("Bağlantı yokken çalışanlar",
                 "<p>Çalma doğrudan yerel dosyadan yürüdüğü için telefon internetsiz kalabilir. Kütüphane, çalma listeleri, favoriler, uyku zamanlayıcısı, 0,75x ile 2x arası oynatma hızı, şarkının yanına kaydedilmiş şarkı sözü dosyaları ve Android'deki ekolayzer ağ bağlantısı olmadan çalışır.</p>"
                 "<p>Ağ isteyen yalnızca iki şey var, ikisi de isteğe bağlı: internet radyosu araması ve yayınları, bir de skin satın almak veya geri yüklemek için mağaza ve hesap ekranları.</p>"),
                ("Müziğiniz hiçbir yere yüklenmez",
                 "<p>Soniform müziklerinizi, kütüphanenizi, çalma listelerinizi veya dosya yollarınızı sunucuya göndermez. Dosyalar cihazda çözülür; ne dinlediğinizi sayan bir analitik SDK'sı da yoktur. Ekran kapalıyken çalma sürer, kilit ekranından ve bildirim gölgesinden yönetilir.</p>"
                 "<p>Şarkıyla aynı adı taşıyan bir <code>.lrc</code> veya <code>.txt</code> dosyasını aynı klasöre koyduğunuzda Soniform sözleri oradan gösterir. Çoğu skin iki ana ekran widget'ıyla gelir: şerit ve kart; ikisi de skinin kendi çizimiyle çizilir.</p>"),
            ],
            "faqs": [
                ("Soniform internetsiz çalışır mı?",
                 "Evet. Çalma, kütüphane, çalma listeleri, favoriler, ücretsiz skinler, yerel dosyadan şarkı sözleri, uyku zamanlayıcısı ve Android'deki ekolayzer çevrimdışı çalışır. Yalnızca internet radyosu ile skin satın alma veya geri yükleme bağlantı ister."),
                ("Soniform müziğimi nereden bulur?",
                 "Kütüphanesini cihazınızda duran ses dosyalarından kurar, etiketleri ve kapak resimlerini okur. Kütüphaneyi istediğiniz zaman kütüphane sayfasından yenileyebilirsiniz."),
                ("Müziğim sunucuya yükleniyor mu?",
                 "Hayır. Soniform müziklerinizi, kütüphanenizi, çalma listelerinizi veya dosya yollarınızı sunucularına göndermez; dosyalar cihazdan çalınır."),
                ("Hangi ses formatlarını oynatır?",
                 "Soniform MP3, FLAC, M4A ve Ogg dosyalarındaki etiketleri ve kapak resimlerini okur ve bu formatları Android'de oynatır."),
                ("Uçak modunda kullanabilir miyim?",
                 "Evet. Uçak modunu açtığınızda kütüphane, çalma listeleri ve ücretsiz skinler çalışmaya devam eder; bağlantıya ihtiyaç duyan tek bölüm radyo ve mağaza sayfalarıdır."),
            ],
        },
    },
    "equalizer": {
        "en": {
            "title": "Music player with a 5-band equalizer | Soniform",
            "description": "A 5-band equalizer on Android with 17 presets, from Rock and Jazz to Podcast and Late Night, plus your own saved presets in every skin.",
            "og_alt": "Soniform music player with a 5-band equalizer",
            "h1": "A music player with a 5-band equalizer",
            "crumb": "Music player with equalizer",
            "lead": "Shape the sound with five bands and 17 built-in presets, from Rock and Jazz to Podcast and Late Night, then save your own. The equalizer sits under every skin.",
            "shots": [
                ("brushed_steel-equalizer", "Soniform equalizer in Brushed Steel", "Brushed Steel: five bands and the preset picker on one screen."),
                ("neon_grid-equalizer", "Soniform equalizer in Neon Grid", "The same controls in Neon Grid colours."),
                ("xerox_punk-equalizer", "Soniform equalizer in Xerox Punk", "Xerox Punk keeps the equalizer legible on a dark panel."),
                ("cassette_kid-equalizer", "Soniform equalizer in Cassette Kid", "Cassette Kid: one shared screen, redrawn with the skin’s palette."),
            ],
            "sections": [
                ("Five bands, seventeen presets",
                 "<p>The equalizer works on the sound Android sends to your headphones or speaker. It uses the system audio effects, so it shapes whatever the player is playing, and it remembers your settings between sessions.</p>"
                 "<p>The built-in presets fall into four groups: neutral, music, voice and mood. There are 17 in all: Flat, Bass, Vocal, Bright, Rock, Pop, Jazz, Classical, Electronic, Hip-Hop, Acoustic, Podcast, Call, Late Night, Loudness, Lo-Fi and Vinyl. Pick the one that fits the track or the room.</p>"),
                ("Save your own curve",
                 "<p>Tap a band to raise or lower it, or shape the curve directly. When a preset is close but not quite right, save the result under your own name: your presets sit next to the built-in ones and stay on the device.</p>"
                 "<p>The equalizer is part of the free player, not a paid add-on. It needs no account and no connection.</p>"),
                ("One equalizer, every skin",
                 "<p>Skins change the player, the library and the playlists, but the equalizer is one shared screen that reads the colours and fonts of whichever skin you wear. It looks at home in all 80 interfaces, and the controls stay the same when you switch skins.</p>"
                 "<p>At launch the equalizer is available in the Android app, where it uses Android’s system equalizer effect. The Windows version in development has no system equalizer.</p>"),
            ],
            "faqs": [
                ("Does Soniform have an equalizer?",
                 "Yes, on Android. It is a 5-band equalizer with 17 built-in presets and saved presets of your own. It is part of the free player."),
                ("How many equalizer presets are there?",
                 "There are 17 built-in presets: Flat, Bass, Vocal, Bright, Rock, Pop, Jazz, Classical, Electronic, Hip-Hop, Acoustic, Podcast, Call, Late Night, Loudness, Lo-Fi and Vinyl. You can also save your own."),
                ("Can I save my own equalizer settings?",
                 "Yes. A curve you adjust yourself can be saved on the device under your own name and picked again later, next to the built-in presets."),
                ("Does the equalizer work on every skin?",
                 "Yes. The equalizer is one shared screen that takes its colours and fonts from the active skin, so it is the same control in all 80 skins."),
                ("Is the equalizer available on Windows?",
                 "Not in the version in development. The equalizer uses Android’s system audio effects and is available in the Android app."),
            ],
        },
        "tr": {
            "title": "Ekolayzerli müzik çalar: 5 bant | Soniform",
            "description": "Android'de 5 bantlı ekolayzer: Rock, Jazz, Podcast ve Late Night dahil 17 hazır ayar, kaydedebileceğiniz kendi eğrileriniz ve her skinde aynı ekolayzer.",
            "og_alt": "5 bantlı ekolayzerli Soniform müzik çalar",
            "h1": "Ekolayzerli müzik çalar: 5 bant, 17 hazır ayar",
            "crumb": "Ekolayzerli müzik çalar",
            "lead": "Sesi beş bantla şekillendirin, Rock ve Jazz'dan Podcast ve Late Night'a 17 hazır ayardan birini seçin ya da kendi eğrinizi kaydedin. Ekolayzer bütün skinlerin altında aynı ekrandır.",
            "shots": [
                ("brushed_steel-equalizer", "Brushed Steel için Soniform ekolayzeri", "Brushed Steel: beş bant ve hazır ayar seçici tek ekranda."),
                ("neon_grid-equalizer", "Neon Grid için Soniform ekolayzeri", "Aynı kontroller Neon Grid renkleriyle."),
                ("xerox_punk-equalizer", "Xerox Punk için Soniform ekolayzeri", "Xerox Punk ekolayzeri koyu bir panelde okunaklı tutar."),
                ("cassette_kid-equalizer", "Cassette Kid için Soniform ekolayzeri", "Cassette Kid: ortak ekran, skinin paletiyle yeniden çizilmiş."),
            ],
            "sections": [
                ("Beş bant, on yedi hazır ayar",
                 "<p>Ekolayzer, Android'in kulaklığa veya hoparlöre gönderdiği ses üzerinde çalışır. Sistemin ses efektlerini kullandığı için çaların çaldığı her sesi şekillendirir ve ayarlarınızı oturumlar arasında hatırlar.</p>"
                 "<p>Hazır ayarlar dört grupta toplanır: nötr, müzik, ses ve ruh hali. Toplam 17 ayar var: Flat, Bass, Vocal, Bright, Rock, Pop, Jazz, Classical, Electronic, Hip-Hop, Acoustic, Podcast, Call, Late Night, Loudness, Lo-Fi ve Vinyl. Parçaya ya da ortama uyanı seçin.</p>"),
                ("Kendi eğrinizi kaydedin",
                 "<p>Bir bandı yükseltmek veya alçaltmak için dokunun ya da eğriyi doğrudan şekillendirin. Hazır bir ayar yakın ama tam istediğiniz gibi değilse sonucu kendi adınızla kaydedin: kendi ayarlarınız hazır ayarların yanında durur ve cihazda kalır.</p>"
                 "<p>Ekolayzer ücretli bir eklenti değil, ücretsiz çaların parçasıdır. Hesap da bağlantı da istemez.</p>"),
                ("Tek ekolayzer, bütün skinler",
                 "<p>Skinler çaları, kütüphaneyi ve çalma listelerini değiştirir; ekolayzer ise aktif skinin renklerini ve yazı tiplerini okuyan ortak bir ekrandır. 80 arayüzün hepsinde yerli yerinde durur, skin değiştirdiğinizde kontroller aynı kalır.</p>"
                 "<p>Ekolayzer ilk sürümde Android uygulamasında bulunur ve Android'in sistem ekolayzer efektini kullanır. Geliştirilen Windows sürümünde sistem ekolayzeri yoktur.</p>"),
            ],
            "faqs": [
                ("Soniform'da ekolayzer var mı?",
                 "Evet, Android'de. 17 hazır ayarı ve kaydedilebilen kendi ayarları olan 5 bantlı bir ekolayzer var. Ücretsiz çaların parçasıdır."),
                ("Kaç ekolayzer ayarı var?",
                 "Flat, Bass, Vocal, Bright, Rock, Pop, Jazz, Classical, Electronic, Hip-Hop, Acoustic, Podcast, Call, Late Night, Loudness, Lo-Fi ve Vinyl olmak üzere 17 hazır ayar vardır. Kendi ayarlarınızı da kaydedebilirsiniz."),
                ("Kendi ekolayzer ayarımı kaydedebilir miyim?",
                 "Evet. Kendiniz ayarladığınız bir eğriyi cihazda kendi adınızla kaydedip hazır ayarların yanından daha sonra tekrar seçebilirsiniz."),
                ("Ekolayzer her skinde çalışır mı?",
                 "Evet. Ekolayzer, renklerini ve yazı tiplerini aktif skinden alan ortak bir ekrandır; 80 skinin hepsinde aynı kontroldür."),
                ("Windows'ta ekolayzer var mı?",
                 "Geliştirilen sürümde yok. Ekolayzer Android'in sistem ses efektlerini kullandığı için Android uygulamasında bulunur."),
            ],
        },
    },
}


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def faq_extractor(page: str, lang: str) -> list[tuple[str, str]]:
    """Read the landing FAQ (summary + paragraph) from index.html for one language."""
    items: list[list[str]] = []

    class Parser(HTMLParser):
        def __init__(self) -> None:
            super().__init__(convert_charrefs=True)
            self.stack: list[tuple[str, dict]] = []
            self.in_details = 0
            self.capture: str | None = None
            self.buf: list[str] = []

        def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
            attr = {k: (v or "") for k, v in attrs}
            self.stack.append((tag, attr))
            if tag == "details":
                self.in_details += 1
                items.append(["", ""])
            elif self.in_details == 1 and tag == "summary":
                self.capture, self.buf = "q", []
            elif self.in_details == 1 and tag == "p" and items:
                self.capture, self.buf = "a", []

        def handle_data(self, data: str) -> None:
            if not self.capture or not self.stack:
                return
            attr = self.stack[-1][1]
            self.buf.append(attr["data-tr"] if lang == "tr" and "data-tr" in attr else data)

        def handle_endtag(self, tag: str) -> None:
            if self.capture and ((tag == "summary" and self.capture == "q") or (tag == "p" and self.capture == "a")):
                items[-1][0 if self.capture == "q" else 1] = " ".join("".join(self.buf).split())
                self.capture = None
            if tag == "details":
                self.in_details -= 1
            for index in range(len(self.stack) - 1, -1, -1):
                if self.stack[index][0] == tag:
                    del self.stack[index:]
                    break

    Parser().feed(page)
    pairs = [(q, a) for q, a in items if q and a]
    if len(pairs) < 5:
        sys.exit(f"index.html FAQ: found {len(pairs)} question/answer pairs, expected at least 5")
    return pairs


def tag_attr(tag: str, name: str) -> str | None:
    match = re.search(r"\s" + re.escape(name) + r'="([^"]*)"', tag)
    return html.unescape(match.group(1)) if match else None


def read_home_meta(page: str, lang: str) -> dict[str, str]:
    def one(pattern: str) -> str:
        match = re.search(pattern, page, re.S)
        if not match:
            sys.exit(f"index.html: missing {pattern}")
        return match.group(0)

    title_tag = one(r"<title[^>]*>[^<]*</title>")
    desc_tag = one(r'<meta name="description"[^>]*>')
    alt_tag = one(r'<meta property="og:image:alt"[^>]*>')
    title = title_tag.split(">", 1)[1].rsplit("<", 1)[0]
    if lang == "tr":
        result = {
            "title": tag_attr(title_tag.rsplit("<", 1)[0], "data-tr"),
            "description": tag_attr(desc_tag, "data-tr-content"),
            "og_alt": tag_attr(alt_tag, "data-tr-content"),
        }
    else:
        result = {
            "title": html.unescape(title),
            "description": tag_attr(desc_tag, "content"),
            "og_alt": tag_attr(alt_tag, "content"),
        }
    if None in result.values() or not all(result.values()):
        sys.exit(f"index.html: missing head copy for {lang}: {result}")
    return {key: html.unescape(value) for key, value in result.items()}


def strip_schema(page: str) -> str:
    if len(SCHEMA_BLOCK.findall(page)) != 1:
        sys.exit("expected exactly one seo:schema block")
    return SCHEMA_BLOCK.sub(lambda _m: SCHEMA_START + "\n" + SCHEMA_END, page)


def set_schema(page: str, block: str) -> str:
    if len(SCHEMA_BLOCK.findall(page)) != 1:
        sys.exit("expected exactly one seo:schema block")
    return SCHEMA_BLOCK.sub(lambda _m: block, page)


# ---------------------------------------------------------------- JSON-LD

def org_node() -> dict:
    return {
        "@type": "Organization", "@id": SITE + "/#organization", "name": "Ercan Labs",
        "url": SITE + "/", "logo": {"@type": "ImageObject", "url": SITE + "/assets/img/icon-512.png", "width": 512, "height": 512},
        "email": CONTACT,
        "contactPoint": [{"@type": "ContactPoint", "contactType": "customer support", "email": CONTACT, "availableLanguage": ["en", "tr"]}],
        "sameAs": ["https://github.com/bahattinercan"],
        "founder": {"@type": "Person", "@id": SITE + "/#founder", "name": "Bahattin Ercan",
                    "url": "https://github.com/bahattinercan", "sameAs": ["https://github.com/bahattinercan"]},
    }


def website_node() -> dict:
    return {
        "@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "Soniform",
        "inLanguage": ["en", "tr"], "publisher": {"@id": SITE + "/#organization"},
    }


def app_node(catalogue: list[dict]) -> dict:
    skins = [skin for band in catalogue for skin in band["skins"]]
    return {
        "@type": "MobileApplication", "@id": SITE + "/#app", "name": "Soniform", "url": SITE + "/",
        "description": f"An ad-free offline music player with {len(skins)} hand-built skins in {len(catalogue)} collections, a 5-band equalizer on Android, radio, lyrics and home screen widgets.",
        "applicationCategory": "MultimediaApplication", "operatingSystem": "Android",
        "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "inLanguage": ["en", "tr"],
        "featureList": [
            f"{len(skins)} hand-built skins in {len(catalogue)} collections, each redrawing the whole interface",
            "Ad-free and offline playback with no account needed",
            "5-band equalizer on Android with 17 built-in presets and saved presets",
            "Internet radio search and favourite stations",
            "Lyrics from .lrc and .txt files saved next to the song",
            "Sleep timer and playback speed from 0.75x to 2x",
            "Strip and card home screen widgets for most skins",
            "Nine languages, including English and Turkish",
            "No analytics or crash-reporting SDKs",
        ],
        "screenshot": [SITE + "/assets/img/screens/" + name for name in
                       ("brushed_steel.webp", "xerox_punk.webp", "neon_grid.webp", "match_day.webp")],
        "publisher": {"@id": SITE + "/#organization"},
    }


def webpage_node(path: str, lang: str, title: str, description: str, page_type: str = "WebPage", extra: dict | None = None) -> dict:
    node = {
        "@type": page_type, "@id": SITE + path + "#webpage", "url": SITE + path, "name": title,
        "description": description, "inLanguage": lang, "isPartOf": {"@id": SITE + "/#website"},
        "about": {"@id": SITE + "/#app"}, "dateModified": LAST_UPDATED,
        "primaryImageOfPage": {"@type": "ImageObject", "url": OG_IMAGE},
        "publisher": {"@id": SITE + "/#organization"}, "author": {"@id": SITE + "/#organization"},
    }
    if extra:
        node.update(extra)
    return node


def breadcrumb_node(path: str, items: list[tuple[str, str]]) -> dict:
    return {
        "@type": "BreadcrumbList", "@id": SITE + path + "#breadcrumb",
        "itemListElement": [{"@type": "ListItem", "position": i, "name": name, "item": SITE + item}
                            for i, (name, item) in enumerate(items, 1)],
    }


def faq_node(path: str, lang: str, pairs: list[tuple[str, str]]) -> dict:
    return {
        "@type": "FAQPage", "@id": SITE + path + "#faq", "inLanguage": lang,
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs],
    }


def schema_block(nodes: list[dict]) -> str:
    graph = {"@context": "https://schema.org", "@graph": nodes}
    text = json.dumps(graph, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return SCHEMA_START + '\n<script type="application/ld+json">' + text + "</script>\n" + SCHEMA_END


# ---------------------------------------------------------------- TR landing

ATTR_SWAPS = (("data-tr-href", "href"), ("data-tr-alt", "alt"), ("data-tr-label", "aria-label"), ("data-tr-content", "content"))
TR_TEXT = re.compile(r'<([a-zA-Z][a-zA-Z0-9]*)((?:\s[^<>]*?)?\sdata-tr="([^"]*)"(?:\s[^<>]*?)?)>([^<]*)</\1>')
START_TAG = re.compile(r"<[a-zA-Z][a-zA-Z0-9]*(?:\s[^<>]*?)?>")


def translate_home(page: str) -> str:
    """Turn the English landing into the static Turkish /tr/ landing."""
    page = strip_schema(page)

    def swap_text(match: re.Match) -> str:
        tag, attrs, value = match.group(1), match.group(2), match.group(3)
        attrs = re.sub(r'\sdata-tr="[^"]*"', "", attrs, count=1)
        return f"<{tag}{attrs}>{value}</{tag}>"

    page = TR_TEXT.sub(swap_text, page)

    def swap_attrs(match: re.Match) -> str:
        tag = match.group(0)
        for source, target in ATTR_SWAPS:
            hit = re.search(r"\s" + source + r'="([^"]*)"', tag)
            if not hit:
                continue
            tag = tag[:hit.start()] + tag[hit.end():]
            pattern = re.compile(r"(\s" + target + r'=")[^"]*(")')
            if pattern.search(tag):
                tag = pattern.sub(lambda m: m.group(1) + hit.group(1) + m.group(2), tag, count=1)
            else:
                tag = tag[:-1] + f' {target}="{hit.group(1)}">'
        return tag

    page = START_TAG.sub(swap_attrs, page)
    page = page.replace('<html lang="en"', '<html lang="tr"', 1)
    # Language switch: the TR link becomes the current one.
    page = page.replace('data-lang="en" lang="en" aria-current="true"', 'data-lang="en" lang="en"')
    page = page.replace('data-lang="tr" lang="tr"', 'data-lang="tr" lang="tr" aria-current="true"')
    # URLs that differ per language.
    page = re.sub(r'(<link rel="canonical" href=")[^"]*(")', r"\g<1>" + SITE + "/tr/" + r"\g<2>", page, count=1)
    page = re.sub(r'(<meta property="og:url" content=")[^"]*(")', r"\g<1>" + SITE + "/tr/" + r"\g<2>", page, count=1)
    page = page.replace('<meta property="og:locale" content="en_US">', '<meta property="og:locale" content="tr_TR">', 1)
    page = page.replace('<meta property="og:locale:alternate" content="tr_TR">', '<meta property="og:locale:alternate" content="en_US">', 1)
    if "data-tr" in page:
        leftover = re.findall(r"data-tr[\w-]*", page)[:5]
        sys.exit(f"untranslated attributes left on the Turkish landing: {leftover}")
    return page


# ---------------------------------------------------------------- page shells

def meta_lines(lang: str, path: str, title: str, description: str, og_alt: str, pair: dict | None) -> list[str]:
    lines = [
        "<title>" + html.escape(title, quote=False) + "</title>",
        '<meta name="description" content="' + esc(description) + '">',
        '<link rel="canonical" href="' + SITE + path + '">',
    ]
    if pair:
        lines += [
            '<link rel="alternate" hreflang="en" href="' + SITE + pair["en"] + '">',
            '<link rel="alternate" hreflang="tr" href="' + SITE + pair["tr"] + '">',
            '<link rel="alternate" hreflang="x-default" href="' + SITE + pair["en"] + '">',
        ]
    lines += [
        '<meta property="og:title" content="' + esc(title) + '">',
        '<meta property="og:description" content="' + esc(description) + '">',
        '<meta property="og:type" content="website">',
        '<meta property="og:url" content="' + SITE + path + '">',
        '<meta property="og:site_name" content="Soniform">',
        '<meta property="og:locale" content="' + OG_LOCALE[lang] + '">',
        '<meta property="og:locale:alternate" content="' + OG_LOCALE_ALT[lang] + '">',
        '<meta property="og:image" content="' + OG_IMAGE + '">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta property="og:image:alt" content="' + esc(og_alt) + '">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="twitter:title" content="' + esc(title) + '">',
        '<meta name="twitter:description" content="' + esc(description) + '">',
        '<meta name="twitter:image" content="' + OG_IMAGE + '">',
        '<meta name="twitter:image:alt" content="' + esc(og_alt) + '">',
    ]
    return lines


def header_html(key: str, lang: str) -> str:
    ui = UI[lang]
    home = PATHS["home"][lang]
    links = [
        (PATHS["skins"][lang], ui["nav"]["skins"]),
        (PATHS["hub"][lang], ui["nav"]["features"]),
        (home + "#desktop", ui["nav"]["desktop"]),
        (home + "#faq", ui["nav"]["faq"]),
    ]
    nav = "".join(f'<li><a href="{href}">{label}</a></li>' for href, label in links)
    current = ' aria-current="true"'
    return (
        '<header class="site-header">\n  <div class="wrap bar">\n'
        f'    <a class="brand" href="{home}"><img src="/assets/img/logo.svg" alt="" width="36" height="36">Soniform</a>\n'
        f'    <nav class="site-nav" aria-label="{ui["nav_label"]}">\n      <ul>{nav}</ul>\n    </nav>\n'
        f'    <div class="lang" role="group" aria-label="{ui["lang_label"]}">\n'
        f'      <a href="{PATHS[key]["en"]}" data-lang="en" lang="en"{current if lang == "en" else ""}>EN</a>\n'
        f'      <a href="{PATHS[key]["tr"]}" data-lang="tr" lang="tr"{current if lang == "tr" else ""}>TR</a>\n'
        '    </div>\n  </div>\n</header>'
    )


def footer_html(lang: str) -> str:
    ui = UI[lang]
    foot = ui["foot"]
    primary = "".join(
        f'<li><a href="{PATHS[k][lang]}">{foot[k]}</a></li>'
        for k in ("home", "skins", "hub", "about", "adfree", "offline", "equalizer")
    )
    suffix = "?lang=tr" if lang == "tr" else ""
    legal_links = [
        (f'/privacy/{suffix}', foot["privacy"]),
        (f'/account-deletion/{suffix}', foot["account"]),
        (f"mailto:{CONTACT}", foot["contact"]),
    ]
    legal_html = "".join(
        f'<li><a data-contact href="{href}">{label}</a></li>' if href.startswith("mailto:") else f'<li><a href="{href}">{label}</a></li>'
        for href, label in legal_links
    )
    return (
        '<footer class="site-footer">\n  <div class="wrap">\n    <div>\n'
        f'      <p><strong>Soniform</strong> · {ui["status"]}</p>\n'
        f'      <p class="updated">© 2026 Ercan Labs · {ui["updated"]}</p>\n    </div>\n'
        f'    <nav class="foot-nav" aria-label="{ui["footer_nav_label"]}">\n'
        f'      <ul>{primary}</ul>\n      <ul>{legal_html}</ul>\n    </nav>\n  </div>\n</footer>'
    )


def byline_html(lang: str) -> str:
    ui = UI[lang]
    return (
        f'<p class="byline">{ui["by"]}: <a href="{PATHS["about"][lang]}">Ercan Labs</a>'
        f' · {ui["updated_label"]}: <time datetime="{LAST_UPDATED}">{UPDATED_LONG[lang]}</time></p>'
    )


def crumbs_html(lang: str, trail: list[tuple[str, str]]) -> str:
    items = "".join(
        f'<li><a href="{href}">{label}</a></li>' if href else f'<li><span aria-current="page">{label}</span></li>'
        for label, href in trail
    )
    return f'<nav class="crumbs" aria-label="{UI[lang]["crumbs_label"]}"><ol>{items}</ol></nav>'


def related_html(key: str, lang: str) -> str:
    cards = []
    for other in RELATED[key]:
        title, blurb = TEASERS[other][lang]
        cards.append(f'<li><a href="{PATHS[other][lang]}"><strong>{html.escape(title)}</strong><span>{html.escape(blurb)}</span></a></li>')
    return (
        f'<section class="page-section" aria-labelledby="related-title">\n  <div class="wrap">\n'
        f'    <div class="section-head"><h2 id="related-title">{UI[lang]["related_title"]}</h2></div>\n'
        f'    <ul class="related">{"".join(cards)}</ul>\n  </div>\n</section>'
    )


def page_shell(lang: str, key: str, meta: list[str], schema: str, body: str) -> str:
    return "\n".join([
        "<!DOCTYPE html>",
        f'<html lang="{LANG_ATTR[lang]}" data-skin="brushed_steel">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        *meta,
        '<meta name="theme-color" content="#f2ead8">',
        '<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">',
        '<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">',
        '<link rel="manifest" href="/site.webmanifest">',
        '<link rel="preload" href="/assets/fonts/syne.woff2" as="font" type="font/woff2" crossorigin>',
        '<link rel="preload" href="/assets/fonts/rajdhani-400.woff2" as="font" type="font/woff2" crossorigin>',
        '<script src="/assets/js/head.js"></script>',
        '<link rel="stylesheet" href="/assets/css/site.css">',
        '<link rel="stylesheet" href="/assets/css/skins.css">',
        '<script src="/assets/js/site.js" defer></script>',
        schema,
        "</head>",
        "<body>",
        f'<a class="skip" href="#main">{UI[lang]["skip"]}</a>',
        header_html(key, lang),
        body,
        footer_html(lang),
        "</body>",
        "</html>",
        "",
    ])


# ---------------------------------------------------------------- pages

def catalog_page(catalogue: list[dict], lang: str) -> tuple[str, list[dict]]:
    data = CATALOGUE[lang]
    ui = UI[lang]
    home = PATHS["home"][lang]
    items: list[dict] = []
    bands_html: list[str] = []
    for band in catalogue:
        slug, title_en, intro_en, title_tr, intro_tr = BANDS[band["title"]]
        title = title_tr if lang == "tr" else title_en
        intro = intro_tr if lang == "tr" else intro_en
        cards = []
        for skin in band["skins"]:
            access = "free" if skin["free"] else "premium"
            label = html.escape(skin["label"])
            tagline = html.escape(skin["tagline"], quote=False)
            alt = f"{label} {'çalar ekranı' if lang == 'tr' else 'player screen'}"
            badge = data["free"] if skin["free"] else data["premium"]
            link = ""
            if skin["id"] in SITE_SKINS:
                link = f'<a class="skin-ref" href="{home}?skin={skin["id"]}#skins">{data["try_label"]}</a>'
            cards.append(
                f'      <li class="card" data-access="{access}" id="skin-{skin["id"]}">'
                f'<img src="/assets/img/screens/{skin["id"]}.webp" alt="{esc(alt)}" width="390" height="844" loading="lazy" decoding="async">'
                f'<h3 lang="en">{label}</h3><p class="tagline" lang="en">{tagline}</p>'
                f'<p class="access">{badge}</p>{link}</li>'
            )
            items.append({"@type": "ListItem", "position": len(items) + 1, "name": skin["label"],
                          "url": SITE + PATHS["skins"][lang] + "#skin-" + skin["id"]})
        bands_html += [
            f'      <section class="band" data-band="{slug}" aria-labelledby="band-{slug}">',
            f'        <div class="band-head"><h2 id="band-{slug}">{html.escape(title)}</h2><p>{html.escape(intro)}</p>'
            f'<span class="band-count">{data["band_count"].format(n=len(band["skins"]))}</span></div>',
            '        <ul class="cards">',
            *cards,
            "        </ul>",
            "      </section>",
        ]
    after = "\n".join("        " + paragraph for paragraph in data["after"])
    body = "\n".join([
        '<main id="main">',
        '  <header class="page-head">',
        '    <div class="wrap">',
        "      " + crumbs_html(lang, [(ui["home"], home), (data["crumb"], "")]),
        f'      <h1>{html.escape(data["h1"])}</h1>',
        f'      <p class="lead">{html.escape(data["lead"])}</p>',
        "      " + byline_html(lang),
        "    </div>",
        "  </header>",
        f'  <section class="page-section" aria-label="{esc(data["crumb"])}">',
        '    <div class="wrap">',
        *bands_html,
        "    </div>",
        "  </section>",
        '  <section class="page-section">',
        '    <div class="wrap prose">',
        f'      <h2>{html.escape(data["after_title"])}</h2>',
        after,
        "    </div>",
        "  </section>",
        related_html("skins", lang),
        "</main>",
    ])
    return body, items


def feature_body(key: str, lang: str) -> tuple[str, list[tuple[str, str]]]:
    data = FEATURES[key][lang]
    ui = UI[lang]
    home = PATHS["home"][lang]
    trail = [(ui["home"], home), (ui["nav"]["features"], PATHS["hub"][lang]), (data["crumb"], "")]
    shots = []
    for stem, alt, caption in data["shots"]:
        shots.append(
            f'<li><figure><img src="/assets/img/screens/{stem}.webp" alt="{esc(alt)}" width="390" height="844" loading="lazy" decoding="async">'
            f'<figcaption>{html.escape(caption)}</figcaption></figure></li>'
        )
    sections = []
    for heading, html_body in data["sections"]:
        sections.append(f"        <h2>{html.escape(heading)}</h2>\n        {html_body}")
    faqs = "".join(
        f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in data["faqs"]
    )
    body = "\n".join([
        '<main id="main">',
        '  <article>',
        '    <header class="page-head">',
        '      <div class="wrap">',
        "        " + crumbs_html(lang, trail),
        f'        <h1>{html.escape(data["h1"])}</h1>',
        f'        <p class="lead">{html.escape(data["lead"])}</p>',
        "        " + byline_html(lang),
        '        <div class="cta"><a class="btn" href="' + PATHS["skins"][lang] + '">' + ui["cta_skins"] + '</a>'
        f'<p class="status">{ui["status"]}</p></div>',
        "      </div>",
        "    </header>",
        f'    <section class="page-section" aria-label="{ui["shots_label"]}">',
        '      <div class="wrap"><ul class="screens">',
        *("        " + shot for shot in shots),
        "      </ul></div>",
        "    </section>",
        '    <section class="page-section">',
        '      <div class="wrap prose">',
        "\n".join(sections),
        "      </div>",
        "    </section>",
        '    <section class="page-section" aria-labelledby="faq-title">',
        '      <div class="wrap prose">',
        f'        <h2 id="faq-title">{ui["faq_title"]}</h2>',
        f'        <div class="faq">{faqs}</div>',
        "      </div>",
        "    </section>",
        "  </article>",
        related_html(key, lang),
        "</main>",
    ])
    return body, data["faqs"]


def hub_body(lang: str) -> str:
    data = HUB[lang]
    ui = UI[lang]
    home = PATHS["home"][lang]
    cards = "\n".join(
        f'<li><a href="{PATHS[other][lang]}"><strong>{html.escape(TEASERS[other][lang][0])}</strong>'
        f'<span>{html.escape(TEASERS[other][lang][1])}</span></a></li>'
        for other in ("adfree", "offline", "equalizer")
    )
    sections = "\n".join(f"        <h2>{html.escape(heading)}</h2>\n        {html_body}" for heading, html_body in data["sections"])
    return "\n".join([
        '<main id="main">',
        '  <header class="page-head">',
        '    <div class="wrap">',
        "      " + crumbs_html(lang, [(ui["home"], home), (data["crumb"], "")]),
        f'      <h1>{html.escape(data["h1"])}</h1>',
        f'      <p class="lead">{html.escape(data["lead"])}</p>',
        "      " + byline_html(lang),
        "    </div>",
        "  </header>",
        '  <section class="page-section">',
        '    <div class="wrap">',
        f'      <ul class="related">{cards}</ul>',
        "    </div>",
        "  </section>",
        '  <section class="page-section">',
        '    <div class="wrap prose">',
        sections,
        "    </div>",
        "  </section>",
        related_html("hub", lang),
        "</main>",
    ])


def about_body(lang: str) -> str:
    data = ABOUT[lang]
    ui = UI[lang]
    home = PATHS["home"][lang]
    sections = "\n".join(f"        <h2>{html.escape(heading)}</h2>\n        {html_body}" for heading, html_body in data["sections"])
    return "\n".join([
        '<main id="main">',
        '  <header class="page-head">',
        '    <div class="wrap">',
        "      " + crumbs_html(lang, [(ui["home"], home), (data["crumb"], "")]),
        f'      <h1>{html.escape(data["h1"])}</h1>',
        f'      <p class="lead">{html.escape(data["lead"])}</p>',
        "      " + byline_html(lang),
        "    </div>",
        "  </header>",
        '  <section class="page-section">',
        '    <div class="wrap prose">',
        sections,
        "    </div>",
        "  </section>",
        related_html("about", lang),
        "</main>",
    ])


def not_found_page() -> str:
    content = """<main id="main" class="wrap legal">
<div lang="en">
<h1>Page not found</h1>
<p class="meta">Soniform by Ercan Labs. The page you asked for does not exist or has moved.</p>
<p>Try one of these instead:</p>
<ul>
<li><a href="/">Home</a></li>
<li><a href="/skins/">All 80 skins</a></li>
<li><a href="/features/">Features</a></li>
<li><a href="/#faq">Questions and answers</a></li>
</ul>
</div>
<div lang="tr">
<h1>Sayfa bulunamadı</h1>
<p class="meta">Ercan Labs'in Soniform uygulaması. İstediğiniz sayfa yok ya da taşınmış.</p>
<p>Bunlardan birini deneyebilirsiniz:</p>
<ul>
<li><a href="/tr/">Ana sayfa</a></li>
<li><a href="/tr/skinler/">Bütün skinler</a></li>
<li><a href="/tr/ozellikler/">Özellikler</a></li>
<li><a href="/tr/#faq">Sık sorulan sorular</a></li>
</ul>
</div>
</main>"""
    footer = """<footer class="site-footer">
  <div class="wrap">
    <p><strong>Soniform</strong> · <span data-tr="Yakında Google Play'de">Coming soon to Google Play</span></p>
    <ul>
      <li><a href="/privacy/" data-tr="Gizlilik politikası">Privacy policy</a></li>
      <li><a href="/account-deletion/" data-tr="Hesap ve veri silme">Account and data deletion</a></li>
    </ul>
    <p>© 2026 Ercan Labs</p>
  </div>
</footer>"""
    return "\n".join([
        "<!DOCTYPE html>",
        '<html lang="en" data-skin="brushed_steel">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>Page not found | Soniform</title>",
        '<meta name="robots" content="noindex">',
        '<meta name="theme-color" content="#f2ead8">',
        '<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">',
        '<link rel="preload" href="/assets/fonts/rajdhani-400.woff2" as="font" type="font/woff2" crossorigin>',
        '<link rel="stylesheet" href="/assets/css/site.css">',
        '<link rel="stylesheet" href="/assets/css/skins.css">',
        '<script src="/assets/js/site.js" defer blocking="render"></script>',
        "</head>",
        "<body>",
        '<a class="skip" href="#main" data-tr="İçeriğe geç">Skip to content</a>',
        '<header class="site-header">\n  <div class="wrap bar">\n    <a class="brand" href="/"><img src="/assets/img/logo.svg" alt="" width="36" height="36">Soniform</a>\n'
        '    <div class="lang" role="group" aria-label="Language" data-tr-label="Dil">\n      <button type="button" data-lang="en" aria-pressed="true" lang="en">EN</button>\n      <button type="button" data-lang="tr" aria-pressed="false" lang="tr">TR</button>\n    </div>\n  </div>\n</header>',
        content,
        footer,
        "</body>",
        "</html>",
        "",
    ])


# ---------------------------------------------------------------- sitemap, llms

def sitemap_xml() -> str:
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for key in PATHS:
        pair = PATHS[key]
        for lang in ("en", "tr"):
            out += ["  <url>", f"    <loc>{SITE}{pair[lang]}</loc>", f"    <lastmod>{LAST_UPDATED}</lastmod>"]
            for alt in ("en", "tr"):
                out.append(f'    <xhtml:link rel="alternate" hreflang="{alt}" href="{SITE}{pair[alt]}"/>')
            out.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{pair["en"]}"/>')
            out.append("  </url>")
    for legal in LEGAL.values():
        out += ["  <url>", f"    <loc>{SITE}{legal['path']}</loc>", f"    <lastmod>{LAST_UPDATED}</lastmod>", "  </url>"]
    out.append("</urlset>")
    return "\n".join(out) + "\n"


def llms_files(catalogue: list[dict], faqs: dict[str, list[tuple[str, str]]]) -> tuple[str, str]:
    skins = [skin for band in catalogue for skin in band["skins"]]
    free = sum(skin["free"] for skin in skins)
    premium = len(skins) - free
    counts = f"{len(skins)} hand-built skins in {len(catalogue)} collections"

    lines = [
        "# Soniform", "",
        f"> Soniform is an ad-free, offline Android music player with {counts}. Each skin replaces the whole interface "
        "(player, library, playlists and mini player). Playing music is free and needs no account; the app has no ads "
        "and no analytics or crash-reporting SDKs.", "",
        "## Key facts", "",
        "- What it is: a music player for Android (Google Play release coming soon) that plays the audio files already on the "
        f"phone. A Windows version is in development with no public download yet; there is no iOS announcement.",
        f"- Price: free to play. {free} skins are free (the six originals and the Six Lights group skin); {premium} premium skins "
        "are bought one at a time or through the Soniform Premium subscription. Google Play handles payment and prices.",
        "- Account: optional. Google sign-in is needed only to buy skins or Premium; playback, the library and the free "
        "skins work offline without an account.",
        "- Features: library search by title, artist and album; playlists, favourites and smart lists; a 5-band equalizer on "
        "Android with 17 presets and saved presets; internet radio search and favourite stations (HTTPS streams); lyrics from a "
        ".lrc or .txt file saved next to the song; sleep timer; playback speed from 0.75x to 2x; strip and card home screen "
        "widgets for most skins; nine languages including English and Turkish.",
        "- Privacy: music, playlists, favourites and settings stay on the device. Soniform does not upload music, library or file "
        "paths, shows no ads and bundles no analytics SDKs.",
        f"- Maker: Ercan Labs, the software studio of Bahattin Ercan (https://github.com/bahattinercan). Contact: {CONTACT}.", "",
        "## Pages", "",
        f"- [Home (English)]({SITE}/): overview, the 80-skin preview and questions",
        f"- [Ana sayfa (Türkçe)]({SITE}/tr/): Türkçe genel bakış, 80 skin önizlemesi ve sorular",
        f"- [All {len(skins)} skins]({SITE}{PATHS['skins']['en']}): every skin by collection, with tier and tagline",
        f"- [Bütün skinler]({SITE}{PATHS['skins']['tr']}): koleksiyonlara göre bütün skinler, ücretsiz ya da premium",
        f"- [Features]({SITE}{PATHS['hub']['en']}) · [Özellikler]({SITE}{PATHS['hub']['tr']}): what the player does under the skins",
        f"- [Ad-free music player]({SITE}{PATHS['adfree']['en']}) · [Reklamsız müzik çalar]({SITE}{PATHS['adfree']['tr']})",
        f"- [Offline music player]({SITE}{PATHS['offline']['en']}) · [Çevrimdışı müzik çalar]({SITE}{PATHS['offline']['tr']})",
        f"- [Music player with equalizer]({SITE}{PATHS['equalizer']['en']}) · [Ekolayzerli müzik çalar]({SITE}{PATHS['equalizer']['tr']})",
        f"- [About Soniform]({SITE}{PATHS['about']['en']}) · [Soniform hakkında]({SITE}{PATHS['about']['tr']}): who makes it, why 80 skins, how it is funded and how this site works",
        f"- [Privacy policy]({SITE}{LEGAL['privacy']['path']}) · [Account and data deletion]({SITE}{LEGAL['account']['path']})", "",
        "## Optional", "",
        f"- [Full fact sheet]({SITE}/llms-full.txt): every skin by collection, the landing questions and answers in English and Turkish", "",
    ]
    llms = "\n".join(lines)

    full = ["# Soniform: full fact sheet", "", llms.split("## Pages")[0].rstrip(), "",
            "## All skins by collection", ""]
    for band in catalogue:
        slug, title_en, intro_en, title_tr, intro_tr = BANDS[band["title"]]
        full.append(f"### {title_en} ({len(band['skins'])})")
        full.append(f"{intro_en} Türkçe: {title_tr}, {intro_tr}")
        for skin in band["skins"]:
            tier = "free" if skin["free"] else "premium"
            full.append(f"- {skin['label']} ({skin['id']}): {tier}. {skin['tagline']}")
        full.append("")
    full += ["## Landing questions and answers (English)", ""]
    for q, a in faqs["en"]:
        full += [f"**{q}** {a}", ""]
    full += ["## Ana sayfa soruları ve cevapları (Türkçe)", ""]
    for q, a in faqs["tr"]:
        full += [f"**{q}** {a}", ""]
    full += ["## About", "",
             f"- [About Soniform]({SITE}{PATHS['about']['en']}): Ercan Labs is the software studio of Bahattin Ercan; 80 skins are drawn in code over one audio engine; the player is free to play and funded by optional skins and Soniform Premium; this site runs no analytics.",
             f"- [Soniform hakkında]({SITE}{PATHS['about']['tr']}): aynı bilgiler Türkçe.",
             ""]
    full += ["## Legal", "",
             f"- [Privacy policy]({SITE}{LEGAL['privacy']['path']}): how Soniform handles information, on-device data, sign-in, purchases and retention.",
             f"- [Account and data deletion]({SITE}{LEGAL['account']['path']}): how to delete the account and download a copy of the data.",
             "", f"Contact: {CONTACT}. Last updated: {UPDATED_LONG['en']}.", ""]
    return llms, "\n".join(full)


# ---------------------------------------------------------------- build

def build(app: Path) -> dict[Path, str]:
    catalogue = read_catalogue(app)
    files: dict[Path, str] = {}
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    faqs = {lang: faq_extractor(index, lang) for lang in ("en", "tr")}
    home_meta = {lang: read_home_meta(index, lang) for lang in ("en", "tr")}
    app_schema = app_node(catalogue)
    skins = [skin for band in catalogue for skin in band["skins"]]

    # Landing (English) and the derived Turkish landing.
    home_nodes = {"en": [], "tr": []}
    for lang in ("en", "tr"):
        path = PATHS["home"][lang]
        meta = home_meta[lang]
        home_nodes[lang] = [
            org_node(), website_node(), app_schema,
            webpage_node(path, lang, meta["title"], meta["description"]),
            faq_node(path, lang, faqs[lang]),
        ]
    files[ROOT / "index.html"] = set_schema(index, schema_block(home_nodes["en"]))
    tr_home = translate_home(index)
    files[ROOT / "tr" / "index.html"] = set_schema(tr_home, schema_block(home_nodes["tr"]))

    def write(key: str, lang: str, meta: dict, schema: list[dict], body: str) -> None:
        path = PATHS[key][lang]
        pair = PATHS[key]
        block = schema_block([org_node(), website_node(), *schema])
        page = page_shell(lang, key, meta_lines(lang, path, meta["title"], meta["description"], meta["og_alt"], pair), block, body)
        files[ROOT / path.strip("/") / "index.html" if path.strip("/") else ROOT / "index.html"] = page

    # Catalogue pages
    for lang in ("en", "tr"):
        data = CATALOGUE[lang]
        body, items = catalog_page(catalogue, lang)
        path = PATHS["skins"][lang]
        list_id = SITE + path + "#catalogue"
        schema = [
            webpage_node(path, lang, data["title"], data["description"], "CollectionPage",
                         {"mainEntity": {"@id": list_id}, "hasPart": {"@id": SITE + "/#app"}}),
            {"@type": "ItemList", "@id": list_id, "name": data["h1"], "numberOfItems": len(items), "itemListElement": items},
            breadcrumb_node(path, [(UI[lang]["home"], PATHS["home"][lang]), (data["crumb"], path)]),
        ]
        write("skins", lang, data, schema, body)

    # Features hub
    for lang in ("en", "tr"):
        data = HUB[lang]
        path = PATHS["hub"][lang]
        schema = [
            webpage_node(path, lang, data["title"], data["description"]),
            breadcrumb_node(path, [(UI[lang]["home"], PATHS["home"][lang]), (data["crumb"], path)]),
        ]
        write("hub", lang, data, schema, hub_body(lang))

    # Feature pages
    for key in ("adfree", "offline", "equalizer"):
        for lang in ("en", "tr"):
            data = FEATURES[key][lang]
            path = PATHS[key][lang]
            body, pairs = feature_body(key, lang)
            schema = [
                webpage_node(path, lang, data["title"], data["description"]),
                breadcrumb_node(path, [(UI[lang]["home"], PATHS["home"][lang]),
                                        (UI[lang]["nav"]["features"], PATHS["hub"][lang]),
                                        (data["crumb"], path)]),
                faq_node(path, lang, pairs),
            ]
            write(key, lang, data, schema, body)

    # About pages
    for lang in ("en", "tr"):
        data = ABOUT[lang]
        path = PATHS["about"][lang]
        schema = [
            webpage_node(path, lang, data["title"], data["description"], "AboutPage",
                         {"about": {"@id": SITE + "/#organization"},
                          "mainEntity": {"@id": SITE + "/#organization"}}),
            breadcrumb_node(path, [(UI[lang]["home"], PATHS["home"][lang]), (data["crumb"], path)]),
        ]
        write("about", lang, data, schema, about_body(lang))

    # Schema blocks only inside the hand-written legal pages.
    for legal in LEGAL.values():
        file = ROOT / legal["file"]
        page = file.read_text(encoding="utf-8")
        nodes = [
            org_node(), website_node(),
            webpage_node(legal["path"], "en", legal["title"], legal["description"],
                         extra={"inLanguage": ["en", "tr"]}),
            breadcrumb_node(legal["path"], [("Home", "/"), (legal["crumb"], legal["path"])]),
        ]
        files[file] = set_schema(page, schema_block(nodes))

    files[ROOT / "404.html"] = not_found_page()
    files[ROOT / "sitemap.xml"] = sitemap_xml()
    llms, llms_full = llms_files(catalogue, faqs)
    files[ROOT / "llms.txt"] = llms
    files[ROOT / "llms-full.txt"] = llms_full
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--app", type=Path, default=ROOT.parent / "soniform-mobile")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    files = build(args.app)
    problems = []
    written = 0
    for path, content in sorted(files.items()):
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current == content:
            continue
        if args.check:
            problems.append(f"drift: {path.relative_to(ROOT)}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8", newline="\n")
            written += 1
    if args.check:
        print("\n".join(problems) if problems else f"up to date: {len(files)} generated files")
        return 1 if problems else 0
    print(f"written: {written} of {len(files)} generated files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
