# Einvoicer — Outreach & Broker/Marketplace Playbook (Exit Readiness)
**Date:** 2026-12-19  
**Confidential — For potential acquirers only**

---

## Target acquirer categories (not spam — warm, category-based)

### Category 1: German accounting / ERP vendors
Adding e-invoice generation as a feature for their SME customer base.
- Examples (categories, not specific outreach targets): DATEV-connected add-on vendors, Rechnungssoftware providers, Handwerkssoftware (craft/trade software) vendors

### Category 2: Tax-tech rollups
Acquiring complementary micro-SaaS tools in the German tax/compliance space.
- Examples: Rollups acquiring E-Rechnung, Buchhaltung, Steuer software tools

### Category 3: Fintechs expanding to B2B invoicing
German or EU fintechs adding invoicing/compliance to their product suite.
- Examples: Business banking, expense management, invoicing platforms

### Category 4: Solo SaaS operators
Individual founders wanting a cash-flowing German niche asset.
- Examples: Indie hackers, micro-SaaS portfolio builders

---

## Listing copy for Acquire.com / EU SaaS brokers

### Headline
**Einvoicer — Client-side EU e-invoice generator (ZUGFeRD / Factur-X, XRechnung, Peppol) for the German e-invoicing mandate (pre-revenue, static site)**

### Description
Einvoicer (einvoicers.de) creates EN 16931 e-invoices in the browser: ZUGFeRD / Factur-X PDF, XRechnung, and Peppol BIS. No upload, no sign-up, no server-side processing. Built for German freelancers, Kleinunternehmen, and Handwerksbetriebe facing mandatory e-invoicing from 2027/2028.

**Key metrics:**
- Static site, 54 URLs in sitemap (DE/EN/FR + industry pages)
- Pre-revenue (~$0) — no checkout or payment processor integrated
- Free tier: unlimited invoices, no registration
- Pro license: €39/year (sold via license key, manual sale)
- Client-side only: pdf-lib PDF generation, KoSIT/veraPDF/Peppol validation claims

**Differentiator:** Zero-upload privacy model — invoice data never leaves the user's device. No competitor in the analyzed set offers a pure client-side e-invoice generator.

**Tech:** Vanilla HTML/JS/CSS, pdf-lib, GitHub Pages hosting, Cloudflare DNS. No framework, no build step, no backend.

**Ask:** €5,000–€50,000 depending on scenario (see deal-structure.md). Founder transition support included.

### Ideal buyer
German accounting/ERP vendor, tax-tech rollup, fintech, or solo SaaS operator.

---

## Broker outreach (warm, category-based, no spam)

**Channels:**
1. Acquire.com listing (self-serve, no broker needed)
2. EU SaaS brokers (Flippa, Empire Flippers — category-based listing)
3. German SaaS founder networks (warm intros only)
4. Steuerberater/tax-tech communities (partner angle, not direct sale pitch)

**Do NOT:**
- Cold email individual founders
- Create accounts on broker platforms (owner executes)
- Spend money on broker fees (owner decision)
- Send unsolicited DMs (UWG §7 applies to commercial outreach)

---

## Founder-to-founder intro scripts (warm only — owner executes)

### To accounting/ERP vendor founder
"Hi [Name], I'm the founder of Einvoicer (einvoicers.de). We built a client-side PDF→ZUGFeRD/XRechnung/Peppol generator for the German e-invoicing mandate. No upload, no sign-up, pre-revenue. Thought it might fit your SME customer base. Open to a chat if you're looking at e-invoicing IP."

### To tax-tech rollup
"Hi [Name], I'm the founder of Einvoicer. German client-side e-invoice generator, EN 16931, ZUGFeRD/Factur-X, XRechnung, Peppol BIS. Pre-revenue but product is complete. Looking for the right home — open to discussing an asset sale."

---

## Data room contents (this folder)

| File | Purpose |
|------|---------|
| executive-teaser.md | One-page positioning for buyers |
| buyer-memo.md | Full business, product, market, competition overview |
| technical-DD.md | Architecture, routes, stack, known issues |
| deal-structure.md | Deal options, valuation scenarios, buyer Q&A |
| outreach-playbook.md | This file — acquirer categories, listing copy, intro scripts |
| ../contradictions-dd-audit.md | Deployed vs. drafted, known risks |
| ../einvoicers-de-release-queue.md | SEO tag fixes, deployment path |

---

## Next steps for owner

1. Decide deal structure (asset sale)
2. Set asking price range (low/base/high)
3. Choose broker/platform (Acquire.com, Flippa, etc.)
4. Prepare listing copy from this playbook
5. Fix SEO tags + hreflang (release queue Part 1) before listing
6. Consider adding payment processor + first Pro sales before sale (increases valuation)
