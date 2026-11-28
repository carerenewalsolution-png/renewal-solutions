#!/usr/bin/env python3
"""Generate the static Renewal Solution lead-generation website.

Single source of truth: site.config.json + content/*.json.
Output: site/ (fully static, server-rendered HTML — safe for AI crawlers).
No third-party dependencies.

Usage: python build.py
"""

from __future__ import annotations

import html
import json
import re
import shutil
from datetime import date
from pathlib import Path
from urllib.parse import quote, urlparse

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "site"
CONFIG = json.loads((ROOT / "site.config.json").read_text(encoding="utf-8"))
SERVICES = json.loads((ROOT / "content" / "services.json").read_text(encoding="utf-8"))
AREAS = json.loads((ROOT / "content" / "areas.json").read_text(encoding="utf-8"))
CITY_LANDINGS = {c["slug"]: c for c in json.loads((ROOT / "content" / "city-landing.json").read_text(encoding="utf-8"))}
LANDING_SLUGS = ("noida", "gurugram", "faridabad", "ghaziabad")

SITE_URL = CONFIG["site_url"].rstrip("/")
BRAND = CONFIG["brand"]
DISCLOSURE = CONFIG["disclosure"]
UPDATED = CONFIG.get("last_updated") or date.today().isoformat()
GA4 = CONFIG.get("ga4_measurement_id", "").strip()
GTM = CONFIG.get("gtm_container_id", "").strip()
ANALYTICS_CONFIGURED = bool(GA4 or GTM)

PHONE = CONFIG.get("phone", "").strip()
WHATSAPP = CONFIG.get("whatsapp", "").strip()
PHONE_DISPLAY = CONFIG.get("phone_display", "").strip() or PHONE
WA_DISPLAY = CONFIG.get("whatsapp_display", "").strip() or WHATSAPP
INDIAN_MOBILE = re.compile(r"^\+91[6-9]\d{9}$")
CONTACT_READY = bool(INDIAN_MOBILE.match(PHONE) and INDIAN_MOBILE.match(WHATSAPP))


def e(value) -> str:
    return html.escape(str(value), quote=True)


def url(path: str) -> str:
    return f"{SITE_URL}{path}"


def safe_json(data) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/")


def ld(data) -> str:
    return f'<script type="application/ld+json">{safe_json(data)}</script>'


BUSINESS_ID = f"{SITE_URL}/#business"

ICONS = {
    "ac": '<rect x="3" y="4" width="18" height="7" rx="2"/><path d="M6 15h12M8 19h8"/>',
    "washer": '<rect x="4" y="3" width="16" height="18" rx="2"/><circle cx="12" cy="13" r="4"/><path d="M8 6h.01M11 6h.01"/>',
    "fridge": '<rect x="6" y="3" width="12" height="18" rx="2"/><path d="M6 10h12M9 6v2M9 13v3"/>',
    "microwave": '<rect x="3" y="5" width="18" height="14" rx="2"/><rect x="6" y="8" width="9" height="8" rx="1"/><path d="M18 8h1M18 12h1"/>',
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 2 .7 2.9a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.2-1.2a2 2 0 0 1 2.1-.5c.9.3 1.9.6 2.9.7a2 2 0 0 1 1.7 2Z"/>',
    # WhatsApp brand glyph: one filled path, handset cut out of the bubble.
    "wa": '<path fill="currentColor" stroke="none" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 0 1 2.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 0 0-3.48-8.413Z"/>',
}


def icon(key: str, cls: str = "") -> str:
    return (
        f'<svg class="{e(cls)}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
        f"{ICONS.get(key, ICONS['ac'])}</svg>"
    )


def wa_link(service: str = "", area: str = "", extra: str = "") -> str:
    if not CONTACT_READY:
        return "#contact"
    parts = [f"Hi {BRAND}, I would like to enquire about an appliance repair."]
    if service:
        parts.append(f"Service: {service}")
    if area:
        parts.append(f"Area: {area}")
    if extra:
        parts.append(f"Appliance / fault: {extra}")
    parts.append("Please let me know the diagnosis and quote process.")
    digits = re.sub(r"\D", "", WHATSAPP)
    return f"https://wa.me/{digits}?text={quote(' '.join(parts))}"


def call_link() -> str:
    return f"tel:{PHONE}" if CONTACT_READY else "#contact"


def wa_form_link() -> str:
    if not CONTACT_READY:
        return "#contact"
    digits = re.sub(r"\D", "", WHATSAPP)
    return f"https://wa.me/{digits}?text={{MESSAGE}}"


def display_phone() -> str:
    return PHONE_DISPLAY if CONTACT_READY else "Verified number to be added"


def cta_buttons(service: str = "", area: str = "", compact: bool = False, source: str = "site") -> str:
    pending = "" if CONTACT_READY else ' aria-disabled="true"'
    cls_extra = " is-disabled" if not CONTACT_READY else ""
    attrs = f'data-service="{e(service)}" data-area="{e(area)}" data-source="{e(source)}"'
    size = " btn-sm" if compact else ""
    return f'''<div class="cta-row">
  <a class="btn btn-call{size}{cls_extra}" href="{e(call_link())}" {attrs} data-event="click_to_call"{pending}>
    {icon('phone', 'btn-icon')}<span>Call now</span>
  </a>
  <a class="btn btn-wa{size}{cls_extra}" href="{e(wa_link(service, area))}" target="_blank" rel="noopener noreferrer" {attrs} data-event="whatsapp_click"{pending}>
    {icon('wa', 'btn-icon')}<span>WhatsApp</span>
  </a>
</div>'''


