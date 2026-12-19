# Einvoicer — Cookie-Free Analytics Config Spec (einvoicers.de)
**Date:** 2026-12-19  
**Target:** Owner deployment (no external sends, no spend)  
**Status:** Ready for owner to activate

---

## Part 1: Requirements

- **Cookie-free:** No cookies, no localStorage for tracking, no consent banner needed for essential events
- **Privacy-compliant:** No personal data collected (no IP anonymization needed if IP is not stored)
- **Buyer-verifiable:** Traffic data exportable as CSV/JSON for DD
- **Lightweight:** Single script, <5KB, no blocking of page render
- **Self-hosted or privacy-first SaaS:** Data stays within EU or with a privacy-compliant provider

---

## Part 2: Recommended providers

| Provider | Model | Cookie-free | EU data | Self-hostable | Notes |
|----------|-------|-------------|---------|---------------|-------|
| **Plausible** | SaaS, open-source core | Yes | EU option | Yes (Docker) | Script hosted on plausible.io or self-hosted |
| **Umami** | SaaS or self-hosted | Yes | Self-hosted | Yes (Docker) | Fully self-hostable, no external calls |
| **Cloudflare Web Analytics** | SaaS (Cloudflare) | Yes | Yes | No | Already on Cloudflare if using Pages; zero-config |
| **Matomo** | SaaS or self-hosted | Yes | Yes | Yes (PHP/MySQL) | Full-featured, heavier |

**Recommended:** Cloudflare Web Analytics (if einvoicers.de is on Cloudflare Pages) or self-hosted Umami/Plausible.

---

## Part 3: Implementation spec

### Option A: Cloudflare Web Analytics (zero-config)

Add to `<head>` of each HTML page:

```html
<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{"token": "OWNER_CF_TOKEN"}'></script>
```

**Owner action:** Create Cloudflare Web Analytics token in Cloudflare dashboard, replace `OWNER_CF_TOKEN`.

### Option B: Self-hosted Plausible (Docker)

```html
<script defer data-domain="einvoicers.de" src="https://analytics.einvoicers.de/js/script.js"></script>
```

**Owner action:** Deploy Plausible on own infrastructure, point `script.js` at own domain.

### Option C: Self-hosted Umami (Docker)

```html
<script defer data-website-id="OWNER_UMAMI_ID" src="https://analytics.einvoicers.de/umami.js"></script>
```

**Owner action:** Deploy Umami, create website entry, get website ID.

---

## Part 4: Events to track (privacy-compliant, no cookies)

| Event | Trigger | Properties |
|-------|---------|------------|
| `page_view` | Any page load | path, referrer, lang |
| `invoice_created` | User downloads e-invoice | format (zugferd/xrechnung/peppol), plan (free/pro) |
| `invoice_opened` | User opens received e-invoice | format |
| `license_viewed` | User views Pro pricing | plan (pro), price |
| `checkout_started` | User clicks buy Pro | price |
| `checkout_completed` | Payment success | order_id, plan, price |
| `license_activated` | User enters licence key | key_prefix, is_valid |

**Implementation:** Lightweight `sendEvent(name, props)` function in `js/analytics.js` that calls the provider's API. No personal data in properties.

---

## Part 5: Data export for buyer DD

- **Plausible/Umami:** Built-in CSV/JSON export from dashboard
- **Cloudflare Web Analytics:** Export via Cloudflare API or dashboard
- **Self-hosted:** Direct SQL query or built-in export

**Owner action:** Enable analytics, wait for traffic, export sample data for buyer verification.

---

## Part 6: Owner actions (not OpenCode)

1. Select provider (Cloudflare WA / Plausible / Umami)
2. Deploy or sign up — owner only
3. Add analytics script to `einvoicer/*.html` and `einvoicer/de/*.html`
4. Verify no cookies are set (check browser DevTools → Application → Cookies)
5. Export traffic data for buyer DD
