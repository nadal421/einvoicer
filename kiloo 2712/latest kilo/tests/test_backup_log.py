import os, re


def test_backup_logs_non_secret_structured_messages():
    """backup_db.sh must log only non-secret, structured status messages."""
    script_path = os.path.join(os.path.dirname(__file__), "..", "scripts", "backup_db.sh")
    with open(script_path, encoding="utf-8") as f:
        content = f.read()

    # All echo statements (log messages)
    echo_msgs = re.findall(r'echo\s+"([^"]*)"', content)
    echo_msgs += re.findall(r"echo\s+'([^']*)'", content)

    # Secret env var names that must never appear in log messages
    secret_vars = ["ENCRYPTION_KEY", "DATABASE_URL", "R2_ENDPOINT", "WEBHOOK_SECRET", "STRIPE_WEBHOOK_SECRET"]

    # Check no secret values are echoed
    for msg in echo_msgs:
        for var in secret_vars:
            assert var not in msg, f"secret var {var} found in log message: {msg}"
        # Also check no ${VAR} expansion of secrets in messages
        assert '${' not in msg or not any(v in msg for v in secret_vars), f"possible secret expansion: {msg}"

    # Verify structured message prefixes
    structured_prefixes = ["BACKUP_OK", "BACKUP_FAIL", "BACKUP_CHECK_OK", "RESTORE_VERIFY", "RESTORE_VERIFY_FAIL"]
    log_lines = [m for m in echo_msgs if any(m.startswith(p) for p in structured_prefixes)]
    assert len(log_lines) >= 4, f"expected at least 4 structured log messages, got {log_lines}"

    # Verify the script uses :${VAR:?} fail-closed pattern for required env vars
    assert '${ENCRYPTION_KEY:?' in content, "missing fail-closed ENCRYPTION_KEY check"
    assert '${DATABASE_URL:?' in content, "missing fail-closed DATABASE_URL check"

    print(f"BACKUP_LOG_OK: {len(log_lines)} structured messages, no secrets leaked")


def test_backup_fail_closed_env_checks():
    """backup_db.sh fails closed on missing required env vars."""
    script_path = os.path.join(os.path.dirname(__file__), "..", "scripts", "backup_db.sh")
    with open(script_path, encoding="utf-8") as f:
        content = f.read()

    required_checks = [
        '${ENCRYPTION_KEY:?',
        '${DATABASE_URL:?',
        '${R2_ENDPOINT:?',
        '${WEBHOOK_SECRET:?',
    ]
    for check in required_checks:
        assert check in content, f"missing fail-closed check: {check}"

    print("BACKUP_FAIL_CLOSED_OK: all required env var fail-closed checks present")
