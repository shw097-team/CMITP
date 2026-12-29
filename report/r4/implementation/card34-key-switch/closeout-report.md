# 卡34 結案報告 — CMITP 快捷換 KEY 小視窗與機械核心（2026-12-29）

> 宣稱上限：**私人自用／私人夠用運行版**。產品狀態維持 `NOT_RELEASED / CANDIDATE_HOLD`；本報告不宣稱正式發布、不宣稱 Native E2E、不宣稱 A/B 增益、不宣稱真 KEY 已在本票實測。真 KEY 在場實測與上推發布待 Owner 後續授權。

## 1. 白話摘要

已交付一個可雙擊桌面捷徑開啟的 tkinter 極簡小視窗，以及 GUI 與背景 agent 共用的機械核心：

- 視窗只有：供應商／KEY 角色下拉、遮罩貼上 KEY 或 `.txt` 路徑二選一、「換上並實測／切回上一把／取消」三鈕、底部一行狀態列；**不顯示用量**。
- 機械核心不經 AI：讀取 KEY 或 `.txt` → owner-only 備份 → 同目錄安全暫存＋fsync＋原子替換 → 寫後逐鍵讀回 → live probe（Vercel 推論 `/models`、監控 `/credits`、Go `/usage`）＋推論 KEY 的最小 Codex session → 失敗自動回滾；全程不回顯、不落 log/report/argv。
- 目前 Owner 憑證目錄（`$API_KEY_DIR`）未被本票讀寫；所有 35 項新測試只用執行期隨機假 KEY；既有 82 筆 CLI 紀錄（78 個唯一案例名，4 個重複名為既有 harness 行為）全 PASS。
- 桌面捷徑已建立，並以開 `.lnk` 的 ShellExecute（等同雙擊）實際開啟 `pythonw.exe`：視窗標題、responding、關閉退出皆讀回成功，並有截圖。
- 第二席 fresh-context 唯讀審查經兩輪 finding 修補後給出 **FINAL PASS**（code/review scope）；accepted lock digest 與 standing 自動綁定未被改動或失效。

## 2. 產物路徑

