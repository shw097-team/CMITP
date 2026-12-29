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

## Owner 接受入帳（2026-12-29，不重開不重做）
- 接受入帳：`owner-acceptance.json`（entry_id `OWNER-ACCEPT-20261229-VTP`；日期 2026-12-29）。Owner 接受 VT-01～VT-10 全 DONE、82/82 測試、上推 commit `eb5663d113316a027462d073aafe7d6003d86796` fresh clone 讀回全綠、Q3/Q4 降級宣告、宣稱上限維持私人運行版／`NOT_RELEASED`；殘餘 11 列照帳（`evidence/vercel-token-pass/vt09-residual-table.tsv`）。
- 入帳帳本：`owner-ledger.tsv` 兩列（一次按壓、兩筆帳）。

## 常設條件授權（真宿主綁定 R-04／R-05）
- 授權：`standing-authorization.json`（`OWNER-AUTH-20261229-HOST-BINDING-R04-R05`）；政策：`policy/HOST-BINDING-STANDING-POLICY.md`。
- Accepted lock digest：`d2428ea4928f085fca64f075b634e497f2e3d54b45639dc96cbe6ff64f1c1166`；任何 lock 內容變更／預設 provider 變更／對外動作自動回升 Owner。
- 觸發：確定性查核（lock/ provider 未變、Hermes 無進行中回合、Desktop 零 codex 進程）；條件不成立排隊續等，永不中斷進行中 session。
- 順序：Hermes 看門員自我重啟（canary）→醒來 doctor＋真任務驗證→Desktop 交易式 install（備份→寫入→doctor→失敗自動 rollback）。
- 到期兜底：2027-01-01T23:59:59+08:00；到期仍無安靜窗口只呈報 Owner 一次（事件與選項）。
- 關閉條件：兩宿主收斂且 doctor 全綠才關 R-04／R-05；之前宣稱「CLI/Hermes lane 可用、Desktop Go-only」，drift 為已知殘餘非故障。
- 本授權不含：lock 內容變更、預設 provider 切換、換 KEY GUI 施工、真金支出、對外發布宣稱升格。
