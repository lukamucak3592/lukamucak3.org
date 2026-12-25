# Base44 integration contract (proposal, not deployed)

Create an authenticated backend function `evaluateQritiq` using Base44's supported server-side function mechanism. Do not expose financial verification switches as client-supplied booleans.

Input: `{ "roundLevel": 15, "qePercent": "101.0", "idempotencyKey": "unique-event-id" }`.

Backend must: (1) authenticate user and rig ownership; (2) load persisted recovery state; (3) derive financial, security and audit checks from trusted server records; (4) reject duplicate event IDs and out-of-order levels atomically; (5) evaluate QRITIQ; (6) commit state and append-only audit event in one transaction; (7) return `{status, level, recoveryDue, evidenceId}`.

Never use client-reported QE as verified without a trusted measurement source. `AUTO_PASS` approves only a QE checkpoint, never token withdrawal or transfer. Keep virtual SQL77 balances separate from real assets. Add integration tests for concurrent requests, restart persistence, missing evidence, stale verification, permission denial, and rollback. No Base44 API connection or deployment has been made.
