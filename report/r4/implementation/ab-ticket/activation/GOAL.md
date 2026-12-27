# CMITP v0.1.0 — 雙宿主完成票（完整版：Owner 裁決零人工完成雙宿主）

| 欄位 | 值 |
|---|---|
| Ticket | CMITP 雙宿主完成票（完整版；取代先前片段；已完成項目證據接續） |
| Workspace | `C:\Projects\Agent_Workspace\CMITP_Workspace` |
| Authority | Owner 2026-12-27 指令；`report/r4/construction-lease.json`；前案 `evidence/ab-status.json`（`NO_GAIN` 保留不改寫） |
| Control dir | `report/r4/implementation/ab-ticket/activation/`（含 prior-blocked-20261227 封存） |
| Status snapshot | 2026-12-27T01:34:45Z：Desktop 啟用/驗證/能力宣告 PASS；Hermes binding 修復；watchdog 乾跑全項 PASS；watchdog 真跑與雙宿主接續由自體重啟觸發（狀態檔 `WATCHDOG-STATUS.json`／`WATCHDOG-CLOSURE.json` 為準） |

## Objective（成功條件）
1. Quiesce 規則：`Test-HostQuiesce` 只擋目標宿主；**名字＋可執行檔路徑雙重核對**（desktop: codex/Codex/OpenAI.Codex + basename `codex.exe`；hermes: hermes/Hermes + basename `Hermes.exe`）；非目標宿主存活不擋但記錄 `observed_non_target_hosts`；基礎設施服務明文豁免清單 `codex-windows-sandbox-service`、`codex-windows-sandbox-setup`（寫入規則與測試）；目標宿主存活仍 fail-closed `HOST_BUSY_QUIESCE_REQUIRED`＋`writes_performed=false`；無新 bypass。
2. 四格測試（desktop+Hermes→放行、desktop+Codex→拒、hermes+Hermes→拒、hermes+Codex→放行）＋路徑雙重核對／豁免清單測試；完整 CLI qualification **51/51 PASS**；lock 依修正後資產重建。
3. Desktop 真宿主啟用：前置核對（HEAD=remote、config sha 29cac2e3…、44 PASS/47 HOLD、CANDIDATE_HOLD）→ 備份附 sha256 → `cmitp.ps1 install --host desktop --lease report/r4/construction-lease.json` → 官方直連主力、Legacy 手動 rollback 保留、無自動 fallback → 三項 fresh session 驗證 PASS（純文字、真實 shell 工具迴圈、Apply Patch 真改檔）。
4. 六項能力真宿主實測（平行工具呼叫、Code Mode、原生子代理、Compaction/Resume、圖片輸入、長 context 最小可負擔探測）；PASS 者才經正常生成器→lock→`cmitp.ps1` receipt→doctor 開啟 capability_matrix 宣告；未通過維持 observe/false；不手改 config。
5. Hermes 宿主：以 install owner 身分修復 `HERMES_CODEX_HOME_UNAVAILABLE`（根因：`$HERMES_HOME/codex-home` 不存在；建立目錄與 baseline config；inspect available=true）；watchdog 於 Hermes 程序全結束後以 `cmitp.ps1 install --host hermes` 安裝、驗證、失敗 rollback、無論成敗重啟 Hermes 並驗證存在＋路徑。
6. Watchdog：Windows Task Scheduler 一次性任務 + wscript 隱藏啟動，活在 Hermes 程序樹外；啟動先寫 marker/status；輪詢確認存活才自我退出；逾時上限 300s；重試 3 次×5s；狀態檔 stage 齊備且冪等；確定性收尾路徑：關機後自動 doctor/route 一致檢查＋報告落盤＋Stage-5 Hermes 行為探測＋git 收尾；認知驗收標 PENDING 不宣稱全部完成。
7. 雙宿主驗收：同一份 managed config／models catalog／official direct 路線；doctor 兩邊綠、漂移檢查通過；雙入口行為一致；AES/CKRS plugin 讀回；任一宿主可獨立 rollback（desktop 實測 rollback→reinstall 已驗；hermes 隔離乾跑 rollback 已驗）互不影響。
8. 收尾：證據回寫（activation report、disposition 備註、implementation-report、VERIFY/CLOSEOUT/HANDOFF；註明 quiesce 修正、Owner 裁決啟用、NO_GAIN 不變、產品維持 CANDIDATE_HOLD/NOT_RELEASED）；secret/PII scan；manifest；commit/push；fresh clone readback。
9. 不變量：不改 AMBP、不加 REQ/AC/WO、不宣稱增益、不改寫 NO_GAIN、憑證只經 env_key 不回顯/不入證據、不 force-kill Owner 程序（自我觸發除外）、無手動 bypass。

## Budget / Stop rules
- 能力探測每項 ≤8 paid calls；遇 401/402/403/429/配額不確定立即停並記 NOT_PROVEN。
- Quiesce 失敗 fail-closed；不得繞過。
- 看門員乾跑任何一項失敗不得真跑；真跑重啟驗證失敗停在 failed 並保留狀態/log。
- 憑證只經 `CMITP_OPENCODE_KEY_FILE` → 子程序 env `OPENCODE_API_KEY`。
