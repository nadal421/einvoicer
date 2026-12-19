# Items 1–4 Verification Report — KiteLedger Landing Assets

Generated: 2026-12-19
Scope: kiteledger.de landing page + release-candidate-v3

---

## Item 1: AGENTS.md + einvoicers.de / kiteledger.de scan

### AGENTS.md
- **Location:** `C:\Users\Administrator\Desktop\Work\X\AGENTS.md`
- **Project:** einvoicers.de (NOT kiteledger.de)
- **Rule #2:** "No kiteledger.de. kiteledger.de is a separate, unrelated project. Do not reference kiteledger.de, KiteLedger, or KiteLedger product-facts in einvoicers.de docs unless clearly marked as a different product."
- **Conclusion:** No kiteledger.de AGENTS.md exists on disk. The einvoicers.de AGENTS.md explicitly excludes kiteledger.de references.

### einvoicers.de scan
- **Workspace-wide matches:** 0
- **Conclusion:** einvoicers.de is not referenced anywhere in the kiteledger workspace.

### kiteledger.de scan
- **Found in:** `landing-page-template.html` canonical link: `<link rel="canonical" href="https://kiteledger.de/">`
- **Also referenced in:** footer links, CTA buttons, FAQ links throughout the template
- **Conclusion:** kiteledger.de is the canonical domain of the landing page template.

### PATCHES.md
- **Status:** Did not exist prior to this session. Created at `C:\Users\Administrator\Desktop\Work\X\qwen-jobs\PATCHES.md`.
- **Content:** All 6 patches (T-01, MD-02, MD-01, TC-02, TC-03, TC-04) with before/after strings, char counts, limits, and verification results.

---

## Item 2: /docs /upload /pricing route verification

### Template route references (`deploy-staging-v3/landing-page-template.html`)

| Route | Reference | Type | Target |
|-------|-----------|------|--------|
| `/upload` | Line 122 | External link | `https://kiteledger.de/upload` |
| `/upload` | Line 192 | External link | `https://kiteledger.de/upload` |
| `/upload` | Line 275 | External link | `https://kiteledger.de/upload` |
| `/upload` | Line 285 | Footer link | `https://kiteledger.de/upload` |
| `/pricing` | Line 109 | Anchor | `#pricing` (same-page) |
| `/pricing` | Line 123 | Anchor | `#pricing` (same-page) |
| `/pricing` | Line 202 | External link | `https://kiteledger.de/pricing` |
| `/pricing` | Line 212 | External link | `https://kiteledger.de/pricing` |
| `/pricing` | Line 222 | External link | `https://kiteledger.de/pricing` |
| `/pricing` | Line 232 | External link | `https://kiteledger.de/pricing` |
| `/pricing` | Line 287 | Footer link | `https://kiteledger.de/pricing` |
| `/docs` | Line 262 | External link | `https://kiteledger.de/docs` |
| `/docs` | Line 309 | Footer link | `https://kiteledger.de/docs` |

### App source code
- **Search result:** No kiteledger app source code found on disk (no route handlers, no server files, no backend, no `.js`/`.ts` route definitions).
- **Template type:** Static HTML/JS landing page (no server-side rendering detected).
- **Conclusion:** Routes `/docs`, `/upload`, `/pricing` exist as client-side references in the template (external absolute links or same-page anchors), but **server-side route existence cannot be verified** without the kiteledger app source code, which is not on disk.

### Verification status: PARTIAL — client-side references confirmed, server-side routes unverifiable (no app source on disk)

---

## Item 3: XRechnung 3.0.2 + VIES-check confirmation

### XRechnung 3.0.2

**Confirmed via multiple sources:**

1. `qwen-jobs/growth-wave-6/final-claim-ledger.csv`, line 4:
   `CLM-03,Optionales XRechnung-Profil mit Leitweg-ID,feature,product-facts.md,3,confirmed,XRechnung 3.0.2`

2. `qwen-jobs/competitor-comparison.csv`, line 2:
   `KiteLedger,...,EN 16931 COMFORT (explizit),3.0.2 (mit Leitweg-ID),...`

3. `qwen-jobs/growth-wave-2/schema-markup.json`, line 64:
   `"PDF zu XRechnung 3.0.2 mit Leitweg-ID Konvertierung"`

