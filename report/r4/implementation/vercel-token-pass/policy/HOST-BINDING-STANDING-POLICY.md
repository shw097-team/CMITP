# 常設政策：真宿主綁定條件授權（R-04／R-05）

- 政策版本：`2026-12-29-r1`
- 狀態：生效（Owner 2026-12-29「結案定案＋常設條件授權」）
- 票據／授權引用：`OWNER-AUTH-20261229-HOST-BINDING-R04-R05`（`standing-authorization.json`）
- 接受入帳引用：`OWNER-ACCEPT-20261229-VTP`（`owner-acceptance.json`、`owner-ledger.tsv`）
- 已接受結案版：CMITP Vercel Token Pass VT-01～VT-10（commit `eb5663d113316a027462d073aafe7d6003d86796`），accepted lock digest `d2428ea4928f085fca64f075b634e497f2e3d54b45639dc96cbe6ff64f1c1166`（`CMITP/cmitp.lock.json` sha256）。
- 宣稱不變：`NOT_RELEASED / CANDIDATE_HOLD`；私人運行版；在兩宿主收斂且 doctor 全綠前，宣稱維持「CLI/Hermes lane 可用、Desktop Go-only」，drift 為已知殘餘、不得誤讀為故障。

## 1. 授權範圍（釘死）
僅授權把**已接受結案版的 lock**套用到真宿主綁定（R-04 Desktop、R-05 Hermes），在確定性安靜窗口成立時自動執行；Owner 只收報告，此類門不再升級。範圍外一律回升 Owner：lock 內容變更、預設 provider 變更、任何對外動作；本授權不含換 KEY GUI、真金支出、A/B 或 release 宣稱升格。

## 2. 確定性觸發查核（每次 tick 重算）
1. **Lock digest 相符**：`sha256(CMITP/cmitp.lock.json) == accepted_lock_sha256`。不一致 → `LOCK_MISMATCH`，立即停止、不寫任何宿主、輸出事件呈報 Owner。
2. **預設 provider 未變**：產品預設與宿主 config root `model_provider` 必須為 `opencode-go`；不符 → `PROVIDER_CHANGED`，停止並呈報 Owner。
3. **Hermes 安靜**：`$USER_HOME/AppData/Local/hermes/profiles/aes-u5168-u68e7/runtime/active_sessions.json` 可讀且無 active entries，且 `state.db`、`state.db-wal`、`runtime/active_sessions.json`、`logs/agent.log`、`.hermes_history` 的最新 mtime 距今 ≥600 秒；檔案不可讀／無活動檔 → 非安靜（fail-closed、排隊）。
4. **Provider 未變**：各宿主 root `model_provider` 必須等於 accepted_default_provider，且宿主 config 缺失／不可讀或無 root provider → `PROVIDER_CHANGED` 停止呈報；產品預設由 accepted lock digest 釘住。
5. **Desktop 安靜**：`codex.exe` 目標宿主程序數為 0 **且** workspace LOOP-tail 程序數為 0（程序命令列指涉 Agent_Workspace 並匹配 `loop`）；程序探測失敗／不可解析 → 非安靜（fail-closed、排隊）。因已接受版 `cmitp` Test-HostQuiesce 嚴格拒絕任何 `codex.exe`，本 gate 採嚴格零程序（比 Owner「無程序或僅閒置」更保守；只閒置仍不可交易式寫入，改 quiesce 需新 lock／Owner 決定）。若有 Codex 程序或任何房在跑 LOOP 尾段 → 排隊續等。
6. **順序**：Hermes 先行（canary）→ 醒來 doctor＋真任務驗證 → Desktop 次之（交易式 install → doctor → 失敗自動 rollback）。Hermes 未收斂前不安裝 Desktop。

條件不成立：寫入 queue 狀態、下次 tick 重查，**永不中斷任何進行中 session**，不因忙而升級。語意與 Owner 原話一致者以 Owner 2026-12-29 訊息為準。

