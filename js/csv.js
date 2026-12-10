// CSV batch import: one row per invoice line, rows with the same invoice_number form one invoice.
// Accepts comma or semicolon (German Excel) delimiters and decimal commas.
import { emptyInvoice } from './model.js';

export const CSV_COLUMNS = [
  'invoice_number', 'type', 'issue_date', 'due_date', 'delivery_date', 'buyer_reference', 'order_reference', 'preceding_invoice',
  'buyer_name', 'buyer_street', 'buyer_postcode', 'buyer_city', 'buyer_country', 'buyer_vat_id', 'buyer_email',
  'item_name', 'item_description', 'quantity', 'unit', 'unit_price', 'vat_category', 'vat_rate', 'note',
];

export const CSV_TEMPLATE =
  CSV_COLUMNS.join(';') +
  '\n' +
  'RE-2026-101;invoice;2026-12-11;2026-12-25;2026-12-10;04011000-12345-67;;;Beispiel AG;Marktplatz 3;80331;München;DE;DE987654321;eingang@beispiel.example;Beratung;Dezember;8;hour;95,00;S;19;\n' +
  'RE-2026-101;invoice;2026-12-11;2026-12-25;2026-12-10;04011000-12345-67;;;Beispiel AG;Marktplatz 3;80331;München;DE;DE987654321;eingang@beispiel.example;Reisekosten;;1;lump sum;120,00;S;19;\n' +
  'RE-2026-102;invoice;2026-12-11;2026-12-25;;Projekt Atlas;PO-55;;Studio Exemple SARL;5 Rue de la Paix;75002;Paris;FR;FR12345678901;factures@exemple.example;UX consulting;;2;day;900;AE;0;\n';

const UNIT_ALIASES = { piece: 'C62', pc: 'C62', stk: 'C62', hour: 'HUR', h: 'HUR', std: 'HUR', day: 'DAY', tag: 'DAY', month: 'MON', monat: 'MON', year: 'ANN', jahr: 'ANN', kg: 'KGM', m: 'MTR', l: 'LTR', 'lump sum': 'LS', pauschal: 'LS' };

export function parseCsv(text) {
  text = text.replace(/^﻿/, '');
  const firstLine = text.split(/\r?\n/, 1)[0];
  const delim = (firstLine.match(/;/g) || []).length > (firstLine.match(/,/g) || []).length ? ';' : ',';
  const rows = [];
  let row = [];
  let field = '';
  let quoted = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c === '"' && text[i + 1] === '"') field += '"', i++;
      else if (c === '"') quoted = false;
      else field += c;
    } else if (c === '"') quoted = true;
    else if (c === delim) row.push(field), (field = '');
    else if (c === '\n' || c === '\r') {
      if (c === '\r' && text[i + 1] === '\n') i++;
      row.push(field);
      rows.push(row);
      row = [];
      field = '';
    } else field += c;
  }
  if (field || row.length) row.push(field), rows.push(row);
  return rows.filter((r) => r.some((v) => v.trim() !== ''));
}

const num = (v) => {
  const s = String(v ?? '').trim();
  if (!s) return 0;
  // "1.234,56" or "1234,56" -> 1234.56 ; "1,234.56" -> 1234.56
  if (/,\d{1,4}$/.test(s)) return Number(s.replace(/\./g, '').replace(',', '.'));
  return Number(s.replace(/,/g, ''));
};

// Returns { invoices, errors }. `seller` and `payment` come from the form.
export function csvToInvoices(text, { seller, payment, currency = 'EUR', exemptionReason = '' }) {
  const rows = parseCsv(text);
  const errors = [];
  if (!rows.length) return { invoices: [], errors: ['The file is empty.'] };
  const header = rows[0].map((h) => h.trim().toLowerCase());
  const missing = ['invoice_number', 'buyer_name', 'item_name', 'quantity', 'unit_price'].filter((c) => !header.includes(c));
  if (missing.length) return { invoices: [], errors: [`Missing columns: ${missing.join(', ')}. Download the template to see the format.`] };
  const byNumber = new Map();
  rows.slice(1).forEach((r, i) => {
    const g = (c) => (header.indexOf(c) >= 0 ? (r[header.indexOf(c)] ?? '').trim() : '');
    const no = g('invoice_number');
    if (!no) return errors.push(`Row ${i + 2}: no invoice_number.`);
    if (!byNumber.has(no)) {
      const inv = emptyInvoice();
      Object.assign(inv, {
        number: no,
        typeCode: /^(381|credit|gutschrift|korrektur|avoir)/i.test(g('type')) ? '381' : '380',
        issueDate: g('issue_date') || inv.issueDate,
        dueDate: g('due_date') || inv.dueDate,
        deliveryDate: g('delivery_date'),
        buyerReference: g('buyer_reference'),
        orderReference: g('order_reference'),
        precedingInvoiceNumber: g('preceding_invoice'),
        note: g('note'),
        currency,
        exemptionReason,
        seller: { ...seller },
        payment: { ...payment, reference: '' },
        buyer: {
          ...inv.buyer,
          name: g('buyer_name'), street: g('buyer_street'), postcode: g('buyer_postcode'), city: g('buyer_city'),
          country: (g('buyer_country') || 'DE').toUpperCase(), vatId: g('buyer_vat_id').replace(/\s+/g, '').toUpperCase(),
          email: g('buyer_email'), endpointScheme: 'EM', endpointId: g('buyer_email'),
        },
        lines: [],
      });
      byNumber.set(no, inv);
    }
    const cat = (g('vat_category') || 'S').toUpperCase();
    const unitRaw = g('unit');
    byNumber.get(no).lines.push({
      name: g('item_name'),
      description: g('item_description'),
      quantity: num(g('quantity') || '1'),
      unitCode: UNIT_ALIASES[unitRaw.toLowerCase()] || unitRaw.toUpperCase() || 'C62',
      unitPrice: num(g('unit_price')),
      vatCategory: cat,
      vatRate: g('vat_rate') === '' ? (cat === 'S' ? 19 : 0) : num(g('vat_rate')),
    });
  });
  return { invoices: [...byNumber.values()], errors };
}
