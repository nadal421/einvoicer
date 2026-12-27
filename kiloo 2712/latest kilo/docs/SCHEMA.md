# Schema

## Tables

- organizations(id, slug, name, created_at)
- machines(id, organization_id, serial, model)
- manual_releases(id, machine_id, locale, release_version, content_sha256, published_at, retention_until, idempotency_key)
- declarations_of_conformity(id, machine_id, locale, content_sha256, issued_at)
- qr_redirects(id, slug, locale, machine_id, release_id)
- paper_requests(id, machine_id, locale, requested_at, paper_request_due_at, status, idempotency_key)
- audit_events(id, event_type, payload, created_at)

## Indexes

- qr_redirects(slug, locale)
- paper_requests(status, paper_request_due_at)

## Immutability

manual_releases and audit_events are append-only via triggers.
EOF