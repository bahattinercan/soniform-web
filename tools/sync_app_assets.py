#!/usr/bin/env python3
"""Mirror the app's skin catalogue, screens and fonts into the website.

    python tools/sync_app_assets.py            # rewrite cards, screens and fonts
    python tools/sync_app_assets.py --cards    # rewrite only the cards in index.html
    python tools/sync_app_assets.py --screens  # rewrite screens and cards, keep the fonts
    python tools/sync_app_assets.py --check    # change nothing, exit 1 on drift

Maintainer tool: the published site needs no build. It reads ../soniform-mobile (override with
--app). --cards and --check use the standard library only; a full run also needs
Pillow, fonttools and brotli.
"""
from __future__ import annotations

import argparse
import html
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
SCREENS = ROOT / "assets" / "img" / "screens"
ART = ROOT / "assets" / "img" / "art"
FONTS = ROOT / "assets" / "fonts"
START, END = "<!-- skins:start -->", "<!-- skins:end -->"

# Skins the website itself can wear. Keep in step with SITE_SKINS in assets/js/site.js.
SITE_SKINS = ["brushed_steel", "xerox_punk", "neon_grid", "cassette_kid", "match_day", "phosphor_crt"]
EXTRA_SCREENS = ["library", "playlists", "equalizer"]
HERO_BACKDROPS = ["neon_grid", "match_day"]
DESKTOP_SHOT = "test/goldens/desktop/neon_grid/neon_grid_shell_home.png"

# Website wording for the app's bands: slug, title and intro (English, then Turkish).
BANDS = {
    "ORIGINALS": ("originals", "Originals", "The six interfaces the app shipped with.",
                  "Orijinaller", "Uygulamayla gelen altı arayüz."),
    "PRINT & PAPER": ("print", "Print & Paper", "Ink, paper and print marks instead of screens.",
                      "Baskı ve Kağıt", "Ekran yerine mürekkep, kağıt ve baskı izleri."),
    "HARDWARE": ("hardware", "Hardware", "Physical decks, cartridges and knobs.",
                 "Donanım", "Teypler, kartuşlar ve düğmeler."),
    "SCREENS & SYSTEMS": ("screens", "Screens & Systems", "Instruments, consoles and data grids.",
                          "Ekranlar ve Sistemler", "Göstergeler, konsollar ve veri tabloları."),
    "SIGNS & POSTERS": ("signs", "Signs & Posters", "Type as architecture, color as signage.",
                        "Tabelalar ve Afişler", "Dev harfler ve tabela renkleri."),
    "PLAYFUL & RETRO": ("retro", "Playful & Retro", "Arcades, bubble chrome, sunsets and coastal nights.",
                        "Eğlenceli ve Retro", "Jetonlu oyunlar, parlak krom, gün batımları ve sahil geceleri."),
    "SPORTS": ("sports", "Sports", "Every arena, one song at a time.",
               "Spor", "Her sahada bir şarkı."),
    "GENRES": ("genres", "Genres", "Every genre gets a room of its own.",
               "Türler", "Her türün kendi odası var."),
    "PLUSH": ("plush", "Plush", "Soft toys with a song in the stuffing.",
              "Pelüş", "İçi şarkıyla doldurulmuş yumuşak oyuncaklar."),
    "ANIME": ("anime", "Anime", "Hand-painted places from stories of our own.",
              "Anime", "Kendi hikâyelerimizden elle boyanmış yerler."),
    "GAMES": ("games", "Games", "One more level, one more track.",
              "Oyunlar", "Bir seviye daha, bir parça daha."),
    "NATURE": ("nature", "Nature", "Weather, water and stone, drawn as a player.",
               "Doğa", "Hava, su ve taş, birer çalar olarak çizilmiş."),
    "INSTRUMENTS & STAGES": ("instruments", "Instruments & Stages", "The things music is made on.",
                             "Enstrümanlar ve Sahneler", "Müziğin yapıldığı şeyler."),
    "MATERIAL & MONO": ("material", "Material & Mono", "One material, one idea.",
                        "Malzeme ve Mono", "Tek malzeme, tek fikir."),
    "SIX LIGHTS": ("lights", "Six Lights", "Six voices. One stage.",
                   "Six Lights", "Altı ses, tek sahne."),
}

