# Einvoicer — Technical & Due-Diligence Packet (Exit Readiness)
**Date:** 2026-12-19  
**Confidential — For potential acquirers only**

---

## Architecture summary

einvoicers.de is a client-side static web application. All invoice generation, validation, and PDF creation runs in the user's browser. Nothing is uploaded to a server. No authentication, no database, no API backend, no customer data stored.

**Source of truth for API docs:** `https://einvoicers.de/developers.html` (REST API concept documented; no live API endpoint on einvoicers.de domain)  
**OpenAPI spec:** `https://einvoicers.de/openapi.json`  
**Sitemap:** `https://einvoicers.de/sitemap.xml` (54 URLs)

---

## Key routes (all static HTML)

| Route | Language | Purpose |
|-------|----------|---------|
| / | en | Homepage: create e-invoices, trust, pricing, FAQ |
| /de/ | de | German homepage |
| /fr/ | fr | French homepage |
| /app.html | en | Invoice generator app (create, batch CSV, open & check, settings) |
| /developers.html | en | API docs for software makers |
| /e-invoice-code-examples.html | en | PHP, Python, Node code examples |
| /germany-e-invoicing-mandate.html | en | Germany e-invoicing mandate overview |
| /imprint.html | en | Legal notice |
| /privacy.html | en | Privacy policy |
| /terms.html | en | Terms of service |
| /thanks.html | en | Thank-you page |
| /woocommerce.html | en | WooCommerce plugin page |
| /404.html | en | 404 page |
| /de/*.html (22 pages) | de | German industry + topic pages |
| /branchen/*.html (22 pages) | de/en | Industry vertical pages |

---

## Stack

- **Frontend:** Vanilla HTML5 + CSS + JavaScript (no framework, no build step)
- **PDF generation:** pdf-lib (vendor/pdf-lib.min.js, vendor/fontkit.umd.min.js)
- **Validation:** Client-side JS validation (js/validate.js, js/cii.js, js/ubl.js)
- **Hosting:** GitHub Pages (static), CNAME: einvoicers.de
- **DNS:** Cloudflare (CNAME einvoicers.de)
- **Payments:** None integrated (Pro via license key, manual sale)
- **Auth:** None (no login, no registration)
- **File storage:** None (all processing in-browser, no upload)

---

## Known technical debt / issues

1. **SEO tags too long:** / title ~84 chars (>60), / meta ~174 chars (>155); /de/ title ~70 chars (>60), /de/ meta ~170 chars (>155); /app.html title ~79 chars (>60)
2. **hreflang self-reference bug:** /de/index.html line 24 points hreflang=de to English URL instead of German self-URL
3. **No analytics:** No tracking installed; traffic unverifiable from repo
4. **No payment integration:** Pro license key sold manually; no checkout flow
5. **App UI English-only:** app.html has language switcher but UI strings are English
6. **French coverage:** /fr/ homepage only; no deep French pages
7. **No mobile app:** Web-only, responsive design

---

## Test coverage

einvoicers.de has **no automated test suite** in this repo. Validation claims (KoSIT, veraPDF, Peppol) are stated in README.md and page copy but are not backed by an executable test suite in the workspace.

A converter test harness from a separate product (`X/converter-test-harness/`, 120/120 pass) is not applicable to einvoicers.de.

---

## Dependencies

- **pdf-lib** (client-side PDF generation) — bundled in vendor/
- **DejaVuSans fonts** (vendor fonts) — for PDF text rendering
- **GitHub Pages** (hosting) — portable to any static host
- **Cloudflare** (DNS) — CNAME einvoicers.de
- No other critical third-party dependencies

---

## Security & compliance

- **HTTPS** via GitHub Pages
- **No upload:** All processing client-side; no invoice data leaves the device
- **No login/registration:** No user accounts, no PII stored
- **§ 19 UStG context:** German Kleinunternehmer exemption noted in FAQ
- **No claimed certifications, seals, or audits**
- **No customer data** beyond what the user types into their own browser

---

## Liabilities for due diligence

1. **Pre-revenue:** $0 as of Dec 2026 (no checkout/payment integration)
2. **No analytics:** Traffic claims unverifiable
3. **No test suite:** Validation claims not backed by executable tests
4. **SEO tags too long:** Titles/meta exceed recommended lengths
5. **hreflang bug:** /de/ self-reference points to wrong URL
6. **Single founder:** Key person risk (no team claimed)
