const PDFLib = window.PDFLib; // vendor/pdf-lib.min.js (UMD)
const fontkit = window.fontkit; // vendor/fontkit.umd.min.js (UMD)
import { emptyInvoice, computeTotals, fmt2, VAT_CATEGORIES, UNIT_CODES, ZERO_RATE_CATEGORIES } from './model.js';
import { buildCII } from './cii.js';
import { buildUBL } from './ubl.js';
import { validateInvoice } from './validate.js';
import { buildFacturXPdf, extractXmlFromPdf } from './pdf.js';
import { parseInvoiceXml, checkReceived } from './parse.js';
import { CONFIG } from './config.js';
import { csvToInvoices, CSV_TEMPLATE } from './csv.js';
import { makeZip } from './zip.js';
import { translateUI, uiLang, t as ui } from './ui-i18n.js';

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const LS_SELLER = 'einv.seller';
const LS_DRAFT = 'einv.draft';
const LS_LICENSE = 'einv.license';
const LS_CUSTOMERS = 'einv.customers';
const FREE_CUSTOMERS = 3;
const FREE_BATCH = 2;

let inv = loadDraft();
let fontCache = null;

// ---------- state helpers ----------
function loadDraft() {
  const base = { ...emptyInvoice(), _profile: 'facturx', _lang: uiLang() === 'en' ? 'en' : uiLang() };
  try {
    const draft = JSON.parse(localStorage.getItem(LS_DRAFT) || 'null');
    if (draft) return { ...base, ...draft };
    const seller = JSON.parse(localStorage.getItem(LS_SELLER) || 'null');
    if (seller) base.seller = { ...base.seller, ...seller };
  } catch {}
  return base;
}
const getK = (o, k) => k.split('.').reduce((a, p) => (a == null ? a : a[p]), o);
function setK(o, k, v) {
  const parts = k.split('.');
  const last = parts.pop();
  parts.reduce((a, p) => a[p], o)[last] = v;
}
function save() {
  localStorage.setItem(LS_DRAFT, JSON.stringify(inv));
  if ($('#remember').checked) localStorage.setItem(LS_SELLER, JSON.stringify(inv.seller));
}
const isPro = () => !!localStorage.getItem(LS_LICENSE);

// ---------- form binding ----------
function fillForm() {
  for (const elx of $$('[data-k]', $('#form'))) {
    const v = getK(inv, elx.dataset.k);
    elx.value = v ?? '';
  }
  renderLines();
}
$('#form').addEventListener('input', (e) => {
  const k = e.target.dataset.k;
  if (!k) return;
  let v = e.target.value;
  if (['seller.country', 'buyer.country', 'currency'].includes(k)) v = v.toUpperCase();
  if (k === 'seller.vatId' || k === 'buyer.vatId') v = v.replace(/\s+/g, '').toUpperCase();
  setK(inv, k, v);
  if (k === 'seller.email' && (!inv.seller.endpointId || inv.seller.endpointScheme === 'EM')) {
    inv.seller.endpointId = v;
    $('[data-k="seller.endpointId"]').value = v;
  }
  update();
});
$('#remember').checked = !!localStorage.getItem(LS_SELLER);
$('#remember').addEventListener('change', (e) => {
  if (e.target.checked) localStorage.setItem(LS_SELLER, JSON.stringify(inv.seller));
  else localStorage.removeItem(LS_SELLER);
});

