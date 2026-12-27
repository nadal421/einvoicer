import os, json, hmac, hashlib

class AttestationLock:
    def __init__(self, admin_key=None):
        self.admin_key = admin_key or os.environ.get("ADMIN_ATTESTATION_KEY")
        self.attested = False

    def attest(self, admin_key):
        if not self.admin_key:
            raise RuntimeError("ADMIN_ATTESTATION_KEY not configured")
        if not hmac.compare_digest(admin_key, self.admin_key):
            return False
        self.attested = True
        return True

    def require_attested(self, release_text):
        if "DRAFT - REQUIRES HUMAN SIGN-OFF" in release_text and not self.attested:
            return False, "human sign-off required before publishing DRAFT remediation"
        return True, None