def landing_call_buttons(area: str) -> str:
    """Large call-first controls for the four dedicated city landing pages."""
    pending = "" if CONTACT_READY else ' aria-disabled="true"'
    cls = "" if CONTACT_READY else " is-disabled"
    label = area.replace(" (Gurgaon)", "")
    return f'''<div class="cta-row call-first-cta">
  <a class="btn btn-call btn-call-lg{cls}" href="{e(call_link())}" data-event="click_to_call" data-service="" data-area="{e(area)}" data-source="city_landing_hero" aria-label="Call {BRAND} about appliance repair in {e(label)}"{pending}>
    {icon('phone', 'btn-icon')}<span>Call now for {e(label)} repair</span>
  </a>
  <a class="btn btn-wa btn-wa-lg{cls}" href="{e(wa_link(area=area))}" target="_blank" rel="noopener noreferrer" data-event="whatsapp_click" data-service="" data-area="{e(area)}" data-source="city_landing_hero" aria-label="WhatsApp enquiry about appliance repair in {e(label)}"{pending}>
    {icon('wa', 'btn-icon')}<span>WhatsApp instead</span>
  </a>
</div>
<p class="call-first-note">Have the appliance type, fault and your {e(label)} locality ready. Estimate after diagnosis; written quote on arrival before work starts.</p>'''


def breadcrumbs(items: list[tuple[str, str]]) -> str:
    crumbs = ['<nav class="breadcrumbs" aria-label="Breadcrumb"><ol>']
    crumbs.append(f'<li><a href="/">Home</a></li>')
    for label, path in items:
        crumbs.append(f'<li aria-current="page"><a href="{e(path)}">{e(label)}</a></li>')
    crumbs.append("</ol></nav>")
    return "".join(crumbs)


def enquiry_form(service: str = "", area: str = "") -> str:
    service_options = '<option value="">Select an appliance service</option>' + "".join(
        f'<option value="{e(s["name"])}"{" selected" if s["name"] == service else ""}>{e(s["name"])}</option>'
        for s in SERVICES
    )
    area_options = '<option value="">Select your area</option>' + "".join(
        f'<option value="{e(a["name"])}"{" selected" if a["name"] == area else ""}>{e(a["name"])}</option>'
        for a in AREAS
    )
    return f'''<section class="section section-alt" id="enquiry"><div class="wrap narrow">
  <h2>Send an enquiry by WhatsApp</h2>
  <p class="lead">Fill this in and we will open WhatsApp with your message ready. Nothing is sent until you press send in WhatsApp.</p>
  <form class="enquiry-form" id="enquiry-form" data-wa="{e(wa_form_link())}" data-source="enquiry_form">
    <div class="form-row">
      <label for="f-name">Your name <span aria-hidden="true">*</span><input id="f-name" name="name" type="text" autocomplete="name" required></label>
      <label for="f-phone">Phone number <span aria-hidden="true">*</span><input id="f-phone" name="phone" type="tel" autocomplete="tel" required></label>
    </div>
    <div class="form-row">
      <label for="f-service">Service <span aria-hidden="true">*</span><select id="f-service" name="service" required>{service_options}</select></label>
      <label for="f-area">Area <span aria-hidden="true">*</span><select id="f-area" name="area" required>{area_options}</select></label>
    </div>
    <label for="f-model">Brand or model (if you know it)<input id="f-model" name="model" type="text"></label>
    <label for="f-issue">What is happening with the appliance? <span aria-hidden="true">*</span><textarea id="f-issue" name="issue" rows="4" required placeholder="For example: not spinning, water left in drum, shows error code E2"></textarea></label>
    <label class="check-field"><input type="checkbox" id="f-agree" required> <span>I understand the estimate comes after diagnosis and a written quote is given on arrival before work starts.</span></label>
    <button class="btn btn-wa" type="submit">{icon('wa', 'btn-icon')}<span>Continue in WhatsApp</span></button>
    <p class="form-status" id="form-status" role="status" aria-live="polite"></p>
  </form>
</div></section>'''


def faq_block(faqs: list[dict], heading: str = "Frequently asked questions") -> str:
    items = "".join(
        f'<div class="faq-item"><h3>{e(q["q"])}</h3><p>{e(q["a"])}</p></div>' for q in faqs
    )
    return f'<section class="section" id="faq"><div class="wrap narrow"><h2>{e(heading)}</h2><div class="faq-list">{items}</div></div></section>'


def schema_faq(faqs: list[dict], page_url: str) -> str:
    return ld(
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "@id": f"{page_url}#faq",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": q["q"],
                    "acceptedAnswer": {"@type": "Answer", "text": q["a"]},
                }
                for q in faqs
            ],
        }
    )


def business_schema() -> str:
    data = {
        "@context": "https://schema.org",
        "@type": "HomeAndConstructionBusiness",
        "@id": BUSINESS_ID,
        "name": BRAND,
        "url": SITE_URL,
        "description": "Independent home appliance repair service for ACs, washing machines, refrigerators and microwave ovens in Delhi NCR.",
        "areaServed": [
            {"@type": "AdministrativeArea", "name": a["name"]} for a in AREAS
        ],
        "knowsAbout": [s["name"] for s in SERVICES],
    }
    if CONTACT_READY:
        data["telephone"] = PHONE
    return ld(data)


