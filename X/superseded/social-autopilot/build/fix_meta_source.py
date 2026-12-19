"""Correct two /en rows in out-meta-polish.md: pages are live (200), not 404."""
from pathlib import Path

p = Path(r"C:\Users\Administrator\Desktop\Work\X\qwen-jobs\out-meta-polish.md")
t = p.read_text(encoding="utf-8")

old1 = ("| https://kiteledger.de/en/e-rechnung-fuer-kleinunternehmen | "
        "E-invoicing for small businesses: receipt and issuance \\| KiteLedger | 67 | "
        "(404 – nicht in Sitemap aufnehmen / prüfen) | 43 | A source-based overview of "
        "receiving and issuing e-invoices for small businesses, based on German Federal "
        "Ministry of Finance information. | 138 | (Seite nicht erreichbar; kein Meta-Vorschlag.) | 46 |")
new1 = ("| https://kiteledger.de/en/e-rechnung-fuer-kleinunternehmen | "
        "E-invoicing for small businesses: receipt and issuance \\| KiteLedger | 67 | "
        "E-Invoicing for Small Businesses \\| KiteLedger | 45 | A source-based overview of "
        "receiving and issuing e-invoices for small businesses, based on German Federal "
        "Ministry of Finance information. | 138 | Small businesses must be able to receive "
        "e-invoices since 1 Jan 2025. Issuing is exempt under § 19 UStG. Convert PDFs to "
        "ZUGFeRD with KiteLedger. | 145 |")

old2 = ("| https://kiteledger.de/en/e-rechnung-pruefen | "
        "Free ZUGFeRD and XRechnung checker \\| KiteLedger | 47 | "
        "(404 – nicht in Sitemap aufnehmen / prüfen) | 43 | Check ZUGFeRD PDFs and XRechnung "
        "XML for free, with no account, no credits, and no conversion. Review technical "
        "format, XML rules, and visible PDF comparisons. | 159 | "
        "(Seite nicht erreichbar; kein Meta-Vorschlag.) | 46 |")
new2 = ("| https://kiteledger.de/en/e-rechnung-pruefen | "
        "Free ZUGFeRD and XRechnung checker \\| KiteLedger | 47 | "
        "Free ZUGFeRD & XRechnung Checker \\| KiteLedger | 45 | Check ZUGFeRD PDFs and "
        "XRechnung XML for free, with no account, no credits, and no conversion. Review "
        "technical format, XML rules, and visible PDF comparisons. | 159 | Check ZUGFeRD "
        "PDFs and XRechnung XML for free. No account, no credits, no conversion. See "
        "format, XML rules and a technical report. | 131 |")

assert old1 in t, "row 1 not found"
assert old2 in t, "row 2 not found"
t = t.replace(old1, new1).replace(old2, new2)
t = t.replace(
    "- `/en/convert-pdf-to-e-invoice` liefert 404 (nicht in Sitemap, aber als Ziel genannt) – nur prüfen, kein Meta nötig.\n",
    "- `/en/convert-pdf-to-e-invoice` liefert 404 (nicht in Sitemap, aber als Ziel genannt) – nur prüfen, kein Meta nötig.\n"
    "- Korrektur 15.12.: `/en/e-rechnung-fuer-kleinunternehmen` und `/en/e-rechnung-pruefen` "
    "sind HTTP 200 (nicht 404) und stehen in der Sitemap. Beide haben `lang=\"de\"` → in T1 "
    "auf `lang=\"en\"` setzen. Keine Seite aus der Sitemap entfernen.\n",
)
p.write_text(t, encoding="utf-8")
print("fixed")
