// UN/CEFACT Cross Industry Invoice (CII D16B) for Factur-X / ZUGFeRD (EN 16931 profile)
// and XRechnung CII. Element order follows the XSD sequence; do not reorder.
import { computeTotals, fmt2, fmtDec, ymd, escapeXml as x } from './model.js';

export const GUIDELINES = {
  facturx: 'urn:cen.eu:en16931:2017',
  xrechnung: 'urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0',
};

const el = (tag, val, attrs = '') =>
  val === undefined || val === null || val === '' ? '' : `<${tag}${attrs}>${x(val)}</${tag}>`;

const date = (tag, d) =>
  d ? `<${tag}><udt:DateTimeString format="102">${ymd(d)}</udt:DateTimeString></${tag}>` : '';

function party(tag, p, { withContact }) {
  const contact =
    withContact && (p.contactName || p.phone || p.email)
      ? `<ram:DefinedTradeContact>${el('ram:PersonName', p.contactName)}${
          p.phone ? `<ram:TelephoneUniversalCommunication>${el('ram:CompleteNumber', p.phone)}</ram:TelephoneUniversalCommunication>` : ''
        }${p.email ? `<ram:EmailURIUniversalCommunication>${el('ram:URIID', p.email)}</ram:EmailURIUniversalCommunication>` : ''}</ram:DefinedTradeContact>`
      : '';
  const endpoint = p.endpointId
    ? `<ram:URIUniversalCommunication><ram:URIID schemeID="${x(p.endpointScheme || 'EM')}">${x(p.endpointId)}</ram:URIID></ram:URIUniversalCommunication>`
    : '';
  const taxRegs =
    (p.vatId ? `<ram:SpecifiedTaxRegistration><ram:ID schemeID="VA">${x(p.vatId)}</ram:ID></ram:SpecifiedTaxRegistration>` : '') +
    (p.taxNumber ? `<ram:SpecifiedTaxRegistration><ram:ID schemeID="FC">${x(p.taxNumber)}</ram:ID></ram:SpecifiedTaxRegistration>` : '');
  // BR-CO-26: without VAT ID or register number, the tax number serves as seller identifier (BT-29).
  const sellerId = withContact && !p.vatId && !p.registrationId && p.taxNumber ? el('ram:ID', p.taxNumber) : '';
  const legal = p.registrationId ? `<ram:SpecifiedLegalOrganization>${el('ram:ID', p.registrationId)}</ram:SpecifiedLegalOrganization>` : '';
  return `<${tag}>${sellerId}${el('ram:Name', p.name)}${legal}${contact}<ram:PostalTradeAddress>${el('ram:PostcodeCode', p.postcode)}${el(
    'ram:LineOne',
    p.street,
  )}${el('ram:CityName', p.city)}${el('ram:CountryID', p.country)}</ram:PostalTradeAddress>${endpoint}${taxRegs}</${tag}>`;
}

