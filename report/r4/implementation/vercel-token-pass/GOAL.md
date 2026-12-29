# GOAL — CMITP Vercel Token Pass $5 second-provider profile (2026-12-29)

- goal_id: `G-CMITP-VTP-20261229`
- mission_id: `M-CMITP-VTP-20261229`
- owner: Owner (authorized 2026-12-29 10:44 for Token Pass $5 adoption; ticket VT-01…VT-10)
- executor: Hermes (AES全棧) as task owner; AES governance ledger; Orca Codex worker lane for independent audit/review.
- scope_ref: `CKRS_Vercel-Token-Pass-5_CMITP導入完整可執行方案_2026-12-29.md` §7 (VT-01～VT-10)
- acceptance_ref: `report/r4/implementation/vercel-token-pass/TASKS.tsv` + `qualification/vercel-2026-12-29/qualification-report.md`
- claim ceiling: private-use / `TEST_ENV_ONLY`; product `NOT_RELEASED` / `CANDIDATE_HOLD` stays unless Owner decides otherwise.

## Success conditions (stop point)

1. VT-01～VT-10 all executed with real evidence in the repo/state.
2. All product tests green: `CMITP/tests/qualification/test_cmitp_cli.py` full suite (existing + new negative tests), both hosts `doctor` ok.
3. Qualification Q1–Q8 executed in isolated `CODEX_HOME` with frozen thresholds (§8, not loosened); raw data + PASS/FAIL + degradation branches written under `qualification/vercel-2026-12-29/`.
4. Catalog declarations match qualification evidence (per-field); Desktop branch A/B decided with evidence.
5. Dual-pool quota warning implemented (Go three windows + Vercel `/v1/credits` monitor key) and read back on the real account.
6. ccusage pinned read-only sidecar installed/verified + CMITP session provider attribution record.
7. Routing rules + wall-hit drill documented and rehearsed (no real-money fallback).
8. 91 AC disposition re-labelled per receipts + residual four-column table.
9. Commit + push to `shw097-team/CMITP` + fresh public clone readback (clone's own verify script) + secret scan 0 hits.
10. Closeout report (plain language: what was done / evidence / residuals / worst case if dropped).

## Constraints / do-not

- No router/proxy in inference path; no multi-account/team quota pooling; no CC Switch; no `vercel ai-gateway setup`; do not touch second/third seat or AES core/ledgers.
- No purchasing/subscribing/recharging. Keys: inference key `cmitp-codex` (`vercel_API KEY_shw097.txt`) only for inference; monitor key `cmitp-monitor-readonly.txt` never used for inference; never print any key value; never put values in repo/config/logs/receipts.
- Default provider stays `opencode-go` until VT-05 finalises; qualification always uses isolated `CODEX_HOME`.
- Quiesce blocks only the target host; never interrupt Owner running sessions. Hermes may stay alive as external supervisor.
- Plan-vs-original conflict: original repo/HANDOFF wins; record the discrepancy in closeout.

## Stop rules

- Any secret value appears in tracked file/log/receipt → STOP and remediate.
- Any R3/archive/source history byte changed → STOP.
- A qualification gate fails → apply the plan §8 degradation branch, do not loosen thresholds.
- Unsupported core capability → HOLD + report (never round up).
