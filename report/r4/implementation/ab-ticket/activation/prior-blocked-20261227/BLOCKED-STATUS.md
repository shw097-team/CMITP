# BLOCKED-STATUS — 真實宿主 Activation 被 quiesce gate 擋下（awaiting Owner）

| 欄位 | 值 |
|---|---|
| Snapshot | 2026-12-27T00:58:33Z（台北 2026-12-27 08:58） |
| Ticket | CMITP v0.1.0 真實宿主 activation（Owner 授權 official direct；前案 NO_GAIN 保留） |
| State | **BLOCKED at quiesce gate — awaiting Owner**；無任何宿主寫入 |
| Authority | Owner 授權（本 ticket）；`report/r4/construction-lease.json` |
| Status 權威 | [`TASKS.tsv`](TASKS.tsv)（12 項：1 done／1 in_progress／6 blocked／4 pending）；[`toolchain-receipt.json`](toolchain-receipt.json) |

## 1. 已通過（Step 1 Precheck — PASS）

- local = remote HEAD `caea8cad880b8288edcb59e5d7d063c8d2bee523`；`git status --porcelain` 乾淨（capture 前）。
- 真實宿主 config `$USER_HOME\.codex\config.toml`：sha256 `29cac2e330fb04ec3dde5d2c27fe42599625cdb164d0ee63d2f2779808c00d56`、18,817 bytes，與基線相符；`effective_route=legacy_or_invalid`。
- 驗收處置 44 PASS / 47 HOLD；release gate `CANDIDATE_HOLD`、`release_gate_satisfied=false`、`product_release_state=NOT_RELEASED`。
- 前案 NO_GAIN 證據保留未改：`ab-status.json` `result=NO_GAIN`、`gain_certified=false`、`attempts_recorded=13`、`paid_calls_used=51`、`pairs_completed=6`。
- 工具鏈正常（唯讀、非付費）：`codex-cli 0.180.0`、PowerShell `5.1.26100.10248`、`Python 3.14.9`、git `main`。

## 2. 確切失敗點（Step 3 quiesce gate）

- 執行命令：`powershell -NoProfile -ExecutionPolicy Bypass -File CMITP/scripts/cmitp.ps1 install --host desktop --lease report/r4/construction-lease.json --json`
- 結果：**exit code 4**、`ok=false`、`errors[0].code=HOST_BUSY_QUIESCE_REQUIRED`
  - message：`Target host must be quiesced before mutation: running host processes detected: Hermes`
  - `data.writes_performed=false`、`receipt_path=null`、`subject_ref=CMITP:v0.1.0/tree:dba32035a2d7b57b`
  - 捕獲輸出：`<scratch>/activation-first-install-attempt.json`（sha256 `62ffeb1172e1fa82f37df6d55d49ea8da42d2f93ad145d466fff0ed385c3d6fb`；Lane C 未重跑 install）
- 原因：`CMITP/scripts/cmitp.ps1` `Test-HostQuiesce` 以程序名 regex `^(codex|Codex|OpenAI\.Codex|hermes|Hermes)$` 阻擋；目前執行中：
  - **5×`Hermes.exe`**（Hermes Desktop app；PIDs 1664, 8944, 9684, 13000, 22652）
  - **1×`hermes.exe`**（Hermes CLI；PID 17084）
  - 無 `codex.exe`／Codex Desktop 程序；`codex-windows-sandbox-service`（PID 4852）為 Windows 服務，名稱不符 regex，不構成阻擋。
- 判定：gate **如設計 fail-closed**，非工具故障。

## 3. 未發生的事（零寫入）

- Steps 4–6（backup、install、fresh-session 驗證、rollback）**未執行**；Steps 7–8（writeback／scan／publish／report）pending。
- **無備份動作、無 config 寫入、無 receipt、無新 Codex session、無付費呼叫**。
- 真實宿主 config sha256 仍為 `29cac2e3…`（18,817 bytes，receipt 重新驗證）、`effective_route=legacy_or_invalid`；因 `writes_performed=false`，**不需 rollback**（無可還原之物，非驗證失敗）。
- NO_GAIN 紀錄未被改寫；無 gain／release 宣稱；`/activation/` 外之檔案未修改（Lane C 只寫本目錄）。

## 4. Owner 如何解除阻擋（需 Owner 決定）

1. **選項 A（繼續 activation）**：由 Owner 關閉 Hermes Desktop app（全部 `Hermes.exe`）與 Hermes CLI（`hermes.exe`），讓其自然結束；確認 `Test-HostQuiesce` 無符合程序後，由 main agent（或 Owner 在外部 shell，`CODEX_HOME` unset）重跑同一命令：
   `powershell -NoProfile -ExecutionPolicy Bypass -File CMITP/scripts/cmitp.ps1 install --host desktop --lease report/r4/construction-lease.json --json`
2. **選項 B**：Owner 裁定暫緩或取消本 activation，維持現狀（真實宿主零改動、NO_GAIN 保留）。

- Lane C **不會** force-kill 任何 Owner 程序、**不會**停用或繞過 quiesce、**不會**改 `cmitp.ps1`、**不會**自行重試 install。
- 注意：Hermes app 即為目前 supervising 環境；關閉它會結束本 session，重跑須在外部 shell 進行。

## 5. 待辦（解除後）

- Step 2 rollback readiness 完成（in_progress → done）。
- Step 3 重檢 quiesce PASS → Step 4 備份＋install＋inspect `official_direct` → Step 5 fresh Codex session 三驗證（text reply、real shell tool loop、Apply Patch real edit）＋ parallel tool calls 觀察（僅觀察、非 gate）→ 任一 fail 立即 Step 6 rollback。
- Step 7–8：activation report／disposition notes／implementation-report／VERIFY／CLOSEOUT／HANDOFF 回寫、secret/PII scan、commit/push + fresh clone readback、最終報告 Owner。
- 全程 NO_GAIN 保留、不宣稱 gain／release；產品維持 `NOT_RELEASED`／`CANDIDATE_HOLD`。

## 6. 本目錄產物

- `GOAL.md`、`PLAN.md`、`TASKS.tsv`、`toolchain-receipt.json`、`BLOCKED-STATUS.md`（本檔）
