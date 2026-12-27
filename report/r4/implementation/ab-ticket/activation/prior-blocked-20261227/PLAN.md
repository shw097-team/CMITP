# CMITP v0.1.0 — 真實宿主 Activation Ticket PLAN

> 依賴：[`GOAL.md`](GOAL.md)（本目錄）、`report/r4/construction-lease.json`、封存前案證據 `report/r4/implementation/evidence/{ab-status.json,ab-attempts.json,release-gate.json}`。
> 本 PLAN 描述 activation 執行與控制流程；**狀態以 [`TASKS.tsv`](TASKS.tsv) 為單一權威**，判定與宿主 mutation 由 main agent 執行；Lane C 僅寫本目錄文件。

## 1. 角色與寫入範圍（disjoint write scopes）

| Role | 責任 | 可寫範圍 | 不可做 |
|---|---|---|---|
| **Owner** | 授權 activation；決定是否關閉 Hermes host 程序或暫緩／取消；最終 release 決定 | 決策；否決 | 由 lane 代為終止程序 |
| **Main agent**（唯一 canonical writer／宿主 operator） | 重跑 quiesce 檢查、備份、`cmitp.ps1 install/rollback`、fresh session 驗證、writeback、secret scan、commit/push、回報 Owner | `report/r4/implementation/ab-ticket/activation/**`、`report/r4/implementation/evidence/*`、`report/r4/implementation/implementation-disposition.tsv`、`implementation-report.md`、`VERIFY.md`／`CLOSEOUT.md`／`HANDOFF.md`、真實宿主 `$USER_HOME\.codex`（僅經 `cmitp.ps1` transactional install／rollback 並先備份）、git repo | 不得改寫 NO_GAIN 為 gain；不得繞過 quiesce；不得 force-kill Owner 程序；不得新增 REQ/AC/WO |
| **Lane C — activation ticket docs** | 建立／維護 activation `GOAL.md`、`PLAN.md`、`TASKS.tsv`、`toolchain-receipt.json`、`BLOCKED-STATUS.md`；非付費唯讀檢查 | `report/r4/implementation/ab-ticket/activation/**` only | 不得執行 `cmitp.ps1 install/rollback/launch`、Codex CLI session、付費呼叫；不得寫宿主、canonical evidence、產品或任何其他路徑；不得 AES/CKRS/PA/FDE |

## 2. Steps 1–8（依賴、動作、acceptance evidence、現況）

