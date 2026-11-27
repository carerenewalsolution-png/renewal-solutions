# Renewal Solution — static lead-generation website

A mobile-first, server-rendered static website for four appliance repair services across five Delhi NCR areas. It is designed for search, answer and generative engines, and for one action: connect a customer to a technician by phone or WhatsApp.

**Current status: contact-ready build.** `site.config.json` contains the verified phone/WhatsApp number, `tel:` and `wa.me` links are live, and `site/PRELAUNCH.md` is absent. Publishing and ad spend still require the independent proof gates below.

---

## What is generated

| Route | Purpose |
|---|---|
| `/` | Homepage: services, areas, process, enquiry form, FAQs |
| `/services/<slug>/` | Four service pages (AC, washing machine, refrigerator, microwave oven) |
| `/areas/<slug>/` | Five area pages; Noida, Gurugram/Gurgaon, Faridabad and Ghaziabad are dedicated call-first city landing pages, Delhi remains a standard area page |
| `/privacy/`, `/terms/` | Website privacy notice and process terms |
| `/404.html` | Not-found page |
| `/sitemap.xml`, `/robots.txt`, `/llms.txt` | Discovery files for search and AI crawlers |
| `/assets/` | CSS, progressive-enhancement JS and favicon |

Every page is plain HTML with inline JSON-LD (`HomeAndConstructionBusiness`, `WebSite`, `Service`, `FAQPage`, `BreadcrumbList`). Nothing depends on client-side rendering for content to appear.

---

## Build and validate

Requires Python 3.9 or newer. No third-party packages.

```powershell
python build.py
python validate.py
```

Expected result with the current verified contact details:

```text
Contact ready: YES
Analytics configured: NO — no analytics scripts load
PASS — structure, links, schema, sitemap and copy gates OK.
```

Local preview:

```powershell
python -m http.server 8000 --directory site
```

Open `http://localhost:8000/`.

---

## Source of truth

Edit source files only. Never hand-edit `site/`; a rebuild deletes and regenerates it.

| File | What it controls |
|---|---|
| `site.config.json` | Brand, domain, phone, WhatsApp, analytics IDs, disclosure, review date |
| `content/services.json` | Service names, titles, meta descriptions, answers, symptoms, checks, maintenance and FAQs |
| `content/areas.json` | Area names, titles, meta descriptions, answers, local notes and FAQs |
| `content/city-landing.json` | Dedicated Noida, Gurugram/Gurgaon, Faridabad and Ghaziabad landing-page copy, pre-call checklists and extra FAQs |
| `assets/css/site.css` | All styling |
| `assets/js/site.js` | Menu toggle, consent gate, analytics events, WhatsApp form handler |
| `build.py` | Page templates, schema, sitemap, robots.txt, llms.txt |
| `validate.py` | Deterministic launch gates |

After any edit:

```powershell
python build.py
python validate.py
```

Then deploy the contents of `site/`.

---

## Configuration fields

```json
{
  "brand": "Renewal Solution",
  "site_url": "https://renewalsolution.in",
  "phone": "+919876543210",
  "whatsapp": "+919876543210",
  "phone_display": "+91 98765 43210",
  "whatsapp_display": "+91 98765 43210",
  "ga4_measurement_id": "",
  "gtm_container_id": "",
  "privacy_contact": "",
  "last_updated": "2026-11-27"
}
```

- `phone` and `whatsapp` must be verified Indian mobile numbers in E.164 format, e.g. `+919876543210`. The same number may be used for both.
- Do **not** enter any number flagged in Google Business Profile for misrepresentation, including the number recorded in the board memo. `validate.py` rejects it.
- `phone_display` / `whatsapp_display` are optional display formats. Blank means the E.164 value is shown.
- `site_url` must match the live HTTPS canonical domain exactly, with no trailing slash.
- `last_updated` should be changed when public facts change.
- `coverage_confirmed` records the founder's confirmation that all five areas have technician coverage; the pages state coverage accordingly.

When `phone` and `whatsapp` are both valid:

- `tel:` and `https://wa.me/...` links become live on every page.
- `site/PRELAUNCH.md` is no longer written.
- The enquiry form opens WhatsApp with a prefilled message; nothing is sent until the visitor presses send.

---

## City landing pages

Noida, Gurugram/Gurgaon, Faridabad and Ghaziabad use dedicated call-first landing content on their existing `/areas/<slug>/` URLs. No duplicate city URLs are generated, so existing links and canonicals stay intact.

Each landing page includes:

- A unique H1, local subheading and crawlable quick-answer block.
- A large primary `tel:` button in the hero, with WhatsApp as the secondary action.
- A pre-call checklist so the caller can describe the fault immediately.
- City-specific reasons to call, local notes, service links and extra FAQs.
- `Service` schema scoped to that city, `FAQPage` schema with the quick-answer question, breadcrumbs and standard business schema.
- Tracking hooks: `click_to_call`, `whatsapp_click` and `enquiry_form_submit`, with `data-source="city_landing_hero"` on the hero buttons.

`validate.py` checks the four landing routes, hero markup, quick-answer block, pre-call checklist, FAQ schema, city-level schema and word depth.

---

## Copy rules (do not break these)

Allowed, proof-safe wording:

- “Estimate after diagnosis.”
- “Written quote on arrival, before work starts.”
- “Work begins only after you approve it.”
- “Independent service provider — not authorised by any appliance manufacturer.”

Do not publish:

- Price bands or fixed prices.
- Review, rating, testimonial or completed-job counts.
- Warranty, insurance, speed, arrival-time or “best/fastest/guaranteed” claims.
- The phrase `fixed quote before dispatch`, or any promise of a quote before diagnosis.
- Any number flagged by Google Business Profile.
- Services not in the four-service catalogue (for example deep freezer), or areas outside the five listed.

`validate.py` checks the generated pages for the main forbidden phrases, the flagged number, one H1 per page, one canonical, one meta description, valid JSON-LD, internal links, area/landing-page depth, city landing markup, sitemap count and contact-link state.

---

## Analytics and events

`ga4_measurement_id` and `gtm_container_id` are blank by default, so **no analytics script loads**. If either is set:

- A consent banner appears.
- Analytics loads only after the visitor accepts.
- Decline prevents loading.
- These events are pushed to `dataLayer`: `click_to_call`, `whatsapp_click`, `enquiry_form_submit`.
- Payloads include `page_path`, `source`, `service`, `area` and `consent_state`.

A click event is a proxy only. It is not proof of a connected call, a conversation, a quote or a completed job. Offline conversion import is a deployment task, described in `DEPLOYMENT-CHECKLIST.md`.

---

## Launch gates

This repository builds a website; it does not satisfy the independent proof gates.

- `renewal-fix-plan.md` contains the approved positioning and page architecture.
- The board memo and proof plan live in `C:\Users\Admin\.claude\boardroom\`.
- Gate 7-R requires signed boxes P0–P14, with **P14 closed by an independent Operations Auditor**, before any ad spend is authorised.
- Current spend authorisation is ₹0.

See `DEPLOYMENT-CHECKLIST.md` for the publish and measurement checklist.
