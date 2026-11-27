# Renewal Solution — Four-Service Fix Plan

**Date:** 2026-11-26
**Status:** MODIFIED — gated pilot approved pending Gate 7
**Source:** Board memo `C:\Users\Admin\.claude\boardroom\2026-11-26-renewal-solution-lead-gen.md`
**Scope decision:** Keep all four services (AC Repair & Maintenance, Washing Machine Repair, Refrigerator Repair, Microwave Oven Repair). Narrow the *promise and proof*, not the service list.

---

## Bottom line

Keeping all four services is fine. The CMO's "pick one narrow NCR job" means narrow the **ICP and the promise**, not the catalogue. A tenant's AC, washing machine, fridge and microwave all need the same thing: a named technician, a fixed quote, and proof for the landlord. That one promise carries four services.

What must be killed: the **20 thin promises** (4 services × 5 cities), the generic "homeowners and tenants" ICP, and the ₹1,000/day spend — not a single service.

---

## 1. Fix the position — stop selling "appliance repair in NCR"

**Competitive alternatives (Dunford step 1):** brand authorised service centres · local repairmen via Justdial/Sulekha · cityrepairs / appliancespro-style sites · the landlord's "engineer."

### Positioning statement

> **FOR** tenants in rented NCR flats with a broken appliance
> **WHO** need it fixed fast without a surprise bill and need proof they can show their landlord
> **THE** Renewal Solution **IS** a tenant-ready appliance repair service
> **THAT** sends a named technician with a fixed quote before dispatch and an invoice within 24 hours
> **UNLIKE** the ten incumbents who promise "doorstep repair" with no name, no price and no paper trail
> **OUR** service publishes the technician, the price band and a 90-day labour warranty before you call.

### Messaging hierarchy (identical across all four services)

| Level | Copy |
|---|---|
| Headline | Appliance repair with a name, a price and an invoice. |
| Subhead | Named technician. Fixed quote before he leaves. 90-day labour warranty. Invoice in 24 hours. |
| Benefits | No surprise bill · Someone accountable by name · Proof for your landlord/expense claim |
| Features | 4 services (AC, washing machine, refrigerator, microwave) · Noida + Gurugram first |
| Proof | Named technician photos · real quotes · genuine reviews · sample invoice |

This differentiates all four services at once. No service needs dropping.

---

## 2. Fix the trust stack (before any rupee of ads)

Sequence matters. Do it in this order.

1. **Replace the flagged phone.** Stop using `09315481933`. Get **one owned number** (Twilio/VoIP with a local area code), verify it, and use that same number on the site, GBP, ads, and every citation. Appeal the flag in parallel, but do not wait for it.
2. **GBP rebuild:**
   - **Description:** rewrite to the four services *including microwave*, **remove deep freezer**, keyword in first sentence, no "best/#1/guaranteed," add *"Independent service provider — not authorised by any appliance manufacturer."*
   - **Website field:** live URL with `?utm_source=gmb`
   - **Opening date:** add it
   - **Hours:** replace "Open 24 hours + Closed Wednesday" with **real dispatch hours** (e.g. Mon–Sun 8am–9pm) — SLA must match
   - **Services section:** all four, 150–300 words each, with price bands
   - **Photos:** logo + cover + 10 real job photos; one post/week; seed 5–10 Q&As; respond to 100% of reviews
3. **NAP consistency:** one exact name / phone / service areas across GBP, site footer, Apple Maps, Bing Places, Justdial, Facebook. Run `nap_checker.py` from the local-seo-manager skill.
4. **Site:** move DNS off the GoDaddy parking IPs to a real origin behind Cloudflare, TLS on, uptime alert on.
5. **Architecture — the key fix for "20 thin promises":** build **homepage + 4 service pages + 5 area pages = 10 pages**. Do **not** build 4×5 = 20 service-city combinations at MVP. Each area page carries real local detail (landmarks, cross-streets, typical faults in that area) and links to all four service pages. Hub-and-spoke, not a grid.
6. **Schema:** `HomeAndConstructionBusiness` on homepage and area pages, `Service` ×4, `FAQPage`. NAP in footer exactly matching GBP.

