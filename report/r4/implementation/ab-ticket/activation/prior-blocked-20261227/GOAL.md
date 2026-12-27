# CMITP v0.1.0 — 真實宿主 Activation Ticket（Owner 授權 official direct activation）

| 欄位 | 值 |
|---|---|
| Ticket | 真實宿主啟用（Owner 裁決；承前案 `CMITP-v0.1.0-AB-2026-12-26`，**不改寫**其 NO_GAIN 紀錄） |
| Workspace | `C:\Projects\Agent_Workspace\CMITP_Workspace` |
| Authority | Owner 授權（本 ticket）；`report/r4/construction-lease.json`；前案 `report/r4/implementation/evidence/ab-status.json`（`result=NO_GAIN`） |
| Control dir | `report/r4/implementation/ab-ticket/activation/`（additive；Lane C 唯一可寫範圍） |
| Status snapshot | 2026-12-27T00:58Z：**BLOCKED at quiesce gate — awaiting Owner**；詳見 [`BLOCKED-STATUS.md`](BLOCKED-STATUS.md) 與 [`TASKS.tsv`](TASKS.tsv) |

## 1. Objective

Owner 裁決：**儘管**前案封存 A/B gate 結果為 `NO_GAIN`（`gain_certified=false`、6/6 pairs 完成、`gate_result=CANDIDATE_HOLD`、`product_release_state=NOT_RELEASED`；`attempts_recorded=13`、`paid_calls_used=51`），仍授權在**真實宿主（Desktop）**以 `cmitp.ps1` sealed transaction **啟用 CMITP official direct**。

- 這是 **state activation 決策**，不是 gain 認證、也不是 release。
- 透過 `cmitp.ps1 install --host desktop --lease report/r4/construction-lease.json --json` 安裝 official direct primary（transactional install），保留 Legacy 手動 fallback。
- **NO_GAIN 紀錄必須原樣保留**：`report/r4/implementation/evidence/ab-status.json`、`ab-attempts.json`、`release-gate.json` 不得被改寫、重算或升級為 gain；任何文件不得宣稱 gain / release；`release_gate_satisfied=false` 不變。

## 2. Success conditions（可檢核）

1. **Quiesce PASS**：本機無任何符合 `^(codex|Codex|OpenAI\.Codex|hermes|Hermes)$` 的執行中程序（CMITP 自身 `Test-HostQuiesce` 判定 `ok=true`）；不得 force-kill Owner 程序。
2. **備份**：先備份真實宿主 config（`$USER_HOME\.codex\config.toml`），記錄備份位置與原始 sha256（基線 `29cac2e330fb04ec3dde5d2c27fe42599625cdb164d0ee63d2f2779808c00d56`，18,817 bytes）。
3. **Install**：`cmitp.ps1 install --host desktop --lease report/r4/construction-lease.json --json` 回傳 receipt 成功（`ok=true`、`writes_performed=true`、receipt path 非 null）；只讀 `inspect --host desktop` 顯示 `effective_route=official_direct`、`managed_block_present=true`、Legacy 手動 fallback 保留（`auto_fallback=false`）。
4. **Fresh Codex session 三項全 PASS**：(a) text reply；(b) real shell tool loop；(c) Apply Patch real edit（真檔修改）。
5. **Parallel tool calls 觀察**：記錄並行工具呼叫觀察結果；**僅觀察、不是 gate**，不阻擋 activation，也不單獨觸發 rollback。
6. **任一驗證項失敗 → 立即 rollback**（見 §5），還原備份並驗證基線 hash／route；記錄 receipt。
7. **證據回寫與發布**（main agent 執行、Lane C 僅寫 activation 文件）：activation report、disposition notes、implementation-report、VERIFY／CLOSEOUT／HANDOFF 更新；secret/PII scan `ok=true`；commit/push；fresh clone readback；最終報告 Owner。

## 3. Budget & stop rules

- **Lane C 本輪預算**：0 paid calls（僅非付費唯讀檢查與文件）；不執行 `cmitp.ps1 install/rollback/launch`、不啟 Codex CLI session、不呼叫付費 API。
- Activation 驗證僅限 ticket 指定之 fresh session（3 驗證 + 觀察）；不重跑 A/B pairs、不改 protocol／oracle／gate 閾值。
- Paid retries = 0；auto fallback = 0（禁止 B↔A 或 official↔Legacy 自動 fallback）。
- **立即停止**（不重試、不放大）：
  1. 任何 `401/402/403/429` 或 quota uncertainty；
  2. Quiesce 未通過／`HOST_BUSY_QUIESCE_REQUIRED`（本次即為此）→ 停止、回報 Owner、**不得繞過 quiesce**；
  3. Install receipt fail、`inspect` 非 `official_direct`、或任一 fresh-session 驗證 fail → 轉 rollback 分支；
  4. 任何 secret／PII 外洩跡象 → 停止、不發布；
  5. Owner pause／撤回授權 → 停止，僅允許唯讀診斷與文件。

## 4. Quiesce rules