## 3. 執行程序
### Hermes（canary，自我重啟路徑）
1. 確認 gate=`READY_HERMES` 且 lock/provider 檢核通過。
2. 以既有看門員（`%LOCALAPPDATA%/CMITP/watchdog/watchdog.ps1 -Mode real -SkipPostStage5`）自我重啟；看門員只在 `state.last_applied.lock_sha256` 等於當前 accepted lock 時才 idempotent skip（本次舊 lock `3445e466…` ≠ accepted `d2428ea…`，會重裝）。備份舊 config（不含 secret 值）→ 交易式 install（`--host hermes --lease report/r4/construction-lease.json`）→ 看門員驗證 → 重啟 Hermes。
3. 醒來後：`cmitp.ps1 doctor --host hermes --json` 必須 rc0／ok；再做真任務驗證（以 Hermes `CODEX_HOME` 執行 `codex exec` 最小提示，檢查 `HERMES_BINDING_OK` 回應，金鑰只從 Owner key file 進子程序環境、不回顯）。
4. 兩者皆綠 → `hosts.hermes.converged=true`；否則 blocked 並呈報，不進 Desktop。

### Desktop（交易式，次之）
1. 僅在 Hermes 收斂後，且 gate=`READY_DESKTOP`（Desktop 零 `codex.exe`）時執行。
2. `cmitp.ps1 install --host desktop --lease … --json`（cmitp 自帶備份／交易鎖／quiesce／managed block）→ `doctor --host desktop --json`。
3. install 或 doctor 任一失敗 → 自動 `rollback --host desktop --to-lkg --json`，記錄 rollback 結果，blocked 並呈報 Owner；不重試不升級。
4. 成功且 doctor 全綠 → `hosts.desktop.converged=true`。

## 4. 到期兜底
- 授權自 2026-12-29 起算 3 天：`deadline_at=2027-01-01T23:59:59+08:00`。
- 到期仍無安靜窗口且兩宿主未收斂 → 輸出一次到期報告（只含事件與選項：維持等待／Owner 指定窗口／調整撤銷授權），不做任何寫入、不重複洗版。

## 5. 關閉條件
只有 Hermes 與 Desktop 兩宿主都套用 accepted lock 且 `doctor` 全綠，才可關閉 R-04／R-05。之前 R-04/R-05 保持未關閉；產品宣稱仍為私人運行版／`NOT_RELEASED`。

## 6. 落地物
- `standing-authorization.json`（授權正本）、`owner-acceptance.json`、`owner-ledger.tsv`（一次按壓兩筆帳）。
- `standing/standing_host_gate.py`：確定性 gate（唯讀；本機路徑來自 `%LOCALAPPDATA%/CMITP/standing/local-paths.json`，repo 內不存任何路徑或 key 值）。
- `standing/standing_host_tick.py`：Hermes cron `no_agent` 每 10 分鐘 tick；等待時 stdout 為空（不通知），只有觸發／失敗／到期／收斂才輸出一次報告。
- Hermes cron job：`standing-host-binding-r04-r05`（job id `fddc60085ab0`，deliver `origin`、workdir repo）；profile 啟動器 `%LOCALAPPDATA%/hermes/profiles/aes-u5168-u68e7/scripts/standing_host_tick.py` 轉呼叫 repo 正本。首次手動 run 驗證 `delivery=nothing sent`（gate=WAIT 空輸出）。
- `standing/standing_host_apply.py`：detached worker；執行前以 `ignore_applying=True` 重算 gate（避免 tick 設 applying 後 worker 自我死鎖）；只在 READY 時動作；所有狀態寫 `%LOCALAPPDATA%/CMITP/standing/state.json`；tick 與 worker 共用 `state.lock` 單寫者鎖（msvcrt）與合併式寫回，worker 超過 1800 秒未清 applying 由 gate 視為 stale 重新排隊。
- 本機看門員（非 repo）已加 `-SkipPostStage5` 並在 standing 模式跳過舊 activation 目錄複寫與舊 post_stage5；備份 `watchdog.ps1.pre-standing-20261229.bak`。
