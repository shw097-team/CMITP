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

## 常設階段（2026-12-29 Owner 接受入帳＋常設條件授權；併入本 plan，不重開）

| ID | Depends | Work | Acceptance evidence | State |
|---|---|---|---|---|
| ACC-01 | VT-10 | owner_acceptance 入帳（附日期）；同步 closeout/TASKS/disposition 狀態行；殘餘 11 列照帳 | `owner-acceptance.json`, `owner-ledger.tsv`, 同步後文件 | DONE |
| STD-01 | ACC-01 | 常設授權正本＋政策包＋gate/tick/apply 腳本＋Hermes cron 註冊 | `standing-authorization.json`, `policy/HOST-BINDING-STANDING-POLICY.md`, `standing/*.py`, cron job | DONE |
| STD-02 | STD-01 | 初始安靜窗口查核（queue 狀態；不中斷任何 session） | `evidence/vercel-token-pass/standing-initial-gate.json`（gate=WAIT, hermes_quiet=false, desktop_quiet=false） | DONE（queue） |
| STD-03 | STD-02 + Hermes quiet | Hermes 看門員自我重啟 canary → doctor → 真任務驗證 | local standing state + watchdog run evidence；gate ready 後自動 | QUEUED_QUIET_WINDOW |
| STD-04 | STD-03 converged + Desktop quiet | Desktop 交易式 install → doctor → 失敗自動 rollback | local standing state + cmitp envelopes；gate ready 後自動 | QUEUED_QUIET_WINDOW |
| STD-05 | STD-01 | 3 天到期兜底呈報 Owner 一次（事件＋選項） | tick 到期事件（deadline 2027-01-01T23:59:59+08:00） | ARMED |
| STD-06 | STD-03 + STD-04 | 兩宿主 doctor 全綠才關 R-04／R-05；更新殘餘與宣稱 | closure report/state | QUEUED |

動態 DAG：ACC-01 → STD-01 → STD-02；STD-02 每個 10 分鐘 tick 重查，READY_HERMES 觸發 STD-03；STD-03 converged 後 Desktop quiet 觸發 STD-04；STD-03+STD-04 皆綠觸發 STD-06；任何 lock/provider 變更或 apply 失敗走自動呈報分支（不寫入）。條件不成立即排隊續等，不升級 Owner。
