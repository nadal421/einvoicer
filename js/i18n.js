// Labels for the PDF and the app. Add a language by copying the `en` block.
const STR = {
  en: {
    unit_C62: 'pc', unit_HUR: 'h', unit_DAY: 'days', unit_MON: 'months', unit_ANN: 'years', unit_KGM: 'kg', unit_MTR: 'm', unit_LTR: 'l', unit_LS: 'lump sum',
    invoice: 'Invoice', creditNote: 'Credit note', refersTo: 'Refers to invoice', of: 'of', invoiceNo: 'Invoice no.', issueDate: 'Date', deliveryDate: 'Delivery date', dueDate: 'Due date',
    buyerReference: 'Your reference', orderReference: 'Order no.', buyerVatId: 'Your VAT ID', item: 'Description', qty: 'Qty',
    unitPrice: 'Unit price', vat: 'VAT', amount: 'Amount', netTotal: 'Net total', grandTotal: 'Total', prepaid: 'Paid',
    due: 'Amount due', payment: 'Payment', paymentReference: 'Payment reference', vatId: 'VAT ID', taxNumber: 'Tax no.',
  },
  de: {
    unit_C62: 'Stk.', unit_HUR: 'Std.', unit_DAY: 'Tage', unit_MON: 'Monate', unit_ANN: 'Jahre', unit_KGM: 'kg', unit_MTR: 'm', unit_LTR: 'l', unit_LS: 'pauschal',
    invoice: 'Rechnung', creditNote: 'Rechnungskorrektur', refersTo: 'Bezieht sich auf Rechnung', of: 'vom', invoiceNo: 'Rechnungsnr.', issueDate: 'Datum', deliveryDate: 'Leistungsdatum', dueDate: 'Fällig am',
    buyerReference: 'Ihre Referenz', orderReference: 'Bestellnr.', buyerVatId: 'Ihre USt-IdNr.', item: 'Beschreibung', qty: 'Menge',
    unitPrice: 'Einzelpreis', vat: 'USt.', amount: 'Betrag', netTotal: 'Nettobetrag', grandTotal: 'Gesamtbetrag', prepaid: 'Bereits gezahlt',
    due: 'Zahlbetrag', payment: 'Zahlung', paymentReference: 'Verwendungszweck', vatId: 'USt-IdNr.', taxNumber: 'St.-Nr.',
  },
  fr: {
    unit_C62: 'pce', unit_HUR: 'h', unit_DAY: 'jours', unit_MON: 'mois', unit_ANN: 'ans', unit_KGM: 'kg', unit_MTR: 'm', unit_LTR: 'l', unit_LS: 'forfait',
    invoice: 'Facture', creditNote: 'Avoir', refersTo: 'Se rapporte à la facture', of: 'du', invoiceNo: 'N° de facture', issueDate: 'Date', deliveryDate: 'Date de livraison', dueDate: 'Échéance',
    buyerReference: 'Votre référence', orderReference: 'N° de commande', buyerVatId: 'Votre n° TVA', item: 'Désignation', qty: 'Qté',
    unitPrice: 'Prix unitaire', vat: 'TVA', amount: 'Montant', netTotal: 'Total HT', grandTotal: 'Total TTC', prepaid: 'Déjà payé',
    due: 'Net à payer', payment: 'Paiement', paymentReference: 'Référence de paiement', vatId: 'N° TVA', taxNumber: 'N° fiscal',
  },
};

export const LANGS = Object.keys(STR);
export function t(lang, key) {
  return (STR[lang] && STR[lang][key]) || STR.en[key] || key;
}
