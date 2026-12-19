# Einvoicer — Buyer Verification Checklist
**Date:** 2026-12-19  
**Project:** einvoicers.de — client-side EU e-invoice generator (ZUGFeRD / Factur-X, XRechnung, Peppol BIS)  
**Purpose:** Separate what a buyer can verify in the repo/local vs. on live einvoicers.de vs. what is blocked until owner provides access.

---

## (a) Verifiable in repo / local tests (no owner access needed)

| # | Item | How to verify | Status |
|---|------|---------------|--------|
| A1 | Static site architecture | All files are plain HTML/JS/CSS in `einvoicer/`; no build step, no backend | Verifiable |
| A2 | No upload claim | `app.html` uses `input type="file"` read via FileReader API; `index.html` trust section: "Nothing is uploaded to a server" | Verifiable |
| A3 | Client-side PDF generation | `vendor/pdf-lib.min.js` bundled; PDF generation runs in browser | Verifiable |
| A4 | Client-side validation | `js/validate.js`, `js/cii.js`, `js/ubl.js` present | Verifiable |
| A5 | No login/registration | No auth forms, no session storage, no login endpoints in any HTML/JS | Verifiable |
| A6 | lang attributes correct | `index.html` lang="en"; `de/index.html` lang="de"; `app.html` lang="en" | Verifiable |
| A7 | Canonical tags present | Each page has `<link rel="canonical">` pointing to itself | Verifiable |
| A8 | hreflang present (bug known) | All pages have hreflang alternates; `/de/` self-reference bug (points to English URL) | Partially verifiable (bug visible) |
| A9 | No customer data stored | No database, no server-side storage, no user accounts | Verifiable |
| A10 | README claims match pages | README.md describes Free €0 / Pro €39/year; matches index.html and de/index.html pricing | Verifiable |
| A11 | SEO tags lengths | Count chars: titles/meta on 3 pages exceed limits (see C5) | Verifiable (issue visible) |
| A12 | Sitemap.xml valid | 54 URLs, DE/EN/FR, lastmod dates present | Verifiable |
| A13 | robots.txt present | `einvoicer/robots.txt` allows all, points to sitemap | Verifiable |

---

## (b) Verifiable on live einvoicers.de (owner must provide URL / access)

| # | Item | How to verify | Status |
|---|------|---------------|--------|
| B1 | Site loads and renders | Open https://einvoicers.de/ in browser | Needs live check |
| B2 | Invoice generation works end-to-end | Fill form in app.html → download ZUGFeRD/XRechnung/Peppol → file opens | Needs live check |
| B3 | Open & check received e-invoice | Drop a XRechnung/ZUGFeRD/Peppol file in app.html → displayed readably | Needs live check |
| B4 | SEO tags render correctly | View page source on live site → title ≤60, meta ≤155, hreflang fixed | Needs live check (after Part 1 deploy) |
| B5 | hreflang self-reference fixed | `/de/` hreflang=de points to `https://einvoicers.de/de/index.html` | Needs live check (after Part 1c deploy) |
| B6 | No server errors | All 54 sitemap URLs return 200 | Needs live check |
| B7 | HTTPS valid | Certificate valid, no mixed content warnings | Needs live check |
| B8 | Mobile responsive | Site renders on mobile viewport | Needs live check |

---

## (c) Blocked until owner provides auth/deploy access

| # | Item | Blocker | Owner action needed |
|---|------|---------|---------------------|
| C1 | Deploy SEO fixes (titles, meta, hreflang) | Owner must edit HTML, commit, push to GitHub Pages | Edit `einvoicer/index.html`, `de/index.html`, `app.html`; commit + push |
| C2 | Traffic/analytics verification | No analytics installed on einvoicers.de | Owner adds privacy-compliant analytics OR provides GitHub Pages / hosting access for log review |
| C3 | First Pro license sale / revenue | No payment processor integrated | Owner integrates Stripe / Lemon Squeezy / Paddle or arranges self-sold license keys |
| C4 | Asset transfer | Domain einvoicers.de, code repo, DNS/Cloudflare | Owner prepares transfer list and initiates transfer at sale |
| C5 | Executable test suite for validation claims | No test suite in repo backing KoSIT/veraPDF/Peppol claims | Owner adds test suite or documents gap as known liability |
| C6 | GitHub Pages deploy access | OpenCode does not deploy or push | Owner deploys Part 1 fixes |

---

## Mock vs. live proof separation

**Mock / fixture-only (NOT live-verified):**
- README.md validation claims (KoSIT, veraPDF, Peppol) — stated but not backed by executable test suite in repo
- All SEO tag length claims (titles >60, meta >155) — measured from local HTML files, not verified against live rendered output
- "No upload" claim — verifiable in code, but live behavior depends on actual deployment

**Live-verified (requires owner deploy + URL access):**
- None yet — Part 1 SEO fixes not yet deployed
- B1–B8 above are all pending live verification

**Blocked (owner action required):**
- C1–C6 above
