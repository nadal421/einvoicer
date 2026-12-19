# einvoicers.de — Status (rebuilt 2026-12-16 from old PC chat)

## What it is
**Einvoicer**: an e-invoice (XRechnung/ZUGFeRD PDF) generation **API** for software makers, sold EU-wide.
Own brand, deliberately separate (user's rule: separate brands may cooperate).
- Site: https://einvoicers.de (hosted on Cloudflare; old nadal421.github.io/einvoicer forwards here)
- API: https://api.einvoicers.de (Cloudflare Worker)
- Code: **GitHub `nadal421/einvoicer`** — NOT on this PC. The old working copy lived in a Claude scratch
  folder on the old PC (`...\scratch-workspaces\109e2972...\scratch-2026-12-10-700713`), not copied over.
  → To continue: `git clone https://github.com/nadal421/einvoicer` into `Desktop\Work\einvoicer`.
- Repo contains: `site/`, API, `tests/`, `tools/`, `woocommerce/einvoicer-for-woocommerce` plugin,
  `automation/` (weekly page drafting), `TODO-FOR-YOU.md`, `MARKETING-POSTS.md`.
- Old chat transcript: `Desktop\Work\.claude\projects\C--Users-kokic-...-scratch-2026-12-10-700713\097a6431-....jsonl` (43 MB).

## Done (as of ~2026-12-15)
- Domain einvoicers.de bought at GoDaddy, nameservers moved to Cloudflare (free plan); apex, www, api attached.
- Site live: 45 pages, 38 in sitemap; ~20 industry guide pages (DE/EN/FR) under /branchen/.
- API works (returns real ~29 KB e-invoice PDF). Tests: 101 site + 78 API pass.
- **Sales open**: Mollie payment links (Einvoicer profile in Mollie org, e.g. €19.00 plan; card/bank transfer; no PayPal).
  Mollie site URL updated; existing links still return to old github.io thank-you page (forwards).
- RapidAPI listing: all 4 plans (incl. PRO/ULTRA/MEGA) switched on.
- Interim AGB + AVV written and live on einvoicers.de.
- Google Search Console verified (DNS TXT), sitemap submitted. IndexNow on publish (Bing/Yandex). llms.txt. Price schema on developers page.
- WooCommerce plugin "Einvoicer for WooCommerce" v1.0.4 uploaded to WordPress.org after review feedback
  (requires WooCommerce, new URLs, no-affiliation note; Plugin Check clean). Test API key valid to 2027-01-14.
- Weekly Monday task: local Qwen drafts pages, auto-publishes only 35B-model drafts (4B drafts wait for review).
  NOTE: that task ran from the old PC's scratch folder → it is not running on this PC.

## Open next steps
1. **User: send 2 Gmail drafts** — reply to WordPress.org plugin reviewers (review blocked until sent);
   German email to IT-Recht Kanzlei (info@it-recht-kanzlei.de) asking to add Einvoicer AGB/AVV, EU/English coverage, RapidAPI.
2. When IT-Recht texts arrive: swap them in for the interim AGB/AVV.
3. **User: link a RapidAPI payout account** (else earnings stay at RapidAPI).
4. **User: post MARKETING-POSTS.md** (Hacker News, Reddit, LinkedIn); also Product Hunt, dev.to, Stack Overflow ideas.
5. Clone repo to this PC; re-create the weekly automation (LM Studio/Ollama) here.
6. No sales yet as of 2026-12-15. Estimated: ~10–15% chance of a sale in 1–2 months, ~50–60% by mid-2027.

## Decisions / rules
- **Local AI first** (permanent rule): writing goes to local Qwen 35B (LM Studio), Ollama (Qwen 4B) as backup, opencode for edits; Claude only checks/fixes and says which model wrote it. Keep Claude usage low.
- User wants full autonomy ("stop asking"), but Claude never sends emails/pays — drafts go to Gmail for the user to send.
- Separate brand; separate Mollie profile; needs its own AGB/AVV (licence + content differ: API, EU-wide, RapidAPI).
- Kleinunternehmer (exempt from 19% VAT for now). Business address: Berlin (see Impressum).
- Kept plugin name "Einvoicer for WooCommerce" (slug can't change after approval; no real name conflict found).
- Google↔Cloudflare one-click DNS access declined; DNS records added manually.
- Memory: Qwen 35B fails to load when Brave + ComfyUI hold ~12 GB; close ComfyUI first.
