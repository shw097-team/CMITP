# CMITP v0.1.0 — Desktop 真宿主啟用＋能力實測＋Hermes 雙宿主 watchdog 報告

- 日期：2026-12-27（Asia/Taipei）
- Authority：Owner 授權；不改 AMBP／不加 REQ/AC/WO／不宣稱增益／不改寫 NO_GAIN／產品維持 CANDIDATE_HOLD（`NOT_RELEASED`）。

## 1. Quiesce 修正（完成）
- `CMITP/scripts/cmitp.ps1` `Test-HostQuiesce`：只依 `Binding.host` 檢查目標宿主；**程名＋Path basename 雙重核對**（desktop：codex/Codex/OpenAI.Codex + `codex.exe`；hermes：hermes/Hermes + `Hermes.exe`）；非目標宿主記錄 `observed_non_target_hosts` 不阻擋；基礎設施明確豁免清單 `codex-windows-sandbox-service`、`codex-windows-sandbox-setup`，記錄 `exempt_processes`；path-only 同名程序不列目標（`ignored_processes`）。
- Safety invariant 不變：目標宿主存活 → `HOST_BUSY_QUIESCE_REQUIRED`、`writes_performed=false`。無新增 bypass。
- 測試：紙上矩陣擴充 8 cases（4 必備格＋名稱正確路徑錯誤 2 格＋豁免 service 2 格）＋3 個真 CLI 隔離整合（無 QUIESCE_ACK；16800 系列 ping 改名假 codex/hermes 程序）；完整 `test_cmitp_cli.py` **51/51 PASS, 0 failed**（`evidence/cli-qualification.json`）。
- Lock 重建：`build_cmitp_lock.py`；`cmitp.ps1` sha256 `c0625d8e1026dd49fbee532401867017dcb6bf7867b2af00603f5601c86369d5`。

## 2. Desktop 真宿主啟用（完成）
- Precheck：HEAD=remote；config sha `29cac2e330fb04ec3dde5d2c27fe42599625cdb164d0ee63d2f2779808c00d56`（18,817B）；disposition 44 PASS/47 HOLD；release gate `CANDIDATE_HOLD`。
- Backup：`$LOCALAPPDATA/hermes/profiles/aes-u5168-u68e7/cache/scratch/cmitp-activation-backup/config.toml.pre-activation-*.bak`（含 sha256）。
- Install：`cmitp.ps1 install --host desktop --lease report/r4/construction-lease.json --json` → `ok=true`, `writes_performed=true`, `route_ok=true`, `observed_non_target_hosts={"hermes":["Hermes"]}`, legacy blocks preserved, `managed_block_sha256=196ad003…`；receipt `$USER_HOME\AppData\Local\CMITP\receipts\desktop\install-receipt.json`。
- 能力宣告更新後 lock/candidate digest 變更；依正常路徑 `rollback --to-lkg` → `install` requalify：rollback ok restored LKG；install ok writes true；`inspect.effective_route=official_direct`；`doctor --host desktop` **23/23 checks ok**；config sha `3fb83ce368112b990049b801fc8714088ab240f1cb3650add94519236464fba7`（19,317B）。
- 三項 fresh Codex session 驗證（`cmitp.ps1 launch --host desktop`）：
  1) 純文字：`CMITP-ACT-TEXT-OK` PASS；
  2) 真實 shell 工具迴圈：建立 `shell_marker.txt`=`CMITP-SHELL-OK`，exit 0，final `ACT-SHELL-DONE` PASS；
  3) Apply Patch 真改檔：`patch.txt` → `one\nTWO-CHANGED\nthree\n`，file_change completed，final `ACT-PATCH-DONE` PASS。
- 憑證：只經 `CMITP_OPENCODE_KEY_FILE`→子程序 env `OPENCODE_API_KEY`；未回顯、未入本文件/證據。

## 3. 六項能力實測＋宣告（完成）
| 能力 | 結果 | 證據摘要 |
|---|---|---|
| 平行工具呼叫 | PASS | 同回合 2 個 command_execution started 先於首個 completed（max concurrent starts=2）；p_a=A/p_b=B；`PARALLEL-DONE`；shipped catalog 未改 |
| Code Mode | PASS | `--enable code_mode`；tool `exec` 計算 12*12；`CODEMODE-144-DONE`；模型不支持宣稱 warning 已記錄 |
| 原生子代理 | PASS | `--subagents`；collab_tool_call `spawn_agent`+`wait`；17*23=391；`SUBAGENT-391-DONE` |
| Compaction/Resume | PASS | resume 同 thread_id；recall/write `ORBIT-731`；最小探測 `model_auto_compact_token_limit=4000` 觸發 2 個 compacted items＋續跑成功 `COMPACT-DONE` |
| 圖片輸入 | PASS | `-i red_square.png`（64x64 純紅 PNG）→ `red ACT-IMG-DONE` |
| 長 context | PASS | stdin 直接跑真宿主 config；prompt 560,349 chars；input_tokens=97,766；needle 回憶 `LC-7431-OK LCTX-DONE`；未燒滿 1M（依指示最小探測） |
- 證據：`evidence/capability-probes.json`（含 raw capture sha256、usage；raw captures 在 scratch 不進 repo）。
- 宣告：`build_cmitp_lock.py` capability_matrix 5 keys（code_mode、parallel_tool_calls、native_subagents、context_compaction_resume、image_input）→ `VERIFIED_REAL_HOST_NATIVE_PROBE`、`catalog_claim=true`、`observe=false`、evidence 指向 capability-probes.json；其餘維持 observe。正常路徑：generator→lock→`install`（rollback→install receipt）→`doctor` 讀回顯示 5 keys 新狀態。模型 catalog 保守 flags（parallel false/input text-only 等）維持不變，未手改設定。

