# TASK LIST — CMITP Vercel Token Pass (VT-01～VT-10)

Updated: 2026-12-29T03:27:53Z

| Task | Status | Owner | Title | Acceptance evidence |
|---|---|---|---|---|
| P0 | IN_PROGRESS | main | Governance artifacts, AES ledger activation, toolchain receipt, quiesce/host preflight | GOAL.md/PLAN.md/TASKS.tsv; aes activation receipt; toolchain-receipt.json |
| VT-01 | NOT_STARTED | main | Fix 3 HIGH + 2 MEDIUM defects (quote-aware TOML guard, launch timeout process-tree kill, publish clone verification, corrupt state fail-closed, doctor no_raw_secret_backup real check) | new negative tests red->green + full CLI suite green |
| VT-02 | NOT_STARTED | main | Tighten key file/dir ACL to current user only; fleet key-source inventory (incl seat-2 wrapper); consolidate Vercel keys into one CMITP key store | icacls readback user-only; inventory table no values |
| VT-03 | NOT_STARTED | main | Add vercel-token-pass provider + CLI profile file + derived conservative catalog + dual-key injection separation (monitor key forbidden as provider negative test) | doctor dual-provider green; default opencode-go; no key values in git/files; monitor-key misuse negative test |
| VT-04 | NOT_STARTED | main | Qualification Q1-Q8 in isolated CODEX_HOME with inference key; frozen thresholds per plan section 8 | per-Q raw data + PASS/FAIL + degradation branch; report on disk |
| VT-05 | NOT_STARTED | main | Finalize catalog declarations per VT-04 evidence; Desktop branch A/B test and landing | catalog declarations match evidence; branch A/B evidence |
| VT-06 | NOT_STARTED | main | Dual-pool quota warning: doctor Go three windows + Vercel /v1/credits via monitor key; 80% thresholds; exit-code contract | real account readback pct + resets_at; dedicated-key credits 403/200 observation recorded |
| VT-07 | NOT_STARTED | main | ccusage pinned read-only sidecar (DO_NOT_TRACK=1 --offline --json) + CMITP session provider attribution record | version fingerprint; cache read split report; log cached_input_tokens cross-check; telemetry off evidence |
| VT-08 | NOT_STARTED | main | Routing rules landing + wall-hit drill (429/403 behavior, Retry-After, no real-money fallback) | drill report; 429 clean stop; credits balance unchanged evidence |
| VT-09 | NOT_STARTED | main | Re-label 91 AC per receipts + residual 4-column table; settle or list Hermes real rollback + sandbox template | AC rows bound to receipts; residual table impact/trigger/owner-ticket/mitigation |
| VT-10 | NOT_STARTED | main | Archive + push + fresh clone readback + closeout report | fresh clone readback via clone own verify; secret scan 0 hits; closeout report |
| REVIEW | NOT_STARTED | orca-codex | Orca Codex worker independent audit/review lane (read-only) | audit report + review verdict |

Status vocabulary: NOT_STARTED / IN_PROGRESS / BLOCKED / DONE / NOT_APPLICABLE / FAILED.
