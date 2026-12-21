import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { CONFIG } from '../js/config.js';

const read = file => readFileSync(new URL('../' + file, import.meta.url), 'utf8');
const privacy = read('privacy.html');

test('all four purchase links go to Mollie, validation remains separate', () => {
  const links = [CONFIG.checkoutUrl, ...Object.values(CONFIG.apiCheckout)];
  assert.equal(links.length, 4);
  for (const link of links) assert.equal(new URL(link).origin, 'https://payment-links.mollie.com');
  assert.equal(new URL(CONFIG.licenseValidateUrl).origin, 'https://api.lemonsqueezy.com');
  assert.match(read('js/app.js'), /new URLSearchParams\(\{ license_key: key \}\)/);
});

test('English, German and French distinguish checkout from licence activation', () => {
  for (const pattern of [
    /Mollie B.V. processes API plan payments[^<]+licence key to the Lemon Squeezy/,
    /Zahlung für API-Tarife[^<]+erfolgt über Mollie[^<]+Lizenzschlüssel zur Prüfung an Lemon Squeezy/,
    /Mollie B.V. traite les paiements[^<]+clé de licence à Lemon Squeezy/,
  ]) assert.match(privacy, pattern);
  assert.doesNotMatch(privacy, /merchant of record, Lemon|Käufe wickelt Lemon|achats sont traités par Lemon/i);
});
