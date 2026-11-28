#!/usr/bin/env python3
"""Deterministic checks for the generated static site. Stdlib only.

Usage: python build.py && python validate.py
"""
from __future__ import annotations

import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
CONFIG_RAW = (ROOT / "site.config.json").read_text(encoding="utf-8")
CONFIG = json.loads(CONFIG_RAW)
EXPECTED_PAGES = [
    "index.html",
    "404.html",
    "privacy/index.html",
    "terms/index.html",
    *[f"services/{s['slug']}/index.html" for s in json.loads((ROOT / "content/services.json").read_text(encoding="utf-8"))],
    *[f"areas/{a['slug']}/index.html" for a in json.loads((ROOT / "content/areas.json").read_text(encoding="utf-8"))],
]
CITY_LANDINGS = {
    c["slug"]: c for c in json.loads((ROOT / "content" / "city-landing.json").read_text(encoding="utf-8"))
}
AREAS = json.loads((ROOT / "content" / "areas.json").read_text(encoding="utf-8"))
REQUIRED_CITY_LANDINGS = ("noida", "gurugram", "faridabad", "ghaziabad")

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
FORBIDDEN = [
    "fixed quote before dispatch",
    "guaranteed",
    "90-day warranty",
    "open 24 hours",
    "call us today",
    "#1 ",
]
FLAGGED_PHONE = ["09315481933", "9315481933"]
WA_ICON_MARKER = "M17.472 14.382c"
OLD_WA_ICON_MARKER = "M20.5 3.5A11.8"


class Audit(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.errors: list[str] = []
        self.h1 = 0
        self.title = 0
        self.canonical: list[str] = []
        self.descriptions: list[str] = []
        self.jsonld: list[str] = []
        self.links: list[str] = []
        self.text: list[str] = []
        self._in_jsonld = False
        self._jsonld_parts: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in VOID:
            self.stack.append(tag)
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self.title += 1
        if tag == "meta" and a.get("name") == "description":
            self.descriptions.append(a.get("content", ""))
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical.append(a.get("href", ""))
        if tag == "script" and a.get("type") == "application/ld+json":
            self._in_jsonld = True
            self._jsonld_parts = []
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])

    def handle_endtag(self, tag):
        if tag == "script":
            self._in_jsonld = False
            block = "".join(self._jsonld_parts).strip()
            self._jsonld_parts = []
            if block:
                self.jsonld.append(block)
        if tag in VOID:
            return
        if not self.stack:
            self.errors.append(f"unexpected </{tag}>")
            return
        if self.stack[-1] == tag:
            self.stack.pop()
            return
        if tag in self.stack:
            self.errors.append(f"mismatched </{tag}>; open: {self.stack[-3:]}")
            while self.stack and self.stack[-1] != tag:
                self.stack.pop()
            if self.stack:
                self.stack.pop()
        else:
            self.errors.append(f"unexpected </{tag}>")

    def handle_data(self, data):
        if self._in_jsonld:
            self._jsonld_parts.append(data)
        if data.strip():
            self.text.append(data.strip())


