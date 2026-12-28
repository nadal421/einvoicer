# Release Blockers & Fill-In Package

## [TODO: VERIFY] Fields
See legal/IMPRINT.md and legal/PRIVACY.md for all markers.

## Required Secrets/Env Vars (names only)
- COMPLIANCE_S3_ACCESS_KEY_ID
- COMPLIANCE_S3_SECRET_ACCESS_KEY
- COMPLIANCE_LOCK_BUCKET
- ADMIN_ATTESTATION_KEY
- WEBHOOK_SECRET / STRIPE_WEBHOOK_SECRET
- TLS certificate bundle
- KMS key ARN (R2/KMS object lock)

## Final Push Commands (run only after fill-in)
git push origin main
git push origin v1.0.0
PYEOF
