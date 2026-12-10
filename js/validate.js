// Pre-flight checks for the most common EN 16931, XRechnung (BR-DE) and Peppol rules.
// This is a guard against obvious mistakes, not a replacement for the official
// KoSIT / Peppol schematron validators (run those in CI on sample output).
import { computeTotals, NEEDS_EXEMPTION_REASON } from './model.js';

export function ibanValid(iban) {
  const s = (iban || '').replace(/\s+/g, '').toUpperCase();
  if (!/^[A-Z]{2}\d{2}[A-Z0-9]{10,30}$/.test(s)) return false;
  const moved = s.slice(4) + s.slice(0, 4);
  let rem = 0;
  for (const ch of moved) {
    const v = ch >= 'A' ? String(ch.charCodeAt(0) - 55) : ch;
    for (const d of v) rem = (rem * 10 + Number(d)) % 97;
  }
  return rem === 1;
}

// Belgian enterprise number (KBO/BCE): 10 digits, last two = 97 - (first eight mod 97).
export function beEnterpriseValid(n) {
  const d = String(n || '').replace(/\D/g, '');
  if (d.length !== 10) return false;
  return 97 - (Number(d.slice(0, 8)) % 97) === Number(d.slice(8));
}

const VAT_ID = /^[A-Z]{2}[A-Z0-9+*.]{2,13}$/;
const ISO_DATE = /^\d{4}-\d{2}-\d{2}$/;

