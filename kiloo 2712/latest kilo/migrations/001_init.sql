-- schema_version: 1
-- version: 1
-- Migration 001: Initial schema (ledger checkpoints, attestation records, SLA state)
-- Forward: creates tables. Rollback: drops tables (see 001_rollback.sql)

CREATE TABLE IF NOT EXISTS ledger_checkpoints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prompt_id TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    pass BOOLEAN NOT NULL DEFAULT 1,
    prev_hash TEXT,
    line_hash TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS attestation_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    release_id TEXT NOT NULL,
    artifact_sha256 TEXT NOT NULL,
    rule_version TEXT NOT NULL,
    timestamp INTEGER NOT NULL,
    token TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS sla_state (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_request_id INTEGER,
    status TEXT NOT NULL DEFAULT 'OPEN',
    requested_at TEXT NOT NULL,
    due_at TEXT NOT NULL,
    overdue_at TEXT,
    alert_sent BOOLEAN NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_ledger_prompt ON ledger_checkpoints(prompt_id);
CREATE INDEX IF NOT EXISTS idx_attestation_release ON attestation_records(release_id);
CREATE INDEX IF NOT EXISTS idx_sla_status ON sla_state(status);
-- version: 1
