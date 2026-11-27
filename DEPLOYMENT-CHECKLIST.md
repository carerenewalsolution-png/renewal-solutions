# Deployment checklist — Renewal Solution

Use this before publishing `renewalsolution.in` and before any ad spend.

**Current state:** contact-ready build. Phone/WhatsApp are configured, buttons are live, `site/PRELAUNCH.md` is absent, and no analytics scripts load. Ad spend authorisation is still ₹0 pending independent proof sign-off.

---

## 1. Contact readiness — blocking

- [x] Founder supplies a **verified, owned** Indian mobile number in E.164 format: `+919876543210`.
- [x] The same number is used for `phone` and `whatsapp`.
- [x] The number is **not** the one flagged in Google Business Profile for misrepresentation, and `validate.py` rejects the flagged number.
- [x] The number is entered in both `phone` and `whatsapp` in `site.config.json`.
- [x] Human-readable formats are added to `phone_display` / `whatsapp_display`.
- [x] Run `python build.py`.
- [x] Confirm `site/PRELAUNCH.md` is **absent**.
- [x] Run `python validate.py` and get `PASS`.
- [x] Open a generated page and confirm `tel:` and `https://wa.me/` links are present and the buttons are no longer disabled.
- [ ] Test click-to-call on a real phone.
- [ ] Test the enquiry form: it must open WhatsApp with the prefilled message, and must not send until the visitor presses send.
- [ ] Confirm a named human answers calls and replies to WhatsApp during the hours you intend to advertise.

---

## 2. Facts, claims and legal — blocking

- [ ] Four services only: AC Repair & Maintenance, Washing Machine Repair, Refrigerator Repair, Microwave Oven Repair.
- [ ] Five areas only: Delhi, Faridabad, Ghaziabad, Gurugram (Gurgaon), Noida.
- [ ] No deep freezer, gas-charging-only, compressor-only or other unlisted service appears on the site, GBP or ads.
- [ ] No published price bands, fixed prices, review counts, testimonials, warranty promises, speed claims, arrival windows or “best/fastest/guaranteed” language.
- [ ] Public wording stays: **estimate after diagnosis**, **written quote on arrival**, **work starts only after approval**.
- [ ] The independent-provider disclosure is visible in the footer, privacy notice, terms and GBP description.
- [ ] Privacy notice and service terms are published and match actual behaviour.
- [ ] The entity name, GSTIN, invoicing owner and settlement account are defined; GST invoices are issued in Renewal Solution's name.
- [ ] Technician agreements, identity verification and in-home damage/liability insurance are in place and independently verified where required.
- [ ] Counsel pre-flight (proof-plan box P12) is signed if it is still a gate in your execution plan.

---

## 3. Google Business Profile and NAP consistency — blocking

- [ ] Replace the flagged phone with the verified owned number.
- [ ] Set the website field to `https://renewalsolution.in`.
- [ ] Add the opening date.
- [ ] Correct hours so they match real answer/reply coverage. Do not publish “Open 24 hours” unless a named human genuinely answers around the clock.
- [ ] Align GBP services with the four-service catalogue.
- [ ] Remove or correct any GBP service/category that contradicts the website (for example deep freezer).
- [ ] Add the independent, not-authorised disclosure to the GBP description.
- [ ] Rebuild citations/directories with the exact same name, phone and address pattern used on the site and GBP.
- [ ] Record a dated NAP check with the verifier's name.

---

## 4. Build and deploy

```powershell
python build.py
python validate.py
```

- [ ] Validation prints `PASS`.
- [ ] Upload the **contents of `site/`**, not the source root, to the static host.
- [ ] HTTPS is enforced; HTTP redirects to `https://renewalsolution.in`.
- [ ] One canonical hostname only: `www` → apex or apex → `www`, consistently. The canonical tags in the generated HTML use `https://renewalsolution.in`.
- [ ] Clean URLs serve the directory indexes: `/services/ac-repair/` etc.
- [ ] Trailing-slash behaviour is consistent with the canonical tags.
- [ ] `/404.html` is mapped as the custom 404 response.
- [ ] `/sitemap.xml`, `/robots.txt`, `/llms.txt` and `/assets/` return `200`.
- [ ] Brotli/gzip and long-lived cache headers are enabled for hashed/static assets where applicable.
- [ ] DNS TTL was lowered before cutover and a dated rollback procedure exists.
- [ ] A dated staging restore/backup check has been performed.

