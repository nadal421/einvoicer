// Invoice data model and EN 16931 totals calculation.
// Pure functions: no DOM, no network. Shared by the browser app and the Node tests.

export const VAT_CATEGORIES = {
  S: 'Standard rate',
  Z: 'Zero rated goods',
  E: 'Exempt from VAT',
  AE: 'Reverse charge',
  K: 'Intra-community supply (EU)',
  G: 'Export outside the EU',
  O: 'Not subject to VAT',
};

// Categories that must carry an exemption reason (BT-120) and a 0 % rate.
export const ZERO_RATE_CATEGORIES = ['Z', 'E', 'AE', 'K', 'G', 'O'];
export const NEEDS_EXEMPTION_REASON = ['E', 'AE', 'K', 'G', 'O'];

export const DEFAULT_EXEMPTION_REASONS = {
  E: 'Steuerbefreit / VAT exempt',
  AE: 'Reverse charge',
  K: 'Intra-community supply',
  G: 'Export outside the EU',
  O: 'Not subject to VAT',
};

export const UNIT_CODES = {
  C62: 'piece',
  HUR: 'hour',
  DAY: 'day',
  MON: 'month',
  ANN: 'year',
  KGM: 'kg',
  MTR: 'metre',
  LTR: 'litre',
  LS: 'lump sum',
};

// Round half away from zero to 2 decimals, avoiding binary float drift.
export function round2(n) {
  const x = Number(n) || 0;
  const s = Math.sign(x);
  return (s * Math.round(Math.abs(x) * 100 + 1e-9)) / 100;
}

export function fmt2(n) {
  return round2(n).toFixed(2);
}

// Quantities and unit prices keep up to 4 decimals, trailing zeros removed.
export function fmtDec(n, max = 4) {
  const x = Number(n) || 0;
  return String(Number(x.toFixed(max)));
}

export function emptyInvoice() {
  const today = new Date().toISOString().slice(0, 10);
  const due = new Date(Date.now() + 14 * 864e5).toISOString().slice(0, 10);
  return {
    number: '',
    issueDate: today,
    dueDate: due,
    deliveryDate: '',
    typeCode: '380',
    precedingInvoiceNumber: '',
    precedingInvoiceDate: '',
    currency: 'EUR',
    buyerReference: '',
    orderReference: '',
    note: '',
    seller: {
      name: '', street: '', postcode: '', city: '', country: 'DE',
      vatId: '', taxNumber: '', registrationId: '', contactName: '', phone: '', email: '',
      endpointScheme: 'EM', endpointId: '',
    },
    buyer: {
      name: '', street: '', postcode: '', city: '', country: 'DE',
      vatId: '', contactName: '', email: '',
      endpointScheme: 'EM', endpointId: '',
    },
    payment: { meansCode: '58', iban: '', bic: '', accountName: '', terms: '', reference: '' },
    lines: [
      { name: '', description: '', quantity: 1, unitCode: 'C62', unitPrice: 0, vatCategory: 'S', vatRate: 19 },
    ],
    exemptionReason: '',
  };
}

// Computes every EN 16931 amount the XML needs. Line totals are rounded first
// (BR-LIN-04), tax per VAT breakdown group (BR-CO-17), totals from the rounded parts.
export function computeTotals(inv) {
  const lines = (inv.lines || []).map((l, i) => {
    const rate = ZERO_RATE_CATEGORIES.includes(l.vatCategory) ? 0 : Number(l.vatRate) || 0;
    return {
      ...l,
      index: i + 1,
      vatRate: rate,
      netAmount: round2((Number(l.quantity) || 0) * (Number(l.unitPrice) || 0)),
    };
  });

  const groups = new Map();
  for (const l of lines) {
    const key = `${l.vatCategory}|${l.vatRate}`;
    if (!groups.has(key)) groups.set(key, { category: l.vatCategory, rate: l.vatRate, basis: 0 });
    groups.get(key).basis = round2(groups.get(key).basis + l.netAmount);
  }
  const vatBreakdown = [...groups.values()].map((g) => ({
    ...g,
    tax: round2((g.basis * g.rate) / 100),
    exemptionReason: NEEDS_EXEMPTION_REASON.includes(g.category)
      ? inv.exemptionReason || DEFAULT_EXEMPTION_REASONS[g.category]
      : '',
  }));

  const lineTotal = round2(lines.reduce((s, l) => s + l.netAmount, 0));
  const taxTotal = round2(vatBreakdown.reduce((s, g) => s + g.tax, 0));
  const grandTotal = round2(lineTotal + taxTotal);
  const prepaid = round2(Number(inv.prepaid) || 0);
  return {
    lines,
    vatBreakdown,
    lineTotal,
    taxBasisTotal: lineTotal,
    taxTotal,
    grandTotal,
    prepaid,
    duePayable: round2(grandTotal - prepaid),
  };
}

export function ymd(dateStr) {
  return (dateStr || '').replaceAll('-', '');
}

export function escapeXml(s) {
  return String(s ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&apos;');
}
