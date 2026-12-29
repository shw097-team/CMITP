# VT-02 reserved interface: key rotation core for future GUI/agent (registered only; NOT implemented)

Owner adopted a tkinter shortcut key-switch GUI for next phase (credential lifecycle); this ticket does not
build the GUI or a new key-rotation executable. This file reserves the mechanical interface contract so a future
GUI and agent can call one shared core.

## Single source
- Canonical key store: `cmitp-keys.env` in the owner key directory (owner-only ACL; never committed, never echoed).
- Keys: `AI_GATEWAY_API_KEY` (Vercel Token Pass inference; dedicated key) and `VERCEL_GATEWAY_MONITOR_KEY`
  (standard monitor key, read-only `/v1/credits`; never inference).
- Go credential source remains the owner-controlled Go key file + user env `OPENCODE_API_KEY` (switch-room
  baseline 2026-12-29; do not rollback).

## Reserved mechanical program contract (future implementation)
Input (no secret values on argv/log):
- `--key-id` in {`AI_GATEWAY_API_KEY`, `VERCEL_GATEWAY_MONITOR_KEY`, `OPENCODE_API_KEY`}
- `--input-key-file <owner-controlled path>` (read once, value stays in memory)
- `--store-file <canonical store path>` (or env `CMITP_KEYSTORE_FILE`)

Execution (atomic, owner-only ACL):
1. Preflight: verify store ACL owner-only; acquire single-writer lock; never print/read back values.
2. Backup: copy current store to owner-only backup file with timestamp + sha256 recorded (no values in report).
3. Write: atomically replace/append the target key value in canonical store (temp file + replace, ACL preserved).
4. Live test:
   - inference key: non-billable `GET https://ai-gateway.vercel.sh/codex/v1/models` -> 200; optional minimal
     Token Pass inference smoke if owner-configured; never echo Authorization.
   - monitor key: `GET https://ai-gateway.vercel.sh/v1/credits` -> 200 and parse token pass balance; never inference.
   - Go key: `GET https://opencode.ai/inference/go/v1/usage` with `User-Agent: CMITP-doctor/0.1` -> 200 (record statuses).
5. On any failure: atomically restore backup, verify sha256, report failure; exit non-zero; no partial state.
6. Report JSON: `{ok, key_id, store_path_masked, backup_path_masked, test_status, rollback_performed, timestamp}`;
   values never included; logs never include values.
7. Future GUI/agent must share this core (same lock, same backup/restore, same live tests); no duplicate writers.

## Current implementation status
- Interface registered only (VT-02 out-of-scope construction: "只登記、不施工").
- VT-02 completed work: ACL tightened across owner key directory (owner-only), single canonical Vercel store created,
  original two Vercel key files archived under `archive-superseded-20261229/`, Go baseline verified by hash-only
  comparison to `shw0968` (HKCU `OPENCODE_API_KEY` matches boolean true).