# Output name -> (source file, Google Fonts directory holding the license).
FONT_FILES = {
    "syne": ("Syne-Variable.ttf", "ofl/syne"),
    "rajdhani-400": ("Rajdhani-Regular.ttf", "ofl/rajdhani"),
    "rajdhani-700": ("Rajdhani-Bold.ttf", "ofl/rajdhani"),
    "space-mono-400": ("SpaceMono-Regular.ttf", "ofl/spacemono"),
    "space-mono-700": ("SpaceMono-Bold.ttf", "ofl/spacemono"),
    "permanent-marker": ("PermanentMarker-Regular.ttf", "apache/permanentmarker"),
    "special-elite": ("SpecialElite-Regular.ttf", "apache/specialelite"),
    "oswald": ("Oswald-Variable.ttf", "ofl/oswald"),
    "orbitron": ("Orbitron-Variable.ttf", "ofl/orbitron"),
    "share-tech-mono": ("ShareTechMono-Regular.ttf", "ofl/sharetechmono"),
    "bungee": ("Bungee-Regular.ttf", "ofl/bungee"),
    "anton": ("Anton-Regular.ttf", "ofl/anton"),
    "vt323": ("VT323-Regular.ttf", "ofl/vt323"),
}
# Basic Latin, Latin-1, the Turkish letters and the punctuation the copy uses.
UNICODES = [*range(0x20, 0x7F), *range(0xA0, 0x100), 0x11E, 0x11F, 0x130, 0x131, 0x15E, 0x15F,
            0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026]


def dart_string(source: str, getter: str, path: Path) -> str:
    match = re.search(rf"String get {getter}\s*=>\s*(?:'((?:[^'\\]|\\.)*)'|\"((?:[^\"\\]|\\.)*)\")", source)
    if not match:
        sys.exit(f"{path}: no literal `{getter}` getter")
    return re.sub(r"\\(.)", r"\1", match[1] if match[1] is not None else match[2])


def id_set(source: str, name: str) -> set[str]:
    match = re.search(rf"{name}\s*=\s*<String>\{{(.*?)\}}", source, re.S)
    if not match:
        sys.exit(f"market_catalog.dart: {name} not found")
    return set(re.findall(r"'([a-z0-9_]+)'", match[1]))


def read_catalogue(app: Path) -> list[dict]:
    skins_dir = app / "lib" / "skins"
    market = (skins_dir / "market_catalog.dart").read_text(encoding="utf-8")
    free, premium = id_set(market, "freeSkinIds"), id_set(market, "premiumSkinIds")
    bands_source = (skins_dir / "bands.dart").read_text(encoding="utf-8")
    catalogue = []
    for title, ids in re.findall(r"SkinBand\(\s*title: '([^']+)'.*?ids: <String>\[(.*?)\]", bands_source, re.S):
        if title not in BANDS:
            sys.exit(f"New band {title!r}: add its wording to BANDS in {Path(__file__).name}")
        skins = []
        for skin_id in re.findall(r"'([a-z0-9_]+)'", ids):
            path = skins_dir / skin_id / "skin.dart"
            source = path.read_text(encoding="utf-8")
            skins.append({
                "id": skin_id,
                "label": dart_string(source, "label", path),
                "tagline": dart_string(source, "tagline", path),
                "free": skin_id in free,
            })
        catalogue.append({"title": title, "skins": skins})
    listed = [skin["id"] for band in catalogue for skin in band["skins"]]
    if len(listed) != len(set(listed)) or set(listed) != free | premium or free & premium:
        sys.exit(f"bands.dart and market_catalog.dart disagree: {sorted(set(listed) ^ (free | premium))}")
    return catalogue


def render_cards(catalogue: list[dict]) -> str:
    out = [START]
    for band in catalogue:
        slug, title, intro, title_tr, intro_tr = (html.escape(text) for text in BANDS[band["title"]])
        out += [
            f'<section class="band" data-band="{slug}" aria-labelledby="band-{slug}">',
            f'  <div class="band-head"><h3 id="band-{slug}" data-tr="{title_tr}">{title}</h3><p data-tr="{intro_tr}">{intro}</p></div>',
            '  <ul class="cards">',
        ]
        for skin in band["skins"]:
            label, tagline = html.escape(skin["label"]), html.escape(skin["tagline"], quote=False)
            access, tag, tag_tr = ("free", "Free", "Ücretsiz") if skin["free"] else ("premium", "Premium", "Premium")
            wear = ""
            if skin["id"] in SITE_SKINS:
                wear = f'<button type="button" class="wear" data-wear="{skin["id"]}" data-tr="Bu sayfada dene">Try it on this page</button>'
            out.append(
                f'    <li class="card" data-access="{access}">'
                f'<img src="/assets/img/screens/{skin["id"]}.webp" alt="{label} player screen" data-tr-alt="{label} çalar ekranı" width="390" height="844" loading="lazy" decoding="async">'
                f'<h4 lang="en">{label}</h4><p class="tagline" lang="en">{tagline}</p>'
                f'<p class="access" data-tr="{tag_tr}">{tag}</p>{wear}</li>'
            )
        out += ["  </ul>", "</section>"]
    out.append(END)
    return "\n".join(out)