- 判定來源：`CMITP/scripts/cmitp.ps1` `Test-HostQuiesce`（程序名 regex `^(codex|Codex|OpenAI\.Codex|hermes|Hermes)$`）；`install` 另有取得 state lock 後之二次 quiesce 重檢。
- **不得** force-kill／終止 Owner 程序（含 Hermes 桌面 app、Hermes CLI、Codex 程序）來讓 gate 通過；**不得**以 dry-run、修改腳本、停用檢查或任何方式繞過 quiesce。
- `codex-windows-sandbox-service` 為 Windows 服務（名稱不符 regex），不視為阻擋程序（以 CMITP 判定為準）。
- 真實宿主讀取一律 `env -u CODEX_HOME`（避免 session `CODEX_HOME` 指向隔離 scratch）。
- 目前阻擋：**5×`Hermes.exe`（PIDs 1664, 8944, 9684, 13000, 22652，Hermes Desktop app）＋ 1×`hermes.exe`（PID 17084，Hermes CLI）** 執行中，導致 `Test-HostQuiesce` `ok=false`、`detail="running host processes detected: Hermes"`，install 於寫入前 fail-closed（rc=4、`writes_performed=false`、`receipt_path=null`）。
- 解除方式（僅 Owner 可決）：關閉所有 Hermes host 程序（讓其自然結束）後，由 Owner／main 在外部 shell 重跑 install；或 Owner 裁定暫緩／取消本 activation。Lane C 不代為終止、不重試。

## 5. Rollback conditions

- **觸發**：install 後 `inspect` 非 `official_direct`、managed block 缺失、install receipt 異常、fresh-session 任一驗證 fail（text／real shell tool loop／Apply Patch real edit）、或 Owner 要求。
- **動作**：停止新 session →（依 CMITP 介面）`cmitp.ps1 rollback --host desktop --lease report/r4/construction-lease.json --json` → 唯讀驗證：`config.toml` sha256 回到備份 hash（基線 `29cac2e3…`、18,817 bytes）、`effective_route=legacy_or_invalid`、doctor 回到基線差異 → 記錄 rollback receipt → 回報 Owner；產品維持 `NOT_RELEASED`／`CANDIDATE_HOLD`。
- **不刪除**任何 install／backup／rollback receipt 或唯讀證據；不重試 install、不自動 fallback。
- 本次 install 在 quiesce gate 即 fail-closed、`writes_performed=false`、無 receipt、無寫入，故**不需 rollback**；真實宿主 config sha 維持 `29cac2e3…`。

## 6. Boundaries／Prohibitions

- **寫入範圍**：Lane C 僅寫 `report/r4/implementation/ab-ticket/activation/**`（唯讀其他一切）。Main agent 才可執行宿主 mutation（經 `cmitp.ps1`）與 canonical 文件回寫、commit／push。
- **不得**修改 `AMBP/**`；**不得**新增 REQ／AC／WO；**不得**擴張產品功能。
- **不得**修 Hermes install-state lock；**不得**更動 Hermes 自身 `CODEX_HOME`（`$USER_HOME\AppData\Local\hermes\...`）；**不得**改 `CMITP/scripts/cmitp.ps1` 或 quiesce 邏輯。
- **不得**執行 AES／CKRS／PA／FDE governance 命令；**不得** force-kill Owner 程序；**不得**繞過 quiesce；**不得**付費重試／auto fallback。
- **不得**宣稱 gain／release；NO_GAIN 紀錄與 `release_gate_satisfied=false` 必須保留。
- **Secret／PII discipline**：不得讀取、echo 或寫入金鑰、token、Authorization header、credential 內容；文件以 `$USER_HOME` token 表示使用者家目錄，不寫 literal 家目錄路徑或 credential-store 路徑。

## 7. 目前 live status（2026-12-27T00:58Z）

- **Step 1 Precheck — PASS**：local=remote HEAD `caea8cad880b8288edcb59e5d7d063c8d2bee523`；config sha256 `29cac2e3…`、18,817 bytes 相符；`effective_route=legacy_or_invalid`；44 PASS / 47 HOLD；`CANDIDATE_HOLD`／`NOT_RELEASED`；NO_GAIN 封存紀錄保留（`result=NO_GAIN`、`gain_certified=false`、13 attempts／51 paid calls／6 pairs）。
- **Step 2 Rollback readiness — in_progress**（未完成）。
- **Step 3 Quiesce check — 已執行、FAIL closed → BLOCKED**：無 `codex.exe`／Codex Desktop 程序（僅 `codex-windows-sandbox-service` 服務），但有 5×`Hermes.exe`＋1×`hermes.exe`；`cmitp.ps1 install --host desktop --lease report/r4/construction-lease.json --json` 回 rc=4、`HOST_BUSY_QUIESCE_REQUIRED`、`writes_performed=false`、`receipt_path=null`。
- **Steps 4–6（backup／install／fresh-session verification／rollback）— 尚未執行（blocked）**；**Steps 7–8（writeback／scan／publish／final report）— pending**。真實宿主零寫入、config sha 未變。
- 狀態權威：`TASKS.tsv`；逐項證據：`toolchain-receipt.json`；阻擋報告：`BLOCKED-STATUS.md`。

## 8. 參考

- `report/r4/construction-lease.json`、`report/r4/implementation/evidence/{ab-status.json,ab-attempts.json,release-gate.json,secret-pii-scan.json}`
- `report/r4/implementation/ab-ticket/{GOAL.md,PLAN.md,TASKS.tsv,REPORT.md}`（前案，read-only 保留）
- `CMITP/scripts/cmitp.ps1`（`Test-HostQuiesce`／install quiesce gate，read-only）
- 本目錄：`GOAL.md`、`PLAN.md`、`TASKS.tsv`、`toolchain-receipt.json`、`BLOCKED-STATUS.md`