| 類別 | 路徑 |
|---|---|
| 機械核心／CLI | `CMITP/scripts/cmitp_key_switch.py` |
| tkinter GUI（pythonw） | `CMITP/scripts/cmitp_key_switch_gui.py` |
| 假 KEY／故障注入 HARNESS | `CMITP/tests/qualification/test_cmitp_key_switch.py` |
| 桌面捷徑 | `%USERPROFILE%\Desktop\CMITP 快捷換 KEY.lnk` |
| 本機非秘密設定 | `%LOCALAPPDATA%\CMITP\key-switch\config.json`（只含金鑰檔路徑與開關，不含任何 KEY 值） |
| Tcl/Tk 非秘密執行資料 | `%LOCALAPPDATA%\CMITP\key-switch\tcl\`（由 runtime 複製，解決 WindowsApps 打包路徑下 Tcl 初始化問題） |
| 治理與證據 | `report/r4/implementation/card34-key-switch/`（GOAL/PLAN/TASKS/TASK-LIST、aes、review、evidence） |
| 最終封存讀回 | repo 根 `CARD34-SEALED-READBACK.json`；封存 zip 與 manifest verify 輸出在 `scratch/card34-seal/`（gitignored、不進 manifest） |

## 3. 定版介面與邊界核對

- **下拉**：3 個角色選項，避免推論 KEY 與監控 KEY 混淆（R-06 已證推論 KEY 也可讀 `/v1/credits`，不可用 probe 猜角色）：
  1. `OpenCode Go（推論）` → `OPENCODE_API_KEY`
  2. `Vercel Token Pass（推論）` → `AI_GATEWAY_API_KEY`
  3. `Vercel Token Pass（監控，唯讀）` → `VERCEL_GATEWAY_MONITOR_KEY`
- **輸入二選一**：遮罩 Entry（`show="•"`、`exportselection=False`；僅按下按鈕時 `get()`，立即清空）或 `.txt` 路徑（GUI 不讀檔內容，核心一次讀取；檔需在 owner-only 目錄／ACL；單一非空行，不可 `NAME=value`）。
- **三鈕**：`換上並實測`、`切回上一把`、`取消`；底部單行狀態列；無用量／餘額顯示。
- **背景工作**：worker thread 不阻塞 UI；busy 期間忽略重入、停用操作；視窗關閉在交易中會被拒絕並提示，硬殺由 journal 復原。
- **啟動自動復原**：開窗先唯讀偵測 pending journal，必要時背景 `recover_pending`；成功狀態顯示「已自動復原中斷交易，切回上一把」；失敗／`recovery_required` 顯示紅字並停用 rotate/rollback/輸入，只留取消。
- **邊界（L-3）**：「同帳號」是本工具的操作邊界，不是帳號身分驗證；不做多帳號清單、多帳號輪換、撞牆自動換帳號、路由器、派工判別。任何通過 live probe 的有效 KEY 都會被接受；不宣稱帳號身分核對。
- **不改供應商預設/profile/lock**：只更換憑證來源；不改 `model_provider`、不改 `cmitp.lock.json`、不改 host config/profile。既有 CLI/agent 以原方式選用 `vercel-token-pass` profile。

## 4. 憑證與交易安全（實作 + 實測）

### 4.1 單一真相來源

- **Vercel**：`cmitp-keys.env` 單一檔；`AI_GATEWAY_API_KEY` 只送推論 probe／Codex session；`VERCEL_GATEWAY_MONITOR_KEY` 只送 `/v1/credits`，永不推論；兩者等值即 fail-closed。
- **Go**：VT-02 契約的 owner-controlled Go key file ＋ HKCU `OPENCODE_API_KEY` 雙表面鏡像；本票把它們當同一個交易單元：preflight 必須兩者相等（否則 `GO_SOURCE_DRIFT`），寫入後兩者 readback 皆等於新值，失敗時兩者一起原子還原。
- **路徑解析**：只從本機非秘密 config／`--store-file`／契約允許的 env（Vercel `CMITP_KEYSTORE_FILE`；Go `CMITP_OPENCODE_KEY_FILE`）取得；不掃描 key 目錄猜檔名。

### 4.2 寫入、備份與回滾

- **鎖**：每個 store 目錄 `.cmitp-key-rotation/rotation.lock`，`msvcrt` OS 鎖＋process-level 防重入；跨整段交易；第二 writer 立即 `BUSY_ANOTHER_ROTATION`。
- **ACL**：Win32 `GetNamedSecurityInfoW`／`SetNamedSecurityInfoW` 精確檢查／設定：owner 為目前 token SID、protected DACL、唯一 Allow FullControl ACE、拒 reparse/hardlink。store、父目錄、rotation dirs、lock、backup、journal、index 全 owner-only。輸入 `.txt` 允許 owner-only 目錄內繼承的單一 Owner ACE。
- **暫存＋原子替換**：空檔先套 ACL 並驗證 → 寫入 → `fsync` → `MoveFileExW(REPLACE_EXISTING|WRITE_THROUGH)` → 驗最終 ACL。
- **逐鍵讀回**：重新開檔解析；Vercel 比對全部 key set 與每個值、目標 key 精確相等；Go 比對 key file 與 HKCU 兩來源；絕不比對記憶體 buffer。
- **備份**：交易前把完整舊 store 原樣寫入 owner-only `.keybak`（含 timestamp/key-id/隨機 suffix）；journal 與 index 只記 SHA-256、時間、key-id、檔名，不記 Key 值，且不進 repo/report。自動回滾成功後刪除該次備份；成功提交才進 undo index；每個 key-id 保留最近 5 份、30 天清理；只刪精確命名且非 active 的檔案。
- **journal 狀態機**：`PREPARED` → `INSTALLED` →（Go）`ENV_SYNCED` → `COMMITTED`；任何未 COMMITTED 的中斷，下次持鎖啟動先清理專用暫存（`.cmitp-ks-write-*`／`.cmitp-ks-tmp-*`）再還原備份並逐鍵讀回。COMMITTED 後若 index 未完成，保留 journal 由 recovery 重建；絕不回滾已提交的新 KEY。
- **回滾失敗**：若備份被破壞或還原失敗，回報 `recovery_required=true`、`rollback_performed=false`、`error_code=ROLLBACK_FAILED`，保留 journal／備份供人工處理；不謊報切回成功。
- **切回上一把**：只從所選 key 的最新有效備份取出「該 key」候選值，走同一交易（先備份當前、再寫入、readback、實測）；若舊 key 已失效，自動還原到按鈕前狀態，不留下壞 key，也不覆蓋另一個 key 的較新值。
- **路徑遮罩**：報告只回 `$KEYSTORE_DIR/cmitp-keys.env`、`$OWNER_KEY_DIR/<opencode-go-key-file>`、`$ROTATION_BACKUP_DIR/<name>`；例外一律映射固定 error code，不輸出 `str(exc)`、body、完整路徑或 key 值。

### 4.3 Live probe 與最小 session

| key-id | 探測 | 成功條件 | 禁止 |
|---|---|---|---|
| `AI_GATEWAY_API_KEY` | `GET https://ai-gateway.vercel.sh/codex/v1/models` | 200 + JSON list schema；其後（本機 config 預設開啟）最小 Codex session | 不因 R-06 去打 credits；不重試 401/403/429 |
| `VERCEL_GATEWAY_MONITOR_KEY` | `GET https://ai-gateway.vercel.sh/v1/credits` | 200 + `token_pass` 數值 schema | 永不 inference／Codex session |
| `OPENCODE_API_KEY` | `GET https://opencode.ai/inference/go/v1/usage`（UA `CMITP-doctor/0.1`） | 200 + `usage.rolling/weekly/monthly` schema；其後最小 Codex session | 不重試 401/403/429 |

