CREATE TABLE IF NOT EXISTS organizations (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS machines (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  organization_id INTEGER NOT NULL REFERENCES organizations(id),
  serial TEXT NOT NULL,
  model TEXT NOT NULL,
  UNIQUE(organization_id, serial)
);

CREATE TABLE IF NOT EXISTS manual_releases (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  machine_id INTEGER NOT NULL REFERENCES machines(id),
  locale TEXT NOT NULL,
  release_version TEXT NOT NULL,
  content_sha256 TEXT NOT NULL,
  published_at TEXT NOT NULL DEFAULT (datetime('now')),
  retention_until TEXT NOT NULL DEFAULT (datetime('now','+10 years')),
  idempotency_key TEXT UNIQUE,
  UNIQUE(machine_id, locale, release_version)
);

CREATE TABLE IF NOT EXISTS declarations_of_conformity (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  machine_id INTEGER NOT NULL REFERENCES machines(id),
  locale TEXT NOT NULL,
  content_sha256 TEXT NOT NULL,
  issued_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS qr_redirects (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT NOT NULL,
  locale TEXT NOT NULL,
  machine_id INTEGER NOT NULL REFERENCES machines(id),
  release_id INTEGER NOT NULL REFERENCES manual_releases(id)
);

CREATE TABLE IF NOT EXISTS paper_requests (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  machine_id INTEGER NOT NULL REFERENCES machines(id),
  locale TEXT NOT NULL,
  requested_at TEXT NOT NULL DEFAULT (datetime('now')),
  paper_request_due_at TEXT NOT NULL DEFAULT (datetime('now','+30 days')),
  status TEXT NOT NULL DEFAULT 'OPEN' CHECK (status IN ('OPEN','DISPATCHED','OVERDUE')),
  idempotency_key TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS audit_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  event_type TEXT NOT NULL,
  payload TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TRIGGER IF NOT EXISTS manual_releases_no_update BEFORE UPDATE ON manual_releases BEGIN SELECT RAISE(ABORT,'immutable'); END;
CREATE TRIGGER IF NOT EXISTS manual_releases_no_delete BEFORE DELETE ON manual_releases BEGIN SELECT RAISE(ABORT,'immutable'); END;
CREATE TRIGGER IF NOT EXISTS audit_events_no_update BEFORE UPDATE ON audit_events BEGIN SELECT RAISE(ABORT,'immutable'); END;
CREATE TRIGGER IF NOT EXISTS audit_events_no_delete BEFORE DELETE ON audit_events BEGIN SELECT RAISE(ABORT,'immutable'); END;

CREATE INDEX IF NOT EXISTS idx_qr_slug_locale ON qr_redirects(slug, locale);
CREATE INDEX IF NOT EXISTS idx_paper_status_due ON paper_requests(status, paper_request_due_at);
