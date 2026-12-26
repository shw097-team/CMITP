# CMITP v0.1.0 — R2 官方 Responses 直連修正 Verification

> 日期：2026-12-26（Asia/Taipei）  
> 本檔只陳述已實跑/讀回證據。R2 Blueprint 仍 `DRAFT / scope_state=HOLD`；direct HTTP smoke 已證，但 Desktop/Hermes native E2E、完整工具 loop、A/B gain、正式 Assurance 未跑。

## 1. R2 裁決

- **路線修正：PASS。** 唯一正式目標為 **OpenCode Go 官方 Responses 直連**（`https://opencode.ai/inference/go/openai/v1`、`wire_api=responses`、`env_key=OPENCODE_API_KEY`、model `deepseek-v4.1-flash`）。Legacy `desktop_router`/OpenCodeX 僅 baseline A／Owner 手動 fallback，不作正式目標/預設/自動 fallback。
- **官方證據：PASS。** 官方 Codex harness、Go guide、Model list API、公開 Go `/models` metadata 已直接讀回；未重複 R1 已完成之研究。
- **本地 auth/usage：PASS（非計費 GET）。** 既有 key 只在記憶體使用、不輸出/不落盤；`/models` 200/42 models/DeepSeek 存在，`/usage` 200/rolling-weekly-monthly ok。
- **官方 `/responses` smoke：PASS（Owner 明確授權最小計費）。**
  - high 文字：HTTP 200/completed、`model=deepseek-v4.1-flash`、輸出 `OK`、input 38/output 12(reasoning 10)/total 50、`billing_source=go`、list_cost `$0.0000129`、allowance `$0.00000774`。
  - low 雙工具：HTTP 200/completed、`model=deepseek-v4.1-flash`、同一 response 回 `ping {}`、`echo {"value":"a"}` 兩個 `function_call`、input 354/output 70(reasoning 22)/total 424、`billing_source=go`、list_cost `$0.0000951`、allowance `$0.00005706`。
  - response hash/headers allowlist/usage 與 sanitized output 存於 `direct-revision/evidence/official-responses-smoke.json`；無 Authorization 字串。
- **尚未跑的完整 E2E：** Desktop/Hermes native direct activation、完整 tool-result loop、Apply Patch/Code Mode/Native Subagent/Compaction/Resume、A/B 對 Legacy baseline 的增益、正式 AES Assurance/Release Grant。

## 2. Evidence checks

| 檢查 | 結果 | SHA / 位置 |
|---|---|---|
| Canonical R2 report | strict report-audit `ok=true`、missing dimensions=[]、locator_count=23、distinct=22、source coverage=1.0 | `run/research-report.md`，`da6b2a6f…19de253` |
| Main report audit | 4 dimensions 全覆蓋；無 invalid explicit locator | `run/report-audit.json`，`4d93e846…fde3c89` |
| Delta direct report | strict report-audit `ok=true`、locator_count=21、distinct=19、source coverage=1.0 | `direct-revision/research-report.md`，`5165b026…61976f`；`direct-revision/report-audit.json`，`8b32c70a…b8329b` |
| Delta JIT | `COMPLETE`；O0–O8 + O1b/O3b 全 DONE；O4 gaps=2 → targeted reread；O6 challenge `REVISED`（Legacy-primary 反例） | `direct-revision/jit-state.json`，`1778ceb6…0112814` |
| Delta JIT artifact integrity | 17 artifact entries 全部 current SHA-256 相符；移除 manifest 自參照（避免 hash 循環） | `direct-revision/jit-state.json` |
| Delta manifest | `ok=true`、file_count=38、486,384 bytes；missing/unlisted/mismatch 全空 | `direct-revision/delivery-manifest.json`，`9b7e968d…46e0b18` |
| Main R2 manifest | `ok=true`、file_count=229、23,277,563 bytes；missing/unlisted/mismatch 全空 | `run/delivery-manifest.json`，`d95dba57…d3144c9` |
| Secret scan | exact GitHub token 0 hits；authored artifacts 無 `ghp_/github_pat_/oc_sk_/private-key` token pattern；probe/smoke 無 Authorization 內容 | 最終 commit 前實跑 |

## 3. AMBP R2

