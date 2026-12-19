# Einvoicer — Checkout & Licensing Integration Spec (einvoicers.de)
**Date:** 2026-12-19  
**Target:** Owner deployment (no external sends, no spend)  
**Status:** Ready for owner to wire live keys

---

## Part 1: Pro licence checkout model

**Product:** Pro licence for the web app (einvoicers.de) — €39/year, one-time fee per year, no automatic renewal.  
**Delivery:** Licence key by email; user enters it in `app.html` → Settings → Pro licence.  
**Activation:** Client-side key validation (format check + optional server signature verification). Key stored in `localStorage`.

**When no payment processor is integrated (current state):**
- "Get Pro" button opens `mailto:` to owner with subject "Einvoicer Pro licence request"
- Owner manually creates licence key and replies by email

**When payment processor is integrated (owner action):**
1. Customer clicks "Get Pro" → checkout page (hosted by processor)
2. Customer pays €39/year → processor webhook fires → owner system generates licence key
3. Licence key emailed to customer + shown on success page
4. Customer enters key in app → features unlocked

---

## Part 2: Checkout provider options (owner selects one)

| Provider | Model | Integration effort | Notes |
|----------|-------|-------------------|-------|
| **Stripe** | Payment Links or Checkout | Medium | `stripe.com`, API keys, webhook for `checkout.session.completed` |
| **Lemon Squeezy** | Merchant of record, licence API | Low | `lemonsqueezy.com`, handles VAT, auto-generates licence keys |
| **Paddle** | Merchant of record | Medium | `paddle.com`, handles VAT, licence key API |
| **Self-sold (manual)** | Mailto + email key | None | No processor needed; owner manually creates keys |

**Recommended for MVP:** Lemon Squeezy or Paddle (merchant of record handles EU VAT). Stripe requires the seller to handle VAT registration.

---

## Part 3: Licence key format & validation

**Key format:** `EINV-XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX` (36 hex chars + prefix)

**Client-side validation** (`js/license.js` — to be created by owner):
1. Format check: regex `^EINV-[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$`
2. Expiry check: key embeds issue date; valid for 365 days
3. Optional: server-side signature verification (if processor provides webhook)

**Storage:** `localStorage.setItem('einvoicer_license_key', key)` — no server round-trip needed for basic validation.

**Feature gates when Pro active:**
- No footer line on PDFs (`opts.watermark` undefined)
- Unlimited saved customers (remove 3-customer limit)
- Unlimited CSV batch (remove 2-per-file limit)
- Email support badge

---

## Part 4: Webhook & entitlement boundaries (when processor is live)

**Events to handle:**
| Event | Trigger | Action |
|-------|---------|--------|
| `payment.completed` | Processor webhook | Generate licence key, email to customer, log order |
| `payment.refunded` | Processor webhook | Mark licence key as revoked |
| `subscription.cancelled` | Processor webhook (if recurring) | Mark licence key as expired at end of term |

**Entitlement boundaries:**
- Licence key is valid for 365 days from issue date
- No automatic renewal (one-time per year)
- Key works offline (client-side expiry check)
- If processor webhook is down, key still works until expiry date

**Owner must provide:**
- Processor API keys (test + live) — **owner only**
- Webhook endpoint URL (if self-hosted) or processor dashboard config
- Licence key generation algorithm
- Email template for key delivery

---

## Part 5: Sales copy (for checkout page)

**Above payment form:**
```
Einmalzahlung – kein Abo.
Sie erhalten eine Rechnung zur Vorsteuer-Abzugsfähigkeit für Ihr Unternehmen.
Rechnung downloadbar nach Zahlung.
```

**After successful payment:**
```
Zahlung erfolgreich. Ihr Lizenzschlüssel wurde per E-Mail gesendet.
[Lizenzschlüssel anzeigen] [Rechnung herunterladen]
```

**On Pro licence card (app.html settings):**
```
Pro-Lizenz: 39 € / Jahr
Einmalzahlung, keine automatische Verlängerung.
Lizenzschlüssel sofort nach Zahlung gültig.
```

---

## Part 6: Owner actions (not OpenCode)

1. Select and sign up with a payment processor (Stripe / Lemon Squeezy / Paddle) — owner only
2. Create test-mode and live-mode API keys — owner only
3. Implement webhook handler (or use processor's hosted licence key delivery)
4. Create `js/license.js` with key validation logic
5. Wire "Get Pro" button to checkout URL (replace `mailto:` fallback)
6. Test one end-to-end purchase in test mode — owner only
