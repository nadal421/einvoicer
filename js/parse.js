// Reads a CII (Factur-X / ZUGFeRD / XRechnung CII) or UBL (XRechnung UBL / Peppol) XML
// back into the invoice model, so received e-invoices can be shown and checked.
// DOMParser is injected: window.DOMParser in the browser, @xmldom/xmldom in tests.

const kids = (node, name) => (node ? [...node.childNodes].filter((n) => n.nodeType === 1 && n.localName === name) : []);
const kid = (node, name) => kids(node, name)[0] || null;
const path = (node, ...names) => names.reduce((n, nm) => kid(n, nm), node);
const txt = (node) => (node ? node.textContent.trim() : '');
const d102 = (s) => (/^\d{8}$/.test(s) ? `${s.slice(0, 4)}-${s.slice(4, 6)}-${s.slice(6, 8)}` : s);

export function detectSyntax(doc) {
  const root = doc.documentElement;
  if (root.localName === 'CrossIndustryInvoice') return 'cii';
  if (root.localName === 'Invoice' || root.localName === 'CreditNote') return 'ubl';
  return null;
}

function ciiParty(p) {
  const addr = kid(p, 'PostalTradeAddress');
  const contact = kid(p, 'DefinedTradeContact');
  const regs = kids(p, 'SpecifiedTaxRegistration').map((r) => kid(r, 'ID'));
  const uri = path(p, 'URIUniversalCommunication', 'URIID');
  return {
    name: txt(kid(p, 'Name')),
    street: txt(kid(addr, 'LineOne')),
    postcode: txt(kid(addr, 'PostcodeCode')),
    city: txt(kid(addr, 'CityName')),
    country: txt(kid(addr, 'CountryID')),
    vatId: txt(regs.find((r) => r && r.getAttribute('schemeID') === 'VA')),
    taxNumber: txt(regs.find((r) => r && r.getAttribute('schemeID') === 'FC')),
    registrationId: txt(path(p, 'SpecifiedLegalOrganization', 'ID')),
    sellerId: txt(kid(p, 'ID')),
    contactName: txt(kid(contact, 'PersonName')),
    phone: txt(path(contact, 'TelephoneUniversalCommunication', 'CompleteNumber')),
    email: txt(path(contact, 'EmailURIUniversalCommunication', 'URIID')),
    endpointScheme: uri ? uri.getAttribute('schemeID') || '' : '',
    endpointId: txt(uri),
  };
}