def service_schema(service: dict) -> str:
    return ld(
        {
            "@context": "https://schema.org",
            "@type": "Service",
            "@id": f"{url('/services/' + service['slug'] + '/')}#service",
            "name": service["name"],
            "serviceType": service["name"],
            "description": service["answer"],
            "provider": {"@id": BUSINESS_ID},
            "areaServed": [
                {"@type": "AdministrativeArea", "name": a["name"]} for a in AREAS
            ],
        }
    )


def city_service_schema(a: dict, city: dict, page_url: str) -> str:
    area_names = ["Gurugram", "Gurgaon"] if a["slug"] == "gurugram" else [a["name"]]
    return ld(
        {
            "@context": "https://schema.org",
            "@type": "Service",
            "@id": f"{page_url}#city-service",
            "name": f"Appliance repair in {a['name']}",
            "serviceType": "Appliance repair",
            "description": city["answer"],
            "provider": {"@id": BUSINESS_ID},
            "areaServed": [{"@type": "City", "name": name} for name in area_names],
        }
    )


def breadcrumb_schema(items: list[tuple[str, str]], page_url: str) -> str:
    nodes = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL}]
    for i, (label, path) in enumerate(items, start=2):
        nodes.append({"@type": "ListItem", "position": i, "name": label, "item": url(path)})
    return ld(
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "@id": f"{page_url}#breadcrumbs",
            "itemListElement": nodes,
        }
    )


def header(active: str = "") -> str:
    def active_cls(key: str) -> str:
        return ' class="active" aria-current="page"' if active == key else ""

    return f'''<header class="site-header" id="top">
  <div class="wrap header-inner">
    <a class="brand" href="/" aria-label="{e(BRAND)} home">
      <span class="brand-mark" aria-hidden="true">RS</span>
      <span class="brand-name">{e(BRAND)}</span>
    </a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="main-nav" aria-label="Open menu">
      <span></span><span></span><span></span>
    </button>
    <nav class="main-nav" id="main-nav" aria-label="Main navigation">
      <a href="/#services"{active_cls('services')}>Services</a>
      <a href="/#areas"{active_cls('areas')}>Areas</a>
      <a href="/#process"{active_cls('process')}>How it works</a>
      <a href="/#faq"{active_cls('faq')}>FAQs</a>
      <a href="#contact"{active_cls('contact')}>Contact</a>
    </nav>
    <div class="header-cta">{cta_buttons(compact=True, source='header')}</div>
  </div>
</header>'''


def footer() -> str:
    services = "".join(
        f'<li><a href="/services/{e(s["slug"])}/">{e(s["name"])}</a></li>' for s in SERVICES
    )
    areas = "".join(
        f'<li><a href="/areas/{e(a["slug"])}/">{e(a["name"])}</a></li>' for a in AREAS
    )
    phone_line = (
        f'<a href="{e(call_link())}">{e(display_phone())}</a>'
        if CONTACT_READY
        else "Verified phone number to be added before launch"
    )
    return f'''<footer class="site-footer" id="contact">
  <div class="wrap footer-grid">
    <div class="footer-about">
      <p class="footer-brand">{e(BRAND)}</p>
      <p>{e(DISCLOSURE)}</p>
      <p class="footer-contact"><strong>Call:</strong> {phone_line}</p>
      <p class="footer-contact"><strong>WhatsApp:</strong> {e(display_phone())}</p>
    </div>
    <div>
      <h2 class="footer-heading">Services</h2>
      <ul class="footer-links">{services}</ul>
    </div>
    <div>
      <h2 class="footer-heading">Service areas</h2>
      <ul class="footer-links">{areas}</ul>
    </div>
    <div>
      <h2 class="footer-heading">More</h2>
      <ul class="footer-links">
        <li><a href="/privacy/">Privacy notice</a></li>
        <li><a href="/terms/">Service terms</a></li>
        <li><a href="/#faq">FAQs</a></li>
        <li><a href="/sitemap.xml">Sitemap</a></li>
      </ul>
    </div>
  </div>
  <div class="wrap footer-bottom">
    <p>&copy; {date.today().year} {e(BRAND)}. Last reviewed {e(UPDATED)}.</p>
    <p>Diagnosis first. Estimate after diagnosis. Written quote on arrival before work starts.</p>
  </div>
</footer>'''


def mobile_bar() -> str:
    pending = "" if CONTACT_READY else ' aria-disabled="true"'
    cls = "" if CONTACT_READY else " is-disabled"
    return f'''<div class="mobile-bar" role="group" aria-label="Quick contact">
  <a class="btn btn-call btn-sm{cls}" href="{e(call_link())}" data-event="click_to_call" data-source="mobile_bar"{pending}>
    {icon('phone', 'btn-icon')}<span>Call</span>
  </a>
  <a class="btn btn-wa btn-sm{cls}" href="{e(wa_link())}" target="_blank" rel="noopener noreferrer" data-event="whatsapp_click" data-source="mobile_bar"{pending}>
    {icon('wa', 'btn-icon')}<span>WhatsApp</span>
  </a>
</div>'''


