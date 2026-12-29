# TASK LIST — CMITP Vercel Token Pass (VT-01～VT-10) + 常設階段

Updated: 2026-12-29T06:09:55Z

Owner acceptance: 2026-12-29 `OWNER-ACCEPT-20261229-VTP`（不重開不重做）；Standing authorization: 2026-12-29 `OWNER-AUTH-20261229-HOST-BINDING-R04-R05`（`standing-authorization.json`, `policy/HOST-BINDING-STANDING-POLICY.md`）。

| Task | Status | Owner | Title | Acceptance evidence |
|---|---|---|---|---|
| P0 | DONE | main | Governance artifacts, AES ledger activation, toolchain receipt, quiesce/host preflight | GOAL.md/PLAN.md/TASKS.tsv; aes activation receipt; toolchain-receipt.json |
| VT-01 | DONE | main | Fix 3 HIGH + 2 MEDIUM defects (quote-aware TOML guard, launch timeout process-tree kill, publish clone verification, corrupt state fail-closed, doctor no_raw_secret_backup real check) | new negative tests red->green + full CLI suite green |
| VT-02 | DONE | main | Tighten key file/dir ACL to current user only; fleet key-source inventory (incl seat-2 wrapper); consolidate Vercel keys into one CMITP key store | icacls readback user-only; inventory table no values |
| VT-03 | DONE | main | Add vercel-token-pass provider + CLI profile file + derived conservative catalog + dual-key injection separation (monitor key forbidden as provider negative test) | doctor dual-provider green; default opencode-go; no key values in git/files; monitor-key misuse negative test |
| VT-04 | DONE | main | Qualification Q1-Q8 in isolated CODEX_HOME with inference key; frozen thresholds per plan section 8 | per-Q raw data + PASS/FAIL + degradation branch; report on disk |
| VT-05 | DONE | main | Finalize catalog declarations per VT-04 evidence; Desktop branch A/B test and landing | catalog declarations match evidence; branch A/B evidence |
| VT-06 | DONE | main | Dual-pool quota warning: doctor Go three windows + Vercel /v1/credits via monitor key; 80% thresholds; exit-code contract | real account readback pct + resets_at; dedicated-key credits 403/200 observation recorded |
| VT-07 | DONE | main | ccusage pinned read-only sidecar (DO_NOT_TRACK=1 --offline --json) + CMITP session provider attribution record | version fingerprint; cache read split report; log cached_input_tokens cross-check; telemetry off evidence |
| VT-08 | DONE | main | Routing rules landing + wall-hit drill (429/403 behavior, Retry-After, no real-money fallback) | drill report; 429 clean stop; credits balance unchanged evidence |
| VT-09 | DONE | main | Re-label 91 AC per receipts + residual 4-column table; settle or list Hermes real rollback + sandbox template | AC rows bound to receipts; residual table impact/trigger/owner-ticket/mitigation |
| VT-10 | DONE | main | Archive + push + fresh clone readback + closeout report | fresh clone readback via clone own verify; secret scan 0 hits; closeout report |
| REVIEW | DONE | orca-codex | Orca Codex worker independent audit/review lane (read-only) | audit report + review verdict |
| ACC-01 | DONE | main | Owner acceptance entry (dated) + sync closeout/TASKS/disposition status lines; 11 residual rows as-is | owner-acceptance.json; owner-ledger.tsv; synced closeout-report/TASKS/TASK-LIST/disposition notes |
| STD-01 | DONE | main | Standing conditional authorization record + policy pack + deterministic gate/tick/apply + Hermes cron registration | standing-authorization.json; owner-ledger.tsv row 2; policy/HOST-BINDING-STANDING-POLICY.md; standing/*.py; Hermes cron job standing-host-binding |
| STD-02 | DONE | main | Initial deterministic quiet-window check and queue record (never interrupt session) | initial gate JSON (gate=WAIT; lock_match=true; hermes_quiet=false; desktop_quiet=false; codex_process_count=2) |
| STD-03 | QUEUED_QUIET_WINDOW | standing-system | Hermes canary auto-apply at quiet window: watchdog self-restart -> doctor -> real task verification | standalone watchdog run closure; cmitp doctor hermes rc0/ok; real codex exec marker HERMES_BINDING_OK; local state hosts.hermes.converged=true |
| STD-04 | QUEUED_QUIET_WINDOW | standing-system | Desktop transactional auto-apply at quiet window (after Hermes converged): install -> doctor -> auto rollback on failure | cmitp install envelope ok; doctor desktop rc0/ok; rollback evidence on failure; local state hosts.desktop.converged=true |
| STD-05 | ARMED | standing-system | 3-day expiry fallback: report Owner once with event and options if still no quiet window | one-shot expiry report event once at/after 2027-01-01T23:59:59+08:00 if unresolved |
| STD-06 | QUEUED | main | Close R-04/R-05 only when both hosts converged and doctor green; update residual/claim | both hosts converged + doctor all green; closure report from tick |

Status vocabulary: NOT_STARTED / IN_PROGRESS / BLOCKED / DONE / NOT_APPLICABLE / FAILED / QUEUED_QUIET_WINDOW / ARMED / QUEUED.
