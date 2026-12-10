// OASIS UBL 2.1 Invoice for XRechnung 3.0 (Germany) and Peppol BIS Billing 3.0
// (Belgium, Netherlands, Nordics, and cross-border Peppol). Element order follows the XSD.
import { computeTotals, fmt2, fmtDec, escapeXml as x } from './model.js';

export const CUSTOMIZATIONS = {
  xrechnung: 'urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0',
  peppol: 'urn:cen.eu:en16931:2017#compliant#urn:fdc:peppol.eu:2017:poacc:billing:3.0',
};
const PROFILE_ID = 'urn:fdc:peppol.eu:2017:poacc:billing:01:1.0';

const el = (tag, val, attrs = '') =>
  val === undefined || val === null || val === '' ? '' : `<${tag}${attrs}>${x(val)}</${tag}>`;

function taxCategory(tag, category, rate, reason) {
  return `<${tag}><cbc:ID>${x(category)}</cbc:ID>${category === 'O' ? '' : `<cbc:Percent>${fmtDec(rate, 2)}</cbc:Percent>`}${el(
    'cbc:TaxExemptionReason',
    reason,
  )}<cac:TaxScheme><cbc:ID>VAT</cbc:ID></cac:TaxScheme></${tag}>`;
}

function party(tag, p, { withContact }) {
  const endpoint = p.endpointId ? `<cbc:EndpointID schemeID="${x(p.endpointScheme || 'EM')}">${x(p.endpointId)}</cbc:EndpointID>` : '';
  const vat = p.vatId
    ? `<cac:PartyTaxScheme><cbc:CompanyID>${x(p.vatId)}</cbc:CompanyID><cac:TaxScheme><cbc:ID>VAT</cbc:ID></cac:TaxScheme></cac:PartyTaxScheme>`
    : '';
  const fc = p.taxNumber
    ? `<cac:PartyTaxScheme><cbc:CompanyID>${x(p.taxNumber)}</cbc:CompanyID><cac:TaxScheme><cbc:ID>FC</cbc:ID></cac:TaxScheme></cac:PartyTaxScheme>`
    : '';
  const contact =
    withContact && (p.contactName || p.phone || p.email)
      ? `<cac:Contact>${el('cbc:Name', p.contactName)}${el('cbc:Telephone', p.phone)}${el('cbc:ElectronicMail', p.email)}</cac:Contact>`
      : '';
  const sellerId = withContact && !p.vatId && !p.registrationId && p.taxNumber ? `<cac:PartyIdentification><cbc:ID>${x(p.taxNumber)}</cbc:ID></cac:PartyIdentification>` : '';
  return `<${tag}><cac:Party>${endpoint}${sellerId}<cac:PartyName>${el('cbc:Name', p.name)}</cac:PartyName><cac:PostalAddress>${el(
    'cbc:StreetName',
    p.street,
  )}${el('cbc:CityName', p.city)}${el('cbc:PostalZone', p.postcode)}<cac:Country>${el(
    'cbc:IdentificationCode',
    p.country,
  )}</cac:Country></cac:PostalAddress>${vat}${fc}<cac:PartyLegalEntity>${el('cbc:RegistrationName', p.name)}${el('cbc:CompanyID', p.registrationId)}</cac:PartyLegalEntity>${contact}</cac:Party></${tag}>`;
}

