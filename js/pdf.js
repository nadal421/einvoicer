// Renders a readable invoice PDF and embeds the CII XML as factur-x.xml
// (Factur-X 1.0 / ZUGFeRD 2.x, EN 16931 profile). Dependencies are injected so the
// same code runs in the browser (vendor/ files) and in Node tests (npm packages).
//
// Output is checked for PDF/A-3b conformance with veraPDF (tests/pdfa.mjs).
import { computeTotals, round2, escapeXml } from './model.js';
import { buildCII } from './cii.js';
import { t as tr } from './i18n.js';

const A4 = [595.28, 841.89];
const M = 50;

const LOCALES = { de: 'de-DE', fr: 'fr-FR', en: 'en-GB' };
const clean = (s) => s.replace(/[  ]/g, ' ');
function num(n, lang, min = 0, max = 4) {
  return clean(new Intl.NumberFormat(LOCALES[lang] || 'en-GB', { minimumFractionDigits: min, maximumFractionDigits: max }).format(Number(n) || 0));
}
function money(n, cur, lang) {
  return `${num(round2(n), lang, 2, 2)} ${cur}`;
}
function dateFmt(iso, lang) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(iso || '')) return iso || '';
  const [y, m, d] = iso.split('-');
  return lang === 'en' ? `${d}/${m}/${y}` : `${d}.${m}.${y}`;
}

function xmp({ title, author, created }) {
  const iso = created.toISOString().replace(/\.\d{3}Z$/, 'Z');
  return `<?xpacket begin="﻿" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/">
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
<rdf:Description rdf:about="" xmlns:pdfaid="http://www.aiim.org/pdfa/ns/id/"><pdfaid:part>3</pdfaid:part><pdfaid:conformance>B</pdfaid:conformance></rdf:Description>
<rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title><rdf:Alt><rdf:li xml:lang="x-default">${escapeXml(title)}</rdf:li></rdf:Alt></dc:title><dc:creator><rdf:Seq><rdf:li>${escapeXml(author)}</rdf:li></rdf:Seq></dc:creator></rdf:Description>
<rdf:Description rdf:about="" xmlns:xmp="http://ns.adobe.com/xap/1.0/"><xmp:CreateDate>${iso}</xmp:CreateDate><xmp:ModifyDate>${iso}</xmp:ModifyDate><xmp:CreatorTool>Einvoicer</xmp:CreatorTool></rdf:Description>
<rdf:Description rdf:about="" xmlns:pdf="http://ns.adobe.com/pdf/1.3/"><pdf:Producer>Einvoicer</pdf:Producer></rdf:Description>
<rdf:Description rdf:about="" xmlns:fx="urn:factur-x:pdfa:CrossIndustryDocument:invoice:1p0#"><fx:DocumentType>INVOICE</fx:DocumentType><fx:DocumentFileName>factur-x.xml</fx:DocumentFileName><fx:Version>1.0</fx:Version><fx:ConformanceLevel>EN 16931</fx:ConformanceLevel></rdf:Description>
<rdf:Description rdf:about="" xmlns:pdfaExtension="http://www.aiim.org/pdfa/ns/extension/" xmlns:pdfaSchema="http://www.aiim.org/pdfa/ns/schema#" xmlns:pdfaProperty="http://www.aiim.org/pdfa/ns/property#">
<pdfaExtension:schemas><rdf:Bag><rdf:li rdf:parseType="Resource">
<pdfaSchema:schema>Factur-X PDFA Extension Schema</pdfaSchema:schema>
<pdfaSchema:namespaceURI>urn:factur-x:pdfa:CrossIndustryDocument:invoice:1p0#</pdfaSchema:namespaceURI>
<pdfaSchema:prefix>fx</pdfaSchema:prefix>
<pdfaSchema:property><rdf:Seq>
<rdf:li rdf:parseType="Resource"><pdfaProperty:name>DocumentFileName</pdfaProperty:name><pdfaProperty:valueType>Text</pdfaProperty:valueType><pdfaProperty:category>external</pdfaProperty:category><pdfaProperty:description>name of the embedded XML invoice file</pdfaProperty:description></rdf:li>
<rdf:li rdf:parseType="Resource"><pdfaProperty:name>DocumentType</pdfaProperty:name><pdfaProperty:valueType>Text</pdfaProperty:valueType><pdfaProperty:category>external</pdfaProperty:category><pdfaProperty:description>INVOICE</pdfaProperty:description></rdf:li>
<rdf:li rdf:parseType="Resource"><pdfaProperty:name>Version</pdfaProperty:name><pdfaProperty:valueType>Text</pdfaProperty:valueType><pdfaProperty:category>external</pdfaProperty:category><pdfaProperty:description>The actual version of the Factur-X XML schema</pdfaProperty:description></rdf:li>
<rdf:li rdf:parseType="Resource"><pdfaProperty:name>ConformanceLevel</pdfaProperty:name><pdfaProperty:valueType>Text</pdfaProperty:valueType><pdfaProperty:category>external</pdfaProperty:category><pdfaProperty:description>The conformance level of the embedded Factur-X data</pdfaProperty:description></rdf:li>
</rdf:Seq></pdfaSchema:property>
</rdf:li></rdf:Bag></pdfaExtension:schemas></rdf:Description>
</rdf:RDF>
</x:xmpmeta>
<?xpacket end="w"?>`;
}

