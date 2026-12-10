// Shared by the landing pages: wires the checkout and contact links from config.js.
import { CONFIG } from './config.js';
for (const a of document.querySelectorAll('.buy-pro, #buyPro')) if (CONFIG.checkoutUrl) a.href = CONFIG.checkoutUrl;
for (const a of document.querySelectorAll('.contact-link, #contactLink')) if (CONFIG.supportEmail) a.href = 'mailto:' + CONFIG.supportEmail;
