import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';

const read = (p) => readFileSync(new URL('../' + p, import.meta.url), 'utf-8');
const PAGES = [
  'de/zugferd-erstellen.html',
  'de/pdf-zu-xrechnung-konvertieren.html',
  'de/e-rechnung-steuerberater.html',
  'de/e-rechnung-freiberufer-handwerker.html',
  'branchen/handwerkersoftware.html',
  'branchen/reinigung-gebaeudeservice.html',
  'branchen/spedition-logistik.html',
  'branchen/steuerberater-mandanten.html',
];

// Runs js/pdf-referral.js against a tiny fake DOM and returns the link it builds.
async function renderReferral(pathname) {
  const slot = { hidden: true, parts: [], append(...p) { this.parts.push(...p); } };
  globalThis.document = {
    querySelector: (s) => (s === '[data-pdf-referral]' ? slot : null),
    createElement: () => ({}),
  };
  globalThis.location = { pathname, search: '?name=Secret&iban=DE00', hash: '#x' };
  await import(new URL('../js/pdf-referral.js?' + pathname, import.meta.url));
  delete globalThis.document;
  delete globalThis.location;
  return slot;
}

describe('KiteLedger referral placements', () => {
  for (const page of PAGES) {
    it(`${page} has one hidden slot and loads the script`, () => {
      const html = read(page);
      assert.strictEqual((html.match(/data-pdf-referral/g) || []).length, 1);
      assert.match(html, /<p class="note" data-pdf-referral hidden><\/p>/);
      assert.match(html, /<script type="module" src="\.\.\/js\/pdf-referral\.js"><\/script>/);
    });
  }

  it('links to https://kiteledger.de/ with static attribution only', async () => {
    const slot = await renderReferral('/de/zugferd-erstellen.html');
    assert.strictEqual(slot.hidden, false);
    const link = slot.parts.find((p) => typeof p === 'object');
    const u = new URL(link.href);
    assert.strictEqual(u.origin + u.pathname, 'https://kiteledger.de/');
    assert.deepStrictEqual(Object.fromEntries(u.searchParams), {
      utm_source: 'einvoicers', utm_medium: 'referral', utm_campaign: 'pdf_guide', utm_content: 'zugferd-erstellen',
    });
    assert.strictEqual(u.hash, '');
    assert.strictEqual(link.referrerPolicy, 'no-referrer');
    assert.match(slot.parts.join(' '), /separater, kostenpflichtiger Dienst/);
  });
});

describe('post-download link', () => {
  const app = read('js/app.js');
  const fn = app.slice(app.indexOf('function showSisterHint'), app.indexOf('function bumpNumber'));
  it('uses the configured URL, static UTM values and no referrer', () => {
    assert.match(read('js/config.js'), /kiteledgerUrl: 'https:\/\/kiteledger\.de\/'/);
    assert.match(fn, /new URL\(CONFIG\.kiteledgerUrl\)/);
    const params = [...fn.matchAll(/searchParams\.set\('(\w+)', '([\w-]+)'\)/g)].map((m) => m[1] + '=' + m[2]);
    assert.deepStrictEqual(params, ['utm_source=einvoicers', 'utm_medium=referral', 'utm_campaign=after_download', 'utm_content=app']);
    assert.strictEqual((fn.match(/searchParams\.set/g) || []).length, 4, 'no dynamic parameters');
    assert.match(fn, /referrerPolicy = 'no-referrer'/);
    assert.match(fn, /rel = 'noopener noreferrer'/);
  });
  it('is shown only after a download', () => {
    assert.match(app, /function bumpNumber\(\) \{\s*showSisterHint\(\);/);
  });
});
