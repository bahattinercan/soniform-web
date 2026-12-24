#!/usr/bin/env python3
"""Deterministic SEO and AI-readiness gate for the static site.

    python tools/seo_gate.py          # exit 0 when every check passes
    python tools/seo_gate.py --list   # print the pages the gate inspects

Checks the pages themselves (titles, descriptions, canonical, hreflang, Open Graph, JSON-LD,
FAQ parity, internal links, assets), robots.txt, sitemap.xml, llms.txt, llms-full.txt and the
web manifest. Standard library only; no server needed.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://soniform.com.tr"
OG_IMAGE = SITE + "/assets/img/og.png"
CONTACT = "bahattin.ercan.job@gmail.com"
SEARCH_BOTS = ["Googlebot", "Bingbot", "Applebot", "DuckAssistBot", "OAI-SearchBot", "ChatGPT-User",
               "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User"]
TRAINING_BOTS = ["GPTBot", "ClaudeBot", "Google-Extended", "CCBot", "Applebot-Extended", "Bytespider",
                 "meta-externalagent", "cohere-ai", "AI2Bot", "AI2Bot-Dolma"]
TEXT = re.compile(r"<script\b.*?</script>|<style\b.*?</style>", re.S)


class Gate:
    def __init__(self) -> None:
        self.failures: list[str] = []
        self.checks = 0

    def ok(self, condition: bool, message: str) -> bool:
        self.checks += 1
        if not condition:
            self.failures.append(message)
        return condition

    def eq(self, actual, expected, message: str) -> None:
        self.ok(actual == expected, f"{message}: got {actual!r}, expected {expected!r}")

    # -- small HTML helpers -------------------------------------------------
    @staticmethod
    def metas(page: str) -> dict[str, str]:
        found: dict[str, str] = {}
        for match in re.finditer(r"<meta\s+([^>]*?)/?>", page):
            attrs = dict(re.findall(r'([\w:-]+)="([^"]*)"', match.group(1)))
            key = attrs.get("name") or attrs.get("property")
            if key and "content" in attrs:
                found[key] = html.unescape(attrs["content"])
        return found

    @staticmethod
    def links(page: str, attr: str) -> list[str]:
        return [html.unescape(m) for m in re.findall(rf'\s{attr}="([^"]*)"', page)]

    @staticmethod
    def visible_text(page: str) -> str:
        text = TEXT.sub(" ", page)
        text = re.sub(r"<[^>]+>", " ", text)
        return " ".join(html.unescape(text).split())

    @staticmethod
    def url_for(path: Path) -> str:
        rel = path.relative_to(ROOT).as_posix()
        if rel == "index.html":
            return "/"
        if rel.endswith("/index.html"):
            return "/" + rel[:-len("index.html")]
        return "/" + rel
    # -----------------------------------------------------------------------

    def run(self) -> int:
        pages = sorted(p for p in ROOT.rglob("*.html")
                       if not any(part.startswith(".") for part in p.relative_to(ROOT).parts))
        urls = {self.url_for(p): p for p in pages}
        all_ids: dict[str, set[str]] = {}
        sitemap = self.check_sitemap(urls.keys())
        seen_titles: dict[str, str] = {}
        seen_desc: dict[str, str] = {}
        skin_counts: list[int] = []

        for path in pages:
            url = self.url_for(path)
            page = path.read_text(encoding="utf-8")
            ids = set(re.findall(r'\sid="([^"]+)"', page))
            all_ids[url] = ids
            is_404 = url == "/404.html"
            kind = self.kind(url)
            self.ok(len(page) > 500, f"{url}: suspiciously small page")

            if is_404:
                self.eq(self.metas(page).get("robots"), "noindex", "404.html robots meta")
                self.ok("canonical" not in page, "404.html must not declare a canonical URL")
                self.eq(len(re.findall(r"<h1\b", page)), 2, "404.html: expected one h1 per language block")
                continue

            # Title and description
            titles = re.findall(r"<title[^>]*>(.*?)</title>", page, re.S)
            self.eq(len(titles), 1, f"{url}: <title> count")
            title = html.unescape(titles[0]).strip() if titles else ""
            self.ok(15 <= len(title) <= 65, f"{url}: title length {len(title)} outside 15..65: {title!r}")
            self.ok(title not in seen_titles, f"{url}: title duplicates {seen_titles.get(title)}")
            seen_titles[title] = url
            meta = self.metas(page)
            desc = meta.get("description", "")
            self.ok(70 <= len(desc) <= 170, f"{url}: description length {len(desc)} outside 70..170")
            self.ok(desc not in seen_desc, f"{url}: description duplicates {seen_desc.get(desc)}")
            seen_desc[desc] = url

            # Language and headings
            html_lang = re.search(r'<html[^>]*\slang="([^"]+)"', page)
            expected_lang = "tr" if url.startswith("/tr/") else "en"
            self.eq(html_lang.group(1) if html_lang else None, expected_lang, f"{url}: html lang")
            # The legal pages and the 404 carry one h1 per inline language block.
            bilingual = '<div lang="en">' in page and '<div lang="tr">' in page
            self.eq(len(re.findall(r"<h1\b", page)), 2 if bilingual else 1, f"{url}: h1 count")

            # Canonical and hreflang
            canonical = SITE + url
            canonicals = re.findall(r'<link rel="canonical" href="([^"]+)">', page)
            self.eq(canonicals, [canonical], f"{url}: canonical")
            alternates = dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">', page))
            self.eq(alternates, sitemap.get(url, {}), f"{url}: hreflang alternates")

            # Open Graph and Twitter
            self.eq(meta.get("og:title"), title, f"{url}: og:title should equal the title")
            self.ok(meta.get("og:description") == desc, f"{url}: og:description should equal the description")
            self.eq(meta.get("og:type"), "website", f"{url}: og:type")
            self.eq(meta.get("og:url"), canonical, f"{url}: og:url")
            self.eq(meta.get("og:site_name"), "Soniform", f"{url}: og:site_name")
            locale, other = ("tr_TR", "en_US") if expected_lang == "tr" else ("en_US", "tr_TR")
            self.eq(meta.get("og:locale"), locale, f"{url}: og:locale")
            self.eq(meta.get("og:locale:alternate"), other, f"{url}: og:locale:alternate")
            self.eq(meta.get("og:image"), OG_IMAGE, f"{url}: og:image")
            self.eq(meta.get("og:image:width"), "1200", f"{url}: og:image:width")
            self.eq(meta.get("og:image:height"), "630", f"{url}: og:image:height")
            self.ok(bool(meta.get("og:image:alt")), f"{url}: og:image:alt missing")
            self.eq(meta.get("twitter:card"), "summary_large_image", f"{url}: twitter:card")
            self.eq(meta.get("twitter:title"), title, f"{url}: twitter:title")
            self.eq(meta.get("twitter:description"), desc, f"{url}: twitter:description")
            self.eq(meta.get("twitter:image"), OG_IMAGE, f"{url}: twitter:image")
            self.ok(bool(meta.get("twitter:image:alt")), f"{url}: twitter:image:alt missing")

            # Assets and text hygiene
            self.ok(all("alt=" in tag for tag in re.findall(r"<img\b[^>]*>", page)), f"{url}: an img has no alt attribute")
            generated = url.startswith(("/tr/", "/skins/", "/features/", "/about/"))
            if generated:
                self.ok("data-tr" not in page, f"{url}: generated page still has data-tr attributes")
            contacts = re.findall(r"<a\b[^>]*\bdata-contact\b[^>]*>", page)
            self.ok(bool(contacts), f"{url}: no data-contact link")
            for tag in contacts:
                href = re.search(r'href="([^"]*)"', tag)
                self.ok(bool(href and href.group(1).startswith("mailto:" + CONTACT)), f"{url}: data-contact must be a real mailto link")

            # JSON-LD
            blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
            self.ok(len(blocks) == 1, f"{url}: expected one JSON-LD block, found {len(blocks)}")
            graph = []
            if blocks:
                try:
                    data = json.loads(blocks[0])
                except json.JSONDecodeError as error:
                    self.ok(False, f"{url}: JSON-LD does not parse: {error}")
                    data = {}
                graph = data.get("@graph", [data])
            types = {node.get("@type") for node in graph}
            nodes = {node.get("@type"): node for node in graph}
            required = {
                "home": {"Organization", "WebSite", "MobileApplication", "WebPage", "FAQPage"},
                "catalog": {"Organization", "WebSite", "CollectionPage", "ItemList", "BreadcrumbList"},
                "hub": {"Organization", "WebSite", "WebPage", "BreadcrumbList"},
                "feature": {"Organization", "WebSite", "WebPage", "BreadcrumbList", "FAQPage"},
                "about": {"Organization", "WebSite", "AboutPage", "BreadcrumbList"},
                "legal": {"Organization", "WebSite", "WebPage", "BreadcrumbList"},
            }[kind]
            self.ok(required <= types, f"{url}: JSON-LD missing {sorted(required - types)}")
            for node in graph:
                for ref in ("@id", "url", "item"):
                    value = node.get(ref)
                    if isinstance(value, dict):
                        continue
                    if isinstance(value, str) and value.startswith("/"):
                        self.ok(False, f"{url}: JSON-LD {node.get('@type')} {ref} is not absolute: {value}")
            if kind == "home":
                self.eq(nodes.get("WebPage", {}).get("@id"), SITE + url + "#webpage", f"{url}: WebPage @id")
                self.eq(nodes.get("FAQPage", {}).get("@id"), SITE + url + "#faq", f"{url}: FAQPage @id")
            for node in graph:
                for ref in ("url", "item"):
                    value = node.get(ref)
                    if isinstance(value, str):
                        self.ok(value.startswith(SITE), f"{url}: JSON-LD {node.get('@type')} {ref} is not absolute: {value}")
            if "FAQPage" in nodes:
                questions = nodes["FAQPage"].get("mainEntity", [])
                visible = self.visible_text(page)
                self.ok(len(questions) >= 4, f"{url}: FAQPage has only {len(questions)} questions")
                details = len(re.findall(r"<details\b", page))
                self.ok(details >= len(questions), f"{url}: {len(questions)} FAQ entries but only {details} visible <details>")
                for item in questions:
                    q = item.get("name", "")
                    a = item.get("acceptedAnswer", {}).get("text", "")
                    self.ok(q and q in visible, f"{url}: FAQ question not visible on the page: {q!r}")
                    self.ok(bool(a) and a[:48] in visible, f"{url}: FAQ answer not visible on the page: {a[:48]!r}")
            if kind == "catalog":
                cards = len(re.findall(r'<li class="card" data-access="(?:free|premium)" id="skin-', page))
                skin_counts.append(cards)
                self.eq(nodes["ItemList"].get("numberOfItems"), cards, f"{url}: ItemList numberOfItems")
                self.eq(len(nodes["ItemList"].get("itemListElement", [])), cards, f"{url}: ItemList entries")
                self.ok(cards >= 7, f"{url}: catalogue lists {cards} skins")

            # Internal links and assets
            for attr in ("href", "src"):
                for target in self.links(page, attr):
                    if target.startswith(("http://", "https://", "mailto:", "tel:")):
                        continue
                    if target.startswith("#"):
                        self.ok(len(target) > 1 and target[1:] in ids, f"{url}: anchor {target} has no target id")
                        continue
                    self.ok(target.startswith("/"), f"{url}: {attr}={target!r} is relative; use a root-absolute path or #anchor")
                    bare = target.split("#", 1)[0].split("?", 1)[0]
                    if not bare:
                        continue
                    self.ok((ROOT / bare.lstrip("/")).exists() or (ROOT / bare.lstrip("/") / "index.html").exists(),
                             f"{url}: broken internal {attr} {target}")

        # Catalogue counts agree across both languages, llms.txt and llms-full.txt
        self.ok(len(skin_counts) == 2 and skin_counts[0] == skin_counts[1], f"catalogue counts differ between languages: {skin_counts}")
        total = skin_counts[0] if skin_counts else 0
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8") if (ROOT / "llms.txt").exists() else ""
        llms_full = (ROOT / "llms-full.txt").read_text(encoding="utf-8") if (ROOT / "llms-full.txt").exists() else ""
        self.ok(llms.startswith("# Soniform\n"), "llms.txt: must start with '# Soniform'")
        for needle in ("## Key facts", f"{total} hand-built skins", SITE + "/tr/", SITE + "/skins/", SITE + "/tr/skinler/",
                       SITE + "/features/", SITE + "/features/ad-free-music-player/", SITE + "/features/offline-music-player/",
                       SITE + "/features/music-player-with-equalizer/", SITE + "/llms-full.txt", CONTACT):
            self.ok(needle in llms, f"llms.txt: missing {needle!r}")
        self.ok(llms_full.startswith("# Soniform: full fact sheet"), "llms-full.txt: wrong heading")
        for needle in ("## All skins by collection", "## Landing questions and answers (English)",
                       "## Ana sayfa soruları ve cevapları (Türkçe)", "## Legal"):
            self.ok(needle in llms_full, f"llms-full.txt: missing {needle!r}")
        self.eq(len(re.findall(r"^- [^(\n]+ \([a-z0-9_]+\): (?:free|premium)\. ", llms_full, re.M)), total,
                "llms-full.txt: skin list size")

        self.check_robots()
        self.check_manifest()
        return self.report()

    @staticmethod
    def kind(url: str) -> str:
        if url in ("/", "/tr/"):
            return "home"
        if url in ("/skins/", "/tr/skinler/"):
            return "catalog"
        if url in ("/features/", "/tr/ozellikler/"):
            return "hub"
        if url.startswith(("/features/", "/tr/ozellikler/")):
            return "feature"
        if url in ("/about/", "/tr/hakkinda/"):
            return "about"
        return "legal"

    def check_sitemap(self, urls) -> dict[str, dict[str, str]]:
        path = ROOT / "sitemap.xml"
        if not self.ok(path.exists(), "sitemap.xml missing"):
            return {}
        tree = ET.parse(path)
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9", "xhtml": "http://www.w3.org/1999/xhtml"}
        alternates: dict[str, dict[str, str]] = {}
        locs: list[str] = []
        for entry in tree.getroot().findall("sm:url", ns):
            loc = entry.find("sm:loc", ns).text
            lastmod = entry.find("sm:lastmod", ns).text
            self.ok(bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", lastmod or "")), f"sitemap: bad lastmod for {loc}: {lastmod}")
            locs.append(loc)
            alt = {link.get("hreflang"): link.get("href") for link in entry.findall("xhtml:link", ns)}
            if alt:
                self.eq(set(alt), {"en", "tr", "x-default"}, f"sitemap {loc}: alternate set")
                self.eq(alt.get("x-default"), alt.get("en"), f"sitemap {loc}: x-default should be the English URL")
                alternates[loc] = alt
            else:
                alternates[loc] = {}
        self.eq(len(locs), len(set(locs)), "sitemap: duplicate URLs")
        expected_without_404 = {SITE + u for u in urls if u != "/404.html"}
        self.eq(set(locs), expected_without_404, "sitemap: URL set should equal the published pages (minus 404.html)")
        for loc, alt in alternates.items():
            if not alt:
                continue
            self.ok(alt["en"] in alternates and alt["tr"] in alternates, f"sitemap {loc}: alternate target missing")
            for other in (alt["en"], alt["tr"]):
                if other in alternates:
                    self.eq(alternates[other], alt, f"sitemap {loc}: alternates are not symmetric with {other}")
        return {loc.replace(SITE, ""): alt for loc, alt in alternates.items()}

    def check_robots(self) -> None:
        path = ROOT / "robots.txt"
        if not self.ok(path.exists(), "robots.txt missing"):
            return
        text = path.read_text(encoding="utf-8")
        self.ok("Sitemap: " + SITE + "/sitemap.xml" in text, "robots.txt: sitemap line")
        groups: list[tuple[list[str], list[str]]] = []
        agents: list[str] = []
        rules: list[str] = []
        for raw in text.splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.lower().startswith("user-agent:"):
                if rules:
                    groups.append((agents, rules))
                    agents, rules = [], []
                agents.append(line.split(":", 1)[1].strip())
            elif line.lower().startswith(("allow:", "disallow:")):
                directive, value = line.split(":", 1)
                rules.append(directive.strip().capitalize() + ":" + value.strip())
        if agents:
            groups.append((agents, rules))
        allowed = {a: r for agents_, rules_ in groups for a in agents_ for r in rules_ if r.startswith("Allow:/")}
        disallowed = {a: r for agents_, rules_ in groups for a in agents_ for r in rules_ if r.startswith("Disallow:/")}
        self.ok("*" in allowed, "robots.txt: the wildcard group should allow crawling")
        for bot in SEARCH_BOTS:
            self.ok(bot in allowed and bot not in disallowed, f"robots.txt: {bot} should be explicitly allowed")
        for bot in TRAINING_BOTS:
            self.ok(bot in disallowed and bot not in allowed, f"robots.txt: {bot} should be disallowed")
        self.eq(set(SEARCH_BOTS) & set(TRAINING_BOTS), set(), "robots.txt: a bot is both allowed and disallowed")

    def check_manifest(self) -> None:
        path = ROOT / "site.webmanifest"
        if not self.ok(path.exists(), "site.webmanifest missing"):
            return
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            self.ok(False, f"site.webmanifest does not parse: {error}")
            return
        self.eq(data.get("name"), "Soniform", "manifest name")
        icons = data.get("icons", [])
        self.ok(len(icons) >= 2, "manifest: at least two icons expected")
        for icon in icons:
            self.ok((ROOT / icon.get("src", "").lstrip("/")).exists(), f"manifest icon missing: {icon.get('src')}")
        for asset in ("assets/img/apple-touch-icon.png", "assets/img/og.png", "assets/img/favicon.svg",
                      "assets/js/head.js", "assets/js/site.js"):
            self.ok((ROOT / asset).exists(), f"missing asset {asset}")

    def report(self) -> int:
        for failure in self.failures:
            print("FAIL " + failure)
        print(f"{'FAILED' if self.failures else 'OK'}: {self.checks} checks, {len(self.failures)} failures")
        return 1 if self.failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()
    if args.list:
        for path in sorted(ROOT.rglob("*.html")):
            if not any(part.startswith(".") for part in path.relative_to(ROOT).parts):
                print(Gate.url_for(path))
        return 0
    return Gate().run()


if __name__ == "__main__":
    sys.exit(main())