def page(
    *,
    path: str,
    title: str,
    description: str,
    body: str,
    schemas: list[str],
    active: str = "",
) -> str:
    canonical = url(path)
    head_extra = "\n".join(schemas)
    analytics_cfg = f'''<script>
window.dataLayer = window.dataLayer || [];
function gtag(){{ dataLayer.push(arguments); }}
window.__RS_GA4__ = "{e(GA4)}";
window.__RS_GTM__ = "{e(GTM)}";
window.__RS_BRAND__ = "{e(BRAND)}";
</script>'''
    banner = ""
    if ANALYTICS_CONFIGURED:
        banner = '''<div class="cookie-banner" id="cookie-banner" role="region" aria-label="Analytics consent" hidden>
  <div class="wrap cookie-inner">
    <p>We use optional analytics to understand which pages help customers enquire. No analytics runs unless you accept.</p>
    <div class="cookie-actions">
      <button type="button" class="btn btn-sm" data-consent="accept">Accept</button>
      <button type="button" class="btn btn-sm btn-ghost" data-consent="decline">Decline</button>
    </div>
  </div>
</div>'''
    prelaunch = ""
    if not CONTACT_READY:
        prelaunch = '''<div class="prelaunch" role="alert"><div class="wrap">
<strong>Pre-launch draft:</strong> add the verified phone and WhatsApp numbers to <code>site.config.json</code>, then run <code>python build.py</code>. Contact buttons are disabled until then.
</div></div>'''
    return f'''<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta name="theme-color" content="#0b1220">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:site_name" content="{e(BRAND)}">
<link rel="canonical" href="{e(canonical)}">
<link rel="stylesheet" href="/assets/css/site.css">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
{analytics_cfg}
{head_extra}
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
{prelaunch}
{header(active)}
{banner}
<main id="main">
{body}
</main>
{footer()}
{mobile_bar()}
<script src="/assets/js/site.js" defer></script>
</body>
</html>
'''


def final_cta(service: str = "", area: str = "") -> str:
    where = f" for {area}" if area else " in Delhi NCR"
    return f'''<section class="section cta-band">
  <div class="wrap cta-inner">
    <div>
      <h2>Ready to describe the fault{where}?</h2>
      <p>Call or send a WhatsApp message with the appliance type and what you observed. We explain the diagnosis and quote process before any work starts.</p>
    </div>
    {cta_buttons(service, area, source='final_cta')}
  </div>
</section>'''


process_steps = [
    ("Tell us the fault", "Call or WhatsApp with the appliance type, brand if you know it, your area and what you observed."),
    ("Diagnosis first", "A technician checks the actual cause. We explain what we found and give an estimate after diagnosis."),
    ("Written quote on arrival", "You receive a written quote for the recommended work. Nothing starts until you approve it."),
    ("Repair and check", "The agreed work is completed and the appliance is checked in front of you before we leave."),
]


def process_section(compact: bool = False) -> str:
    cls = "section process-section" if not compact else "section process-section compact"
    steps = "".join(
        f'<li><span class="step-num">{i}</span><div><h3>{e(t)}</h3><p>{e(d)}</p></div></li>'
        for i, (t, d) in enumerate(process_steps, start=1)
    )
    return f'''<section class="{cls}" id="process"><div class="wrap">
  <h2>How an enquiry works</h2>
  <ol class="steps">{steps}</ol>
</div></section>'''


general_faqs = [
    {"q": "How much will my appliance repair cost?", "a": "We give an estimate after diagnosis. The technician checks the fault, explains the recommended work and shares a written quote on arrival. Work begins only after you approve it. We do not publish price bands because they are not verified."},
    {"q": "Which areas do you cover?", "a": "We accept enquiries in Delhi, Faridabad, Ghaziabad, Gurugram (Gurgaon) and Noida. Share your locality when you enquire so coverage and access can be confirmed."},
    {"q": "Are you authorised by appliance brands?", "a": "No. Renewal Solution is an independent appliance repair service provider and is not authorised by any appliance manufacturer. Brand names are used only to describe the appliances we service."},
    {"q": "Which appliances do you repair?", "a": "We handle four appliance types: AC repair and maintenance, washing machine repair, refrigerator repair and microwave oven repair. Tell us the type and fault when you contact us."},
    {"q": "How do I contact a technician?", "a": "Use the Call or WhatsApp button on any page. Describe the appliance, your area and the symptom. You will receive an explanation of the diagnosis and quote process before any work starts."},
    {"q": "Do you offer a warranty on repairs?", "a": "The scope of the work and the terms that apply are explained in the written quote you receive on arrival, before work starts. We do not make warranty claims on this website that are not confirmed in that quote."},
]