---

## 5. Post-deploy verification

- [ ] Homepage, all four service pages and all five area pages return `200` with one H1 each.
- [ ] `/areas/noida/`, `/areas/gurugram/`, `/areas/faridabad/` and `/areas/ghaziabad/` each show the call-first hero: large `tel:` button, pre-call checklist, quick answer and city-specific FAQs.
- [ ] Canonical URL on each page matches its live URL.
- [ ] Meta description is unique and present on each page.
- [ ] JSON-LD parses without errors; business `@id`, `telephone`, `areaServed` and FAQ markup are present.
- [ ] Mobile sticky Call/WhatsApp bar is visible and does not cover form fields or the last FAQ.
- [ ] Tap targets are comfortably thumb-sized; text is readable without zoom.
- [ ] Menu toggle works with mouse and keyboard; `aria-expanded` changes.
- [ ] Skip link works.
- [ ] Enquiry form validation works on a phone.
- [ ] No page shows the pre-launch banner or “Verified number to be added”.
- [ ] No forbidden phrase or flagged number appears in rendered HTML.

---

## 6. Search and AI crawler setup

- [ ] Submit `https://renewalsolution.in/sitemap.xml` in Google Search Console.
- [ ] Use URL Inspection on the homepage and request indexing.
- [ ] Check Coverage/Pages after a few days for accidental `noindex`, redirects or 404s.
- [ ] Submit the same sitemap to Bing Webmaster Tools.
- [ ] `robots.txt` explicitly allows `Googlebot`, `OAI-SearchBot`, `Claude-SearchBot` and `PerplexityBot`.
- [ ] Confirm server access logs show those crawlers fetching pages, not being blocked by WAF/rate limits.
- [ ] Compare live copy with `llms.txt`; update `last_updated` whenever facts change.
- [ ] After roughly 28 days of field data, check CrUX/Core Web Vitals targets: p75 LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1, TTFB ≤ 800 ms. Lab-only scores are not sufficient.

---

## 7. Analytics and conversion measurement

- [ ] `ga4_measurement_id` and/or `gtm_container_id` added to `site.config.json` only if you will actually use them.
- [ ] Rebuild and deploy after adding IDs.
- [ ] Consent banner appears for first-time visitors.
- [ ] Decline: no Google analytics request is made.
- [ ] Accept: GA4/GTM loads and a test pageview appears in real time.
- [ ] `click_to_call`, `whatsapp_click` and `enquiry_form_submit` appear in `dataLayer` with source/service/area fields.
- [ ] Calls are answered by a named human and logged with a call ID.
- [ ] WhatsApp replies come from a human, not an unapproved automated responder.
- [ ] `gclid → call_id → job_id → GST invoice → settled payment` join is tested with real, non-test jobs.
- [ ] Offline conversions are imported only for consented, settled jobs; test/self-sent numbers are excluded.
- [ ] Click events are never counted as proof of a conversation or completed repair.

---

## 8. Gate 7-R and ad spend — blocking

- [ ] Remember: this build is not proof. It does not close P4, P6, P9 or P14.
- [ ] Proof-plan boxes P0–P13 are GREEN with dated, re-fetchable artifacts and no `void_flag`.
- [ ] P14 closure record is signed by an **independent Operations Auditor**, not the founder, spender, dispatcher, technician or agency.
- [ ] No founder/spender self-certification, backdated evidence, template artifact or projected number is accepted.
- [ ] Only then may the capped pilot be considered: washing machine × Noida, ₹300/day × 14 days, ₹4,200 combined cap as recorded in the proof plan.
- [ ] Log demand, conversion and fulfilment experiments separately with their own pre-registered kill thresholds.
- [ ] If any box FAILs or is VOID, spend stays at ₹0.

---

## 9. Sign-off

| Check | Verifier name | Date | Result |
|---|---|---|---|
| Contact links live and human answers | | | |
| NAP matches GBP and citations | | | |
| Claims and disclosure reviewed | | | |
| Build + validation PASS | | | |
| Deploy + post-deploy checks PASS | | | |
| Analytics consent and events tested | | | |
| Gate 7-R P14 signed | | | |

Do not publish a green tick in this table without a named verifier and a date.
