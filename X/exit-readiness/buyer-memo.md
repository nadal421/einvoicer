# Einvoicer — Buyer Memo (Exit Readiness)
**Date:** 2026-12-19  
**Confidential — For potential acquirers only**

---

## Business overview

Einvoicer (einvoicers.de) is a client-side EU e-invoice generator that creates ZUGFeRD (EN 16931 COMFORT), Factur-X, XRechnung (UBL/CII), and Peppol BIS 3.0 invoices entirely in the browser. Nothing is uploaded; no registration required. The product targets the German B2B e-invoicing mandate (E-Rechnungspflicht): receive since 1.1.2025, send from 1.1.2027 (>800.000 € prior-year turnover) and 1.1.2028 (all domestic B2B).

## Product

**Core flow:** User enters invoice data (seller, buyer, line items, amounts, tax, bank) → client-side totals and VAT calculated to EN 16931 rounding rules → instant pre-flight checks (missing VAT ID, wrong IBAN, missing Leitweg-ID) → download ZUGFeRD-PDF with embedded CII-XML, or pure XRechnung/Peppol XML.

**"Open & check" tab:** Upload a received XRechnung/ZUGFeRD/Peppol file; it is read locally and displayed readably. Nothing is uploaded.

**Validation:** Pre-flight checks before download. Claims of KoSIT validator, veraPDF, and Peppol rules testing are stated in README.md and page copy but are not backed by an executable test suite in this repo.

**Pricing:**
- Free: unlimited invoices and credit notes, all formats, save up to 3 customers, small "Created with Einvoicer" footer line
- Pro: €39/year — no footer line, unlimited saved customers, unlimited CSV batch, email support
- For accountants and agencies: on request

**License model:** Pro activated via license key entered in app settings. No checkout, no payment processor integrated.

**Market:**
- TAM: Millions of German freelancers, Kleinunternehmen, Handwerksbetriebe issuing B2B invoices
- SAM: German SMEs writing invoices in Word/Excel/simple tools who need a low-cost converter without subscribing to accounting software
- SOM: Capture even 0.1% = thousands of users

## Competition (verified from public pages)

| Competitor | Model | Einvoicer differentiation |
|------------|-------|---------------------------|
| Lexware | Free generator → upsell to Office subscription | Client-side, no upload, no subscription |
| sevdesk | Free generator → upsell to bookkeeping | Client-side, no upload, one-time Pro fee |
| PDF24 | 100% free, upload-based, AI processing possibly outside EU | No upload, data stays on device |
| kostenlose-erechnung.de | Freemium, −30% yearly sub | No upload, no subscription fatigue |
| B2Brouter | 24 free txns/year, paid plans, Peppol | Simpler, no ERP/Peppol complexity, client-side |
| xrechnung-erstellen.com | Free generator, maintenance banner | Client-side, validation report |

**Key differentiator:** Zero-upload privacy — invoice data never leaves the user's device. Pure client-side architecture with no server component.

## Revenue model

- Free tier: unlimited, no registration, €0
- Pro license: €39/year, sold via license key (manual sale, no automated checkout)
- Pre-revenue as of Dec 2026 (~$0)
- No VAT claimed on einvoicers.de sales (no sales to date)

## Technology

- **Frontend:** Vanilla HTML5 + CSS + JavaScript (no framework, no build step)
- **PDF generation:** pdf-lib (bundled in vendor/)
- **Validation:** Client-side JS (js/validate.js, js/cii.js, js/ubl.js)
- **Hosting:** GitHub Pages (static), CNAME: einvoicers.de
- **DNS:** Cloudflare
- **OpenAPI spec:** einvoicer/openapi.json (API concept, no live endpoint)
- **i18n:** German (/de/), English (/), French (/fr/) homepages; app UI English-only

## Known liabilities

- Pre-revenue ($0) — no payment integration
- No analytics — traffic unverifiable
- No automated test suite — validation claims not backed by executable tests
- SEO tags too long on 3 pages (titles >60, meta >155)
- hreflang self-reference bug on /de/
- Single founder (key person risk)
- App UI English-only; French coverage homepage-only

## Financials (as of Dec 2026)

- Revenue: $0 (pre-revenue, no checkout)
- Pricing: Free €0 / Pro €39/year / agencies on request
- Hosting: GitHub Pages (free tier)
- No external funding, no debt

## Team

- Founder: single founder (name not disclosed in public copy)
- No employees, no contractors

## IP

- Custom vanilla JS application, einvoicers.de domain
- OpenAPI spec at einvoicer/openapi.json
- No patents, no trademarks registered

## Deal structure

- Asset sale: domain (einvoicers.de), codebase, IP, any license-key records
- Buyer re-points DNS and redeploys static files
- No entity liabilities, no payment processor contracts, no customer data to transfer
- Transition support: 30–90 days founder availability for handoff
