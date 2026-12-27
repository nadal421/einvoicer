# run_ledger.jsonl — Schema & Stage Documentation

` .artifacts/run_ledger.jsonl` is an append-only JSONL ledger recording every
pipeline stage execution. One JSON object per line, never modified or deleted
after append (append-only guarantee).

## Base schema (all stages)
| Field | Type | Description |
|---|---|---|
| `timestamp` | string (ISO-8601 UTC) | Execution time |
| `prompt_id` | string | Stage identifier (e.g. `p13-release-ready`) |
| `pass` | boolean | Gate/test pass flag |
| `gate` | string | `"pass"` when local-AI gate passed (p01–p12) |

## Stage-specific fields
| prompt_id | Extra fields | Meaning |
|---|---|---|
| `p01-scaffold` … `p09-e2e` | — | Base pipeline stages |
| `p10-release` | — | Release artifacts committed |
| `p12-prod-launch` | `ai_self_review` ("NEEDS_FIXES_timeout"\|...) | Local-AI self-review outcome |
| `p13-release-ready` | `tests` (int) | Test count at gate time |

## p12–p14 entries
- `p12-prod-launch`: gate pass:true; `ai_self_review=NEEDS_FIXES_timeout` (LOCAL_AI_OFFLINE=1)
- `p13-release-ready`: gate pass:true, tests=48
- `p14-live-host-prep`: gate pass:true, tests=N (after p14 suite)

## Append-only guarantee
Lines are only appended; consumers must treat the file as an immutable audit
trail. Do not rewrite or truncate.
