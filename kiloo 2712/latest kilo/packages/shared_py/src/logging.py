"""Structured JSON logging for machinery-vault (p17).

Emits one JSON object per log line with consistent fields:
  ts, level, component, event, correlation_id, plus optional payload fields.
"""
import json, os, sys, time
from datetime import datetime, timezone

SENSITIVE_KEYS = {"secret", "token", "key", "password", "authorization", "api_key", "access_token"}


def _redact(value):
    """Recursively scrub sensitive keys from a dict/list/scalar."""
    if isinstance(value, dict):
        return {k: ("[REDACTED]" if k.lower() in SENSITIVE_KEYS else _redact(v)) for k, v in value.items()}
    if isinstance(value, list):
        return [_redact(v) for v in value]
    return value


def log(component, event, level="info", correlation_id=None, **fields):
    """Emit a structured JSON log line.

    Always includes: ts (ISO-8601 UTC), level, component, event, correlation_id.
    Extra keyword args are added to the payload; sensitive keys are redacted.
    """
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "component": component,
        "event": event,
        "correlation_id": correlation_id,
    }
    if fields:
        record.update(_redact(fields))
    sys.stdout.write(json.dumps(record, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def get_logger(component):
    """Return a small logger object bound to a component."""
    return _ComponentLogger(component)


class _ComponentLogger:
    def __init__(self, component):
        self.component = component

    def info(self, event, correlation_id=None, **fields):
        log(self.component, event, level="info", correlation_id=correlation_id, **fields)

    def warn(self, event, correlation_id=None, **fields):
        log(self.component, event, level="warn", correlation_id=correlation_id, **fields)

    def error(self, event, correlation_id=None, **fields):
        log(self.component, event, level="error", correlation_id=correlation_id, **fields)

    def debug(self, event, correlation_id=None, **fields):
        log(self.component, event, level="debug", correlation_id=correlation_id, **fields)
