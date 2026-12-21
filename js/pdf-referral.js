import { CONFIG } from './config.js';

// Explicit choice only. No invoice data, URL parameters or browser identifiers are forwarded.
const slot = document.querySelector('[data-pdf-referral]');
if (slot && CONFIG.kiteledgerUrl === 'https://kiteledger.de/') {
  const target = new URL(CONFIG.kiteledgerUrl);
  target.searchParams.set('utm_source','einvoicers');
  target.searchParams.set('utm_medium','referral');
  target.searchParams.set('utm_campaign','pdf_guide');
  target.searchParams.set('utm_content',location.pathname.split('/').pop().replace(/\.html$/,''));
  const link = document.createElement('a');
  link.href = target.href;
  link.referrerPolicy = 'no-referrer';
  link.textContent = 'PDF bei KiteLedger umwandeln';
  slot.append('Ihre Rechnung ist schon als PDF fertig? ',link,'. KiteLedger ist ein separater, kostenpflichtiger Dienst. Sie laden die Datei dort selbst hoch. Einvoicer überträgt keine Rechnung.');
  slot.hidden = false;
}
