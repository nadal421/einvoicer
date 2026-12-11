// The only file you need to edit before launch.
export const CONFIG = {
  // Working name. Check the name and domain are free (EUIPO trademark search) before launch.
  brand: 'Einvoicer',
  // Lemon Squeezy checkout link for the Pro plan (merchant of record: it collects
  // and remits EU VAT / worldwide sales tax for you). Leave empty until the account exists.
  checkoutUrl: '',
  // Lemon Squeezy public license API. Keys are created automatically on purchase.
  licenseValidateUrl: 'https://api.lemonsqueezy.com/v1/licenses/validate',
  // Line printed on free-plan PDFs. Doubles as word-of-mouth marketing.
  freeWatermark: 'Created with Einvoicer – free EU e-invoice generator (Factur-X / ZUGFeRD / XRechnung)',
  supportEmail: '',
  // ---- E-invoice API (developers page) ----
  // Address of the deployed Cloudflare Worker, e.g. 'https://einvoicer-api.<name>.workers.dev'.
  // Empty = the page shows "early access" and hides the live examples.
  apiBaseUrl: '',
  // Payment links per API plan (Mollie payment links or any checkout URL). Empty = the
  // buttons open the early-access request instead.
  apiCheckout: { starter: '', pro: '', business: '' },
  // Where early-access requests go while sales are not open yet.
  apiEarlyAccessUrl: 'https://github.com/nadal421/einvoicer/issues/new?title=API+early+access&body=Company%3A%0AWebsite%3A%0AWhat+software+will+create+e-invoices%3F%0AExpected+invoices+per+month%3A%0AFormats+needed+(ZUGFeRD%2C+XRechnung%2C+Peppol)%3A',
  // Legal notice (Impressum, required in DE/AT for commercial sites): your real details.
  operator: {
    name: '',
    address: '', // street, postcode city, country
    email: '',
    vatId: '', // if you have one
  },
};