function parseCII(root) {
  const ctx = kid(root, 'ExchangedDocumentContext');
  const docEl = kid(root, 'ExchangedDocument');
  const tx = kid(root, 'SupplyChainTradeTransaction');
  const agr = kid(tx, 'ApplicableHeaderTradeAgreement');
  const del = kid(tx, 'ApplicableHeaderTradeDelivery');
  const set = kid(tx, 'ApplicableHeaderTradeSettlement');
  const means = kid(set, 'SpecifiedTradeSettlementPaymentMeans');
  const terms = kid(set, 'SpecifiedTradePaymentTerms');
  const sum = kid(set, 'SpecifiedTradeSettlementHeaderMonetarySummation');
  const taxes = kids(set, 'ApplicableTradeTax');
  return {
    syntax: 'CII',
    guideline: txt(path(ctx, 'GuidelineSpecifiedDocumentContextParameter', 'ID')),
    number: txt(kid(docEl, 'ID')),
    typeCode: txt(kid(docEl, 'TypeCode')),
    issueDate: d102(txt(path(docEl, 'IssueDateTime', 'DateTimeString'))),
    note: kids(docEl, 'IncludedNote').map((n) => txt(kid(n, 'Content'))).join('\n'),
    buyerReference: txt(kid(agr, 'BuyerReference')),
    orderReference: txt(path(agr, 'BuyerOrderReferencedDocument', 'IssuerAssignedID')),
    deliveryDate: d102(txt(path(del, 'ActualDeliverySupplyChainEvent', 'OccurrenceDateTime', 'DateTimeString'))),
    currency: txt(kid(set, 'InvoiceCurrencyCode')),
    precedingInvoiceNumber: txt(path(set, 'InvoiceReferencedDocument', 'IssuerAssignedID')),
    dueDate: d102(txt(path(terms, 'DueDateDateTime', 'DateTimeString'))),
    seller: ciiParty(kid(agr, 'SellerTradeParty')),
    buyer: ciiParty(kid(agr, 'BuyerTradeParty')),
    payment: {
      meansCode: txt(kid(means, 'TypeCode')),
      iban: txt(path(means, 'PayeePartyCreditorFinancialAccount', 'IBANID')),
      accountName: txt(path(means, 'PayeePartyCreditorFinancialAccount', 'AccountName')),
      bic: txt(path(means, 'PayeeSpecifiedCreditorFinancialInstitution', 'BICID')),
      terms: txt(kid(terms, 'Description')),
      reference: txt(kid(set, 'PaymentReference')),
    },
    lines: kids(tx, 'IncludedSupplyChainTradeLineItem').map((li) => {
      const tax = path(li, 'SpecifiedLineTradeSettlement', 'ApplicableTradeTax');
      const qty = path(li, 'SpecifiedLineTradeDelivery', 'BilledQuantity');
      return {
        id: txt(path(li, 'AssociatedDocumentLineDocument', 'LineID')),
        name: txt(path(li, 'SpecifiedTradeProduct', 'Name')),
        description: txt(path(li, 'SpecifiedTradeProduct', 'Description')),
        quantity: Number(txt(qty)),
        unitCode: qty ? qty.getAttribute('unitCode') : '',
        unitPrice: Number(txt(path(li, 'SpecifiedLineTradeAgreement', 'NetPriceProductTradePrice', 'ChargeAmount'))),
        vatCategory: txt(kid(tax, 'CategoryCode')),
        vatRate: Number(txt(kid(tax, 'RateApplicablePercent')) || 0),
        netAmount: Number(txt(path(li, 'SpecifiedLineTradeSettlement', 'SpecifiedTradeSettlementLineMonetarySummation', 'LineTotalAmount'))),
      };
    }),
    vatBreakdown: taxes.map((g) => ({
      category: txt(kid(g, 'CategoryCode')),
      rate: Number(txt(kid(g, 'RateApplicablePercent')) || 0),
      basis: Number(txt(kid(g, 'BasisAmount'))),
      tax: Number(txt(kid(g, 'CalculatedAmount'))),
      exemptionReason: txt(kid(g, 'ExemptionReason')),
    })),
    totals: {
      lineTotal: Number(txt(kid(sum, 'LineTotalAmount'))),
      taxBasisTotal: Number(txt(kid(sum, 'TaxBasisTotalAmount'))),
      taxTotal: Number(txt(kid(sum, 'TaxTotalAmount'))),
      grandTotal: Number(txt(kid(sum, 'GrandTotalAmount'))),
      prepaid: Number(txt(kid(sum, 'TotalPrepaidAmount')) || 0),
      duePayable: Number(txt(kid(sum, 'DuePayableAmount'))),
    },
  };
}

function ublParty(wrapper) {
  const p = kid(wrapper, 'Party');
  const addr = kid(p, 'PostalAddress');
  const schemes = kids(p, 'PartyTaxScheme');
  const byScheme = (id) => txt(kid(schemes.find((s) => txt(path(s, 'TaxScheme', 'ID')) === id), 'CompanyID'));
  const contact = kid(p, 'Contact');
  const ep = kid(p, 'EndpointID');
  return {
    name: txt(path(p, 'PartyLegalEntity', 'RegistrationName')) || txt(path(p, 'PartyName', 'Name')),
    street: txt(kid(addr, 'StreetName')),
    postcode: txt(kid(addr, 'PostalZone')),
    city: txt(kid(addr, 'CityName')),
    country: txt(path(addr, 'Country', 'IdentificationCode')),
    vatId: byScheme('VAT'),
    taxNumber: schemes.filter((s) => txt(path(s, 'TaxScheme', 'ID')) !== 'VAT').map((s) => txt(kid(s, 'CompanyID')))[0] || '',
    registrationId: txt(path(p, 'PartyLegalEntity', 'CompanyID')),
    sellerId: txt(path(p, 'PartyIdentification', 'ID')),
    contactName: txt(kid(contact, 'Name')),
    phone: txt(kid(contact, 'Telephone')),
    email: txt(kid(contact, 'ElectronicMail')),
    endpointScheme: ep ? ep.getAttribute('schemeID') || '' : '',
    endpointId: txt(ep),
  };
}