def main() -> int:
    problems: list[str] = []
    checks = 0
    contact_ready = bool(re.match(r"^\+91[6-9]\d{9}$", CONFIG.get("phone", "").strip())) and bool(
        re.match(r"^\+91[6-9]\d{9}$", CONFIG.get("whatsapp", "").strip())
    )
    for digits in FLAGGED_PHONE:
        if digits in CONFIG_RAW:
            problems.append(f"site.config.json contains flagged phone number: {digits}")

    for slug in REQUIRED_CITY_LANDINGS:
        if slug not in CITY_LANDINGS:
            problems.append(f"city-landing.json missing required city: {slug}")

    for rel in EXPECTED_PAGES:
        p = SITE / rel
        if not p.exists():
            problems.append(f"missing page: {rel}")
            continue
        raw = p.read_text(encoding="utf-8")
        audit = Audit()
        audit.feed(raw)
        audit.close()
        checks += 1
        if audit.stack:
            problems.append(f"{rel}: unclosed tags {audit.stack[-4:]}")
        if audit.errors:
            problems.append(f"{rel}: {audit.errors[:3]}")
        if audit.h1 != 1:
            problems.append(f"{rel}: expected 1 h1, got {audit.h1}")
        if not audit.title or audit.title > 1:
            problems.append(f"{rel}: title count {audit.title}")
        if len(audit.descriptions) != 1 or not audit.descriptions[0]:
            problems.append(f"{rel}: meta description missing")
        if len(audit.canonical) != 1:
            problems.append(f"{rel}: canonical count {len(audit.canonical)}")
        for block in audit.jsonld:
            try:
                json.loads(block)
            except json.JSONDecodeError as exc:
                problems.append(f"{rel}: invalid JSON-LD: {exc}")
        lower = raw.lower()
        for phrase in FORBIDDEN:
            if phrase in lower:
                problems.append(f"{rel}: forbidden phrase '{phrase}'")
        for digits in FLAGGED_PHONE:
            if digits in raw:
                problems.append(f"{rel}: flagged phone number present")

        if contact_ready:
            if "tel:" not in raw or "wa.me/" not in raw:
                problems.append(f"{rel}: contact links missing despite configured numbers")
            if WA_ICON_MARKER not in raw:
                problems.append(f"{rel}: WhatsApp icon is not the official brand glyph")
            if OLD_WA_ICON_MARKER in raw:
                problems.append(f"{rel}: old hand-drawn WhatsApp icon still present")
        elif "aria-disabled=\"true\"" not in raw:
            problems.append(f"{rel}: contact buttons are not disabled before launch")

        for href in audit.links:
            parsed = urlparse(href)
            if parsed.scheme or href.startswith("#"):
                continue
            path = parsed.path
            if path == "/":
                target = SITE / "index.html"
            elif path == "/sitemap.xml":
                target = SITE / "sitemap.xml"
            elif path.startswith("/assets/"):
                target = SITE / path.lstrip("/")
            else:
                target = SITE / path.lstrip("/") / "index.html"
            if not target.exists():
                problems.append(f"{rel}: broken internal link {href}")

        if "/areas/" in rel:
            words = len(" ".join(audit.text).split())
            slug = rel.split("/")[1]
            city = CITY_LANDINGS.get(slug)
            if city:
                minimum = 700
                required = [
                    ("city-landing-hero", "call-first city hero"),
                    ("call-first-cta", "call-first CTA row"),
                    ("btn-call-lg", "large call button"),
                    ('data-source="city_landing_hero"', "landing CTA source"),
                    ('data-event="click_to_call"', "call event hook"),
                    ("quick-answer", "quick-answer block"),
                    ("call-checklist", "pre-call checklist"),
                    ("why-call", "why-call section"),
                ]
                area_name = next((a["name"] for a in AREAS if a["slug"] == slug), slug)
                required.append((f'data-area="{area_name}"', "landing CTA area"))
                required.append((city["h1"], "landing H1"))
                required.append((city["answer"][:80], "landing quick answer"))
                for needle, label in required:
                    if needle not in raw:
                        problems.append(f"{rel}: missing {label} ({needle})")
                if slug == "gurugram" and "Gurgaon" not in raw:
                    problems.append(f"{rel}: Gurgaon alias missing")
                quick_question = f"How do appliance repair enquiries work in {area_name}?"
                faq_ok = False
                city_schema_ok = False
                for block in audit.jsonld:
                    try:
                        data = json.loads(block)
                    except json.JSONDecodeError:
                        continue
                    if data.get("@type") == "FAQPage":
                        names = [q.get("name", "") for q in data.get("mainEntity", [])]
                        if quick_question in names:
                            faq_ok = True
                    if data.get("@type") == "Service" and any(
                        x.get("@type") == "City" for x in data.get("areaServed", [])
                    ):
                        city_schema_ok = True
                if not faq_ok:
                    problems.append(f"{rel}: FAQ schema missing quick-answer question")
                if not city_schema_ok:
                    problems.append(f"{rel}: city-level Service schema missing")
            else:
                minimum = 550
            if words < minimum:
                problems.append(f"{rel}: thin landing/area page ({words} words, minimum {minimum})")

    prelaunch = (SITE / "PRELAUNCH.md").exists()
    if contact_ready == prelaunch:
        problems.append("PRELAUNCH.md state does not match configured contact details")

    for name in ("robots.txt", "sitemap.xml", "llms.txt", "CNAME", "assets/css/site.css", "assets/js/site.js", "assets/favicon.svg"):
        checks += 1
        if not (SITE / name).exists():
            problems.append(f"missing asset: {name}")

    expected_cname = urlparse(CONFIG.get("site_url", "")).netloc
    if expected_cname:
        cname = (SITE / "CNAME").read_text(encoding="utf-8").strip()
        if cname != expected_cname:
            problems.append(f"CNAME is '{cname}', expected '{expected_cname}'")

    sitemap = (SITE / "sitemap.xml").read_text(encoding="utf-8")
    locs = re.findall(r"<loc>(.*?)</loc>", sitemap)
    if len(locs) != len(EXPECTED_PAGES) - 1:
        problems.append(f"sitemap has {len(locs)} URLs, expected {len(EXPECTED_PAGES) - 1}")

    robots = (SITE / "robots.txt").read_text(encoding="utf-8")
    for bot in ("Googlebot", "OAI-SearchBot", "Claude-SearchBot", "PerplexityBot"):
        if bot not in robots:
            problems.append(f"robots.txt does not mention {bot}")

    print(f"Checked {checks} artifacts across {len(EXPECTED_PAGES)} pages.")
    if problems:
        print("FAIL")
        for p in problems:
            print(f" - {p}")
        return 1
    print("PASS — structure, links, icon, schema, sitemap and copy gates OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