export function buildCII(inv, { profile = 'facturx' } = {}) {
  const t = computeTotals(inv);
  const cur = inv.currency || 'EUR';
  const isXR = profile === 'xrechnung';

  const lines = t.lines
    .map(
      (l) => `<ram:IncludedSupplyChainTradeLineItem>
<ram:AssociatedDocumentLineDocument><ram:LineID>${l.index}</ram:LineID></ram:AssociatedDocumentLineDocument>
<ram:SpecifiedTradeProduct>${el('ram:Name', l.name)}${el('ram:Description', l.description)}</ram:SpecifiedTradeProduct>
<ram:SpecifiedLineTradeAgreement><ram:NetPriceProductTradePrice><ram:ChargeAmount>${fmtDec(l.unitPrice)}</ram:ChargeAmount></ram:NetPriceProductTradePrice></ram:SpecifiedLineTradeAgreement>
<ram:SpecifiedLineTradeDelivery><ram:BilledQuantity unitCode="${x(l.unitCode || 'C62')}">${fmtDec(l.quantity)}</ram:BilledQuantity></ram:SpecifiedLineTradeDelivery>
<ram:SpecifiedLineTradeSettlement><ram:ApplicableTradeTax><ram:TypeCode>VAT</ram:TypeCode><ram:CategoryCode>${x(l.vatCategory)}</ram:CategoryCode>${
        l.vatCategory === 'O' ? '' : `<ram:RateApplicablePercent>${fmtDec(l.vatRate, 2)}</ram:RateApplicablePercent>`
      }</ram:ApplicableTradeTax><ram:SpecifiedTradeSettlementLineMonetarySummation><ram:LineTotalAmount>${fmt2(
        l.netAmount,
      )}</ram:LineTotalAmount></ram:SpecifiedTradeSettlementLineMonetarySummation></ram:SpecifiedLineTradeSettlement>
</ram:IncludedSupplyChainTradeLineItem>`,
    )
    .join('\n');

  const taxes = t.vatBreakdown
    .map(
      (g) =>
        `<ram:ApplicableTradeTax><ram:CalculatedAmount>${fmt2(g.tax)}</ram:CalculatedAmount><ram:TypeCode>VAT</ram:TypeCode>${el(
          'ram:ExemptionReason',
          g.exemptionReason,
        )}<ram:BasisAmount>${fmt2(g.basis)}</ram:BasisAmount><ram:CategoryCode>${x(g.category)}</ram:CategoryCode>${
          g.category === 'O' ? '' : `<ram:RateApplicablePercent>${fmtDec(g.rate, 2)}</ram:RateApplicablePercent>`
        }</ram:ApplicableTradeTax>`,
    )
    .join('');

  const pay = inv.payment || {};
  const means = `<ram:SpecifiedTradeSettlementPaymentMeans><ram:TypeCode>${x(pay.meansCode || '58')}</ram:TypeCode>${
    pay.iban
      ? `<ram:PayeePartyCreditorFinancialAccount>${el('ram:IBANID', pay.iban.replace(/\s+/g, ''))}${el(
          'ram:AccountName',
          pay.accountName,
        )}</ram:PayeePartyCreditorFinancialAccount>`
      : ''
  }${pay.bic ? `<ram:PayeeSpecifiedCreditorFinancialInstitution>${el('ram:BICID', pay.bic)}</ram:PayeeSpecifiedCreditorFinancialInstitution>` : ''}</ram:SpecifiedTradeSettlementPaymentMeans>`;

  const terms =
    pay.terms || inv.dueDate
      ? `<ram:SpecifiedTradePaymentTerms>${el('ram:Description', pay.terms)}${date('ram:DueDateDateTime', inv.dueDate)}</ram:SpecifiedTradePaymentTerms>`
      : '';

  return `<?xml version="1.0" encoding="UTF-8"?>
<rsm:CrossIndustryInvoice xmlns:rsm="urn:un:unece:uncefact:data:standard:CrossIndustryInvoice:100" xmlns:ram="urn:un:unece:uncefact:data:standard:ReusableAggregateBusinessInformationEntity:100" xmlns:qdt="urn:un:unece:uncefact:data:standard:QualifiedDataType:100" xmlns:udt="urn:un:unece:uncefact:data:standard:UnqualifiedDataType:100">
<rsm:ExchangedDocumentContext>${
    isXR
      ? '<ram:BusinessProcessSpecifiedDocumentContextParameter><ram:ID>urn:fdc:peppol.eu:2017:poacc:billing:01:1.0</ram:ID></ram:BusinessProcessSpecifiedDocumentContextParameter>'
      : ''
  }<ram:GuidelineSpecifiedDocumentContextParameter><ram:ID>${GUIDELINES[profile]}</ram:ID></ram:GuidelineSpecifiedDocumentContextParameter></rsm:ExchangedDocumentContext>
<rsm:ExchangedDocument>${el('ram:ID', inv.number)}<ram:TypeCode>${x(inv.typeCode || '380')}</ram:TypeCode>${date(
    'ram:IssueDateTime',
    inv.issueDate,
  )}${inv.note ? `<ram:IncludedNote>${el('ram:Content', inv.note)}</ram:IncludedNote>` : ''}</rsm:ExchangedDocument>
<rsm:SupplyChainTradeTransaction>
${lines}
<ram:ApplicableHeaderTradeAgreement>${el('ram:BuyerReference', inv.buyerReference)}${party('ram:SellerTradeParty', inv.seller, {
    withContact: true,
  })}${party('ram:BuyerTradeParty', inv.buyer, { withContact: false })}${
    inv.orderReference ? `<ram:BuyerOrderReferencedDocument>${el('ram:IssuerAssignedID', inv.orderReference)}</ram:BuyerOrderReferencedDocument>` : ''
  }</ram:ApplicableHeaderTradeAgreement>
<ram:ApplicableHeaderTradeDelivery>${
    inv.deliveryDate ? `<ram:ActualDeliverySupplyChainEvent>${date('ram:OccurrenceDateTime', inv.deliveryDate)}</ram:ActualDeliverySupplyChainEvent>` : ''
  }</ram:ApplicableHeaderTradeDelivery>
<ram:ApplicableHeaderTradeSettlement>${el('ram:PaymentReference', pay.reference || inv.number)}<ram:InvoiceCurrencyCode>${x(cur)}</ram:InvoiceCurrencyCode>${means}${taxes}${terms}<ram:SpecifiedTradeSettlementHeaderMonetarySummation><ram:LineTotalAmount>${fmt2(
    t.lineTotal,
  )}</ram:LineTotalAmount><ram:TaxBasisTotalAmount>${fmt2(t.taxBasisTotal)}</ram:TaxBasisTotalAmount><ram:TaxTotalAmount currencyID="${x(cur)}">${fmt2(
    t.taxTotal,
  )}</ram:TaxTotalAmount><ram:GrandTotalAmount>${fmt2(t.grandTotal)}</ram:GrandTotalAmount>${
    t.prepaid ? `<ram:TotalPrepaidAmount>${fmt2(t.prepaid)}</ram:TotalPrepaidAmount>` : ''
  }<ram:DuePayableAmount>${fmt2(t.duePayable)}</ram:DuePayableAmount></ram:SpecifiedTradeSettlementHeaderMonetarySummation>${
    inv.precedingInvoiceNumber
      ? `<ram:InvoiceReferencedDocument>${el('ram:IssuerAssignedID', inv.precedingInvoiceNumber)}${
          inv.precedingInvoiceDate ? `<ram:FormattedIssueDateTime><qdt:DateTimeString format="102">${ymd(inv.precedingInvoiceDate)}</qdt:DateTimeString></ram:FormattedIssueDateTime>` : ''
        }</ram:InvoiceReferencedDocument>`
      : ''
  }</ram:ApplicableHeaderTradeSettlement>
</rsm:SupplyChainTradeTransaction>
</rsm:CrossIndustryInvoice>
`;
}
