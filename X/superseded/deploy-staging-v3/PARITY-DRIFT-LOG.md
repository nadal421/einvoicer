# PARITY-DRIFT-LOG — Staged kiteledger.de Manifests

Generated: 2026-12-19
Scope: read-only audit of staged Markdown, CSV, and JSON manifests
Files compared:
- deploy-staging-v3/growth-wave-2/schema-markup.json
- qwen-jobs/growth-wave-6/final-claim-ledger.csv
- qwen-jobs/competitor-comparison.csv
- qwen-jobs/growth-wave-12/release-candidate-v3/release-candidate-v3.json
- qwen-jobs/growth-wave-11/staging-patch-bundle-v3.json
- qwen-jobs/growth-wave-10/staging-patch-bundle-v2.json
- qwen-jobs/growth-wave-7/staging-patch-bundle.json
- qwen-jobs/growth-wave-5/meta-tag-patch-set.json

---

## 1. Pricing Parity

### Expected values (from product-facts.md lineage)
- Free tier: 3 Konvertierungen/Monat kostenlos, ohne Registrierung
- Einzeln: 0,90 € pro Dokument (einmalig)
- Starter: 4,90 € (20 Dokumente / 30 Tage)
- Pro: 9,90 € (150 Dokumente / 30 Tage)
- Business: 19,90 € (250 Dokumente / 30 Tage)
- All paid plans: Einmalzahlung, keine automatische Verlängerung

### File-by-file check

| File | Free | Einzeln | Starter | Pro | Business | Status |
|------|------|---------|---------|-----|----------|--------|
| schema-markup.json (deploy-staging-v3) | 0 €, 3/Monat | 0.90 € | 4.90 €, 20/30 | 9.90 €, 150/30 | 19.90 €, 250/30 | PASS |
| final-claim-ledger.csv (CLM-07..11) | 3 kostenlos/Monat | 0,90 € | 4,90 € (20/30) | 9,90 € (150/30) | 19,90 € (250/30) | PASS |
| competitor-comparison.csv (KiteLedger row) | 3 Konvertierungen/Monat | 0,90 € | 4,90 € (20/30) | 9,90 € (150/30) | 19,90 € (250/30) | PASS |
| release-candidate-v3.json (MD-01, MD-02) | 3 gratis/Monat | 0,90 €/Stück | — | — | 0,90–19,90 € | PASS |
| staging-patch-bundle-v3.json (CL-07..11) | 3 kostenlose/Monat | 0,90 € | 4,90 € (20/30) | 9,90 € (150/30) | 19,90 € (250/30) | PASS |
| staging-patch-bundle-v2.json (CL-07..11) | 3 kostenlose/Monat | 0,90 € | 4,90 € (20/30) | 9,90 € (150/30) | 19,90 € (250/30) | PASS |
| staging-patch-bundle.json (wave-7 qa_validation) | — | — | — | — | — | PASS (price_notation: "0,90 € (komma, konsistent)") |

**Result: PASS** — All pricing values consistent across manifests. Decimal notation differs (schema-markup.json uses JSON period "0.90"; all others use German comma "0,90 €") which is expected and not a drift.

---

## 2. Patch Counts & Claim-Ledger Status Totals

### Patch counts by manifest

| Manifest | meta_tag_patches (declared) | meta_tag_patches (array) | claim_replacements (declared) | claim_replacements (array) | Internal consistency |
|----------|----------------------------|--------------------------|-------------------------------|----------------------------|---------------------|
| release-candidate-v3.json (wave-12) | 2 | 2 (T-01, MD-02) | 4 | 4 (MD-01, TC-02, TC-03, TC-04) | PASS |
| staging-patch-bundle-v3.json (wave-11) | 2 | 2 (T-01, MD-02) | 4 | 4 (MD-01, TC-02, TC-03, TC-04) | PASS |
| staging-patch-bundle-v2.json (wave-10) | 10 | 10 (T-01..T-06, MD-01..MD-04) | 2 | 2 (TC-02, TC-03) | PASS |
| staging-patch-bundle.json (wave-7) | — | 10 (6 titles + 4 descriptions) | — | 3 (TC-01, TC-02, TC-03) | PASS (no summary count) |

**Cross-wave difference (by design):** wave-10/7 cover 10 meta patches across 6 HTML files; wave-11/12 cover only 2 meta patches on landing-page-template.html. This is a scope reduction in the remediation, not a data error.

