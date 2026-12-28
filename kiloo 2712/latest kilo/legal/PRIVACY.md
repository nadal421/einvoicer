# Privacy Policy / Datenschutzerklärung

## Data Controller
**[TODO: VERIFY] Controller name and address:** [TODO: VERIFY]
**[TODO: VERIFY] Contact (Data Protection Officer):** [TODO: VERIFY]

## Data Categories Processed
- Account identifiers (email, organization slug)
- Machine metadata (serial number, model, locale)
- Manual release records (version, SHA-256, retention date)
- Paper request records (org, address, SKU, SLA timestamps)
- Audit event logs (event type, payload, timestamp, correlation ID)
- Technical logs (IP address, user-agent, request timestamps)

## Legal Basis (Art. 6 GDPR)
- Contract performance (Art. 6(1)(b)) for core service delivery
- Legal obligation (Art. 6(1)(c)) for retention and audit requirements
- Legitimate interest (Art. 6(1)(f)) for security monitoring and fraud prevention

## Retention
- Manual releases: 10 years (EU 2023/1230 compliance)
- Paper requests: 30-day SLA cycle, then archived
- Audit events: append-only, retained per retention policy
- Technical logs: 90 days rolling

## Processors and Subprocessors
- **[TODO: VERIFY] Cloud storage (R2/S3):** [TODO: VERIFY] — Object Lock WORM storage
- **[TODO: VERIFY] Database (PostgreSQL):** [TODO: VERIFY]
- **[TODO: VERIFY] Monitoring/alerting:** [TODO: VERIFY]

## Data Subject Rights (DSR)
- Right of access (Art. 15), rectification (Art. 16), erasure (Art. 17)
- Right to restrict processing (Art. 18), data portability (Art. 20)
- Right to object (Art. 21)
- Contact: [TODO: VERIFY] email for DSR requests
- Response within 30 days of verified request

## International Transfers
- **[TODO: VERIFY]** Transfer mechanisms (SCCs, adequacy decisions) for non-EU processors

## Security Measures
- TLS 1.3 in transit, encryption at rest
- Object Lock WORM for immutability
- Append-only audit triggers
- Structured logging with PII redaction

---
*Template generated for machinery-vault v1.0.0. All [TODO: VERIFY] fields must be completed before production use.*
