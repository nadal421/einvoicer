# staged-assets — kiteledger.de placeholder assets

Generated: 2026-12-19
Scope: isolated staging folder (does not touch qwen-jobs/ originals or existing templates)

## Files

| File | Dimensions | Intended target path | Status |
|------|-----------|---------------------|--------|
| `robots.txt` | — | `https://kiteledger.de/robots.txt` | Draft |
| `sitemap.xml` | — | `https://kiteledger.de/sitemap.xml` | Draft |
| `logo.svg` | 240×72 | `https://kiteledger.de/logo.png` (replace placeholder) | SVG placeholder |
| `screenshot-placeholder.svg` | 1200×630 | `https://kiteledger.de/screenshot.png` (replace placeholder) | SVG placeholder |

## Notes

- `robots.txt` and `sitemap.xml` use only confirmed canonical slugs from `deploy-staging-v3/growth-wave-2/schema-markup.json` page_mapping:
  `/`, `/konvertieren`, `/e-rechnung-validator-pruefbericht`, `/pdf-zugferd-xrechnung-konverter-kostenlos`, `/kiteledger-vs-sevdesk`, `/kiteledger-vs-lexware`, `/kiteledger-vs-fastbill`, `/kiteledger-vs-papierkram`, `/kiteledger-vs-accountable`, `/transparenz-checkliste`.
- SVG placeholders match KiteLedger's clean B2B aesthetic (primary #1a5fb4, surface #ffffff, muted #6b7280, border #e5e7eb) and carry exact dimensions noted above.
- These are placeholders only; owner must replace with actual raster assets before deploy (see schema-markup.json deploymentNotes line 575).