def home_body() -> str:
    services_cards = "".join(
        f'''<article class="service-card">
  <div class="card-icon">{icon(s['icon'])}</div>
  <h3>{e(s['name'])}</h3>
  <p>{e(s['answer'].split('.')[0])}.</p>
  <div class="card-links">
    <a class="text-link" href="/services/{e(s['slug'])}/">See repair details <span aria-hidden="true">&rarr;</span></a>
    <a class="mini-wa" href="{e(wa_link(s['name']))}" target="_blank" rel="noopener noreferrer" data-event="whatsapp_click" data-service="{e(s['name'])}" data-source="service_card" aria-label="WhatsApp enquiry about {e(s['name'])}">{icon('wa')}</a>
  </div>
</article>''' for s in SERVICES
    )
    area_cards = "".join(
        f'''<li><a href="/areas/{e(a['slug'])}/"><strong>{e(a['name'])}</strong><span>Repair enquiries in {e(a['name'])} &rarr;</span></a></li>'''
        for a in AREAS
    )
    return f'''<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="eyebrow">Appliance repair &middot; Delhi NCR</p>
      <h1>Appliance repair without the guesswork.</h1>
      <p class="hero-sub">Tell us what's wrong. We diagnose first, give an estimate after diagnosis and share a written quote on arrival. Work starts only after you approve it.</p>
      {cta_buttons(source='hero')}
      <p class="hero-note">Independent service provider &mdash; not authorised by any appliance manufacturer.</p>
    </div>
    <aside class="hero-panel" aria-label="What to expect">
      <h2>What to expect</h2>
      <ul>
        <li><span>01</span> A clear description of the fault before any part is suggested</li>
        <li><span>02</span> An estimate after diagnosis, not a guessed price online</li>
        <li><span>03</span> A written quote on arrival, before work begins</li>
      </ul>
      <p>Call or WhatsApp. No complicated booking portal.</p>
    </aside>
  </div>
</section>

<section class="trust-strip"><div class="wrap trust-grid">
  <div><strong>Diagnosis first</strong><span>We check the cause before recommending work.</span></div>
  <div><strong>Written quote on arrival</strong><span>You approve the work before it starts.</span></div>
  <div><strong>One number, two ways</strong><span>Call or WhatsApp, whichever suits you.</span></div>
</div></section>

<section class="section" id="services"><div class="wrap">
  <p class="eyebrow">Our four services</p>
  <h2>Choose the appliance that needs attention</h2>
  <p class="lead">Each page explains common faults, what the service checks, simple maintenance steps and direct answers to frequent questions.</p>
  <div class="service-grid">{services_cards}</div>
</div></section>

{process_section()}

<section class="section section-alt" id="areas"><div class="wrap">
  <p class="eyebrow">Service areas</p>
  <h2>Appliance repair across Delhi NCR</h2>
  <p class="lead">Each area page explains local conditions and links to all four repair services. Share your locality when you enquire.</p>
  <ul class="area-grid">{area_cards}</ul>
</div></section>

<section class="section"><div class="wrap narrow">
  <p class="eyebrow">Why this is different</p>
  <h2>A straightforward repair enquiry</h2>
  <div class="value-list">
    <div><h3>No invented price bands</h3><p>Repair cost depends on the diagnosed fault. The estimate comes after diagnosis.</p></div>
    <div><h3>No work before approval</h3><p>A written quote is given on arrival. Work begins only after you agree to it.</p></div>
    <div><h3>No app or portal to learn</h3><p>Call or WhatsApp with the fault. That is the whole enquiry process.</p></div>
  </div>
</div></section>

{enquiry_form()}
{faq_block(general_faqs)}
{final_cta()}'''


def service_body(s: dict) -> str:
    symptoms = "".join(
        f'<div class="info-card"><h3>{e(x["title"])}</h3><p>{e(x["text"])}</p></div>' for x in s["symptoms"]
    )
    work = "".join(
        f'<li><strong>{e(x["title"])}</strong><span>{e(x["text"])}</span></li>' for x in s["work"]
    )
    maintenance = "".join(f"<li>{e(x)}</li>" for x in s["maintenance"])
    area_links = "".join(
        f'<li><a href="/areas/{e(a["slug"])}/">{e(a["name"])}</a></li>' for a in AREAS
    )
    return f'''{breadcrumbs([('Services', '/#services'), (s['name'], f"/services/{s['slug']}/")])}
<section class="page-hero"><div class="wrap narrow">
  <p class="eyebrow">Appliance repair service</p>
  <h1>{e(s['h1'])}</h1>
  <div class="answer-block"><h2>What this service covers</h2><p>{e(s['answer'])}</p></div>
  {cta_buttons(s['name'], source='service_page')}
  <p class="hero-note">Estimate after diagnosis. Written quote on arrival before work starts.</p>
</div></section>

<section class="section"><div class="wrap">
  <p class="eyebrow">Common signs</p>
  <h2>When to enquire about {e(s['short_name'])}</h2>
  <p class="lead">These symptoms have several possible causes. Diagnosis identifies which one applies to your appliance.</p>
  <div class="info-grid">{symptoms}</div>
</div></section>

<section class="section section-alt"><div class="wrap narrow">
  <h2>What the service checks</h2>
  <ul class="check-list">{work}</ul>
</div></section>

<section class="section"><div class="wrap narrow">
  <h2>Simple maintenance that helps</h2>
  <ul class="bullet-list">{maintenance}</ul>
</div></section>

{process_section(compact=True)}

<section class="section section-alt"><div class="wrap narrow">
  <h2>Service areas for {e(s['short_name'])}</h2>
  <p>We accept enquiries for this service in:</p>
  <ul class="inline-links">{area_links}</ul>
</div></section>

{enquiry_form(s['name'])}
{faq_block(s['faqs'], f"{s['short_name']} questions")}
{final_cta(s['name'])}'''