- 直連 `http.client`，不吃 proxy env；不跟隨 redirect；3xx／4xx／5xx／TLS／timeout／超 256 KiB body／畸形 JSON 全部失敗並回滾。
- 最小 Codex session：隔離暫存 `CODEX_HOME`、最小 env allowlist、只注入目標 KEY、`codex exec --skip-git-repo-check --ephemeral --color never --sandbox read-only --json -o <last> ...`，要求最後訊息 `CMITP_KEY_OK`；逾時以 `taskkill /T` 殺子樹；只接受精確 marker；輸出不留盤（暫存目錄 owner-only 並清除）。此步驟在推論 key 的「換上並實測」預設開啟（本機 config `minimal_session_smoke=true`），監控 key 不跑。
- 單元／整合測試全部用假 KEY＋本機 stub HTTP＋fake Codex script；**本票未執行任何真 KEY 推論或真供應商 session**。

## 5. 實測證據（皆為本機實際跑出）

| 證據 | 結果 | 檔案 |
|---|---|---|
| 卡34 HARNESS | **35/35 PASS, exit 0, 27.963s**；全部假 KEY；最後一次執行 2026-12-29 | `evidence/test-summary.json`、`evidence/key-switch-tests-raw.txt`、`evidence/key-switch-tests.exit.txt` |
| 既有 CLI 回歸 | **82/82 recorded entries PASS, exit 0**；既有 harness 有 4 個重複 `corrupt_state_*` 名 → **78 unique case names**；本票未改既有 harness | `evidence/regression-readback.json`、`evidence/existing-82-cli-qualification.json`、`evidence/existing-82-cli-raw.txt` |
| Lock/standing 不變性 | lock SHA-256 `d2428ea4928f085fca64f075b634e497f2e3d54b45639dc96cbe6ff64f1c1166` 與 accepted 相同；4 個 lock 列管檔 hash 全同；tracked protected diff 為空；standing gate readback `WAIT`、`lock_match=true`、providers 無漂移、`applying=null` | `evidence/lock-standing-invariance.json`、`evidence/standing-gate-readback.json` |
| 桌面捷徑 | `.lnk` 存在；target＝runtime `pythonw.exe`；arguments 指向 GUI script；working dir 正確；以 ShellExecute 開 `.lnk` 後出現 pythonw（無 console）、標題 `CMITP 快捷換 KEY`、responding、截圖 576×309、關閉後退出 | `evidence/shortcut-doubleclick-readback.json`、`evidence/shortcut-gui-window.png` |
| 秘密樣式掃描 | 34 檔（產品新檔＋卡34 report/evidence）shape/PII pattern **0 命中**；未執行會讀真 Key 檔的 exact scan（依票規禁止讀真 KEY） | `evidence/secret-pattern-scan.json` |
| 工具鏈 | Git 2.53.0、PowerShell 5.1、Python 3.12.16、codex-cli 0.180.0、AES 1.1.2 版本檢查通過；AES doctor 的 reviewer-gate readiness 在此 host 回 `TASK_QUERY_UNOBSERVABLE`（非產品閘門，列殘餘） | `evidence/toolchain-receipt.json` |
| AES 治理 | GoalCard/ExecPlan/LaneMatrix/HostReceipt 驗證通過；M2 activation `act2-c3328ba35ff04df7`；3 lanes／waves [3]；JIT ticket 已發 | `aes/activation-m2-final.json`、`aes/lanes-validate.json`、`aes/plan-import.json`、`aes/ticket-next.json` |
| 第二席審查 | Round 1 CONDITIONAL_PASS → Round 2 CONDITIONAL_PASS（新 4 finding）→ Round 3 **FINAL PASS**（code/review scope）；finding 對照見 remediation | `review/L1/second-seat-review.md`、`review/L1/re-review-verdict.md`、`evidence/review-remediation.md` |
| 封存讀回 | 見 repo 根 `CARD34-SEALED-READBACK.json`；manifest build/verify、sealed subject hashes、zip hash 與 readback 均落盤 | `CARD34-SEALED-READBACK.json`、`scratch/card34-seal/` |