// profile: 'facturx' | 'xrechnung' | 'peppol'
export function validateInvoice(inv, profile = 'facturx') {
  const errors = [];
  const warnings = [];
  const err = (rule, msg) => errors.push({ rule, msg });
  const warn = (rule, msg) => warnings.push({ rule, msg });
  const s = inv.seller || {};
  const b = inv.buyer || {};
  const pay = inv.payment || {};

  if (!inv.number) err('BR-02', 'Invoice number is required.');
  if (!ISO_DATE.test(inv.issueDate || '')) err('BR-03', 'Issue date is required.');
  if (!inv.currency) err('BR-05', 'Currency is required.');
  if (!s.name) err('BR-06', 'Seller name is required.');
  if (!b.name) err('BR-07', 'Buyer name is required.');
  if (!s.country) err('BR-09', 'Seller country is required.');
  if (!b.country) err('BR-11', 'Buyer country is required.');
  if (!inv.lines || inv.lines.length === 0) err('BR-16', 'At least one invoice line is required.');
  (inv.lines || []).forEach((l, i) => {
    if (!l.name) err('BR-25', `Line ${i + 1}: item name is required.`);
    if (l.quantity === '' || l.quantity === null || isNaN(Number(l.quantity))) err('BR-22', `Line ${i + 1}: quantity is required.`);
    if (Number(l.unitPrice) < 0) err('BR-27', `Line ${i + 1}: unit price must not be negative.`);
    if (l.vatCategory === 'S' && !(Number(l.vatRate) > 0)) err('BR-S-05', `Line ${i + 1}: standard rate needs a VAT rate above 0.`);
  });
  if (String(inv.typeCode) === '381' && !inv.precedingInvoiceNumber) warn('BT-25', 'A credit note should name the invoice it corrects.');
  if (inv.dueDate && inv.issueDate && inv.dueDate < inv.issueDate) warn('DUE', 'Due date is before the issue date.');

  const cats = new Set((inv.lines || []).map((l) => l.vatCategory));
  const hasVatOrTaxNo = s.vatId || s.taxNumber;
  if (!s.vatId && !s.taxNumber && !s.registrationId) err('BR-CO-26', 'Give your VAT ID, tax number or commercial register number so the buyer can identify you.');
  if (cats.has('S') && !hasVatOrTaxNo) err('BR-S-02', 'Standard-rated invoices need the seller VAT ID or tax number.');
  if (cats.has('AE')) {
    if (!s.vatId) err('BR-AE-02', 'Reverse charge needs the seller VAT ID.');
    if (!b.vatId) err('BR-AE-02', 'Reverse charge needs the buyer VAT ID.');
  }
  if (cats.has('K')) {
    if (!s.vatId) err('BR-IC-02', 'Intra-community supply needs the seller VAT ID.');
    if (!b.vatId) err('BR-IC-02', 'Intra-community supply needs the buyer VAT ID.');
    if (!inv.deliveryDate) err('BR-IC-11', 'Intra-community supply needs a delivery date.');
  }
  if ([...cats].some((c) => NEEDS_EXEMPTION_REASON.includes(c)) && !inv.exemptionReason)
    warn('BR-E-10', 'No exemption reason entered: a generic default text will be used. Add the legal reference (e.g. "§ 19 UStG").');
  if (s.vatId && !VAT_ID.test(s.vatId)) err('VAT-ID', 'Seller VAT ID must start with the 2-letter country prefix (e.g. DE123456789).');
  if (b.vatId && !VAT_ID.test(b.vatId)) err('VAT-ID', 'Buyer VAT ID must start with the 2-letter country prefix.');

  if (pay.meansCode === '58' || pay.meansCode === '30') {
    if (!pay.iban) err('BR-61', 'Credit transfer needs an IBAN / account number.');
  }
  if (pay.iban && /^[A-Z]{2}/i.test(pay.iban.trim()) && !ibanValid(pay.iban)) err('IBAN', 'The IBAN check digits are wrong.');

  const t = computeTotals(inv);
  if (t.duePayable > 0 && !inv.dueDate && !pay.terms) err('BR-CO-25', 'An amount is due: give a due date or payment terms.');

  if (profile === 'xrechnung') {
    if (!inv.buyerReference) err('BR-DE-15', 'XRechnung needs a buyer reference (Leitweg-ID for public authorities).');
    if (!s.city || !s.postcode) err('BR-DE-3/4', 'XRechnung needs the seller city and postcode.');
    if (!b.city || !b.postcode) err('BR-DE-7/8', 'XRechnung needs the buyer city and postcode.');
    if (!s.contactName) err('BR-DE-5', 'XRechnung needs a seller contact name.');
    if (!s.phone) err('BR-DE-6', 'XRechnung needs a seller contact phone.');
    if (!s.email) err('BR-DE-7', 'XRechnung needs a seller contact email.');
    if (!s.endpointId) err('BR-DE-SELLER-EAS', 'XRechnung needs the seller electronic address (e.g. invoice email).');
    if (!b.endpointId) err('BR-DE-BUYER-EAS', 'XRechnung needs the buyer electronic address (e.g. invoice email).');
    if (!pay.meansCode) err('BR-DE-1', 'XRechnung needs payment instructions.');
  }
  for (const [who, p] of [['Seller', s], ['Buyer', b]]) {
    if (p.endpointScheme === '0208' && p.endpointId && !beEnterpriseValid(p.endpointId)) err('PEPPOL-COMMON-R043', `${who} Belgian enterprise number has wrong check digits.`);
    if (/^BE/.test(p.vatId || '') && !beEnterpriseValid(p.vatId)) err('VAT-ID-BE', `${who} Belgian VAT ID has wrong check digits.`);
  }
  if (profile === 'peppol') {
    if (!inv.buyerReference && !inv.orderReference) err('PEPPOL-R003', 'Peppol needs a buyer reference or an order reference.');
    if (!s.endpointId) err('PEPPOL-R020', 'Peppol needs the seller Peppol ID (endpoint).');
    if (!b.endpointId) err('PEPPOL-R010', 'Peppol needs the buyer Peppol ID (endpoint).');
    if (s.endpointScheme === 'EM' || b.endpointScheme === 'EM') err('PEPPOL-EAS', 'Peppol endpoints cannot be email addresses: use a scheme such as 0208 (BE) or 0106 (NL).');
  }
  return { ok: errors.length === 0, errors, warnings, totals: t };
}