// Word-wrap text to a width using the font's metrics.
function wrap(text, font, size, width) {
  const out = [];
  for (const para of String(text || '').split('\n')) {
    let line = '';
    for (const word of para.split(' ')) {
      const test = line ? `${line} ${word}` : word;
      if (font.widthOfTextAtSize(test, size) > width && line) {
        out.push(line);
        line = word;
      } else line = test;
    }
    out.push(line);
  }
  return out;
}

export async function buildFacturXPdf(inv, deps, opts = {}) {
  const { PDFLib, fontkit, fontBytes, boldBytes, iccBytes } = deps;
  const { PDFDocument, rgb, AFRelationship, PDFName, PDFHexString, PDFString } = PDFLib;
  const lang = opts.lang || 'en';
  const L = (k) => tr(lang, k);
  const cur = inv.currency || 'EUR';
  const t = computeTotals(inv);
  const xml = buildCII(inv, { profile: 'facturx' });
  const created = opts.now || new Date();

  const doc = await PDFDocument.create({ updateMetadata: false });
  doc.registerFontkit(fontkit);
  const font = await doc.embedFont(fontBytes, { subset: true });
  const bold = await doc.embedFont(boldBytes, { subset: true });
  const title = `${String(inv.typeCode) === '381' ? L('creditNote') : L('invoice')} ${inv.number}`;
  doc.setTitle(title);
  doc.setAuthor(inv.seller.name || '');
  doc.setCreator('Einvoicer');
  doc.setProducer('Einvoicer');
  doc.setCreationDate(created);
  doc.setModificationDate(created);

  const grey = rgb(0.4, 0.4, 0.45);
  const ink = rgb(0.1, 0.1, 0.12);
  let page = doc.addPage(A4);
  let y = A4[1] - M;
  const text = (s, x, size = 9, f = font, color = ink) => page.drawText(String(s ?? ''), { x, y, size, font: f, color });
  const right = (s, xr, size = 9, f = font) => text(s, xr - f.widthOfTextAtSize(String(s), size), size, f);
  const newPageIfNeeded = (needed) => {
    if (y - needed < M + 40) {
      page = doc.addPage(A4);
      y = A4[1] - M;
    }
  };

  // Header: seller
  const s = inv.seller;
  text(s.name, M, 16, bold);
  y -= 16;
  text([s.street, `${s.postcode} ${s.city}`, s.country].filter((v) => v && v.trim()).join(' · '), M, 8, font, grey);
  y -= 40;

  // Buyer block (left) and meta (right)
  const b = inv.buyer;
  const metaX = 360;
  const top = y;
  for (const line of [b.name, b.contactName, b.street, `${b.postcode} ${b.city}`, b.country].filter((v) => v && v.trim())) {
    text(line, M, 10);
    y -= 13;
  }
  let my = top;
  const meta = [
    [L('invoiceNo'), inv.number],
    [L('issueDate'), dateFmt(inv.issueDate, lang)],
    inv.deliveryDate ? [L('deliveryDate'), dateFmt(inv.deliveryDate, lang)] : null,
    inv.dueDate ? [L('dueDate'), dateFmt(inv.dueDate, lang)] : null,
    inv.buyerReference ? [L('buyerReference'), inv.buyerReference] : null,
    inv.orderReference ? [L('orderReference'), inv.orderReference] : null,
    inv.precedingInvoiceNumber ? [L('refersTo'), `${inv.precedingInvoiceNumber}${inv.precedingInvoiceDate ? ` ${L('of')} ${dateFmt(inv.precedingInvoiceDate, lang)}` : ''}`] : null,
    b.vatId ? [L('buyerVatId'), b.vatId] : null,
  ].filter(Boolean);
  for (const [k, v] of meta) {
    page.drawText(k, { x: metaX, y: my, size: 9, font, color: grey });
    page.drawText(String(v), { x: metaX + 95, y: my, size: 9, font: bold, color: ink });
    my -= 13;
  }
  y = Math.min(y, my) - 30;

  text(title, M, 18, bold);
  y -= 26;
  if (inv.note) {
    for (const l of wrap(inv.note, font, 9, A4[0] - 2 * M)) {
      text(l, M, 9);
      y -= 12;
    }
    y -= 6;
  }

  // Line table
  const cols = { pos: M, name: M + 22, qty: 318, price: 400, vat: 445, total: A4[0] - M };
  const nameW = 205;
  const header = () => {
    text('#', cols.pos, 8, bold, grey);
    text(L('item'), cols.name, 8, bold, grey);
    right(L('qty'), cols.qty, 8, bold);
    right(L('unitPrice'), cols.price, 8, bold);
    right(L('vat'), cols.vat, 8, bold);
    right(L('amount'), cols.total, 8, bold);
    y -= 6;
    page.drawLine({ start: { x: M, y }, end: { x: A4[0] - M, y }, thickness: 0.5, color: grey });
    y -= 14;
  };
  header();
  for (const l of t.lines) {
    const nameLines = wrap(l.name, bold, 9, nameW);
    const descLines = l.description ? wrap(l.description, font, 8, nameW) : [];
    const h = nameLines.length * 12 + descLines.length * 10 + 6;
    if (y - h < M + 40) {
      page = doc.addPage(A4);
      y = A4[1] - M;
      header();
    }
    text(l.index, cols.pos, 9);
    right(`${num(l.quantity, lang)} ${tr(lang, 'unit_' + l.unitCode).replace(/^unit_/, '')}`, cols.qty, 9);
    right(`${num(l.unitPrice, lang, 2, 4)} ${cur}`, cols.price, 9);
    right(l.vatCategory === 'S' ? `${num(l.vatRate, lang)} %` : l.vatCategory, cols.vat, 9);
    right(money(l.netAmount, cur, lang), cols.total, 9);
    for (const nl of nameLines) {
      text(nl, cols.name, 9, bold);
      y -= 12;
    }
    for (const dl of descLines) {
      text(dl, cols.name, 8, font, grey);
      y -= 10;
    }
    y -= 6;
  }

  // Totals
  newPageIfNeeded(40 + t.vatBreakdown.length * 13 + 60);
  page.drawLine({ start: { x: 330, y: y + 6 }, end: { x: A4[0] - M, y: y + 6 }, thickness: 0.5, color: grey });
  y -= 8;
  const totalRow = (k, v, f = font, size = 9) => {
    text(k, 330, size, f);
    right(v, A4[0] - M, size, f);
    y -= size + 5;
  };
  totalRow(L('netTotal'), money(t.lineTotal, cur, lang));
  for (const g of t.vatBreakdown) {
    const label = g.category === 'S' ? `${L('vat')} ${num(g.rate, lang)} % (${money(g.basis, cur, lang)})` : `${L('vat')} ${g.category} (${money(g.basis, cur, lang)})`;
    totalRow(label, money(g.tax, cur, lang));
  }
  y -= 2;
  totalRow(L('grandTotal'), money(t.grandTotal, cur, lang), bold, 11);
  if (t.prepaid) {
    totalRow(L('prepaid'), money(t.prepaid, cur, lang));
    totalRow(L('due'), money(t.duePayable, cur, lang), bold, 11);
  }
  y -= 10;

  // Exemption notes
  for (const g of t.vatBreakdown.filter((g) => g.exemptionReason)) {
    newPageIfNeeded(14);
    text(`${g.category}: ${g.exemptionReason}`, M, 8, font, grey);
    y -= 12;
  }

  // Payment block
  const pay = inv.payment || {};
  const payLines = [
    pay.terms,
    pay.iban ? `IBAN ${pay.iban}${pay.bic ? ` · BIC ${pay.bic}` : ''}${pay.accountName ? ` · ${pay.accountName}` : ''}` : '',
    `${L('paymentReference')}: ${pay.reference || inv.number}`,
  ].filter(Boolean);
  newPageIfNeeded(20 + payLines.length * 12);
  y -= 6;
  text(L('payment'), M, 9, bold);
  y -= 13;
  for (const pl of payLines) {
    for (const w of wrap(pl, font, 9, A4[0] - 2 * M)) {
      text(w, M, 9);
      y -= 12;
    }
  }

  // Footer on every page
  const pages = doc.getPages();
  const footer = [s.name, s.vatId ? `${L('vatId')} ${s.vatId}` : '', s.taxNumber ? `${L('taxNumber')} ${s.taxNumber}` : '', s.email, s.phone]
    .filter(Boolean)
    .join(' · ');
  pages.forEach((p, i) => {
    p.drawText(footer, { x: M, y: 30, size: 7, font, color: grey });
    p.drawText(`${i + 1} / ${pages.length}`, { x: A4[0] - M - 20, y: 30, size: 7, font, color: grey });
    if (opts.watermark) p.drawText(opts.watermark, { x: M, y: 18, size: 6, font, color: grey });
  });

  // Embed XML as an associated file and add Factur-X XMP metadata.
  await doc.attach(new TextEncoder().encode(xml), 'factur-x.xml', {
    mimeType: 'text/xml',
    description: 'Factur-X / ZUGFeRD invoice data (EN 16931)',
    creationDate: created,
    modificationDate: created,
    afRelationship: AFRelationship.Alternative,
  });
  const metaStream = doc.context.stream(new TextEncoder().encode(xmp({ title, author: s.name || '', created })), {
    Type: 'Metadata',
    Subtype: 'XML',
  });
  doc.catalog.set(PDFName.of('Metadata'), doc.context.register(metaStream));

  // PDF/A: sRGB output intent (the page uses DeviceRGB) and a file identifier in the trailer.
  if (iccBytes) {
    const icc = doc.context.register(doc.context.flateStream(new Uint8Array(iccBytes), { N: 3 }));
    const intent = doc.context.obj({
      Type: 'OutputIntent',
      S: 'GTS_PDFA1',
      OutputConditionIdentifier: PDFString.of('sRGB'),
      Info: PDFString.of('sRGB IEC61966-2.1'),
      DestOutputProfile: icc,
    });
    doc.catalog.set(PDFName.of('OutputIntents'), doc.context.obj([intent]));
  }
  const idBytes = new Uint8Array(16);
  globalThis.crypto.getRandomValues(idBytes);
  const idHex = [...idBytes].map((b) => b.toString(16).padStart(2, '0')).join('');
  doc.context.trailerInfo.ID = doc.context.obj([PDFHexString.of(idHex), PDFHexString.of(idHex)]);

  return { bytes: await doc.save({ useObjectStreams: false }), xml };
}

// Finds an embedded CII/UBL invoice XML inside any PDF (Factur-X, ZUGFeRD, XRechnung-in-PDF).
export async function extractXmlFromPdf(pdfBytes, PDFLib) {
  const { PDFDocument, PDFName, PDFRawStream, decodePDFRawStream } = PDFLib;
  const doc = await PDFDocument.load(pdfBytes, { ignoreEncryption: true, updateMetadata: false });
  for (const [, obj] of doc.context.enumerateIndirectObjects()) {
    if (!(obj instanceof PDFRawStream)) continue;
    const type = obj.dict.get(PDFName.of('Type'));
    if (!type || type.toString() !== '/EmbeddedFile') continue;
    const bytes = decodePDFRawStream(obj).decode();
    const textContent = new TextDecoder('utf-8').decode(bytes);
    if (/CrossIndustryInvoice|<(\w+:)?Invoice[\s>]|<(\w+:)?CreditNote[\s>]/.test(textContent)) return textContent;
  }
  return null;
}
