# Einvoicer — Contradiction & DD Risk Audit (einvoicers.de)
**Date:** 2026-12-19  
**Purpose:** Flag every item that is drafted vs. deployed vs. unverified on einvoicers.de, and identify contradictions that would fail a buyer's legal/IP spot check.  
**Project:** einvoicers.de — client-side EU e-invoice generator (ZUGFeRD / Factur-X, XRechnung, Peppol BIS). Static site, no server, no Polsia, no BetterAuth, no Mollie checkout, no customer data stored.

---

## Section 1: Deployed vs. Drafted Status

| Item | Status | Deployed? | Evidence |
|------|--------|-----------|----------|
| hreflang self-reference on /de/ | Drafted (Part 1c) | **NO** | de/index.html line 24 points hreflang=de to English URL |
| Titles ≤60 chars | Drafted (Part 1a) | **NO** | / ~84 chars, /de/ ~70 chars, /app.html ~79 chars (all >60) |
| Meta ≤155 chars | Drafted (Part 1b) | **NO** | / ~174 chars, /de/ ~170 chars (both >155) |
| lang attribute correct | Deployed (Part 4) | **YES** | index.html lang="en", de/index.html lang="de", app.html lang="en" |
| No server-side retention claim | Deployed (Part 2) | **YES** | Client-side only; no "Archiv für X Jahre" service claim |
| Pricing model consistent | Deployed (Part 3) | **YES** | Free €0 / Pro €39/year / agencies on request — no contradiction |
| /e-rechnung-agenturen, /e-rechnung-alternativen | N/A (Part 5) | **NO** | Not part of einvoicers.de; no such routes planned |

**Duplicate work risk:** None — this is the first einvoicers.de release queue. No prior batch submitted.

---

## Section 2: Contradictions Caught (Legal/IP Spot Check Risks)

### C1: llms.txt DATEV-CSV claim — N/A for einvoicers.de
**Location:** N/A — einvoicers.de has no llms.txt and no DATEV-CSV export.  
**Reason:** einvoicers.de is a client-side generator with no server-side export features. DATEV-CSV is a KiteLedger (kiteledger.de) feature, not einvoicer.  
**Risk:** None.  
**Fix:** None needed. Flag as unverified third-party claim if any buyer-facing doc mentions DATEV-CSV for einvoicer.

### C2: Homepage "Archiv für 8 Jahre" — N/A for einvoicers.de
**Location:** N/A — einvoicers.de homepage makes no archive/retention claim.  
**Reason:** einvoicers.de processes everything in-browser; nothing is stored server-side. The German mandate page `de/e-rechnungspflicht.html` mentions 8-year XML retention (GoBD) as a legal obligation for customers, not as an einvoicer service feature.  
**Risk:** None.  
**Fix:** None needed.

### C3: Pricing page subscription vs one-time — N/A for einvoicers.de
**Location:** N/A — einvoicers.de pricing is consistently subscription-based (Free €0 / Pro €39/year / agencies on request).  
**Reason:** No contradiction exists on einvoicers.de. The one-time-pack model (0,90 € / 4,90 € / 9,90 € / 19,90 €) is KiteLedger's model at kiteledger.de, not einvoicer's.  
**Risk:** None.  
**Fix:** None needed.

### C4: lang="de" on English pages — N/A for einvoicers.de
**Location:** N/A — einvoicers.de has one English page (`/`, lang="en") and one German page (`/de/`, lang="de"), both correct.  
**Reason:** The `lang="de"` on `/en/*` pages was a KiteLedger issue. einvoicers.de uses separate de/ and fr/ subdirectories with correct lang attributes.  
**Risk:** None.  
**Fix:** None needed.

### C5: Titles >60 chars and meta >155 chars
**Location:** `/` (index.html), `/de/` (de/index.html), `/app.html`  
**Live:** index.html title ~84 chars (>60), meta ~174 chars (>155); de/index.html title ~70 chars (>60), meta ~170 chars (>155); app.html title ~79 chars (>60)  
**Risk:** SEO truncation in search results; minor DD flag for attention to detail.  
**Fix:** Release queue Part 1a/1b — shorten titles and meta descriptions.

