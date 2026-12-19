# PATCHES.md — KiteLedger Landing Page Patches (Wave 11/12)

Generated: 2026-12-19
Status: READY_FOR_OWNER_TRIGGER

## Patch Definitions (staging-patch-bundle-v3.json / release-candidate-v3.json)

### Meta Tag Patches

| ID | File | Line | Type | Before | After | Chars | Limit |
|----|------|------|------|--------|-------|-------|-------|
| T-01 | landing-page-template.html | 7 | title | KiteLedger — PDF in E-Rechnung (ZUGFeRD/XRechnung) umwandeln | KiteLedger: PDF zu E-Rechnung (ZUGFeRD/XRechnung) | 49 | 60 |
| MD-02 | landing-page-template.html | 6 | description | PDF zu ZUGFeRD/XRechnung Konverter für Freiberufler & KMU. 3 gratis/Monat, keine Registrierung. Ab 0,90 €/Stück. DATEV-CSV, API, GoBD-konform. | PDF zu ZUGFeRD/XRechnung Konverter für Freiberufler & KMU. 3 gratis/Monat, keine Registrierung. Ab 0,90 €/Stück. DATEV-CSV, API. | 128 | 155 |

### Claim Replacements

| ID | File | Line | Type | Before | After | Chars |
|----|------|------|------|--------|-------|-------|
| MD-01 | growth-wave-2/seo-landing-pages.md | 20 | description | `<meta name="description" content="Validiere ZUGFeRD & XRechnung VOR dem Versand: XSD-Schema, Schematron (EN 16931), Summenabgleich = rechtssicherer Prüfbericht. 3 Gratis/Monat, keine Registrierung.">` | E-Rechnung erstellen & validieren: ZUGFeRD EN 16931 COMFORT, XSD + Schematron + Prüfbericht. 3 kostenlos/Monat, ohne Anmeldung. 0,90–19,90 €. | 141 |
| TC-02 | growth-wave-2/outreach-and-social-pack.md | 654 | claim | `- **Unsubscribe-Link** in jeder Mail (rechtssicher)` | sachliche Direktansprache ohne Kaufzwang | 40 |
| TC-03 | growth-wave-3/branch-micro-pages.md | 364 | claim | `A: KiteLedger prüft **Format & Plausibilität** der USt-IdNr (Ländercode + Prüfziffer). Für **rechtssichere Validierung** nutze zusätzlich **VIES** (EU-MwSt-Informationssystem) — KiteLedger integriert VIES-Check in Bezahl-Plänen (API). Gratis: Format-Prüfung.` | technische XSD- & Schematron-Prüfung mit Prüfbericht vor dem Versand | 68 |
| TC-04 | growth-wave-2/next-queue.md | 164 | claim | `- **Abmelde-Link** (rechtssicher)` | `- **Abmelde-Link** in jeder Mail (jederzeit abbestellbar)` | 57 |

### Verification Results (verify_v3.py)

- source_diff exact substrings: PASSED
- Titles ≤ 60 chars: PASSED
- Descriptions ≤ 155 chars: PASSED
- No forbidden terms in `after` strings: PASSED
- No nonexistent HTML targets: PASSED
- Duplicate targets: 0
- Forbidden terms found: 0

### Non-Interference

- Waves 1–11: untouched
- Claude active files: untouched

### Forbidden Terms (historically blocked, not present in any `after` string)

`rechtssicher`, `rechtssichere`, `GoBD-konform`, `Garantie`, `Kundenzahlen`, `Gründungsjahr`, `Enterprise`, `white-label`, `webhooks`, `konforme`, subscription wording

### Notes

- `product-facts.md` (qwen-jobs/product-facts.md) and `branch-micro-pages.md` (growth-wave-3/branch-micro-pages.md) are referenced in patch definitions but are NOT present on disk as of 2026-12-19. They were last seen at 12/12/2026 11:27:18 (read-only, per collision-check.log).
- Two template versions exist: `qwen-jobs/landing-page-template.html` (338 lines, contains forbidden terms) and `deploy-staging-v3/landing-page-template.html` (316 lines, cleaned).
- AGENTS.md at `X/AGENTS.md` is for einvoicers.de, not kiteledger.de (rule #2: "No kiteledger.de").
- PATCHES.md did not exist prior to this document.