---

## 3. Fix capacity and proof

| Item | Commitment |
|---|---|
| People | **One named dispatcher** + 1–2 named technicians + one backup per cluster |
| Coverage | **15 km radius**, **max 3 jobs/technician/day** |
| SLA | Answer in <60s · 3 attempts within 10 minutes · auto-WhatsApp within 2 minutes on miss |
| Proof before ads | Named technician photos · fixed-quote policy · 90-day labour warranty · sample invoice · **5–10 genuine reviews** from real jobs |
| Compliance | "Independent, not authorised by any brand" on site + GBP + ads · DPDP notice + consent at enquiry · technician background check + insurance |

> **Do not invent price bands.** The board's ₹465 contribution and ₹151 CPQL were assumptions, not facts. Measure real contribution per completed job before gating on them.

---

## 4. Keep all four services, but concentrate the spend

| Service | On site? | Ads now (Nov)? | Why |
|---|---|---|---|
| Washing Machine | Yes | **Yes — lead** | Year-round breakdowns, urgent, good ticket |
| Refrigerator | Yes | **Yes** | Year-round, urgent (food spoilage) |
| AC Repair & Maintenance | Yes | No / minimal | Off-season in November; ramp March–May |
| Microwave Oven | Yes | No / minimal | Low ticket, low volume — SEO/AEO/GEO only |

**Pilot:** 2 cities (Noida + Gurugram), ₹300–700/day, 14–30 days, hard cap ₹3,500–9,000. Exact/phrase match only, geo-target those two cities, negative keywords for `course / jobs / why not cooling / gas rate / DIY / free`. Count **answered calls** (CallRail DNI + answer detection) and WhatsApp replies as conversions — not clicks.

---

## 5. Seven-day sequence

| Day | Action | Done when |
|---|---|---|
| 1 | New owned number live; DNS off parking IPs; site up with one working call + WhatsApp loop | A click reaches a human who answers |
| 2 | GBP: description, four services, hours, website, opening date, "independent" disclosure | No contradictions with the site |
| 3 | NAP consistency across six properties; LocalBusiness + Service + FAQ schema | One phone number everywhere |
| 4 | Name dispatcher + technicians; publish 15 km / 3-jobs policy and SLA | Coverage map written down |
| 5 | Publish four service pages + five area pages; fixed quotes, 90-day warranty, sample invoice | 10 pages, no duplicates |
| 6 | Run 5–10 real jobs; collect reviews + consented records in first-party CRM | First reviews live |
| 7 | **Gate 7:** all green → start capped pilot. Any red → no spend | Written sign-off |

---

## 6. Stop doing immediately

- ❌ ₹1,000/day until the pilot passes
- ❌ "Homeowners and tenants" as an ICP
- ❌ 20 service-city pages
- ❌ "Open 24 hours" / "Closed Wednesday" / deep freezer vs microwave contradictions
- ❌ Any claim of "best," "guaranteed," "fastest," or a warranty you cannot honour

---

## 7. Open inputs (founder only)

1. Solo operator or technician roster?
2. Real fourth service — microwave or deep freezer? (This plan locks **microwave**.)
3. Is ₹1,000/day capped, and what is the runway?

---

## Gate 7 pass/fail checklist

- [ ] Owned, verified phone live and identical everywhere
- [ ] Site on real origin with TLS + uptime alert; call + WhatsApp loop tested end to end
- [ ] GBP description / services / hours / website / opening date / disclosure all consistent with site
- [ ] NAP identical across GBP, site, Apple Maps, Bing Places, Justdial, Facebook
- [ ] 10 pages live (4 service + 5 area + homepage), no duplicate city-service combos
- [ ] Named dispatcher + named technicians + backup; 15 km / 3-jobs policy published
- [ ] Fixed quote, 90-day warranty, sample invoice published
- [ ] 5–10 genuine reviews live; first-party CRM capturing consented records
- [ ] Real contribution per completed job measured (not assumed)
- [ ] Written founder sign-off to release the capped pilot budget