### C6: Missing routes /e-rechnung-agenturen and /e-rechnung-alternativen — N/A for einvoicers.de
**Location:** N/A — these are KiteLedger route names, not einvoicer routes.  
**Reason:** einvoicers.de does not have or plan these routes.  
**Risk:** None.  
**Fix:** None needed.

---

## Section 3: Test Harness Status

einvoicers.de has **no converter test harness** in this workspace. The KiteLedger test harness (`X/converter-test-harness/harness.py`, 120/120 pass) is a KiteLedger artifact and is **not applicable** to einvoicers.de, which generates e-invoices from user-entered data (not PDF extraction). No mock-vs-live separation needed for einvoicer extraction logic.

---

## Section 4: Known DD Risks (Buyer Questions)

| Risk | Severity | Mitigation |
|------|----------|------------|
| No revenue ($0) | High | einvoicers.de is free + Pro license key; no checkout integrated yet |
| Single founder | High | Clean static HTML/JS codebase, easy to hand off |
| No Polsia dependency | None | Self-hosted static site (GitHub Pages), portable to any static host |
| No payment processor | None | No Mollie/Stripe on einvoicers.de; Pro via license key only |
| No customer reviews | Medium | Early users can provide testimonials post-acquisition |
| SEO tags too long (C5) | Low | Fix in Part 1 of release queue |
| hreflang self-reference bug | Low | Fix in Part 1c of release queue |

---

## Section 5: Recommended Deployment Sequence

**Release 1 (earliest):**
1. Part 1a: Titles ≤60 chars (3 pages)
2. Part 1b: Meta ≤155 chars (2 pages)
3. Part 1c: hreflang self-reference fix on /de/

**Later releases:** SEO content pages, JSON-LD schema, industry landing pages (branchen/ already exist).

**Already correct (do not change):** lang attributes, no retention claim, consistent subscription pricing, no /e-rechnung-agenturen or /e-rechnung-alternativen routes.

---

## Section 6: Mollie Reference Reconciliation

Mollie references exist in legacy copy, legal disclosures, and unused config. Per `checkout-licensing-spec.md`, the Pro web-app licence (€39/year) uses Stripe / Lemon Squeezy / Paddle or self-sold licence keys — Mollie is not part of the current checkout model. No live keys, payment logic, or `config.js` behavior were changed.

| File | Mollie Reference | Classification | Rationale relative to checkout-licensing-spec.md |
|------|-----------------|----------------|--------------------------------------------------|
| `einvoicer/js/config.js` | `checkoutUrl` = Mollie payment link (Pro €39/year) | **unused config** | Mollie payment link is a legacy checkout URL; `checkout-licensing-spec.md` specifies Stripe/Lemon Squeezy/Paddle or self-sold licence keys. No behavior change. |
| `einvoicer/js/config.js` | `apiCheckout.starter/pro/business` = Mollie payment links | **unused config** | Legacy API plan payment links; API paid plans are a concept (openapi.json), not live. `checkout-licensing-spec.md` covers web-app Pro only. |
| `einvoicer/de/e-rechnung-api.html` line 97 | "Zahlung per Karte oder SEPA-Überweisung (Mollie)." | **legal disclosure** | Discloses Mollie as payment processor for API plan sales-open note; kept for buyer transparency. Not live billing logic. |
| `einvoicer/privacy.html` line 52 | "API plans are paid through Mollie B.V. …" | **legal disclosure** | GDPR privacy disclosure naming Mollie as payment processor for API plans. Kept for buyer transparency. |
| `einvoicer/privacy.html` line 68 | "Zahlungen für API-Tarife: über Mollie B.V., Amsterdam" | **legal disclosure** | German privacy summary naming Mollie. Kept for buyer transparency. |
| `einvoicer/developers.html` line 187 | "Pay by card or SEPA bank transfer (Mollie)." | **legal disclosure** | Payment method disclosure in sales-open note. Kept for buyer transparency. |
| `einvoicer/terms.html` line 30 | "Payment by card or SEPA bank transfer through Mollie B.V." | **legal disclosure** | Terms of sale naming Mollie as payment processor. Kept for buyer transparency. |

**Owner action:** When wiring a payment processor per `checkout-licensing-spec.md`, replace legacy Mollie links/disclosures with the chosen provider (Stripe / Lemon Squeezy / Paddle / self-sold). Until then, Mollie references remain as legacy copy and legal disclosures only — no live keys, no spend.