| Step | 動作 | 依賴 | 執行者 | Acceptance evidence | 現況（2026-12-27T00:58Z） |
|---|---|---|---|---|---|
| **1** | **Precheck**（唯讀）：封存協定／lease、local=remote HEAD、真實宿主 config sha／bytes、`effective_route`、release gate、NO_GAIN 紀錄保留 | — | main（Lane C 記錄） | HEAD `caea8cad880b8288edcb59e5d7d063c8d2bee523`＝remote；config sha256 `29cac2e330fb04ec3dde5d2c27fe42599625cdb164d0ee63d2f2779808c00d56`（18,817 bytes）相符；`effective_route=legacy_or_invalid`；44 PASS／47 HOLD；`CANDIDATE_HOLD`／`NOT_RELEASED`；`ab-status.json` `result=NO_GAIN` 未改 | **done** |
| **2** | **Rollback readiness**：備份位置、rollback 命令、預期還原後狀態（config sha＝備份 hash、`effective_route=legacy_or_invalid`、doctor 基線差異）書面化；確認 rollback 路徑與 lease 可用 | 1 | main | rollback 命令與驗證步驟明確；無 rollback 以外之宿主寫入；文件記錄於 activation report | **in_progress** |
| **3** | **Quiesce check**：確認無 `codex`/`Codex`/`OpenAI.Codex`/`hermes`/`Hermes` 程序（`Test-HostQuiesce`）；不以 force-kill 處理 | 2（可與 1/2 並行唯讀） | main | 程序清單無符合 regex 之程序；`Test-HostQuiesce ok=true`；若有殘留 → 停止並回報 Owner，不 install | **blocked（已執行、FAIL closed）**：無 `codex.exe`／Codex Desktop（僅 `codex-windows-sandbox-service` 服務）；但 5×`Hermes.exe`（1664, 8944, 9684, 13000, 22652）＋1×`hermes.exe`（17084）→ install rc=4 `HOST_BUSY_QUIESCE_REQUIRED`、`writes_performed=false` |
| **4** | **Backup + transactional install**：備份 `$USER_HOME\.codex\config.toml`（記路徑＋sha256）；執行 `cmitp.ps1 install --host desktop --lease report/r4/construction-lease.json --json`；只讀 `inspect` 確認 `effective_route=official_direct`、managed block present、Legacy 手動 fallback 保留 | 3 PASS | main | 備份存在且 hash 記錄；install `ok=true`、receipt path 非 null、`writes_performed=true`；`inspect` `effective_route=official_direct`、`managed_block_present=true`、`auto_fallback=false` | **blocked**：未執行（Step 3 未過；無備份、install 已 fail-closed 且零寫入） |
| **5** | **Fresh Codex session 驗證 + parallel tool calls 觀察**：同一 fresh session 驗 (a) text reply、(b) real shell tool loop、(c) Apply Patch real edit；並記錄 parallel tool calls 觀察（**僅觀察、非 gate**） | 4 PASS（install receipt ok 且 inspect official_direct） | main | 三項驗證逐項 PASS 之遮罩後證據＋session/receipt 記錄；parallel 觀察單獨記錄且標明不參與 gate；任一驗證 fail → Step 6 | **blocked**：未執行（無 fresh session、無付費呼叫） |
| **6** | **Conditional rollback**：若 Step 4 install 後 `inspect` 非 `official_direct`／receipt 異常，或 Step 5 任一驗證 fail、或 Owner 要求 → 立即 `cmitp.ps1 rollback --host desktop --lease report/r4/construction-lease.json --json`；唯讀驗證 config sha 回到備份值、`effective_route=legacy_or_invalid`；記錄 receipt | Step 4/5 失敗條件成立 | main | rollback receipt；config sha 回到備份 hash（基線 `29cac2e3…`）；`effective_route=legacy_or_invalid`；產品維持 `NOT_RELEASED`；不刪除任何 receipt | **blocked**（條件分支；目前僅 Step 3 前置失敗且零寫入，**不觸發 rollback**） |
| **7** | **Evidence writeback + secret scan + publish/readback**：更新 activation report、disposition notes、implementation-report、VERIFY／CLOSEOUT／HANDOFF（保留 NO_GAIN 原紀錄）；secret/PII scan；commit/push；fresh clone readback | Step 5 全 PASS 或 Step 6 rollback 完成後 | main（Lane C 僅文件草案） | 所有指定文件更新且 NO_GAIN／`release_gate_satisfied=false` 保留；scan `ok=true` 0 exact/pattern/PII hits；push HEAD 與 fresh clone hash 相符 | **pending** |
| **8** | **Final report to Owner / closeout**：終態 `TASKS.tsv`、障礙或結果摘要、Owner 報告 | 7 | main（Lane C 文件） | 最終報告含 outcome（activated 或 rolled back 或 blocked）、驗證結果、NO_GAIN 保留聲明、殘餘 HOLD；TASKS.tsv 全數終態 | **pending** |

## 3. 依賴圖

```
Step 1 Precheck (done)
  └─► Step 2 Rollback readiness (in_progress)
        └─► Step 3 Quiesce check (executed: FAIL closed → blocked, await Owner)
              │  PASS
              ▼
            Step 4 Backup + install ──fail/inspect 異常──┐
              │ PASS                                     │
              ▼                                          ▼
            Step 5 Fresh session 3 verifications    Step 6 Rollback
              │ 3/3 PASS  (+ parallel obs: 非 gate)    │
              ▼                                          ▼
            Step 7 Writeback + secret scan + commit/push/readback
              └─► Step 8 Final report / closeout
```

目前路徑：Step 1 done → Step 2 in_progress → Step 3 blocked（Owner 未關閉 Hermes host 程序）；Step 4–6 不執行；Step 7–8 pending。