def area_body(a: dict) -> str:
    service_cards = "".join(
        f'''<article class="mini-service">
  <div class="card-icon">{icon(s['icon'])}</div>
  <div><h3><a href="/services/{e(s['slug'])}/">{e(s['name'])}</a></h3><p>{e(s['answer'].split('.')[0])}.</p></div>
</article>''' for s in SERVICES
    )
    notes = "".join(
        f'<div class="info-card"><h3>{e(n["title"])}</h3><p>{e(n["text"])}</p></div>' for n in a["local_notes"]
    )
    other_areas = "".join(
        f'<li><a href="/areas/{e(x["slug"])}/">{e(x["name"])}</a></li>' for x in AREAS if x["slug"] != a["slug"]
    )
    where = a["name"]
    return f'''{breadcrumbs([('Areas', '/#areas'), (where, f"/areas/{a['slug']}/")])}
<section class="page-hero"><div class="wrap narrow">
  <p class="eyebrow">Service area</p>
  <h1>{e(a['h1'])}</h1>
  <div class="answer-block"><h2>Appliance repair in {e(where)}</h2><p>{e(a['answer'])}</p></div>
  {cta_buttons(source='area', area=where)}
  <p class="hero-note">Share your locality, society or landmark when you enquire.</p>
</div></section>

<section class="section"><div class="wrap narrow">
  <p class="lead">{e(a['intro'][0])}</p>
  <p>{e(a['intro'][1])}</p>
</div></section>

<section class="section section-alt"><div class="wrap">
  <h2>Repairs available in {e(where)}</h2>
  <p class="lead">Select a service to see common faults, what the visit checks and service-specific answers.</p>
  <div class="mini-grid">{service_cards}</div>
</div></section>

<section class="section"><div class="wrap">
  <h2>Local notes for {e(where)}</h2>
  <div class="info-grid">{notes}</div>
</div></section>

{process_section(compact=True)}

<section class="section section-alt"><div class="wrap narrow">
  <h2>Other areas we take enquiries from</h2>
  <ul class="inline-links">{other_areas}</ul>
</div></section>

{enquiry_form(area=where)}
{faq_block(a['faqs'], f"Appliance repair in {where}: questions")}
{final_cta(area=where)}'''


def landing_faqs(a: dict, city: dict) -> list[dict]:
    where = a["name"]
    return [
        {
            "q": f"How do appliance repair enquiries work in {where}?",
            "a": f"{city['sub']} Work starts only after you approve the written quote.",
        },
        *a["faqs"],
        *city["extra_faqs"],
    ]


def landing_meta(a: dict) -> tuple[str, str]:
    where = a["name"]
    title = f"Appliance Repair in {where} | AC, Washer, Fridge, Microwave | {BRAND}"
    desc = (
        f"Appliance repair in {where}: AC, washing machine, refrigerator and microwave. "
        "Diagnosis first, estimate after diagnosis, written quote on arrival. Call or WhatsApp."
    )
    return title, desc


def landing_body(a: dict) -> str:
    city = CITY_LANDINGS[a["slug"]]
    where = a["name"]
    label = where.replace(" (Gurgaon)", "")

    service_cards = "".join(
        f'''<article class="mini-service">
  <div class="card-icon">{icon(s['icon'])}</div>
  <div><h3><a href="/services/{e(s['slug'])}/">{e(s['name'])}</a></h3><p>{e(s['answer'].split('.')[0])}.</p></div>
</article>''' for s in SERVICES
    )
    checklist = "".join(f"<li>{e(item)}</li>" for item in city["call_checklist"])
    why_cards = "".join(
        f'<div class="info-card"><h3>{e(item["title"])}</h3><p>{e(item["text"])}</p></div>'
        for item in city["why_call"]
    )
    notes = "".join(
        f'<div class="info-card"><h3>{e(n["title"])}</h3><p>{e(n["text"])}</p></div>' for n in a["local_notes"]
    )
    other_areas = "".join(
        f'<li><a href="/areas/{e(x["slug"])}/">{e(x["name"])}</a></li>' for x in AREAS if x["slug"] != a["slug"]
    )

    return f'''{breadcrumbs([('Areas', '/#areas'), (where, f"/areas/{a['slug']}/")])}
<section class="city-landing-hero" id="main-cta"><div class="wrap city-landing-grid">
  <div>
    <p class="eyebrow">Dedicated {e(label)} repair page</p>
    <h1>{e(city['h1'])}</h1>
    <p class="city-landing-sub">{e(city['sub'])}</p>
    {landing_call_buttons(where)}
  </div>
  <aside class="call-first" aria-labelledby="call-first-heading">
    <h2 id="call-first-heading">Before you call</h2>
    <p>Have these details ready so the fault can be described clearly:</p>
    <ol class="call-checklist">{checklist}</ol>
  </aside>
</div></section>

<section class="city-trust"><div class="wrap trust-grid city-trust-grid">
  <div><strong>Diagnosis first</strong><span>The cause is checked before any part is recommended.</span></div>
  <div><strong>Estimate after diagnosis</strong><span>No guessed price is published online.</span></div>
  <div><strong>Written quote on arrival</strong><span>Work starts only after you approve it.</span></div>
</div></section>

<section class="section quick-answer" id="quick-answer"><div class="wrap narrow">
  <p class="eyebrow">Quick answer</p>
  <h2>Appliance repair in {e(where)}: what happens</h2>
  <p>{e(city['answer'])}</p>
</div></section>

<section class="section section-alt"><div class="wrap narrow">
  <p class="lead">{e(a['intro'][0])}</p>
  <p>{e(a['intro'][1])}</p>
</div></section>

<section class="section"><div class="wrap">
  <p class="eyebrow">Why call from {e(label)}</p>
  <h2>A direct route from fault description to written quote</h2>
  <div class="info-grid why-call">{why_cards}</div>
</div></section>

<section class="section section-alt"><div class="wrap">
  <h2>Repairs available in {e(where)}</h2>
  <p class="lead">Select a service to see common faults, what the visit checks and service-specific answers.</p>
  <div class="mini-grid">{service_cards}</div>
</div></section>

<section class="section"><div class="wrap">
  <h2>Local notes for {e(where)}</h2>
  <div class="info-grid">{notes}</div>
</div></section>

{process_section(compact=True)}

<section class="section section-alt"><div class="wrap narrow">
  <h2>Other areas we take enquiries from</h2>
  <ul class="inline-links">{other_areas}</ul>
</div></section>

{enquiry_form(area=where)}
{faq_block(landing_faqs(a, city), f"Appliance repair in {where}: questions")}
{final_cta(area=where)}'''


