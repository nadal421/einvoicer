# Einvoicer: EU e-invoices (ZUGFeRD / Factur-X, XRechnung, Peppol)

Create EN 16931 e-invoices in the browser or with one REST call. Every output is tested against the official **KoSIT validator** (XRechnung) and **veraPDF** (PDF/A-3).

- **Free web app**: create ZUGFeRD / XRechnung and open received XRechnung files. Runs in your browser, no upload, no sign-up. → https://nadal421.github.io/einvoicer/
- **REST API for software makers**: invoice JSON in, ZUGFeRD PDF or XRechnung (UBL/CII) out; parse and validate received e-invoices. → https://nadal421.github.io/einvoicer/developers.html
- **WooCommerce plugin**: attaches the e-invoice to order emails. → https://nadal421.github.io/einvoicer/woocommerce.html

Germany: every business must be able to receive e-invoices since 2025 and send them from 2027/2028 ([timeline](https://nadal421.github.io/einvoicer/germany-e-invoicing-mandate.html) · [deutsch](https://nadal421.github.io/einvoicer/de/e-rechnungspflicht.html)).

## API quick start (no key needed for the free plan)

```bash
curl -X POST "https://einvoicer-api.einvoicer.workers.dev/v1/invoices?format=facturx" \
  -H "Content-Type: application/json" -o invoice.pdf \
  -d '{"number":"RE-1001","issueDate":"2027-01-15",
       "seller":{"name":"Muster GmbH","street":"Hauptstr. 1","postcode":"10115","city":"Berlin","country":"DE","vatId":"DE123456789","email":"rechnung@muster.de"},
       "buyer":{"name":"Kunde AG","street":"Ring 2","postcode":"80331","city":"München","country":"DE"},
       "payment":{"iban":"DE89370400440532013000"},
       "lines":[{"name":"Beratung","quantity":2,"unitCode":"HUR","unitPrice":95,"vatRate":19}]}'
```

`format` = `facturx` (ZUGFeRD PDF/A-3), `xrechnung-cii`, `xrechnung-ubl`, `peppol` or `cii`. Endpoints: `/v1/invoices`, `/v1/validate`, `/v1/parse`, `/v1/health`.
OpenAPI: [openapi.json](https://nadal421.github.io/einvoicer/openapi.json) · Examples for PHP, Python, Node: [code examples](https://nadal421.github.io/einvoicer/e-invoice-code-examples.html) · Also on [RapidAPI](https://rapidapi.com/nadal421/api/e-invoice-api-zugferd-factur-x-xrechnung-peppol).

## Plans

| Plan | Documents / month | Price |
|---|---|---|
| Free | 50 (small footer line on PDFs) | €0 |
| Starter | 1,000 | €19 / month |
| Pro | 10,000 | €49 / month |
| Business | 100,000 | €149 / month |

No invoice data is stored. Paid plans open in early 2027; the free plan works now. [Request early access](https://nadal421.github.io/einvoicer/developers.html#pricing) · Questions: einoiverde@gmail.com