export function buildUBL(inv, { profile = 'xrechnung' } = {}) {
  const t = computeTotals(inv);
  const cur = x(inv.currency || 'EUR');
  const amt = (tag, v) => `<${tag} currencyID="${cur}">${fmt2(v)}</${tag}>`;
  const pay = inv.payment || {};
  const credit = String(inv.typeCode) === '381';
  const R = credit ? 'CreditNote' : 'Invoice';

  const lines = t.lines
    .map(
      (l) => `<cac:${R}Line><cbc:ID>${l.index}</cbc:ID><cbc:${credit ? 'Credited' : 'Invoiced'}Quantity unitCode="${x(l.unitCode || 'C62')}">${fmtDec(
        l.quantity,
      )}</cbc:${credit ? 'Credited' : 'Invoiced'}Quantity>${amt('cbc:LineExtensionAmount', l.netAmount)}<cac:Item>${el('cbc:Description', l.description)}${el(
        'cbc:Name',
        l.name,
      )}${taxCategory('cac:ClassifiedTaxCategory', l.vatCategory, l.vatRate)}</cac:Item><cac:Price><cbc:PriceAmount currencyID="${cur}">${fmtDec(
        l.unitPrice,
      )}</cbc:PriceAmount></cac:Price></cac:${R}Line>`,
    )
    .join('\n');

  const subtotals = t.vatBreakdown
    .map(
      (g) =>
        `<cac:TaxSubtotal>${amt('cbc:TaxableAmount', g.basis)}${amt('cbc:TaxAmount', g.tax)}${taxCategory(
          'cac:TaxCategory',
          g.category,
          g.rate,
          g.exemptionReason,
        )}</cac:TaxSubtotal>`,
    )
    .join('');

  return `<?xml version="1.0" encoding="UTF-8"?>
<${R} xmlns="urn:oasis:names:specification:ubl:schema:xsd:${R}-2" xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2" xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
<cbc:CustomizationID>${CUSTOMIZATIONS[profile]}</cbc:CustomizationID>
<cbc:ProfileID>${PROFILE_ID}</cbc:ProfileID>
${el('cbc:ID', inv.number)}
${el('cbc:IssueDate', inv.issueDate)}
${credit ? '' : el('cbc:DueDate', inv.dueDate)}
<cbc:${R}TypeCode>${x(inv.typeCode || '380')}</cbc:${R}TypeCode>
${el('cbc:Note', inv.note)}
<cbc:DocumentCurrencyCode>${cur}</cbc:DocumentCurrencyCode>
${el('cbc:BuyerReference', inv.buyerReference)}
${inv.orderReference ? `<cac:OrderReference>${el('cbc:ID', inv.orderReference)}</cac:OrderReference>` : ''}
${inv.precedingInvoiceNumber ? `<cac:BillingReference><cac:InvoiceDocumentReference>${el('cbc:ID', inv.precedingInvoiceNumber)}${el('cbc:IssueDate', inv.precedingInvoiceDate)}</cac:InvoiceDocumentReference></cac:BillingReference>` : ''}
${party('cac:AccountingSupplierParty', inv.seller, { withContact: true })}
${party('cac:AccountingCustomerParty', inv.buyer, { withContact: false })}
${inv.deliveryDate ? `<cac:Delivery>${el('cbc:ActualDeliveryDate', inv.deliveryDate)}</cac:Delivery>` : ''}
<cac:PaymentMeans><cbc:PaymentMeansCode>${x(pay.meansCode || '58')}</cbc:PaymentMeansCode>${el('cbc:PaymentID', pay.reference || inv.number)}${
    pay.iban
      ? `<cac:PayeeFinancialAccount>${el('cbc:ID', pay.iban.replace(/\s+/g, ''))}${el('cbc:Name', pay.accountName)}${
          pay.bic ? `<cac:FinancialInstitutionBranch>${el('cbc:ID', pay.bic)}</cac:FinancialInstitutionBranch>` : ''
        }</cac:PayeeFinancialAccount>`
      : ''
  }</cac:PaymentMeans>
${pay.terms || (credit && inv.dueDate) ? `<cac:PaymentTerms>${el('cbc:Note', pay.terms || `Due ${inv.dueDate}`)}</cac:PaymentTerms>` : ''}
<cac:TaxTotal>${amt('cbc:TaxAmount', t.taxTotal)}${subtotals}</cac:TaxTotal>
<cac:LegalMonetaryTotal>${amt('cbc:LineExtensionAmount', t.lineTotal)}${amt('cbc:TaxExclusiveAmount', t.taxBasisTotal)}${amt(
    'cbc:TaxInclusiveAmount',
    t.grandTotal,
  )}${t.prepaid ? amt('cbc:PrepaidAmount', t.prepaid) : ''}${amt('cbc:PayableAmount', t.duePayable)}</cac:LegalMonetaryTotal>
${lines}
</${R}>
`.replace(/\n\n+/g, '\n');
}
