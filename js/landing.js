// Shared by the landing pages: wires the checkout and contact links from config.js.
import { CONFIG } from './config.js';
for (const a of document.querySelectorAll('.buy-pro, #buyPro')) if (CONFIG.checkoutUrl) a.href = CONFIG.checkoutUrl;
for (const a of document.querySelectorAll('.contact-link, #contactLink')) if (CONFIG.supportEmail) a.href = 'mailto:' + CONFIG.supportEmail;

// Developers page: API base URL, plan checkout links, early-access fallback.
const apiBase = (CONFIG.apiBaseUrl || '').replace(/\/+$/, '');
for (const el of document.querySelectorAll('[data-api-base]')) el.textContent = apiBase || 'https://api.einvoicer.example';
for (const el of document.querySelectorAll('[data-api-live]')) el.hidden = !apiBase;
for (const el of document.querySelectorAll('[data-api-soon]')) el.hidden = !!apiBase;
for (const a of document.querySelectorAll('a[data-api-plan]')) {
  const url = CONFIG.salesOpen ? (CONFIG.apiCheckout || {})[a.dataset.apiPlan] : '';
  a.href = url || CONFIG.apiEarlyAccessUrl;
  if (!url) a.textContent = a.dataset.soonLabel || 'Request early access';
}
for (const el of document.querySelectorAll('[data-sales-open]')) el.hidden = !CONFIG.salesOpen;
for (const el of document.querySelectorAll('[data-sales-closed]')) el.hidden = !!CONFIG.salesOpen;
for (const a of document.querySelectorAll('a[data-early-access]')) a.href = CONFIG.apiEarlyAccessUrl;
