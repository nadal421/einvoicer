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
  // Legal notice (Impressum, required in DE/AT for commercial sites): your real details.
  operator: {
    name: '',
    address: '', // street, postcode city, country
    email: '',
    vatId: '', // if you have one
  },
};