## 6. 第二席審查摘要（Reviewer: Kierkegaard，fresh-context 唯讀）

- Round 1 (CONDITIONAL_PASS) 找出的 Medium：中斷後 `.cmitp-ks-write-*` 明文暫存殘留、GUI 開窗不自動 recover pending journal、GUI import 失敗被 skip 且故障覆蓋不足；Low：after_commit fault 遺失 undo index、Tcl bootstrap 權限、輸入檔 ACL、同帳號邊界、治理證據不一致。
- 修補：精準專用暫存前綴清理＋owner decoy 保留、GUI startup auto-recovery＋`recovery_required` 停用操作、GUI import 不再 skip、after_commit journal 保留與 recover index、Tcl bootstrap/MessageBox、輸入檔 owner-only（含 inherited 單一 Owner ACE）、proxy/timeout/body/多點 fault 測試、review/closeout/狀態對齊。
- Round 2 複核再抓出：清理前綴過寬（會刪 `.cmitp-keys.env.notes`/`.swp`）、inherited ACL 誤拒、recovery_required 按鈕未停用；均已修並由定向測試 3/3 綠確認。
- Round 3 **FINAL PASS**：M-1/M-1b、M-2/M-2b、L-1、L-4/L-4b、M-3、L-2 關閉；35/35 重跑綠；lock/standing 無變化；無新 blocker（D-1 封存行政收尾由主施工房於本報告落盤後完成）。

## 7. 殘餘與誠實限制（未關／已知）