def legal_body(kind: str) -> str:
    if kind == "privacy":
        content = f'''<section class="page-hero"><div class="wrap narrow">
  <p class="eyebrow">Website information</p>
  <h1>Privacy notice</h1>
  <p class="lead">This notice explains what this website does with information you enter. It is about the website itself; the terms that apply to a repair job are given in the written quote you receive on arrival.</p>
</div></section>
<section class="section"><div class="wrap narrow prose">
  <h2>What happens when you use the enquiry form</h2>
  <p>The form on this site does not send data to a server. It places the details you type into a prefilled WhatsApp message on your own device. Nothing is sent until you press send in WhatsApp. If you use a Call button, your phone app opens the dialler; this site does not record the call.</p>
  <h2>Analytics</h2>
  <p>Optional analytics is loaded only if you accept the analytics banner. If analytics is not configured or you decline, no analytics script is loaded by this site. A Call or WhatsApp button click is not proof of a conversation or a completed repair.</p>
  <h2>Information you share by phone or WhatsApp</h2>
  <p>Details you choose to send by phone or WhatsApp are handled by your phone provider and WhatsApp, not by this static website. Tell us only what is needed to describe the appliance fault and location.</p>
  <h2>Your choices</h2>
  <p>You can ask what information is held about an enquiry, ask for it to be corrected, or ask for it to be deleted. Until a contact address is published, use the phone or WhatsApp number shown on this site to make the request.</p>
  <h2>Independent provider</h2>
  <p>{e(DISCLOSURE)}</p>
  <p class="muted">Last reviewed: {e(UPDATED)}. This notice is a description of website behaviour, not legal advice.</p>
</div></section>'''
        title = "Privacy notice"
        desc = "How this appliance repair website handles information you enter, and what happens when you call or send a WhatsApp message."
    else:
        content = f'''<section class="page-hero"><div class="wrap narrow">
  <p class="eyebrow">Website information</p>
  <h1>Service terms</h1>
  <p class="lead">This page explains the process published on this website. The binding terms for a specific repair job are the written quote provided on arrival and approved before work starts.</p>
</div></section>
<section class="section"><div class="wrap narrow prose">
  <h2>Scope of service</h2>
  <p>We take enquiries for four appliance types: AC repair and maintenance, washing machine repair, refrigerator repair and microwave oven repair. Enquiries are accepted for Delhi, Faridabad, Ghaziabad, Gurugram (Gurgaon) and Noida.</p>
  <h2>Diagnosis and quote</h2>
  <p>The estimate is given after diagnosis. A written quote is provided on arrival and work begins only after you approve it. This website does not publish fixed prices or price bands, and it does not promise a specific arrival time.</p>
  <h2>Independent status</h2>
  <p>{e(DISCLOSURE)}</p>
  <h2>What this site does not promise</h2>
  <p>This website does not promise a quote before a technician has diagnosed the fault, a response time, or a completed repair. Any term that applies to your job will be stated in the written quote you approve.</p>
  <p class="muted">Last reviewed: {e(UPDATED)}. This page is a description of process, not legal advice.</p>
</div></section>'''
        title = "Service terms"
        desc = "Process terms for appliance repair enquiries in Delhi NCR: diagnosis first, estimate after diagnosis and a written quote on arrival before work."
    return title, desc, content


def not_found_body() -> str:
    return '''<section class="page-hero"><div class="wrap narrow">
  <p class="eyebrow">404</p>
  <h1>That page is not here</h1>
  <p class="lead">The page may have moved. Use the links below to find the repair service or service area you need.</p>
  <p><a class="text-link" href="/">Back to the homepage &rarr;</a></p>
</div></section>'''


