"""Extract canonical/source URLs from cached competitor snapshots."""
from pathlib import Path
import re

root = Path(r"C:\Users\Administrator\Desktop\Work\X\competitors")
for p in sorted(root.glob("*.html")):
    t = p.read_text(encoding="utf-8", errors="replace")
    m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)', t, re.I)
    if not m:
        m = re.search(r'<link[^>]+href=["\']([^"\']+)["\'][^>]+rel=["\']canonical["\']', t, re.I)
    og = re.search(r'<meta[^>]+property=["\']og:url["\'][^>]+content=["\']([^"\']+)', t, re.I)
    print(p.name)
    print("   canonical:", m.group(1) if m else "none")
    print("   og:url   :", og.group(1) if og else "none")