| ID | 殘餘／限制 | 影響 | 觸發 | 負責 | 補償 |
|---|---|---|---|---|---|
| K34-R1 | **真 KEY 在場實測尚未執行**（依票規留結尾） | 未以真供應商確認實測成功路徑 | Owner 在場 | Owner + main | 本報告 §8 提供逐字步驟；假 KEY 全套已綠；失敗自動回滾 |
| K34-R2 | **未上推**（依票規） | 遠端未更新 | Owner 後續授權 | Owner | 本地 commit／manifest／封存讀回可追溯 |
| K34-R3 | 同帳號無身分驗證 | 任何有效 KEY 可被接受 | 誤貼他帳號 KEY | Owner | 文件明示邊界；不建多帳號輪替／自動換帳號 |
| K34-R4 | Python str 無硬性 zeroization | 記憶體中短暫殘留 | 程序記憶體被讀 | Owner | widget/local ref 立即清空、不落盤；不宣稱零殘留 |
| K34-R5 | Go 舊程序保留舊 env | 既有 Codex／終端仍用舊 KEY 直到重開 | 換 Go KEY 後未重開 | Owner | 狀態列明示「新開的 Codex／終端生效」；用新 session 驗證 |
| K34-R6 | 捷徑指向版本化 WindowsApps runtime `pythonw.exe` | runtime 更新後 target 可能失效 | Codex runtime 更新 | Owner | 重建 `.lnk`；GUI bootstrap 會重建 Tcl 資料；列殘餘 |
| K34-R7 | AES doctor reviewer-gate readiness 在此 host 回 `TASK_QUERY_UNOBSERVABLE` | 不影響 AES activation/本產品；只影響 reviewer 正式閘 | 執行 aes doctor | Owner | 本票用 fresh-context 第二席獨立審查＋activation receipts；不宣稱正式 attestation |
| K34-R8 | 精確真 KEY 值掃描未跑 | 僅 shape/PII 掃描 0 命中 | 若要正式 secret scan | Owner | 依票規不讀真 KEY；封存前只掃新檔 shape；既有 repo scan 收據在舊票 |
| K34-R9 | 備份政策張力 | lock `persisted_anywhere=false` vs 換 KEY 需備份 | 真 KEY 操作 | Owner | 備份只存在 owner key 目錄 `.cmitp-key-rotation/backups`、owner-only、最多 5 份/30 天、不進 repo/log/report；不修改 lock |
| K34-R10 | 最小 Codex session 會消耗少量真供應額度 | Token Pass 微額 credit／Go 計量 | 真 KEY 按「換上並實測」 | Owner | 依定版執行；可把 `minimal_session_smoke` 設 false 僅跑非計費 metadata probe（本次本機 config 為 true） |
| K34-R11 | 既有 CLI 82 紀錄含 4 重複名（78 unique） | 宣稱「82 項」易誤讀 | 引用回歸 | main | 證據與本報告明註 82 recorded / 78 unique；未改既有 harness |
| K34-R12 | standing 真宿主綁定仍 queued（gate WAIT，兩宿主未 converged） | 既有 R-04/R-05 未關 | 安靜窗口 | standing system | 本票未跑 tick/apply、未改 standing state；gate readback 證明 lock match 且未失效 |
| K34-R13 | 捷徑開啟採 ShellExecute `.lnk`（等同雙擊），非硬體滑鼠事件 | 未做物理滑鼠雙擊 | 嚴格 GUI 自動化要求 | main | 已驗 `.lnk` properties、pythonw process、視窗標題/responding/關閉與截圖；Owner 可直接雙擊 |

## 8. 用戶在場真 KEY 實測確切步驟（尚未執行，待授權）

> 全程不把 KEY 貼進命令列、不開 debug log、不抄錄 KEY 值、不把任何含 KEY 檔案放在 repo。以下步驟會實際呼叫供應商非計費 metadata、Go `/usage`，以及（因 `minimal_session_smoke=true`）最小 Codex session；可能消耗極少量 Token Pass credit／Go 計量。建議先由 Owner 確認。

1. **前置核對**（Owner 終端，唯讀）：
   - 確認無人正在使用 CMITP 換 KEY 小視窗。
   - 確認 `CMITP/cmitp.lock.json` SHA-256 仍為 `d2428ea4928f085fca64f075b634e497f2e3d54b45639dc96cbe6ff64f1c1166`。
   - 確認 `%LOCALAPPDATA%\CMITP\key-switch\config.json` 存在；若要跳過 Codex 最小 session 可先把 `minimal_session_smoke` 設為 `false`（非必要；本票預設 true）。