## 4. 分支（branch）

| 分支 | 條件 | 動作 |
|---|---|---|
| **SUCCESS（activated）** | Step 3 PASS → Step 4 install ok 且 inspect `official_direct` → Step 5 三項全 PASS | parallel 觀察記錄（不阻擋）；Step 7 writeback/scan/publish；Step 8 報告（不含 gain／release 宣稱） |
| **ROLLBACK** | Step 4 後 inspect 非 `official_direct`／receipt 異常，或 Step 5 任一驗證 fail，或 Owner 要求 | 立即 Step 6 rollback；唯讀驗證 config sha 回備份 hash、route 回 `legacy_or_invalid`；記錄 receipt；Step 7/8 註明 rolled back；產品維持 `NOT_RELEASED` |
| **BLOCKED — await Owner（目前）** | Quiesce 未過（本次 5×`Hermes.exe`＋1×`hermes.exe`）；`HOST_BUSY_QUIESCE_REQUIRED` | 停止、零寫入、不重試、不繞過、不 force-kill；寫入 `BLOCKED-STATUS.md`；等 Owner 決定關閉 Hermes host 程序後重跑，或暫緩／取消 activation |
| **PAUSE／CANCELLED** | Owner pause 或撤回授權 | 停止所有步驟；僅允許唯讀文件與診斷；由 Owner 決定後續 |

## 5. 風險與預先處置

| 風險 | 徵兆 | 處置 |
|---|---|---|
| Hermes host 程序阻擋 quiesce | `HOST_BUSY_QUIESCE_REQUIRED`、`running host processes detected: Hermes` | 停止並回報 Owner；由 Owner 關閉 Hermes Desktop／CLI；**不得** force-kill、不得改 `cmitp.ps1` 或繞過 |
| Session `CODEX_HOME` 指向隔離 scratch | `inspect` 顯示非 `$USER_HOME\.codex` | 真實宿主讀取先 `env -u CODEX_HOME`，以 config sha `29cac2e3…` 交叉確認 |
| NO_GAIN 紀錄被誤改 | `ab-status.json` result 改變或 `gain_certified=true` | 凍結前案證據；activation 文件僅引用；writeback 時核對 `result=NO_GAIN`、`release_gate_satisfied=false` |
| 驗證失敗未 rollback | 3 項驗證任一 fail 仍對外稱成功 | 一律立即 Step 6 rollback；記錄 receipt；產品維持 `NOT_RELEASED` |
| Secret／PII 外洩 | 文件含金鑰／literal 家目錄／credential-store 路徑 | 只用 `$USER_HOME` token；不 echo 憑證；掃描後才發布 |
| 未經授權重試 install | 在 quiesce 失敗後重跑或加 flag 繞過 | 禁止；每次重跑須 Owner 先解除阻擋 |

## 6. 預算／停止機制

- Lane C：0 paid calls、不執行 install/rollback/launch、不啟 Codex CLI session。
- Main：activation 期間僅 ticket 指定操作；遇 401/402/403/429／quota uncertainty／quiesce fail／secret 跡象立即停止。
- Paid retries = 0、auto fallback = 0；不重跑 A/B、不改 protocol／oracle／gate。

## 7. 產物對照

| Artifact | Path |
|---|---|
| Activation goal | `report/r4/implementation/ab-ticket/activation/GOAL.md` |
| Activation plan | `report/r4/implementation/ab-ticket/activation/PLAN.md` |
| Task status | `report/r4/implementation/ab-ticket/activation/TASKS.tsv` |
| Toolchain receipt | `report/r4/implementation/ab-ticket/activation/toolchain-receipt.json` |
| Blocked status report | `report/r4/implementation/ab-ticket/activation/BLOCKED-STATUS.md` |
| 已捕捉 install 嘗試輸出（scratch，唯讀） | $SCRATCH/activation-first-install-attempt.json |
| 前案 NO_GAIN 證據（唯讀） | `report/r4/implementation/evidence/{ab-status.json,ab-attempts.json,release-gate.json}` |
