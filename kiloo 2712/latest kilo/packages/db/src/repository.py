import sqlite3, hashlib, os
from pathlib import Path

SCHEMA = Path(__file__).resolve().parents[1] / "migrations" / "001_init.sql"

def connect(db_path):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def migrate(conn):
    conn.executescript(SCHEMA.read_text())
    conn.commit()

def sha256_text(s):
    return hashlib.sha256(s.encode()).hexdigest()

def seed(conn):
    cur = conn.cursor()
    cur.execute("INSERT OR IGNORE INTO organizations(slug,name) VALUES (?,?)", ("acme","ACME Machinery"))
    org = cur.execute("SELECT id FROM organizations WHERE slug='acme'").fetchone()[0]
    for serial,model in [("M-100","Press X"),("M-200","Lathe Y"),("M-300","Drill Z")]:
        cur.execute("INSERT OR IGNORE INTO machines(organization_id,serial,model) VALUES (?,?,?)", (org,serial,model))
    for m in cur.execute("SELECT id FROM machines").fetchall():
        mid=m[0]
        for loc in ("de","en","fr"):
            rv=f"1.0.0-{loc}"
            cur.execute("INSERT OR IGNORE INTO manual_releases(machine_id,locale,release_version,content_sha256,idempotency_key) VALUES (?,?,?,?,?)",
                        (mid,loc,rv,sha256_text(f"manual {mid} {loc}"), f"rel-{mid}-{loc}"))
    conn.commit()