| 項目 | 結果 |
|---|---|
| Revision / scope | `2026.12.26-cmitp-v010-r2-direct`；`scope_state=HOLD`；`scope_ref=CMITP-MVP-BP-001/R2-DIRECT-ROUTE-DRAFT-HOLD` |
| Bundle | `report/ambp-bundle/`；`bundle_digest=581331f2c5f30a55bff863740de62927736b8c7a419241249f29bc5b03dd961d`；6 files（4 PACK + dag.tsv + discovery.json）hash 全符 |
| Candidate import | `run/verification/ambp-import-root-r2/imports/581331f2c5f30a55/` 成功（結構 smoke；不執行、不授權） |
| Sources | 14 turns（含 R2 Owner direct 更正/conflict）、2 input attachments hash、**46 REQ**（35 + D-REQ-01..11）、**61 AC**（49 + D-AC-01..12）、**24 WO**、15 contracts、2 hosts |
| Traceability | `report/traceability.json` 46 rows；集合 assert：每個 REQ mapped、全部 61 AC mapped、WO 存在、tests/receipts 非空；`sha256=a22133cb…948701c` |
| R2 修正內容 | 正式 binding=official Go Responses direct；AC-042 不再以 Legacy listener 為 direct 前置；D-AC-09 只檢查 resolved/effective selection/request trace，允許無效 Legacy blocks 留存；CMITP backup/journal 全不含 secret、rollback 只還原 managed fields；WO-024 加 WO-013 依賴；契約數=15 |
| HOLD | Owner 對 R2 Blueprint 逐項核定、Desktop/Hermes direct native activation + env inheritance、完整工具 loop/CodeMode/Subagent/Compaction、A/B gain 未完成。最小 `/responses` 文字與雙 function-call emission smoke 已完成 |

## 4. 修正後的 Fresh-Context Review 處理

`direct-revision/fresh-review-r2.md` 初始裁決 BLOCKED；7 項均已處理：

- **B-01** README/VERIFY/TASKS 的 R1 入口 → 本檔已重寫為 R2；main manifest 已重建為 229 files 並 verify；TASKS/PLAN 狀態將與 final commit 同步。
- **B-02** AC-042 無條件 Legacy listener → 改為 direct preflight 不依賴 Legacy；只有 Owner 明確 baseline/fallback 才驗。
- **B-03** D-AC-09 與保留 Legacy blocks 矛盾 → 改為檢查 resolved effective selection/request trace，允許未選用 Legacy definitions 留存。
- **B-04** 備份秘密衝突 → 統一 CMITP backup/journal/receipt 絕不含 secret；rollback 只還原 managed fields；不建立 raw secret backup。
- **B-05** WO-024 缺 WO-013 → 已加 `WO-013` dependency。
- **B-06** 契約數 14 vs 15 → canonical 報告改 15，與 PACK/source 一致。
- **B-07** delta JIT manifest hash 循環/stale → 移除 JIT artifact 自參照 manifest；定稿後刷新其餘 artifact hashes；重建/verify delta manifest，mismatch=0。

## 5. GitHub 發布

- Repository：https://github.com/shw097-team/CMITP （public，main）
- R1 initial commits 已在遠端：`15ae907` → `ceca9e3` → `5f3869c` → `a87dd3c`。
- R2 內容 commit：`6ad5ef2cc61327d1a4941fdb2386112c648daa45`（`Correct CMITP v0.1.0 to official OpenCode Go Responses direct`）已推送。
- 推送後以公開 clone 再驗：local/remote/clone commit 三者一致；clone 288 files、working tree clean；visibility=public/private=false。
- Remote `manifest-verify`：main exit=0、delta exit=0。
- Remote strict `report-audit`：main exit=0、delta exit=0。
- Remote `bundle-info`：revision `2026.12.26-cmitp-v010-r2-direct`、digest `581331f2…dd961d`、file_count=6。
- 本 VERIFY/PLAN/TASKS 狀態更新是後續 metadata-only status commit；它不改 `run/` 或 `direct-revision/` manifests。

## 6. 不可宣稱

- 不可把 direct HTTP smoke 說成 Desktop/Hermes native E2E、完整工具 loop 或 A/B 增益。
- 不可宣稱 CMITP 已實作、正式 ACCEPTED/RELEASED、或遠端權重 digest 已固定（仍 `DOCUMENTED_ALIAS`）。
- 不可把官方 Go metadata 的 `recommended_api=chat-completions` 誤說成 DeepSeek 原生 Responses；Responses 是官方 Go Gateway translation contract，已由 HTTP smoke 支持。
- 不可把 `/models` `/usage` 200 當成模型品質或工具執行全通過。
