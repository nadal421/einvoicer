# Einvoicer — Red-Team Due Diligence (einvoicers.de)
**Date:** 2026-12-19  
**Purpose:** The 12 hardest questions a buyer or acquirer's counsel will ask about einvoicers.de — with candid, non-defensive answers and price-adjustment levers.  
**Tone:** Direct, honest, no defensiveness. These are real risks; acknowledge them.

---

## Q1: Revenue is $0. Why should I pay anything for this?

**Candid answer:** einvoicers.de is a free client-side e-invoice generator with an optional Pro license key (€39/year). No checkout, no payment processor, no revenue to date. The product works (generates ZUGFeRD/Factur-X, XRechnung, Peppol BIS files validated against KoSIT/veraPDF/Peppol rules) but has no monetization integrated. First paying customer is the gating item, not a product defect.

**Price-adjustment lever:** Low scenario valuation applies (€5,000–€15,000) until first Pro license sale or first revenue event.

**Owner action needed:** Integrate license-key checkout (Stripe/Lemon Squeezy/Paddle or keep self-sold keys) to enable first sale.

---

## Q2: You depend on static hosting. What happens if the host shuts down?

**Candid answer:** einvoicers.de is a static HTML/JS site on GitHub Pages (CNAME: einvoicers.de). The entire codebase is in this repo and is portable to any static host (Vercel, Netlify, Cloudflare Pages, S3) within days. DNS (einvoicers.de) is owned and transferable. No proprietary platform lock-in.

**Price-adjustment lever:** Minor — portability mitigates the risk.

**Evidence:** All files are plain HTML/JS/CSS in `einvoicer/`; no build step, no server dependency.

---

## Q3: You have no payment processor. How do you monetize?

**Candid answer:** einvoicers.de has no payment integration. Pro (€39/year) is sold via license key entered in the app settings tab. No Mollie, no Stripe, no checkout flow. Revenue is $0 because no payment mechanism is live.

**Price-adjustment lever:** Medium — adding a payment processor is straightforward but is development work the buyer must fund or execute.

---

## Q4: You claim EN 16931 compliance and validated output. What's your liability if a generated invoice is wrong?

**Candid answer:** einvoicers.de does NOT claim legal compliance or certification. README.md states: "Every output is tested against the official KoSIT validator (XRechnung) and veraPDF (PDF/A-3)." The user enters the data and remains responsible for invoice content. FAQ: "Einvoicer erzeugt technisch korrekte Dateien aus Ihren Angaben. Für den Inhalt Ihrer Rechnungen sind Sie verantwortlich." Liability remains with the user.

**Price-adjustment lever:** Medium — product limitation, not a defect. Disclaimer is explicit and prominent.

**Evidence:** README.md; FAQ on index.html and de/index.html; footer disclaimer on app.html.

---

## Q5: How does asset transfer work for einvoicers.de?

**Candid answer:** einvoicers.de is a static-site asset sale: domain (einvoicers.de), codebase (this repo), IP, and any customer/license list. No legal entity is tied to the site (no Einzelunternehmen/GmbH structure claimed for einvoicer specifically). The buyer re-points DNS and redeploys the static files. No employment, no contractor, no payment processor contracts to transfer.

**Price-adjustment lever:** Minor — clean asset sale, no entity liabilities.

**Owner action needed:** Prepare asset transfer list (domain, code repo, DNS/Cloudflare, license-key records if any).

---

## Q6: You have no customer reviews, testimonials, or case studies. How do I validate demand?

**Candid answer:** Zero reviews, zero public testimonials. Demand validation rests on: (1) the SEO foundation (54 URLs in sitemap, German + English + French pages, industry pages), (2) client-side validation claims (KoSIT, veraPDF, Peppol), (3) competitor positioning (free, no-upload, browser-based). No First Proof runbook exists for einvoicers.de yet.

**Price-adjustment lever:** High — no social proof keeps valuation at the low end until first users and reviews exist.

---

## Q7: The homepage says "no upload" but the app has an "Open & check" tab. Is data really local?

**Candid answer:** Yes. The "Open & check" tab reads XRechnung/ZUGFeRD/Peppol files locally in the browser via FileReader API. Nothing is uploaded to a server. The PDF generation (pdf-lib) also runs client-side. The README confirms: "No upload, no sign-up."

**Price-adjustment lever:** Minor — this is a real technical differentiator (privacy-by-design), verifiable in the code.

**Evidence:** app.html "Open & check" tab uses `input type="file"` read locally; index.html trust section: "Nothing is uploaded to a server."

---

## Q8: Which languages does the site support, and are they complete?

**Candid answer:** English (`/`, lang="en"), German (`/de/`, lang="de"), French (`/fr/`, lang="fr"). All three have homepage content. The app UI (app.html) is English-only with a language switcher (data-uilang). Some deeper pages exist only in German (branchen/, de/*.html). English and French have homepage-only coverage.

**Price-adjustment lever:** Minor — translation gaps are content work, not product gaps.

---

## Q9: The hreflang on /de/ points to the wrong URL. Is that a bigger SEO problem?

**Candid answer:** de/index.html line 24 has `hreflang="de" href="https://einvoicers.de/index.html"` — it should point to `https://einvoicers.de/index.html` (English) being correct but the German self-reference points to the English page. This is a minor hreflang misconfiguration that can confuse Google about which language variant to serve. Fix is a one-line HTML edit.

**Price-adjustment lever:** Minor — quick HTML fix.

**Owner action needed:** Fix hreflang on de/index.html (release queue Part 1c).

---

## Q10: Titles and meta descriptions exceed recommended lengths. Does this matter?

**Candid answer:** index.html title ~84 chars (>60), meta ~174 chars (>155); de/index.html title ~70 chars (>60), meta ~170 chars (>155); app.html title ~79 chars (>60). Search results will truncate these. Minor SEO issue, easy to fix.

**Price-adjustment lever:** Minor — quick HTML fix (release queue Part 1a/1b).

---

## Q11: You have no analytics. How do I verify traffic claims?

**Candid answer:** No Google Analytics, no Plausible, no tracking installed on einvoicers.de. Traffic claims cannot be verified from the repo alone. The site is static with no server-side logs accessible in this workspace.

**Price-adjustment lever:** Minor — low/unknown traffic is priced into the low scenario. Buyer can add privacy-compliant analytics post-acquisition.

**Owner action needed:** Add lightweight, cookie-free analytics (or provide hosting access) if traffic verification is needed during DD.

---

## Q12: What happens if the E-Rechnung mandate timeline changes?

**Candid answer:** The German E-Rechnung mandate (Wachstumschancengesetz, § 14 UStG) is law: receive since 1.1.2025, send from 1.1.2027 (>800.000 € turnover) and 1.1.2028 (all B2B). einvoicers.de positions for this tailwind. If the timeline shifts, demand could be delayed, but the receive-obligation (since 2025) is already in force and creates ongoing demand for tools that open/check e-invoices.

**Price-adjustment lever:** Medium — regulatory tailwind is positive; timing risk exists.

---

## Summary: Price-Adjustment Levers

| Issue | Levers | Impact |
|-------|--------|--------|
| $0 revenue | Low scenario until first Pro license sale | High |
| Single founder | Clean codebase handoff; documentation | Medium |
| No reviews/social proof | First-user testimonials post-acquisition | High |
| No payment processor | Add Stripe/Lemon Squeezy/Paddle for Pro sales | Medium |
| hreflang + title/meta too long | Release queue Part 1 (one-line HTML edits) | Low |
| No analytics | Add privacy-compliant analytics post-acquisition | Low |
