from urllib.request import Request, urlopen
import re
import html

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0 Safari/537.36"
for u in ["https://kiteledger.de/en/e-rechnung-fuer-kleinunternehmen",
          "https://kiteledger.de/en/e-rechnung-pruefen"]:
    for attempt in (1, 2):
        try:
            with urlopen(Request(u, headers={"User-Agent": UA}), timeout=20) as r:
                t = r.read().decode("utf-8", errors="replace")
                title = re.search(r"(?is)<title[^>]*>(.*?)</title>", t)
                desc = re.search(r'(?is)<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']', t)
                lang = re.search(r'<html[^>]+lang=["\']([^"\']+)', t, re.I)
                print(u, "attempt", attempt, "status", r.status,
                      "lang", lang.group(1) if lang else "?",
                      "title_len", len(html.unescape(title.group(1)).strip()) if title else 0,
                      "desc_len", len(html.unescape(desc.group(1)).strip()) if desc else 0)
                print("   TITLE:", html.unescape(title.group(1)).strip() if title else "?")
                break
        except Exception as e:
            print(u, "attempt", attempt, type(e).__name__, getattr(e, "code", ""))