## 4. Hermes 宿主 install-state lock 根因與修復（診斷＋預備完成；真安裝由 watchdog）
- 根因：`Get-HermesBinding` 預設 `$HERMES_HOME/codex-home`；該目錄不存在 → `availability_code=HERMES_CODEX_HOME_UNAVAILABLE`（fail-closed）。`$HERMES_HOME` = Hermes profile dir (see toolchain receipt env readback)。
- Install-owner 修復：建立 `$HERMES_HOME/codex-home` 目錄與 baseline `config.toml`；`inspect --host hermes` → `available=true`、`availability_code=""`；`install --host hermes --dry-run --json` → `ok=true`, `no_op=false`, root key changes 4 項。真安裝需 Hermes 程序全結束（watchdog 職責）。
- Hermes 重啟將以 `CODEX_HOME=$HERMES_HOME/codex-home`、`HERMES_HOME=$HERMES_HOME` 啟動（watchdog 明確設定）。

## 5. Watchdog（乾跑全 PASS；真跑已編排）
- 腳本：`$LOCALAPPDATA/CMITP/watchdog/watchdog.ps1`（Task Scheduler 一次性任務→wscript.exe 隱藏啟動→powershell.exe，位於 Hermes 程序樹外）；`post_stage5.py` 在重啟後做確定性 Stage-5 Hermes 行為探測＋git 收尾。
- 設計寫死：Hermes 等待逾時上限 300s（poll 1s）；重啟驗證 3 attempts ×5s（每次 10s poll）；watchdog 先寫 `WATCHDOG-READY.marker` 與 `WATCHDOG-STATUS.json`；階段 prepared/waiting/quiesced/backed_up/installing/installed/install_verified/rolled_back/relaunched/closure_written；冪等（已安裝+managed block→略過重裝）。
- 乾跑（`WATCHDOG-DRYRUN-RESULTS.json`）：happy（install rc0→doctor ok→route official_direct→relaunch verified→closure DRYRUN_HAPPY_OK）；timeout（wait_timeout→relaunched=True）；rollback（install→rollback rc0 restored baseline→DRYRUN_ROLLBACK_PATH_OK）；install_fail（回退備份 restored=true→DRYRUN_INSTALL_FAIL_ROLLBACK_OK）；scheduled task+wscript（LastTaskResult 0，marker 3.75s，closure DRYRUN_HAPPY_OK）；idempotence（reinstall_skipped=True，install 未重跑）。
- 接續路徑：採「確定性收尾」分支（看門員做確定性 doctor/route 驗證＋報告落盤＋post_stage5 行為探測＋git closure；`cognitive_acceptance=PENDING_CONTINUATION`，不宣稱全部完成）。乾跑已演練 closure 檔寫入與狀態讀回。

## 6. 真跑（本文件提交後由自我退出觸發）
- 真跑結果權威檔（重啟後自動落盤）：`WATCHDOG-STATUS.json`、`WATCHDOG-CLOSURE.json`、`WATCHDOG-DUAL-HOST-CONSISTENCY.json`、`STAGE5-HERMES-RESULTS.json`、`GIT-CLOSURE-READBACK.json`（可能由 post_stage5.py 產生/提交）。
- 未完成／PENDING：watchdog 真跑結果；Stage-5 兩入口行為一致性最終認知驗收；若真跑失敗狀態為 rolled_back/failed 只回報不宣稱完成。

## 7. Rollback 就緒
- Desktop：`cmitp.ps1 rollback --host desktop --to-lkg --json` 已實際演練成功（restored LKG baseline），再由 install 回 official direct（receipt）。Legacy blocks 保留。
- Hermes：`rollback --host hermes --to-lkg --json` 乾跑成功還原 baseline bytes（DRYRUN_ROLLBACK_PATH_OK）；watchdog 真跑 install 失敗時自動 rollback，失敗再回退備份。
- 兩宿主 state/config 分離，互不影響；未新增 auto fallback。


---

## Addendum — 憑證交付修復票（2026-12-27）
- 根因：`env_key="OPENCODE_API_KEY"` 只在 `cmitp.ps1 launch` 注入；Owner 直開 Codex Desktop/CLI 無此 env → 要求 API KEY。
- 修復：HKCU User env `OPENCODE_API_KEY`（值自 Owner 密鑰檔讀入，未回顯/未入 repo/config/log/evidence）＋WM_SETTINGCHANGE 廣播；移除與還原乾跑通過；rollback --to-lkg baseline 不引用此 var，無錯誤指向。
- Owner 路徑（registry-only fresh env，無 launch/無手動注入）：純文字、真實 shell loop、Apply Patch 3/3 PASS（`credential-fix/evidence/owner-path-verification.json`）。
- Hermes 入口同驗 3/3 PASS（`credential-fix/evidence/hermes-entry-verification.json`）；Stage5 Hermes 四項重跑全 PASS（`stage5-hermes-rerun.json`），雙入口一致。
- 沙盒提示連環彈出：Hermes codex-home 缺 `sandbox_users.json`；已自桌面有效狀態預種 marker+secrets+bin（兩 home hash 相同），seeding 後零彈窗、marker 不變（`sandbox-seeding-verification.json`）；template+seeder 留存 watchdog dir。
- plugin/rollback 證據：`plugin-rollback-evidence.json`；完成定義十項對照：`COMPLETION-CHECKLIST.md`。
- 詳見 `credential-fix/CREDENTIAL-FIX-REPORT.md`。
