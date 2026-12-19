# Einvoicer — Data Room Index
**Date:** 2026-12-19  
**Status tags:** READY = file exists and verified | BLOCKED_ON_OWNER = needs owner action | UNVERIFIED = not yet confirmed against live reality  
**10-minute buyer review order:** Items marked with ⭐ should be reviewed first in a 10-minute session.

---

## Section 1: Executive Summary (Review first — 3 minutes)

| File | Path | Status | What it proves |
|------|------|--------|----------------|
| ⭐ Executive Teaser | `exit-readiness/executive-teaser.md` | READY | One-line positioning, traction, moat, ideal acquirer |
| ⭐ Buyer Memo | `exit-readiness/buyer-memo.md` | READY | Full business, product, market, competition, financials ($0 pre-revenue) |
| Contradiction Audit | `X/contradictions-dd-audit.md` | READY | Deployed vs. drafted status, all known contradictions, DD risks |

---

## Section 2: Technical Due Diligence (Review next — 3 minutes)

| File | Path | Status | What it proves |
|------|------|--------|----------------|
| ⭐ Technical DD | `exit-readiness/technical-DD.md` | READY | Architecture, routes, stack, known issues |
| OpenAPI Spec | `einvoicer/openapi.json` | READY | API concept spec for developers |
| Sitemap | `einvoicer/sitemap.xml` | READY | 54 URLs, DE/EN/FR, industry pages |
| README | `einvoicer/README.md` | READY | Product description, API quick start, plans |
| Test suite | N/A | UNVERIFIED | No automated test suite in repo for einvoicers.de |

---

## Section 3: Deal & Valuation (Review next — 2 minutes)

| File | Path | Status | What it proves |
|------|------|--------|----------------|
| ⭐ Deal Structure | `exit-readiness/deal-structure.md` | READY | Deal options, valuation scenarios, earn-out milestones |
| Red-Team DD | `exit-readiness/red-team-dd.md` | READY | 12 hardest buyer questions with candid answers + price-adjustment levers |
| Buyer Demo Assets | `exit-readiness/buyer-demo-assets.md` | READY | 5-minute walkthrough script, demo flow |
| Outreach Playbook | `exit-readiness/outreach-playbook.md` | READY | Acquirer categories, listing copy, founder intro scripts |

---

## Section 4: Release & Operations (Reference — as needed)

| File | Path | Status | What it proves |
|------|------|--------|----------------|
| Release queue | `X/einvoicers-de-release-queue.md` | READY | SEO tag fixes, hreflang fix |
| SEO/GEO clusters | DELETED — moved to X/superseded/distribution/ | N/A | Purged |
| Partner kit | DELETED — moved to X/superseded/distribution/ | N/A | Purged |
| Directory pack | DELETED — moved to X/superseded/distribution/ | N/A | Purged |
| Social 14-day calendar | DELETED — moved to X/superseded/distribution/ | N/A | Purged |

---

## Section 5: Source of Truth

| File | Path | Status | What it is |
|------|------|--------|------------|
| README + live pages | `einvoicer/README.md`, `einvoicer/*.html` | READY | Only authorized source for einvoicers.de copy and claims |

---

## 10-Minute Buyer Review Order

| Minute | File | Purpose |
|--------|------|---------|
| 0–1 | Executive Teaser | One-line pitch, traction, moat |
| 1–2 | Buyer Memo | Business model, pricing, competition |
| 2–3 | Technical DD | Architecture, routes, stack |
| 3–4 | Deal Structure | Valuation scenarios, deal terms |
| 4–5 | Red-Team DD | Hardest questions, candid answers |
| 5–6 | Contradiction Audit | What's deployed vs. drafted, known risks |
| 6–7 | README + Sitemap | Product scope, 54 URLs |
| 7–8 | Buyer Demo Assets | Walkthrough script, demo flow |
| 8–9 | Release Queue | SEO fixes, deployment path |
| 9–10 | Q&A / Next steps | Owner availability, data room access |

---

## File Access Notes

- All files are Markdown, HTML, or JSON — no proprietary formats
- No test PDFs, no synthetic customer data in the einvoicers.de scope
- OpenAPI spec at `einvoicer/openapi.json` (API concept, no live endpoint)
- No live API keys, payment credentials, or customer PII in any file
- einvoicers.de stores no customer data (all processing in-browser)

---

## Owner Actions Needed Before Buyer Access

| Item | Status | Action |
|------|--------|--------|
| Fix titles >60 / meta >155 (3 pages) | BLOCKED_ON_OWNER | Edit einvoicer/index.html, de/index.html, app.html; commit + push |
| Fix hreflang self-reference on /de/ | BLOCKED_ON_OWNER | Edit einvoicer/de/index.html line 24; commit + push |
| Add privacy-compliant analytics | BLOCKED_ON_OWNER | Optional; for traffic verification during DD |
| Integrate payment processor for Pro | BLOCKED_ON_OWNER | Stripe/Lemon Squeezy/Paddle or self-sold license keys |
| Prepare asset transfer list | BLOCKED_ON_OWNER | Domain, code repo, DNS/Cloudflare, license-key records |
| Grant hosting/GitHub Pages access | BLOCKED_ON_OWNER | For buyer to verify deployment pipeline |
