# PLAN — CMITP Vercel Token Pass second-provider profile

## Execution shape

- Hermes is the single canonical writer and integration gate; AES ledger (`aes/` in this folder) records mission/goal/plan activation + events.
- Orca runtime hosts a Codex worker lane for independent read-only audit / fresh-context review (disjoint evidence scope `scratch/orca-lanes/`); no CLI parent-child agent loops.
- Dynamic DAG: VT-01 and VT-02 first (foundation), VT-03 next, VT-04 is the qualification gate; VT-05 depends on VT-04; VT-06/07 can proceed in parallel with VT-04; VT-08 depends on VT-05/06; VT-09 after all evidence; VT-10 last.

## Steps (see TASKS.tsv for authoritative status)

| ID | Depends | Work | Acceptance evidence |
|---|---|---|---|
| P0 | — | Governance artifacts + AES ledger + toolchain receipt + quiesce preflight | GOAL/PLAN/TASKS, aes activation receipt |
| VT-01 | P0 | Fix 3 HIGH + 2 MEDIUM in `cmitp.ps1` / `publish_implementation.py` / tests (first-red-then-green) | new negative tests + full suite green |
| VT-02 | P0 | Tighten key file/dir ACL to current user only; inventory all key sources incl. seat-2 wrapper; consolidate Vercel keys into single CMITP key store | icacls readback, inventory table |
| VT-03 | VT-01,02 | Add `vercel-token-pass` provider + CLI profile file + derived conservative catalog + dual-key injection separation (monitor key forbidden as provider negative test); default stays opencode-go | doctor dual provider green, key scan, negative test |
| VT-04 | VT-03 | Q1–Q8 qualification in isolated CODEX_HOME using inference key; frozen thresholds | `qualification/vercel-2026-12-29/Q*.json` + report |
| VT-05 | VT-04 | Finalize catalog declarations per evidence; Desktop branch A/B test + landing | catalog diff vs evidence; branch evidence |
| VT-06 | VT-03 | Dual-pool quota warning: doctor Go 3 windows + Vercel `/v1/credits`; 80% warnings; exit contract | real readback + negative test |
| VT-07 | VT-03 | ccusage pinned read-only sidecar + session provider attribution record | version fingerprint, offline JSON cache read hit, telemetry off |
| VT-08 | VT-05,06 | Routing rules landed + wall-hit drill (429/403 clean stop, Retry-After, no real-money fallback) | drill report + credits before/after |
| VT-09 | VT-01..08 | Re-label 91 AC disposition per receipts + residual 4-column table; Hermes real rollback + sandbox template settle/list | disposition TSV + residual table |
| VT-10 | VT-09 | Archive + push + fresh clone readback + closeout report | readback JSON, secret scan 0, closeout report |

## Failure branches

- Any regression → fix root cause, re-run affected suite + full suite before advancing.
- Qualification Q fail → apply plan §8 degradation branch (catalog conservative, long work → Go), never loosen threshold.
- External dependency (Orca/network) fail → record recheck input, continue other tickets in parallel, retry loop.
- Host busy/quiesce → never interrupt; isolate tests and wait/route around.

## Rollback

- Product state rollback via `cmitp.ps1 rollback --to-lkg`; Vercel profile kept for re-enable; keys revoked in dashboard (Owner action) would cut inference path.
- All repo changes revertible via git commit before/after; R3/archive read-only untouched.
