# Einvoicer roadmap: Dec 2026 – Jan 2027

Goal: make einvoicers.de genuinely sellable — clean codebase, fixed SEO tags, verifiable claims, path to first Pro revenue.

## Rules for the whole plan
- **No Polsia.** einvoicers.de is a static GitHub Pages site. Deploy by editing HTML/JS/CSS in `einvoicer/`, committing, and pushing. Owner deploys only.
- **No kiteledger.de.** kiteledger.de is a separate project. Do not mix its facts, batches, or queues into einvoicers.de.
- **No cold email/DM** (UWG §7). No accounts created by agents. No spend.
- **Facts only from einvoicers.de README.md and live pages.** No invented numbers.

## Phase 1: Scrub + fix contradictions (Dec 19-21)
- [x] Purge Polsia + kiteledger.de references from X/ docs, batches, exit-readiness
- [x] Create `X/einvoicers-de-release-queue.md` (repo-native release queue)
- [ ] Fix titles ≤60 chars on `/`, `/de/`, `/app.html` (release queue Part 1a)
- [ ] Fix meta descriptions ≤155 chars on `/`, `/de/` (release queue Part 1b)
- [ ] Fix hreflang self-reference on `/de/index.html` (release queue Part 1c)
- [ ] Verify no /e-rechnung-agenturen or /e-rechnung-alternativen routes needed (N/A for einvoicers.de)

## Phase 2: Make sellable (Dec 22 – Jan 7)
- [ ] Add privacy-compliant, cookie-free analytics (traffic verification for buyers)
- [ ] Integrate payment processor for Pro (Stripe / Lemon Squeezy / Paddle or self-sold license keys)
- [ ] Add executable test suite backing KoSIT/veraPDF/Peppol validation claims
- [ ] Prepare asset transfer list: domain (einvoicers.de), code repo, DNS/Cloudflare, license-key records

## Phase 3: First revenue (Jan 8-31)
- [ ] First Pro license sale (€39/year)
- [ ] First customer testimonial/review
- [ ] Buyer verification checklist completed (see exit-readiness/)

## Not in scope for einvoicers.de
- llms.txt DATEV-CSV claim (C1) — einvoicers.de has no llms.txt, no DATEV-CSV
- "Archiv für 8 Jahre" (C2) — einvoicers.de is client-side, no storage claim
- One-time vs subscription pricing (C3) — einvoicers.de is consistently subscription (Pro €39/year)
- lang="de" on /en pages (C4) — einvoicers.de has correct lang on all pages
- /e-rechnung-agenturen and /e-rechnung-alternativen (C6) — not einvoicers.de routes

- 19 Dec 12:06: Admin still sees "Checkout is not configured yet". Polsia (chat, 0 credits): test mode needs MOLLIE_TEST_KEY starting with test_ (or MOLLIE_API_KEY with test_); live mode needs PAYMENTS_LIVE=true + MOLLIE_API_KEY live_. MOLLIE_PROFILE_ID not checked. Webhook = NEXT_PUBLIC_APP_URL + /api/webhooks/mollie. App Secrets take effect only after a deploy → Redeploy needed. MOLLIE_TEST_KEY is listed in App Secrets. Admin account needs a confirmed email. Redeploy: owner clicks Website "…" → REDEPLOY (Claude's click was blocked).
- 19 Dec 12:24 ✅ FIRST END-TO-END TEST-MODE SUBSCRIPTION WORKS (after owner redeploy): payment tr_4etSZxG34VTjMeq9iB9bJ 6,90 € Paid (test card ****6992) → customer cst_vX2z5XbjjG → mandate mdt_Ao4JAGiR2t confirmed → 2 active subscriptions created automatically: sub_hg5aHGb4Ph / sub_mVV8ToQW4X = "KiteLedger Abo Pro intro" 6,90 €/1 month and "KiteLedger Abo Pro regular" 9,90 €/1 month. Start dates / times=11 not visible in the Mollie dashboard (not verified).
- Gaps for batch 8: /dashboard/billing shows only "Administrator access" for the admin, no plan / next charge date / invoices / cancel button → check with a normal (non-admin) test account, and show the subscription to admins too. Not yet tested: yearly, failed payment, cancellation via /vertraege-kuendigen, duplicate webhook, single pack 0,90 € (one test payment from 12:19 still "Open").
- 19 Dec 12:27 ✅ Cancellation test: /vertraege-kuendigen "Abos jetzt kündigen" → POST /api/contract-cancellation 200 → "Alle aktiven und zukünftigen Abos wurden in Mollie gekündigt. Zugang bis einschließlich 19. Januar 2027. Bestätigung per E-Mail." Mollie (test): sub_hg5aHGb4Ph + sub_mVV8ToQW4X both "Canceled" at 12:27. Still untested: yearly, failed payment, duplicate webhook, single pack.
