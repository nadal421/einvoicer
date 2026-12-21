// The only file you need to edit before launch.
export const CONFIG = {
  // Working name. Check the name and domain are free (EUIPO trademark search) before launch.
  brand: 'Einvoicer',
  // Mollie checkout link for the web-app Pro plan (€39/year).
  checkoutUrl: 'https://payment-links.mollie.com/payment/3GKCGTbR8Na4r9XaCp7th',
  // Lemon Squeezy validates Pro keys. Mollie handles checkout separately.
  licenseValidateUrl: 'https://api.lemonsqueezy.com/v1/licenses/validate',
  // Line printed on free-plan PDFs. Doubles as word-of-mouth marketing.
  freeWatermark: 'Created with Einvoicer – free EU e-invoice generator (Factur-X / ZUGFeRD / XRechnung)',
  supportEmail: 'einoiverde@gmail.com',
  // ---- E-invoice API (developers page) ----
  // Address of the deployed Cloudflare Worker, e.g. 'https://einvoicer-api.<name>.workers.dev'.
  // Empty = the page shows "early access" and hides the live examples.
  apiBaseUrl: 'https://einvoicer-api.einvoicer.workers.dev',
  // Sales switch. false = Buy buttons open the early-access request and pricing notes say
  // "paid plans open soon". Flip with `npm run sales -- open` once the AGB and AVV are in place.
  salesOpen: true,
  // Payment links per API plan (Mollie payment links or any checkout URL). Empty = the
  // buttons open the early-access request instead.
  apiCheckout: {
    starter: 'https://payment-links.mollie.com/payment/hmfbSvSzocGvX5uKwdYsv',
    pro: 'https://payment-links.mollie.com/payment/3GKCGTbR8Na4r9XaCp7th',
    business: 'https://payment-links.mollie.com/payment/2zobtbZYpP7ajV7ZWbtSy',
  },
  // Where early-access requests go while sales are not open yet.
  apiEarlyAccessUrl: 'mailto:einoiverde@gmail.com?subject=Einvoicer%20API%20early%20access&body=Company%3A%0AWebsite%3A%0AWhat%20software%20will%20create%20e-invoices%3F%0AExpected%20invoices%20per%20month%3A%0AFormats%20needed%20(ZUGFeRD%2C%20XRechnung%2C%20Peppol)%3A',
  // Sister service for converting EXISTING PDF invoices (owner-approved, 2026-12-20).
  kiteledgerUrl: 'https://kiteledger.de/',
  // Legal notice (Impressum, required in DE/AT for commercial sites): your real details.
  operator: {
    name: 'Giorgos Antoniou',
    address: 'Marienburger Straße 30, 10405 Berlin, Deutschland', // street, postcode city, country
    email: 'einoiverde@gmail.com',
    phone: '+49 151 68537085',
    vatId: '', // if you have one
  },
};