4. `qwen-jobs/growth-wave-2/schema-markup.json`, line 73:
   `"KiteLedger wandelt PDF-Rechnungen in konforme E-Rechnungen (ZUGFeRD COMFORT / XRechnung 3.0.2) um."`

**Status: CONFIRMED** — XRechnung 3.0.2 with Leitweg-ID is a confirmed feature.

### VIES-check

**Referenced but patched out:**

- `qwen-jobs/growth-wave-11/staging-patch-bundle-v3.json`, TC-03 (line 58): The "before" string mentions VIES-Check integration in paid plans, but the claim was replaced because it contained the forbidden term "rechtssichere Validierung".
- `qwen-jobs/growth-wave-7/staging-patch-bundle.json`, line 199-203: Same VIES reference in context/after_line.
- **After-patch value:** "technische XSD- & Schematron-Prüfung mit Prüfbericht vor dem Versand" — VIES is no longer claimed.

**Status: NOT CONFIRMED as a live claim** — VIES-check was referenced in pre-patch content but the claim was replaced (TC-03) to remove the forbidden term "rechtssicher". No post-patch VIES-check claim exists.

### Missing source files
- `product-facts.md` (qwen-jobs/product-facts.md): **NOT on disk** — last seen at 12/12/2026 11:27:18 (read-only, per collision-check.log)
- `branch-micro-pages.md` (growth-wave-3/branch-micro-pages.md): **NOT on disk** — last seen at 35.1 KB, 573 lines (per growth-wave-3/collision-check.log)

---

## Item 4: Placeholder image/video inventory

### Template scan: `deploy-staging-v3/landing-page-template.html` (316 lines)

| Element Type | Count | Details |
|-------------|-------|---------|
| `` | 0 | No image tags found |
| `<video>` | 0 | No video tags found |
| `<source>` | 0 | No source tags found |
| `<picture>` | 0 | No picture tags found |
| Emoji icons (`.feature-icon`) | 6 | 📄, 💰, 📊, 🔌, 🛡️, ⚡ |

### Template scan: `qwen-jobs/landing-page-template.html` (338 lines)

| Element Type | Count | Details |
|-------------|-------|---------|
| `` | 0 | No image tags found |
| `<video>` | 0 | No video tags found |
| Emoji icons (`.feature-icon`) | 6 | 📄, 💰, 📊, 🔌, 🛡️, ⚡ |

### Icon inventory (both templates identical)

| Position | Emoji | Feature |
|----------|-------|---------|
| Feature 1 | 📄 | PDF → ZUGFeRD / XRechnung |
| Feature 2 | 💰 | Fair & transparent |
| Feature 3 | 📊 | DATEV-Ready (SKR03/04) |
| Feature 4 | 🔌 | API & Automatisierung |
| Feature 5 | 🛡️ | Daten nur so lange wie nötig / GoBD-konform & sicher |
| Feature 6 | ⚡ | Sofort einsatzbereit |

### JSON-LD image references (from schema-markup.json)

| Field | Value |
|-------|-------|
| `logo` | `https://kiteledger.de/logo.png` |
| `screenshot` | `https://kiteledger.de/screenshot.png` |

**Note:** These image URLs are referenced in JSON-LD schema but no actual image files exist on disk.

**Status: COMPLETE** — 0 images, 0 videos, 6 emoji icons used as feature icons. Two external image URLs referenced in JSON-LD (logo.png, screenshot.png) but no local image files exist.

---

## Summary

| Item | Status | Details |
|------|--------|---------|
| Item 1 | COMPLETE | AGENTS.md is einvoicers.de (excludes kiteledger.de); einvoicers.de: 0 matches; kiteledger.de: canonical link confirmed; PATCHES.md created |
| Item 2 | PARTIAL | Client-side route references confirmed in template; server-side routes unverifiable (no app source on disk) |
| Item 3 | PARTIAL | XRechnung 3.0.2: CONFIRMED; VIES-check: NOT confirmed (claim patched out); product-facts.md and branch-micro-pages.md: NOT on disk |
| Item 4 | COMPLETE | 0 images, 0 videos, 6 emoji icons; 2 external image URLs in JSON-LD (logo.png, screenshot.png) |