def split_index() -> tuple[str, str, str]:
    page = INDEX.read_text(encoding="utf-8")
    if page.count(START) != 1 or page.count(END) != 1:
        sys.exit(f"index.html must contain {START} and {END} exactly once")
    head, rest = page.split(START)
    cards, tail = rest.split(END)
    return head, START + cards + END, tail


def screen_jobs(app: Path, catalogue: list[dict]) -> list[tuple[Path, Path]]:
    goldens = app / "test" / "goldens" / "skins"
    jobs = [(goldens / s["id"] / f'{s["id"]}.png', SCREENS / f'{s["id"]}.webp') for b in catalogue for s in b["skins"]]
    jobs += [(goldens / s / f"{s}_{page}.png", SCREENS / f"{s}-{page}.webp") for s in SITE_SKINS for page in EXTRA_SCREENS]
    key_art = app / "assets" / "key_art"
    jobs += [(key_art / s / "cover.webp", ART / f"{s}-cover.webp") for s in SITE_SKINS]
    jobs += [(key_art / s / "background.webp", ART / f"{s}-background.webp") for s in HERO_BACKDROPS]
    jobs.append((app / DESKTOP_SHOT, SCREENS / "desktop.webp"))
    return jobs


def write_screens(jobs: list[tuple[Path, Path]]) -> None:
    from PIL import Image

    def convert(job: tuple[Path, Path]) -> None:
        with Image.open(job[0]) as image:
            image = image.convert("RGB")
            if job[1].stem.endswith("-cover"):
                image = image.resize((512, 512), Image.Resampling.LANCZOS)
            image.save(job[1], "WEBP", quality=70 if job[1].parent == ART else 82, method=5)

    SCREENS.mkdir(parents=True, exist_ok=True)
    ART.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(convert, jobs))


def write_fonts(app: Path) -> None:
    from fontTools import subset

    (FONTS / "licenses").mkdir(parents=True, exist_ok=True)
    for name, (source, license_dir) in FONT_FILES.items():
        options = subset.Options(flavor="woff2", layout_features=["kern", "liga", "mark", "mkmk", "ccmp", "locl"])
        font = subset.load_font(str(app / "assets" / "fonts" / source), options)
        subsetter = subset.Subsetter(options)
        subsetter.populate(unicodes=UNICODES)
        subsetter.subset(font)
        subset.save_font(font, str(FONTS / f"{name}.woff2"), options)
        family = license_dir.split("/")[1]
        license_file = FONTS / "licenses" / f"{family}.txt"
        if not license_file.exists():
            remote = "OFL.txt" if license_dir.startswith("ofl/") else "LICENSE.txt"
            url = f"https://raw.githubusercontent.com/google/fonts/main/{license_dir}/{remote}"
            with urllib.request.urlopen(url, timeout=30) as response:
                license_file.write_bytes(response.read())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--app", type=Path, default=ROOT.parent / "soniform-mobile")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--cards", action="store_true")
    mode.add_argument("--screens", action="store_true")
    args = parser.parse_args()

    catalogue = read_catalogue(args.app)
    skins = [skin for band in catalogue for skin in band["skins"]]
    free = sum(skin["free"] for skin in skins)
    summary = f"{len(skins)} skins, {free} free, {len(skins) - free} premium, {len(catalogue)} collections"
    head, current, tail = split_index()
    cards = render_cards(catalogue)
    jobs = screen_jobs(args.app, catalogue)

    if args.check:
        problems = [f"missing {target.relative_to(ROOT)}" for _, target in jobs if not target.exists()]
        problems += [f"missing font {name}.woff2" for name in FONT_FILES if not (FONTS / f"{name}.woff2").exists()]
        if current != cards:
            problems.append("skin cards in index.html differ from the app; run with --cards")
        # The headline numbers are hand-written copy, so check them against the app as well.
        for key, value in {"skins": len(skins), "free": free, "premium": len(skins) - free, "collections": len(catalogue)}.items():
            shown = re.findall(rf'data-count="{key}">(\d+)<', head + tail)
            if not shown or any(int(number) != value for number in shown):
                problems.append(f"data-count={key} shows {shown or 'nothing'}, the app has {value}")
        print("\n".join(problems) if problems else f"in sync: {summary}")
        return 1 if problems else 0

    if not args.cards:
        write_screens(jobs)
    if not args.cards and not args.screens:
        write_fonts(args.app)
    INDEX.write_text(head + cards + tail, encoding="utf-8", newline="\n")
    print(f"written: {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
