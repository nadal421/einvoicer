# Einvoicer — Monetization & Conversion Spec (einvoicers.de)
**Date:** 2026-12-19  
**Target:** Owner deployment (no external sends, no spend)  
**Focus:** Revenue mechanics — Pro license checkout, tax-deductibility copy, activation tracking  
**Facts source:** einvoicers.de/README.md and live pages only

---

## Part 1: Pro license checkout clarity

**Current state:** Pro is €39/year, sold via license key entered in app settings tab. No checkout, no payment processor, no automated sale.

**Issues to fix:**
- No payment processor integrated — Pro cannot be purchased on the site
- No tax-deductibility note (Rechnung für Vorsteuerabzug)
- No invoice/receipt download after license purchase
- No license key validation or expiry tracking

**Copy additions (when payment processor is added):**

**On Pro license card:**
```
Einmalzahlung pro Jahr – keine automatische Verlängerung.
Keine Umsatzsteuer ausgewiesen (§ 19 UStG Kleinunternehmer, falls anwendbar).
Rechnung zum Download nach Kauf.
```

**On checkout page (above payment form):**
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

---

## Part 2: Tax-deductibility / invoice copy

**Rationale:** German B2B buyers need a proper invoice for tax purposes.

**Invoice template:**
```
Rechnungsnummer: [order ID]
Rechnungsdatum: [date]
Leistungsdatum: [date]

Leistung: Einmalkauf Einvoicer Pro Lizenz – 1 Jahr
Betrag: 39,00 €
USt: 0 % gemäß § 19 UStG (Kleinunternehmer)
Gesamt: 39,00 €

Zahlungsart: [payment method]
Zahlungsstatus: Bezahlt

Aussteller: Einvoicer
```

---

## Part 3: License activation UX

**Scenario:** User on free tier wants to upgrade to Pro.

**UX flow:**
1. User clicks "Pro holen" or enters license key in settings
2. If no payment processor: show "Pro-Lizenz auf Anfrage — kontaktieren Sie uns" with contact link
3. If payment processor integrated: one-click checkout → license key by email → activate in app

**Copy:**
```
Pro-Lizenz: 39 € / Jahr
Einmalzahlung, keine automatische Verlängerung.
Lizenzschlüssel sofort nach Zahlung gültig.
```

---

## Part 4: Activation & conversion tracking spec

**Goal:** Give any buyer verifiable demand data (not vanity metrics). Events, funnels, UTM hygiene, cohorts.

### Events to track (client-side, privacy-compliant, no cookies needed)

| Event | Trigger | Properties |
|-------|---------|------------|
| `page_view` | Any page load | path, referrer, lang |
| `invoice_created` | User downloads e-invoice | format (zugferd/xrechnung/peppol), is_free |
| `invoice_opened` | User opens received e-invoice | format, is_free |
| `license_viewed` | User views Pro pricing | plan (pro), price |
| `checkout_started` | User clicks buy Pro | price |
| `checkout_completed` | Payment success | order_id, plan, price, is_new_customer |
| `license_activated` | User enters license key | key_prefix, is_valid |

### Funnel stages

1. **Landing:** Page view on / or /de/
2. **Create:** User enters invoice data → downloads
3. **Open:** User opens received e-invoice
4. **Upgrade:** User views Pro pricing → checkout_started
5. **Pay:** checkout_completed (first Pro sale)
6. **Activate:** license_activated

### Conversion metrics to report

| Metric | Definition | Target |
|--------|-----------|--------|
| Visitor→Create rate | invoice_created / page_view | >10% |
| Create→Pay rate | checkout_completed / invoice_created | >2% |
| Free→Pro rate | checkout_completed / unique visitors | >1% |

### UTM hygiene

**Required UTM parameters for all inbound campaigns:**
- `utm_source` (e.g., linkedin, directory, partner)
- `utm_medium` (e.g., social, email, organic)
- `utm_campaign` (e.g., launch-2026-12, er-pflicht-2027)

### Implementation note

Tracking should be lightweight, privacy-compliant (no personal data, no cookies for essential events), and exportable as CSV/JSON for buyer verification. Avoid Google Analytics or similar third-party trackers that require consent banners.