### Claim-ledger status totals

| Manifest | Total | Confirmed | Roadmap | Pending | Matches detail array? |
|----------|-------|-----------|---------|---------|----------------------|
| release-candidate-v3.json (wave-12) | 27 | 20 | 3 | 4 | PASS |
| staging-patch-bundle-v3.json (wave-11) | 27 | 20 | 3 | 4 | PASS |
| staging-patch-bundle-v2.json (wave-10) | 27 | 20 | 3 | 4 | PASS |
| staging-patch-bundle.json (wave-7) — summary | 27 | 19 | 2 | 6 | **FAIL** |
| staging-patch-bundle.json (wave-7) — tags_by_id | 27 | 20 | 3 | 4 | N/A (detail source) |

### MISMATCH DETECTED — wave-7 staging-patch-bundle.json

**File:** `qwen-jobs/growth-wave-7/staging-patch-bundle.json`

**Location of mismatch:**
- Lines 240-244 (`claim_ledger_status_tags` summary): `total_claims: 27, confirmed: 19, roadmap: 2, pending_verification: 6`
- Lines 245-273 (`tags_by_id` detail): CLM-01–CLM-20 all "confirmed" (20), CLM-21–CLM-23 all "roadmap" (3), CLM-24–CLM-27 all "pending-verification" (4)

**Detail:** The detail map `tags_by_id` counts 20 confirmed / 3 roadmap / 4 pending (= 27 total), but the summary object declares 19 confirmed / 2 roadmap / 6 pending (= 27 total). The total is correct but the status breakdown does not match the per-claim tags.

**Expected (per tags_by_id):** confirmed: 20, roadmap: 3, pending_verification: 4
**Declared (per summary):** confirmed: 19, roadmap: 2, pending_verification: 6

**Drift:** confirmed −1, roadmap −1, pending_verification +2 (net zero, but distribution is wrong).

---

## 3. Terminology Parity

### Expected terminology
- `ZUGFeRD COMFORT` (EN 16931 COMFORT profile)
- `XRechnung 3.0.2` (with Leitweg-ID)
- `60min/30d` retention (60 Minuten Gast / 30 Tage angemeldet)
- `"Keine Steuer- oder Rechtsberatung"` (disclaimer)

### File-by-file check

| Terminology | schema-markup.json | final-claim-ledger.csv | competitor-comparison.csv | release-candidate-v3.json | staging-patch-bundle-v3.json | staging-patch-bundle-v2.json | staging-patch-bundle.json (wave-7) | meta-tag-patch-set.json (wave-5) |
|-------------|-------------------|----------------------|------------------------|------------------------|--------------------------|--------------------------|----------------------------------|----------------------------------|
| ZUGFeRD COMFORT | L78, L260, L328 | CLM-02, CLM-04 | Col H | MD-01 after | CL-01 | MD-04 after | MD-02 after | MD-02 after |
| XRechnung 3.0.2 | L79, L115, L138, L154, L194 | CLM-03 | Col I | — | CL-02 | — | — | — |
| 60min/30d retention | L115, L178, L243, L328 | CLM-15, CLM-16 | Col R | — | CL-15, CL-16 | CL-15, CL-16 | — | — |
| "Keine Steuer- oder Rechtsberatung" | L578 (deploymentNotes) | CLM-19 | — | Not present | Not present | Not present | L161 (qa_validation) | L153 (qa_validation) |

**Result: PASS** — All core terminology consistent across manifests. The disclaimer `"Keine Steuer- oder Rechtsberatung"` is absent from release-candidate-v3.json and staging-patch-bundle-v3.json, but those are patch manifests (not content manifests), so its absence is expected; it is present in the schema-markup deployment notes and wave-5/7 QA validation.

---

## Summary

| Check | Result | Mismatches |
|-------|--------|------------|
| Pricing parity | PASS | None |
| Patch counts | PASS | Cross-wave scope difference (wave-10/7: 10 meta patches vs wave-11/12: 2) is by design |
| Claim-ledger status totals | **FAIL** | wave-7 staging-patch-bundle.json: summary (19/2/6) ≠ tags_by_id (20/3/4) |
| Terminology | PASS | None |

**Overall: FAIL** — 1 mismatch found in wave-7 `staging-patch-bundle.json` claim-ledger status totals. Waves 10–12 are mutually consistent.
