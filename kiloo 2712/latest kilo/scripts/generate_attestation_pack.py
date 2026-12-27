#!/usr/bin/env python3
"""p14/p15: Generate a human-review attestation pack.

Exports a clean human-review bundle (JSON + Markdown) containing all pending
DRAFT remediation items, pricing disclaimers, and source rule versions.
Intended for qualified human sign-off before publishing any release that
contains DRAFT remediation text.
"""
import json, os, re, sys, hashlib
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / ".artifacts" / "attestation_packs"
DRAFT_MARKER = "DRAFT - REQUIRES HUMAN SIGN-OFF"

RULE_VERSION = os.environ.get("GAP_RULE_VERSION", "EU-2023-1230-v1")


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def scan_draft_items(root=ROOT):
    """Find files containing DRAFT remediation marker and return item records."""
    items = []
    for path in root.rglob("*"):
        if path.is_dir():
            continue
        if any(part in IGNORE_DIRS for part in path.parts):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        if DRAFT_MARKER not in text:
            continue
        # collect line numbers containing the marker
        lines = [i + 1 for i, line in enumerate(text.splitlines()) if DRAFT_MARKER in line]
        items.append({
            "file": str(path.relative_to(root)),
            "marker": DRAFT_MARKER,
            "lines": lines,
            "sha256": _sha256_file(path),
        })
    return items


IGNORE_DIRS = {".git", "__pycache__", "node_modules", ".artifacts", "tests"}


def load_pricing_disclaimers():
    pricing = ROOT / "docs" / "PRICING.md"
    text = pricing.read_text(encoding="utf-8") if pricing.exists() else ""
    disclaimers = re.findall(r"## Legal disclaimer\n(.*)", text, re.S)
    return text[:2000], disclaimers[0].strip() if disclaimers else ""


def build_pack():
    draft_items = scan_draft_items()
    pricing_text, legal_disclaimer = load_pricing_disclaimers()
    now = datetime.now(timezone.utc).isoformat()

    pack = {
        "generated_at": now,
        "rule_version": RULE_VERSION,
        "regulation": "EU 2023/1230",
        "draft_remediation_items": draft_items,
        "pricing_disclaimer": legal_disclaimer,
        "pricing_source": "docs/PRICING.md",
        "human_sign_off_required": len(draft_items) > 0,
        "attestation_note": (
            "All items tagged DRAFT - REQUIRES HUMAN SIGN-OFF must be reviewed "
            "by qualified counsel and attested via ADMIN_ATTESTATION_KEY before publishing."
        ),
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    json_path = OUT_DIR / f"attestation_pack_{stamp}.json"
    md_path = OUT_DIR / f"attestation_pack_{stamp}.md"

    json_path.write_text(json.dumps(pack, indent=2), encoding="utf-8")

    # Markdown bundle
    md_lines = [
        "# Attestation Pack — Human Review Bundle",
        f"Generated: {now}",
        f"Rule version: {RULE_VERSION}",
        f"Regulation: EU 2023/1230",
        "",
        "## Human Sign-Off Required",
        f"{'YES' if pack['human_sign_off_required'] else 'NO'} — {len(draft_items)} DRAFT item(s) pending review.",
        "",
        pack["attestation_note"],
        "",
        "## Pricing Disclaimer",
        legal_disclaimer or "(none found)",
        "",
        "## Pending DRAFT Remediation Items",
    ]
    if draft_items:
        for it in draft_items:
            md_lines.append(f"- `{it['file']}` (lines {', '.join(map(str, it['lines']))}) — SHA-256: {it['sha256'][:12]}...")
    else:
        md_lines.append("- None")
    md_lines.extend([
        "",
        "## Source Rule Versions",
        f"- gap engine rule version: {RULE_VERSION}",
        f"- SLA window: 30 days (Day-25 alert)",
        "",
        "---",
        "This pack is not a legal publication. Qualified counsel must countersign before release.",
    ])
    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    return json_path, md_path, pack


def main():
    json_path, md_path, pack = build_pack()
    print(f"ATTESTATION_PACK_OK")
    print(f"  JSON: {json_path}")
    print(f"  MD:   {md_path}")
    print(f"  DRAFT items pending: {len(pack['draft_remediation_items'])}")
    print(f"  Human sign-off required: {pack['human_sign_off_required']}")
    return 0 if not pack["human_sign_off_required"] else 0  # pack generated regardless; human reviews


if __name__ == "__main__":
    sys.exit(main())