2. **準備新 KEY**（Owner 手動）：
   - 方式 A：直接雙擊桌面 `CMITP 快捷換 KEY`，在遮罩欄貼上（推薦，不落盤）。
   - 方式 B：把單一 KEY 一行存成 `.txt`，放進 owner key 目錄（該目錄已 owner-only；新建檔會繼承單一 owner ACE）或其他 owner-only 目錄；若在其他目錄，先以 `icacls "<txt路徑>" /inheritance:r /grant:r "%USERDOMAIN%\%USERNAME%:(F)"` 收緊。檔內不可有 `NAME=`、不可多行、不可加引號。
3. **開啟視窗**：Owner 雙擊 `%USERPROFILE%\Desktop\CMITP 快捷換 KEY.lnk`。若上次中斷交易，狀態列會先顯示自動復原結果；若顯示「需復原」，停止操作並回報。
4. **選擇角色**：由下拉選 `OpenCode Go（推論）`、`Vercel Token Pass（推論）` 或 `Vercel Token Pass（監控，唯讀）`。**不要把監控 KEY 選成推論**。
5. **輸入**：選「貼上 KEY（遮罩）」貼新 KEY，或選「從 .txt 讀取」填路徑。只選一種。
6. **按「換上並實測」**：等待狀態列；成功應顯示「已換上並實測成功（…）」；失敗會顯示「失敗，已自動切回上一把（固定錯誤碼）」；若顯示「需復原」紅字，**不要繼續操作**，保留現場回報。
7. **套用到新 session**：
   - Go：關閉所有既有 Codex／終端，另開全新終端／Codex（舊程序繼承舊 env）；用新 session 小任務確認可用；不要用舊終端再判定失敗。
   - Vercel 推論：用新 session 以 `codex exec --profile vercel-token-pass ...` 或 `cmitp.ps1 launch --provider vercel-token-pass -- ... --profile vercel-token-pass ...`。
   - Vercel 監控：可用 `cmitp.ps1 doctor --host <host> --quota --json` 讀回（只顯示狀態，不顯示 KEY）。
8. **若需手動回退**：在同一視窗選同角色，按「切回上一把」；系統會先備份當前、還原備份候選並實測，若舊 KEY 已失效會自動保留目前 KEY 並回報。
9. **收尾**：關閉視窗；僅回報成功／失敗與固定錯誤碼，不貼 KEY、不貼含 KEY 檔案、不開 debug log。真 KEY 實測完成前不應上推或宣稱已真實驗證。

## 9. 最壞情況與補償

- **真 KEY 寫入後才發現供應商拒絕**：交易自動以備份原子還原 store＋Go HKCU，readback 舊值，狀態列寫固定錯誤碼；不會留下半套新舊混合。
- **程序在交易中被硬殺**：journal＋owner-only 備份在下次持鎖啟動時自動還原未提交交易並清專用暫存；若已 COMMITTED 則保留新 KEY 並補 index；原始 key 目錄不被掃描猜檔。
- **回滾也失敗**：狀態列紅字「需復原」、按鈕停用、journal 留 `RECOVERY_REQUIRED`，不謊報成功；Owner 可保留備份人工復原。
- **監控 KEY 被誤送推論**：角色選項固定映射，monitor 只打 `/v1/credits`、永不跑 Codex；測試驗證請求路徑與 Authorization 角色分離。
- **秘密外洩**：備份/暫存/journal/index 全 owner-only 且不進 repo/log/report；報告遮罩固定 token；錯誤只回固定 code；模型／HTTP body 不落報告。
- **改壞 standing/lock**：本票未改 lock/standing 檔；gate readback lock_match=true、providers 無漂移；若未來有人重建 lock，standing 才會如設計 `LOCK_MISMATCH` 停報，本票不觸發。

## 10. 停點

- 本票到「結案報告＋封存讀回」即停。
- **未做（待 Owner 授權）**：真 KEY 在場實測、上推／發布、任何真主機 profile 或 standing tick/apply 操作。
- 下一步由 Owner：依 §8 在場做真 KEY 換鑰實測；通過後再決定是否授權上推與後續發布。