def write_file(rel: str, content: str) -> None:
    target = OUT / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def build() -> None:
    if OUT.exists():
        marker = OUT / ".generated-by-build.py"
        if not marker.exists():
            raise SystemExit(f"{OUT} exists but was not generated by build.py — refusing to overwrite.")
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    write_file(".generated-by-build.py", "Generated by build.py — do not edit files in this directory.\n")

    shared_schemas = [business_schema()]
    home_faq_schema = schema_faq(general_faqs, SITE_URL)

    write_file(
        "index.html",
        page(
            path="/",
            title=f"{BRAND} | Appliance Repair in Delhi NCR",
            description="Appliance repair in Delhi NCR for ACs, washing machines, refrigerators and microwave ovens. Diagnosis first, estimate after diagnosis and a written quote on arrival before work starts. Call or WhatsApp.",
            body=home_body(),
            schemas=[
                *shared_schemas,
                ld({"@context": "https://schema.org", "@type": "WebSite", "@id": f"{SITE_URL}/#website", "name": BRAND, "url": SITE_URL}),
                home_faq_schema,
            ],
        ),
    )

    for s in SERVICES:
        p = f"/services/{s['slug']}/"
        write_file(
            f"services/{s['slug']}/index.html",
            page(
                path=p,
                title=s["title"],
                description=s["meta"],
                body=service_body(s),
                schemas=[
                    *shared_schemas,
                    service_schema(s),
                    breadcrumb_schema([("Services", "/#services"), (s["name"], p)], url(p)),
                    schema_faq(s["faqs"], url(p)),
                ],
                active="services",
            ),
        )

    for a in AREAS:
        p = f"/areas/{a['slug']}/"
        is_landing = a["slug"] in CITY_LANDINGS
        title, description = landing_meta(a) if is_landing else (a["title"], a["meta"])
        body = landing_body(a) if is_landing else area_body(a)
        schemas = [
            *shared_schemas,
            breadcrumb_schema([("Areas", "/#areas"), (a["name"], p)], url(p)),
            schema_faq(landing_faqs(a, CITY_LANDINGS[a["slug"]]) if is_landing else a["faqs"], url(p)),
        ]
        if is_landing:
            schemas.append(city_service_schema(a, CITY_LANDINGS[a["slug"]], url(p)))
        write_file(
            f"areas/{a['slug']}/index.html",
            page(
                path=p,
                title=title,
                description=description,
                body=body,
                schemas=schemas,
                active="areas",
            ),
        )

    for kind in ("privacy", "terms"):
        title, desc, body = legal_body(kind)
        p = f"/{kind}/"
        write_file(
            f"{kind}/index.html",
            page(path=p, title=f"{title} | {BRAND}", description=desc, body=body, schemas=shared_schemas),
        )

    write_file(
        "404.html",
        page(
            path="/404.html",
            title=f"Page not found | {BRAND}",
            description="The requested page was not found.",
            body=not_found_body(),
            schemas=shared_schemas,
        ),
    )

    assets = ROOT / "assets"
    shutil.copytree(assets, OUT / "assets")

    routes = ["/"] + [f"/services/{s['slug']}/" for s in SERVICES] + [f"/areas/{a['slug']}/" for a in AREAS] + ["/privacy/", "/terms/"]
    urls = "\n".join(f"<url><loc>{e(url(r))}</loc><lastmod>{e(UPDATED)}</lastmod></url>" for r in routes)
    write_file("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')

    robots = f'''# {BRAND} — robots.txt
# Search and AI-search crawlers are explicitly allowed. The wildcard rule also
# allows other crawlers; change that only after a licensing decision.
User-agent: Googlebot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: *
Allow: /

Sitemap: {SITE_URL}/sitemap.xml
'''
    write_file("robots.txt", robots)

    domain = urlparse(SITE_URL).netloc
    write_file("CNAME", f"{domain}\n")

    llms = f'''# {BRAND}
> Independent appliance repair service for ACs, washing machines, refrigerators and microwave ovens in Delhi NCR. Diagnosis first, estimate after diagnosis, written quote on arrival before work starts.

## Services
''' + "\n".join(f"- [{s['name']}]({url('/services/' + s['slug'] + '/')}): {s['answer']}" for s in SERVICES) + '''

## Service areas
''' + "\n".join(f"- [{a['name']}]({url('/areas/' + a['slug'] + '/')}): {a['answer']}" for a in AREAS) + '''

## City landing pages
''' + "\n".join(
    f"- [{CITY_LANDINGS[s]['h1']}]({url('/areas/' + s + '/')}): {CITY_LANDINGS[s]['answer']}"
    for s in LANDING_SLUGS
) + f'''

## Key facts
- Independent service provider; not authorised by any appliance manufacturer.
- Four appliance types only: AC, washing machine, refrigerator, microwave oven.
- Service areas: {', '.join(a['name'] for a in AREAS)}.
- Estimate after diagnosis; written quote on arrival before work starts.
- Contact by phone or WhatsApp from any page.

Last reviewed: {UPDATED}
'''
    write_file("llms.txt", llms)

    if not CONTACT_READY:
        write_file(
            "PRELAUNCH.md",
            "# Pre-launch draft\n\nContact buttons are disabled because `site.config.json` does not contain a verified Indian mobile number in E.164 format (for example `+919876543210`) for both `phone` and `whatsapp`.\n\n1. Add the verified number to `site.config.json`.\n2. Run `python build.py` again.\n3. Confirm the number matches Google Business Profile and every citation.\n\nDo not publish or spend on ads until this file is removed by a successful build.\n",
        )

    generated = len(list(OUT.rglob("index.html"))) + 3
    print(f"Generated {generated} pages in {OUT}")
    print(f"Contact ready: {'YES' if CONTACT_READY else 'NO — see site/PRELAUNCH.md'}")
    print(f"Analytics configured: {'YES' if ANALYTICS_CONFIGURED else 'NO — no analytics scripts load'}")


if __name__ == "__main__":
    build()
