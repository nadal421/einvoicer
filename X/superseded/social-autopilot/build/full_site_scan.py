"""Full read-only website scan: every URL in sitemap.xml.
Checks: status, lang, title length, meta description length, H1 count,
images without alt, internal links, broken internal links.
Writes website-scan-full-2026-12-15.md / .json. No publishing, no writes to the site.
"""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urljoin, urlparse
from html.parser import HTMLParser
import json
import re

ROOT = Path(r"C:\Users\Administrator\Desktop\Work\X")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/122.0 Safari/537.36")
BASE = "https://kiteledger.de"

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ""
        self.in_title = False
        self.meta = {}
        self.h1 = 0
        self.in_h1 = False
        self.lang = ""
        self.canonical = ""
        self.imgs_no_alt = 0
        self.links = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "title":
            self.in_title = True
        elif tag == "meta":
            name = a.get("name") or a.get("property")
            if name:
                self.meta[name.lower()] = a.get("content", "")
        elif tag == "h1":
            self.h1 += 1
            self.in_h1 = True
        elif tag == "link" and "canonical" in (a.get("rel") or ""):
            self.canonical = a.get("href", "")
        elif tag == "img" and not a.get("alt"):
            self.imgs_no_alt += 1
        elif tag == "a" and a.get("href"):
            self.links.add(a["href"])

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag == "h1":
            self.in_h1 = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def get(url, timeout=20):
    req = Request(url, headers={"User-Agent": UA, "Accept-Language": "de,en;q=0.8"})
    with urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode("utf-8", errors="replace")


def norm(u):
    p = urlparse(u)
    return p.path.rstrip("/") or "/"


# 1) sitemap
sitemap_urls = []
try:
    _, xml = get(BASE + "/sitemap.xml")
    sitemap_urls = re.findall(r"<loc>\s*([^<]+?)\s*</loc>", xml)
except Exception as e:
    print("sitemap error", e)

# include known problem URLs and old slugs
extra = [BASE + "/checkliste", BASE + "/avv", BASE + "/en", BASE + "/en/pricing",
         BASE + "/e-rechnung-erstellen", BASE + "/zugferd-rechnung-pruefen",
         BASE + "/pdf-zu-zugferd"]
for u in extra:
    if u not in sitemap_urls:
        sitemap_urls.append(u)

print("URLs to scan:", len(sitemap_urls))

results = []
internal_links = set()
for u in sitemap_urls:
    rec = {"url": u, "status": None, "lang": "", "h1": 0, "title_len": 0,
           "desc_len": 0, "canonical": "", "imgs_no_alt": 0, "links": 0, "note": ""}
    try:
        status, html = get(u)
        p = Page()
        p.feed(html)
        rec["status"] = status
        rec["lang"] = p.lang
        rec["h1"] = p.h1
        rec["title_len"] = len(p.title.strip())
        rec["desc_len"] = len(p.meta.get("description", ""))
        rec["canonical"] = p.canonical
        rec["imgs_no_alt"] = p.imgs_no_alt
        rec["links"] = len(p.links)
        for href in p.links:
            full = urljoin(u, href)
            if urlparse(full).netloc in ("kiteledger.de", "www.kiteledger.de") \
               and not full.startswith(("mailto:", "tel:", "#")):
                internal_links.add(full.split("#")[0].split("?")[0])
    except Exception as e:
        code = getattr(e, "code", None)
        rec["status"] = code if code else type(e).__name__
        rec["note"] = str(e)[:100]
    results.append(rec)
    print(rec["status"], rec["url"])

# 2) check unique internal links (HEAD-ish via GET, read-only)
link_status = {}
for u in sorted(internal_links):
    try:
        status, _ = get(u, timeout=12)
        link_status[u] = status
    except Exception as e:
        link_status[u] = getattr(e, "code", type(e).__name__)
print("internal links checked:", len(link_status))

# 3) write JSON
(ROOT / "website-scan-full-2026-12-15.json").write_text(
    json.dumps({"pages": results, "internal_links": link_status},
               ensure_ascii=False, indent=2), encoding="utf-8")

# 4) write Markdown
md = [
    "# Full website scan – 2026-12-15", "",
    "Read-only scan of every URL in sitemap.xml plus known problem URLs. "
    "No publishing, no site changes.", "",
    f"Pages checked: {len(results)}. Unique internal links checked: {len(link_status)}.", "",
    "## Summary", "",
]
ok = [r for r in results if r["status"] == 200]
bad = [r for r in results if r["status"] != 200]
md += [
    f"- HTTP 200: {len(ok)}",
    f"- Non-200: {len(bad)}" + (": " + ", ".join(f"{r['url']} ({r['status']})" for r in bad) if bad else ""),
    f"- Title > 60: {sum(1 for r in ok if r['title_len'] > 60)}",
    f"- Meta description > 155: {sum(1 for r in ok if r['desc_len'] > 155)}",
    f"- Missing H1: {sum(1 for r in ok if r['h1'] == 0)}",
    f"- Wrong lang (non-en page): {sum(1 for r in ok if r['lang'] != 'de' and '/en' not in r['url'])}",
    f"- English page with lang != en: {sum(1 for r in ok if '/en' in r['url'] and r['lang'] != 'en')}",
    f"- Missing canonical: {sum(1 for r in ok if not r['canonical'])}",
    f"- Images without alt: {sum(r['imgs_no_alt'] for r in ok)}",
    f"- Broken internal links (non-200): {sum(1 for v in link_status.values() if v != 200)}",
    "", "## Page checks", "",
    "| URL | Status | lang | H1 | Title | Desc | Canonical | Img no-alt |",
    "|---|---:|---|---:|---:|---:|---|---:|",
]
for r in results:
    md.append(f"| {r['url']} | {r['status']} | {r['lang'] or '-'} | {r['h1']} | "
              f"{r['title_len']} | {r['desc_len']} | "
              f"{'yes' if r['canonical'] else 'NO'} | {r['imgs_no_alt']} |")

md += ["", "## Titles > 60", ""]
for r in ok:
    if r["title_len"] > 60:
        md.append(f"- {r['url']} ({r['title_len']})")
md += ["", "## Meta descriptions > 155", ""]
for r in ok:
    if r["desc_len"] > 155:
        md.append(f"- {r['url']} ({r['desc_len']})")
md += ["", "## Broken internal links", ""]
broken = {u: s for u, s in link_status.items() if s != 200}
if broken:
    for u, s in sorted(broken.items()):
        md.append(f"- {s} – {u}")
else:
    md.append("- none")
md += [""]

(ROOT / "website-scan-full-2026-12-15.md").write_text("\n".join(md), encoding="utf-8")
print("wrote reports")