function parseUBL(root) {
  const isCredit = root.localName === 'CreditNote';
  const means = kid(root, 'PaymentMeans');
  const acct = kid(means, 'PayeeFinancialAccount');
  const tt = kids(root, 'TaxTotal').find((t) => kids(t, 'TaxSubtotal').length) || kid(root, 'TaxTotal');
  const lmt = kid(root, 'LegalMonetaryTotal');
  return {
    syntax: 'UBL',
    guideline: txt(kid(root, 'CustomizationID')),
    number: txt(kid(root, 'ID')),
    typeCode: txt(kid(root, isCredit ? 'CreditNoteTypeCode' : 'InvoiceTypeCode')),
    issueDate: txt(kid(root, 'IssueDate')),
    dueDate: txt(kid(root, 'DueDate')),
    note: kids(root, 'Note').map(txt).join('\n'),
    currency: txt(kid(root, 'DocumentCurrencyCode')),
    buyerReference: txt(kid(root, 'BuyerReference')),
    orderReference: txt(path(root, 'OrderReference', 'ID')),
    precedingInvoiceNumber: txt(path(root, 'BillingReference', 'InvoiceDocumentReference', 'ID')),
    deliveryDate: txt(path(root, 'Delivery', 'ActualDeliveryDate')),
    seller: ublParty(kid(root, 'AccountingSupplierParty')),
    buyer: ublParty(kid(root, 'AccountingCustomerParty')),
    payment: {
      meansCode: txt(kid(means, 'PaymentMeansCode')),
      iban: txt(kid(acct, 'ID')),
      accountName: txt(kid(acct, 'Name')),
      bic: txt(path(acct, 'FinancialInstitutionBranch', 'ID')),
      terms: txt(path(root, 'PaymentTerms', 'Note')),
      reference: txt(kid(means, 'PaymentID')),
    },
    lines: kids(root, isCredit ? 'CreditNoteLine' : 'InvoiceLine').map((li) => {
      const q = kid(li, isCredit ? 'CreditedQuantity' : 'InvoicedQuantity');
      const cat = path(li, 'Item', 'ClassifiedTaxCategory');
      return {
        id: txt(kid(li, 'ID')),
        name: txt(path(li, 'Item', 'Name')),
        description: txt(path(li, 'Item', 'Description')),
        quantity: Number(txt(q)),
        unitCode: q ? q.getAttribute('unitCode') : '',
        unitPrice: Number(txt(path(li, 'Price', 'PriceAmount'))),
        vatCategory: txt(kid(cat, 'ID')),
        vatRate: Number(txt(kid(cat, 'Percent')) || 0),
        netAmount: Number(txt(kid(li, 'LineExtensionAmount'))),
      };
    }),
    vatBreakdown: kids(tt, 'TaxSubtotal').map((g) => ({
      category: txt(path(g, 'TaxCategory', 'ID')),
      rate: Number(txt(path(g, 'TaxCategory', 'Percent')) || 0),
      basis: Number(txt(kid(g, 'TaxableAmount'))),
      tax: Number(txt(kid(g, 'TaxAmount'))),
      exemptionReason: txt(path(g, 'TaxCategory', 'TaxExemptionReason')),
    })),
    totals: {
      lineTotal: Number(txt(kid(lmt, 'LineExtensionAmount'))),
      taxBasisTotal: Number(txt(kid(lmt, 'TaxExclusiveAmount'))),
      taxTotal: Number(txt(kid(tt, 'TaxAmount'))),
      grandTotal: Number(txt(kid(lmt, 'TaxInclusiveAmount'))),
      prepaid: Number(txt(kid(lmt, 'PrepaidAmount')) || 0),
      duePayable: Number(txt(kid(lmt, 'PayableAmount'))),
    },
  };
}

export function parseInvoiceXml(xmlString, DOMParserImpl) {
  const doc = new DOMParserImpl().parseFromString(xmlString, 'text/xml');
  const syntax = doc && doc.documentElement ? detectSyntax(doc) : null;
  if (!syntax) throw new Error('Not a CII or UBL invoice.');
  return syntax === 'cii' ? parseCII(doc.documentElement) : parseUBL(doc.documentElement);
}

// Arithmetic cross-checks on a received invoice (catches broken or tampered files).
export function checkReceived(p) {
  const issues = [];
  const near = (a, b) => Math.abs(a - b) < 0.011;
  const lineSum = p.lines.reduce((s, l) => s + l.netAmount, 0);
  p.lines.forEach((l) => {
    if (!near(l.quantity * l.unitPrice, l.netAmount)) issues.push(`Line ${l.id}: quantity × price ≠ line amount.`);
  });
  if (!near(lineSum, p.totals.lineTotal)) issues.push('Sum of lines does not match the net total (BR-CO-10).');
  const taxSum = p.vatBreakdown.reduce((s, g) => s + g.tax, 0);
  if (!near(taxSum, p.totals.taxTotal)) issues.push('VAT breakdown does not add up to the total VAT (BR-CO-14).');
  if (!near(p.totals.taxBasisTotal + p.totals.taxTotal, p.totals.grandTotal)) issues.push('Net + VAT ≠ gross total (BR-CO-15).');
  if (!near(p.totals.grandTotal - (p.totals.prepaid || 0), p.totals.duePayable)) issues.push('Amount due is inconsistent (BR-CO-16).');
  if (!p.number) issues.push('Missing invoice number (BR-02).');
  if (!p.seller.name) issues.push('Missing seller name (BR-06).');
  return issues;
}
