# Einvoicer — Buyer Demo Assets
**Date:** 2026-12-19  
**Format:** Scrubbed — no secrets, no live keys, no customer PII  
**Use:** 5-minute buyer walkthrough, due diligence, technical review  
**Project:** einvoicers.de — client-side EU e-invoice generator (ZUGFeRD / Factur-X, XRechnung, Peppol BIS)

---

## Asset 1: Architecture (client-side, static)

```
User[User / Steuerberater]
  -->|1. Open einvoicers.de| Browser[Browser - Vanilla HTML/JS]
  -->|2. Enter invoice data| Browser
  -->|3. Client-side totals + VAT (EN 16931)| App[App Logic - js/app.js]
  -->|4. Pre-flight checks (VAT ID, IBAN, Leitweg-ID)| Validate[js/validate.js]
  -->|5. Generate PDF + XML| PdfLib[pdf-lib - client-side]
  -->|6. Download ZUGFeRD/XRechnung/Peppol| Browser
  
  "Open & check" tab:
  -->|7. Drop received e-invoice (XML/PDF)| Browser
  -->|8. Read locally (FileReader API)| App
  -->|9. Display readably| Browser
  
classDef internal fill:#bbf,stroke:#333,stroke-width:1px;
class User,Browser,App,Validate,PdfLib internal;
```

**Architecture summary:**
- **Frontend:** Vanilla HTML5 + CSS + JavaScript (no framework, no build step, no server)
- **PDF generation:** pdf-lib (client-side, bundled in vendor/)
- **Validation:** Client-side JS (js/validate.js, js/cii.js, js/ubl.js)
- **Hosting:** GitHub Pages (static), CNAME: einvoicers.de
- **DNS:** Cloudflare
- **Auth:** None (no login, no registration)
- **File storage:** None (all processing in-browser, nothing uploaded)
- **OpenAPI spec:** einvoicer/openapi.json (API concept, no live endpoint)

---

## Asset 2: API & Security Posture Summary

### Authentication model
- No authentication — no login, no registration, no session
- No customer data stored (all processing in-browser)
- No public API endpoint on einvoicers.de domain (API concept documented at developers.html + openapi.json)

### App routes (all client-side tabs)
| Tab | Purpose |
|-----|---------|
| Create invoice | Enter seller/buyer/items/payment → generate e-invoice |
| Batch from CSV | Create many invoices from spreadsheet |
| Open & check | Read received XRechnung/ZUGFeRD/Peppol locally |
| Settings | Pro license key activation |

### Security posture

| Control | Status | Notes |
|---------|--------|-------|
| HTTPS via GitHub Pages | ✅ Deployed | All traffic encrypted |
| No upload / client-side only | ✅ Deployed | Invoice data never leaves device |
| No login / no registration | ✅ Deployed | No accounts, no PII stored |
| § 19 UStG context | ✅ Documented | German Kleinunternehmer exemption in FAQ |
| No claimed certification | ⚠️ Documented | KoSIT/veraPDF/Peppol claims not backed by test suite |
| No payment integration | ⚠️ Documented | Pro via manual license key; no checkout |

### Known limitations
- Static site only (no server, no backend)
- Web-only (no mobile app)
- App UI English-only
- French coverage: homepage only
- No analytics installed
- No automated test suite

---

## Asset 3: 5-Minute Buyer Walkthrough Script

**Demo input:** Sample invoice (Muster GmbH, Berlin → Kunde AG, München, 95 € × 2 qty, 19% VAT)  
**Demo output:** ZUGFeRD-PDF with embedded CII-XML, or pure XRechnung XML

### Minute 0-1: The problem
"German e-invoicing is mandatory. Since 1.1.2025 all companies must be able to receive E-Rechnungen. From 1.1.2027/2028, sending becomes mandatory based on turnover thresholds. Millions of freelancers and Kleinunternehmen write invoices in Word/Excel as PDF — those PDFs are NOT valid E-Rechnungen."

### Minute 1-2: Create an invoice
[Screen: einvoicers.de/app.html — Create invoice tab]
"I enter the seller, buyer, line items, amounts, and bank details. Totals and VAT are calculated instantly to EN 16931 rounding rules. Pre-flight checks flag missing VAT ID, wrong IBAN, or missing Leitweg-ID before I download."

### Minute 2-3: Download
[Screen: Download ZUGFeRD-PDF / XRechnung XML]
"I download the ZUGFeRD-PDF — a normal PDF with embedded CII-XML that any German accounting system can read. Or pure XML for XRechnung/Peppol. Nothing was uploaded to a server."

### Minute 3-4: Open & check a received e-invoice
[Screen: Open & check tab — drop a received XRechnung file]
"A customer sends me a XRechnung XML. I drop it in the 'Open & check' zone. It's read locally in my browser and displayed readably. I can print it or save as PDF. Nothing leaves my device."

### Minute 4-5: Pricing + Pro license
[Screen: einvoicers.de/ — Pricing section]
"Free: unlimited invoices, all formats, no registration, small footer line. Pro: €39/year via license key — no footer line, unlimited saved customers, CSV batch, email support. No checkout, no subscription, no payment processor. One-time fee."

**Key talking points for buyer:**
- Zero-upload privacy (no competitor offers pure client-side generation)
- One-time Pro fee vs. subscription fatigue
- Near-zero operating cost (GitHub Pages static)
- German/English/French coverage, § 19 UStG context, Leitweg-ID support

**What NOT to show:**
- Any server-side code (there is none)
- Customer PII or real invoices (none stored)
- Unverified claims (customer counts, revenue, KoSIT/veraPDF test results)