// ---------- line items ----------
const catOptions = Object.entries(VAT_CATEGORIES).map(([k, v]) => `<option value="${k}">${k} – ${v}</option>`).join('');
const unitOptions = Object.entries(UNIT_CODES).map(([k, v]) => `<option value="${k}">${v}</option>`).join('');
function renderLines() {
  const tb = $('#lines');
  tb.innerHTML = '';
  inv.lines.forEach((l, i) => {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td><input data-l="name" placeholder="Item or service"><input data-l="description" placeholder="Description (optional)" style="margin-top:3px;font-size:13px"></td>
      <td><input data-l="quantity" type="number" step="any" style="width:70px"></td>
      <td><select data-l="unitCode" style="width:95px">${unitOptions}</select></td>
      <td><input data-l="unitPrice" type="number" step="any" style="width:95px"></td>
      <td><select data-l="vatCategory" style="width:90px">${catOptions}</select></td>
      <td><input data-l="vatRate" type="number" step="any" style="width:60px"></td>
      <td class="num" data-net></td>
      <td><button type="button" class="btn small" data-del title="Remove">✕</button></td>`;
    for (const f of $$('[data-l]', tr)) f.value = l[f.dataset.l] ?? '';
    tr.addEventListener('input', (e) => {
      const f = e.target.dataset.l;
      if (!f) return;
      l[f] = ['quantity', 'unitPrice', 'vatRate'].includes(f) ? e.target.value : e.target.value;
      if (f === 'vatCategory') {
        if (ZERO_RATE_CATEGORIES.includes(l.vatCategory)) l.vatRate = 0;
        $('[data-l="vatRate"]', tr).value = l.vatRate;
      }
      update();
    });
    $('[data-del]', tr).addEventListener('click', () => {
      inv.lines.splice(i, 1);
      if (!inv.lines.length) inv.lines.push({ ...emptyInvoice().lines[0] });
      renderLines();
      update();
    });
    tb.appendChild(tr);
  });
}
$('#addLine').addEventListener('click', () => {
  const prev = inv.lines[inv.lines.length - 1] || {};
  inv.lines.push({ name: '', description: '', quantity: 1, unitCode: prev.unitCode || 'C62', unitPrice: 0, vatCategory: prev.vatCategory || 'S', vatRate: prev.vatRate ?? 19 });
  renderLines();
  update();
});

// ---------- live totals and checks ----------
const ublOrCii = () => (inv._profile === 'facturx' ? 'facturx' : inv._profile.startsWith('xrechnung') ? 'xrechnung' : 'peppol');
function update() {
  document.body.classList.toggle('credit', String(inv.typeCode) === '381');
  const v = validateInvoice(inv, ublOrCii());
  const t = v.totals;
  const cur = inv.currency || 'EUR';
  $$('#lines tr').forEach((tr, i) => ($('[data-net]', tr).textContent = t.lines[i] ? fmt2(t.lines[i].netAmount) : ''));
  $('#totals').innerHTML =
    `<tr><td>Net</td><td>${fmt2(t.lineTotal)} ${cur}</td></tr>` +
    t.vatBreakdown.map((g) => `<tr><td>VAT ${g.category}${g.category === 'S' ? ' ' + g.rate + ' %' : ''}</td><td>${fmt2(g.tax)} ${cur}</td></tr>`).join('') +
    `<tr class="grand"><td>Total</td><td>${fmt2(t.grandTotal)} ${cur}</td></tr>`;
  const items = [
    ...v.errors.map((e) => `<li class="err">${esc(e.msg)} <code>${e.rule}</code></li>`),
    ...v.warnings.map((e) => `<li class="warn">${esc(e.msg)} <code>${e.rule}</code></li>`),
  ];
  $('#msgs').innerHTML = items.join('') || `<li class="ok">${ui('Ready. All pre-flight checks passed.')}</li>`;
  $('#download').disabled = !v.ok;
  $('#downloadXml').disabled = !v.ok;
  $('#download').textContent = inv._profile === 'facturx' ? (uiLang() === 'de' ? 'PDF herunterladen (ZUGFeRD)' : uiLang() === 'fr' ? 'Télécharger le PDF (Factur-X)' : 'Download PDF (ZUGFeRD / Factur-X)') : (uiLang() === 'en' ? 'Download XML' : uiLang() === 'de' ? 'XML herunterladen' : 'Télécharger le XML');
  $('#downloadXml').classList.toggle('hidden', inv._profile !== 'facturx');
  save();
}
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

// ---------- downloads ----------
function downloadBlob(data, name, type) {
  const url = URL.createObjectURL(new Blob([data], { type }));
  const a = Object.assign(document.createElement('a'), { href: url, download: name });
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
}
async function fonts() {
  if (!fontCache) {
    const [r, b, icc] = await Promise.all(['fonts/DejaVuSans.ttf', 'fonts/DejaVuSans-Bold.ttf', 'assets/sRGB-v2-micro.icc'].map((u) => fetch(u).then((x) => x.arrayBuffer())));
    fontCache = { fontBytes: r, boldBytes: b, iccBytes: icc };
  }
  return fontCache;
}
const safeName = () => (inv.number || 'invoice').replace(/[^\w.-]+/g, '_');
function xmlFor(profile) {
  if (profile === 'xrechnung-ubl') return buildUBL(inv, { profile: 'xrechnung' });
  if (profile === 'xrechnung-cii') return buildCII(inv, { profile: 'xrechnung' });
  if (profile === 'peppol') return buildUBL(inv, { profile: 'peppol' });
  return buildCII(inv, { profile: 'facturx' });
}
$('#download').addEventListener('click', async () => {
  const btn = $('#download');
  if (inv._profile !== 'facturx') {
    downloadBlob(xmlFor(inv._profile), `${safeName()}.xml`, 'application/xml');
    bumpNumber();
    return;
  }
  btn.disabled = true;
  btn.textContent = 'Building PDF…';
  try {
    const { bytes } = await buildFacturXPdf(inv, { PDFLib, fontkit, ...(await fonts()) }, { lang: inv._lang, watermark: isPro() ? '' : CONFIG.freeWatermark });
    downloadBlob(bytes, `${safeName()}.pdf`, 'application/pdf');
    bumpNumber();
  } catch (e) {
    alert('Could not build the PDF: ' + e.message);
  } finally {
    update();
  }
});
$('#downloadXml').addEventListener('click', () => downloadBlob(xmlFor('facturx'), `${safeName()}.factur-x.xml`, 'application/xml'));

$('#loadSample').addEventListener('click', () => {
  inv = {
    ...inv,
    number: 'RE-2026-001', deliveryDate: inv.issueDate, buyerReference: '04011000-12345-67', orderReference: '', note: '',
    seller: { name: 'Muster Design GmbH', street: 'Hauptstraße 12', postcode: '10115', city: 'Berlin', country: 'DE', vatId: 'DE123456789', taxNumber: '', contactName: 'Anna Muster', phone: '+49 30 1234567', email: 'rechnung@muster-design.example', endpointScheme: 'EM', endpointId: 'rechnung@muster-design.example' },
    buyer: { name: 'Beispiel AG', street: 'Marktplatz 3', postcode: '80331', city: 'München', country: 'DE', vatId: 'DE987654321', contactName: '', email: '', endpointScheme: 'EM', endpointId: 'eingang@beispiel.example' },
    payment: { meansCode: '58', iban: 'DE89 3704 0044 0532 0130 00', bic: 'COBADEFFXXX', accountName: 'Muster Design GmbH', terms: 'Zahlbar innerhalb 14 Tagen ohne Abzug.', reference: '' },
    lines: [
      { name: 'Webdesign Landingpage', description: 'Konzept, Design und Umsetzung', quantity: 12.5, unitCode: 'HUR', unitPrice: 85, vatCategory: 'S', vatRate: 19 },
      { name: 'Hosting 12 Monate', description: '', quantity: 1, unitCode: 'ANN', unitPrice: 119.4, vatCategory: 'S', vatRate: 19 },
    ],
  };
  fillForm();
  update();
});
$('#reset').addEventListener('click', () => {
  if (!confirm('Clear the form? Your remembered business details are kept.')) return;
  localStorage.removeItem(LS_DRAFT);
  inv = loadDraft();
  fillForm();
  update();
});

// ---------- tabs ----------
$$('.tabs button').forEach((b) =>
  b.addEventListener('click', () => {
    $$('.tabs button').forEach((x) => x.classList.toggle('active', x === b));
    for (const id of ['create', 'batch', 'open', 'settings']) $('#tab-' + id).classList.toggle('hidden', b.dataset.tab !== id);
    history.replaceState(null, '', '#' + b.dataset.tab);
  }),
);
if (location.hash) $(`.tabs button[data-tab="${location.hash.slice(1)}"]`)?.click();

// ---------- open & check ----------
const drop = $('#drop');
drop.addEventListener('click', () => $('#file').click());
drop.addEventListener('dragover', (e) => (e.preventDefault(), drop.classList.add('over')));
drop.addEventListener('dragleave', () => drop.classList.remove('over'));
drop.addEventListener('drop', (e) => {
  e.preventDefault();
  drop.classList.remove('over');
  if (e.dataTransfer.files[0]) openFile(e.dataTransfer.files[0]);
});
$('#file').addEventListener('change', (e) => e.target.files[0] && openFile(e.target.files[0]));

async function openFile(file) {
  const view = $('#viewer');
  view.classList.remove('hidden');
  view.innerHTML = '<p>Reading…</p>';
  try {
    const buf = new Uint8Array(await file.arrayBuffer());
    const isPdf = buf[0] === 0x25 && buf[1] === 0x50 && buf[2] === 0x44 && buf[3] === 0x46;
    let xml;
    if (isPdf) {
      xml = await extractXmlFromPdf(buf, PDFLib);
      if (!xml) throw new Error('This PDF contains no embedded e-invoice XML. It is a plain PDF, not a ZUGFeRD / Factur-X invoice.');
    } else xml = new TextDecoder('utf-8').decode(buf);
    const p = parseInvoiceXml(xml, DOMParser);
    renderViewer(p, checkReceived(p), file.name, isPdf);
  } catch (e) {
    view.innerHTML = `<ul class="msgs"><li class="err">${esc(e.message)}</li></ul>`;
  }
}

function partyHtml(title, p) {
  return `<div><div class="note">${title}</div><strong>${esc(p.name)}</strong><br>${esc(p.street)}<br>${esc(p.postcode)} ${esc(p.city)} ${esc(p.country)}
    ${p.vatId ? `<br>VAT ID: ${esc(p.vatId)}` : ''}${p.taxNumber ? `<br>Tax no.: ${esc(p.taxNumber)}` : ''}
    ${p.contactName || p.email || p.phone ? `<br><span class="note">${esc([p.contactName, p.email, p.phone].filter(Boolean).join(' · '))}</span>` : ''}</div>`;
}
function renderViewer(p, issues, fileName, isPdf) {
  const cur = p.currency;
  const fmt = (n) => `${fmt2(n)} ${cur}`;
  const kind = /xrechnung/.test(p.guideline) ? 'XRechnung' : /peppol/.test(p.guideline) ? 'Peppol BIS' : isPdf ? 'ZUGFeRD / Factur-X' : 'EN 16931';
  $('#viewer').innerHTML = `
    <div class="no-print" style="display:flex;gap:8px;justify-content:space-between;align-items:center;margin-bottom:12px">
      <span class="badge">${esc(kind)} · ${p.syntax} · ${esc(fileName)}</span>
      <button class="btn small" onclick="window.print()">Print / save as PDF</button>
    </div>
    <ul class="msgs no-print">${issues.length ? issues.map((i) => `<li class="err">${esc(i)}</li>`).join('') : '<li class="ok">Arithmetic checks passed (lines, VAT, totals).</li>'}</ul>
    <h2>Invoice ${esc(p.number)}</h2>
    <div class="note">Issued ${esc(p.issueDate)}${p.dueDate ? ` · due ${esc(p.dueDate)}` : ''}${p.deliveryDate ? ` · delivered ${esc(p.deliveryDate)}` : ''}${
      p.buyerReference ? ` · ref. ${esc(p.buyerReference)}` : ''
    }${p.orderReference ? ` · order ${esc(p.orderReference)}` : ''}</div>
    <div class="parties">${partyHtml('From', p.seller)}${partyHtml('To', p.buyer)}</div>
    ${p.note ? `<p>${esc(p.note).replace(/\n/g, '<br>')}</p>` : ''}
    <table><thead><tr><th>#</th><th>Item</th><th class="r">Qty</th><th class="r">Unit price</th><th class="r">VAT</th><th class="r">Net</th></tr></thead><tbody>
    ${p.lines
      .map(
        (l) => `<tr><td>${esc(l.id)}</td><td><strong>${esc(l.name)}</strong>${l.description ? `<br><span class="note">${esc(l.description)}</span>` : ''}</td>
        <td class="r">${l.quantity} ${esc(UNIT_CODES[l.unitCode] || l.unitCode)}</td><td class="r">${fmt(l.unitPrice)}</td>
        <td class="r">${esc(l.vatCategory)} ${l.vatRate} %</td><td class="r">${fmt(l.netAmount)}</td></tr>`,
      )
      .join('')}
    </tbody></table>
    <table style="max-width:360px;margin:16px 0 0 auto">
      <tr><td>Net</td><td class="r">${fmt(p.totals.lineTotal)}</td></tr>
      ${p.vatBreakdown.map((g) => `<tr><td>VAT ${esc(g.category)} ${g.rate} % on ${fmt(g.basis)}${g.exemptionReason ? `<br><span class="note">${esc(g.exemptionReason)}</span>` : ''}</td><td class="r">${fmt(g.tax)}</td></tr>`).join('')}
      <tr><td><strong>Total</strong></td><td class="r"><strong>${fmt(p.totals.grandTotal)}</strong></td></tr>
      ${p.totals.prepaid ? `<tr><td>Paid</td><td class="r">${fmt(p.totals.prepaid)}</td></tr>` : ''}
      <tr><td><strong>Amount due</strong></td><td class="r"><strong>${fmt(p.totals.duePayable)}</strong></td></tr>
    </table>
    <h3>Payment</h3>
    <p>${esc(p.payment.terms)}${p.payment.iban ? `<br>IBAN ${esc(p.payment.iban)}${p.payment.bic ? ` · BIC ${esc(p.payment.bic)}` : ''}` : ''}${
      p.payment.reference ? `<br>Reference: ${esc(p.payment.reference)}` : ''
    }</p>`;
}

// ---------- licence ----------
function renderPlan() {
  $('#planBadge').textContent = isPro() ? 'Pro' : ui('Free plan');
  if (CONFIG.checkoutUrl) $('#buyLink').href = CONFIG.checkoutUrl;
  $('#licenseKey').value = localStorage.getItem(LS_LICENSE) || '';
}
$('#activate').addEventListener('click', async () => {
  const key = $('#licenseKey').value.trim();
  const msg = $('#licenseMsg');
  if (!key) {
    localStorage.removeItem(LS_LICENSE);
    msg.textContent = 'Licence removed.';
    return renderPlan();
  }
  msg.textContent = 'Checking…';
  try {
    const r = await fetch(CONFIG.licenseValidateUrl, {
      method: 'POST',
      headers: { Accept: 'application/json', 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({ license_key: key }),
    });
    const j = await r.json();
    if (j.valid) {
      localStorage.setItem(LS_LICENSE, key);
      msg.textContent = 'Pro activated. Thank you!';
    } else msg.textContent = 'This licence key is not valid: ' + (j.error || 'unknown error');
  } catch (e) {
    msg.textContent = 'Could not reach the licence server. Try again later.';
  }
  renderPlan();
});

// ---------- next invoice number ----------
// After a download, suggest the next number: RE-2026-007 -> RE-2026-008.
// After a download: one honest pointer to the sister service, only if configured.
function showSisterHint() {
  if (!CONFIG.kiteledgerUrl || $('#sisterHint')) return;
  const p = document.createElement('p');
  p.id = 'sisterHint';
  p.className = 'note';
  const a = document.createElement('a');
  const u = new URL(CONFIG.kiteledgerUrl);
  u.searchParams.set('utm_source', 'einvoicers');
  u.searchParams.set('utm_medium', 'referral');
  u.searchParams.set('utm_campaign', 'after_download');
  u.searchParams.set('utm_content', 'app');
  a.href = u.toString();
  a.rel = 'noopener noreferrer';
  a.referrerPolicy = 'no-referrer';
  a.target = '_blank';
  a.textContent = ui('Convert them with KiteLedger');
  p.append(ui('Already have old PDF invoices?') + ' ', a, ' ' + ui('(separate paid service: your files are uploaded there, unlike this tool).'));
  $('#download').insertAdjacentElement('afterend', p);
}
function bumpNumber() {
  showSisterHint();
  const m = (inv.number || '').match(/^(.*?)(\d+)(\D*)$/);
  if (!m) return;
  const next = String(Number(m[2]) + 1).padStart(m[2].length, '0');
  setTimeout(() => {
    inv.number = m[1] + next + m[3];
    $('[data-k="number"]').value = inv.number;
    update();
  }, 400);
}

// ---------- saved customers ----------
const loadCustomers = () => JSON.parse(localStorage.getItem(LS_CUSTOMERS) || '[]');
function renderCustomers() {
  const list = loadCustomers().sort((a, b) => a.name.localeCompare(b.name));
  $('#customerSelect').innerHTML = `<option value="">${ui('Choose a saved customer…')}</option>` + list.map((c, i) => `<option value="${esc(c.name)}">${esc(c.name)}${c.city ? ' – ' + esc(c.city) : ''}</option>`).join('');
}
$('#customerSelect').addEventListener('change', (e) => {
  const c = loadCustomers().find((x) => x.name === e.target.value);
  if (!c) return;
  inv.buyer = { ...emptyInvoice().buyer, ...c };
  if (c.buyerReference !== undefined) inv.buyerReference = c.buyerReference;
  fillForm();
  update();
});
$('#saveCustomer').addEventListener('click', () => {
  if (!inv.buyer.name) return alert('Enter the customer name first.');
  const list = loadCustomers().filter((c) => c.name !== inv.buyer.name);
  if (!isPro() && list.length >= FREE_CUSTOMERS) return alert(`The free plan saves up to ${FREE_CUSTOMERS} customers. Get Pro for unlimited customers.`);
  list.push({ ...inv.buyer, buyerReference: inv.buyerReference });
  localStorage.setItem(LS_CUSTOMERS, JSON.stringify(list));
  renderCustomers();
  $('#customerSelect').value = inv.buyer.name;
});
$('#deleteCustomer').addEventListener('click', () => {
  const name = $('#customerSelect').value;
  if (!name || !confirm(`Delete saved customer "${name}"?`)) return;
  localStorage.setItem(LS_CUSTOMERS, JSON.stringify(loadCustomers().filter((c) => c.name !== name)));
  renderCustomers();
});

// ---------- CSV batch ----------
$$('[data-goto]').forEach((a) => a.addEventListener('click', (e) => (e.preventDefault(), $(`.tabs button[data-tab="${a.dataset.goto}"]`).click())));
$('#csvTemplate').addEventListener('click', () => downloadBlob('\uFEFF' + CSV_TEMPLATE, 'einvoicer-template.csv', 'text/csv'));
const csvDrop = $('#csvDrop');
csvDrop.addEventListener('click', () => $('#csvFile').click());
csvDrop.addEventListener('dragover', (e) => (e.preventDefault(), csvDrop.classList.add('over')));
csvDrop.addEventListener('dragleave', () => csvDrop.classList.remove('over'));
csvDrop.addEventListener('drop', (e) => {
  e.preventDefault();
  csvDrop.classList.remove('over');
  if (e.dataTransfer.files[0]) runBatch(e.dataTransfer.files[0]);
});
$('#csvFile').addEventListener('change', (e) => e.target.files[0] && runBatch(e.target.files[0]));

async function runBatch(file) {
  const msgs = $('#batchMsgs');
  const say = (cls, text) => (msgs.innerHTML += `<li class="${cls}">${esc(text)}</li>`);
  msgs.innerHTML = '';
  const text = await file.text();
  const { invoices, errors } = csvToInvoices(text, { seller: inv.seller, payment: inv.payment, currency: inv.currency, exemptionReason: inv.exemptionReason });
  errors.forEach((e) => say('err', e));
  if (!invoices.length) return;
  const limit = isPro() ? invoices.length : Math.min(FREE_BATCH, invoices.length);
  const profile = ublOrCii();
  const files = [];
  let skipped = 0;
  for (const one of invoices.slice(0, limit)) {
    const v = validateInvoice(one, profile);
    if (!v.ok) {
      skipped++;
      say('err', `${one.number}: ${v.errors.map((e) => e.msg).join(' ')}`);
      continue;
    }
    const name = one.number.replace(/[^\w.-]+/g, '_');
    if (inv._profile === 'facturx') {
      const { bytes } = await buildFacturXPdf(one, { PDFLib, fontkit, ...(await fonts()) }, { lang: inv._lang, watermark: isPro() ? '' : CONFIG.freeWatermark });
      files.push({ name: `${name}.pdf`, data: bytes });
    } else {
      const xml = inv._profile === 'xrechnung-ubl' ? buildUBL(one, { profile: 'xrechnung' }) : inv._profile === 'xrechnung-cii' ? buildCII(one, { profile: 'xrechnung' }) : buildUBL(one, { profile: 'peppol' });
      files.push({ name: `${name}.xml`, data: xml });
    }
  }
  if (files.length) {
    downloadBlob(makeZip(files), `invoices-${new Date().toISOString().slice(0, 10)}.zip`, 'application/zip');
    say('ok', `${files.length} invoice(s) created and downloaded as a ZIP.`);
  }
  if (skipped) say('warn', `${skipped} invoice(s) skipped because of the errors above. Fix the CSV or your business details and try again.`);
  if (limit < invoices.length) say('warn', `Free plan: ${invoices.length - limit} more invoice(s) in this file were not created. Get Pro to process the whole file.`);
}

translateUI();
for (const b of $$('[data-uilang]')) b.addEventListener('click', () => (location.search = '?lang=' + b.dataset.uilang));
fillForm();
update();
renderPlan();
renderCustomers();
