# Architecture

machinery-vault is a 10-year immutable vault for EU 2023/1230 machinery manuals.

## QR Redirect Flow

1. Machine QR code encodes a short redirect URL.
2. Redirect service resolves to the immutable manual snapshot for the machine's serial + revision.
3. Snapshots are content-addressed and never mutated; new revisions create new snapshots.
4. Offline fallback serves cached manual from local AI gate harness.

## Monorepo

- apps/web: web frontend
- apps/api: API service
- packages/shared: shared env/types
- scripts/local_gate.py: local AI verification harness
EOF