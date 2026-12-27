# PLAN — CMITP 雙宿主完成票（JIT/DAG；每步驗收）

| 步 | 內容 | 依賴 | 驗收 |
|---|---|---|---|
| P1 | Quiesce：target-host-only + name/path 雙重核對 + 明文豁免清單 | — | code diff；4 格＋路徑／豁免測試；`Test-HostQuiesce` mock matrix 8 cases PASS |
| P2 | 完整 CLI qualification 回歸 | P1 | `cli-qualification.json` 51/51 PASS 0 failed |
| P3 | 重建 lock 並重裝 desktop requalify | P2 | `build_cmitp_lock.py`；rollback→install receipt；doctor 23/23 |
| P4 | Desktop 啟用三驗證 | P3（實際先於 requalify 完成，config sha 3fb83ce3… 不變） | text/shell/apply-patch events PASS；receipt |
| P5 | 六項能力探測 | P4 | capability-probes.json 全 PASS（long context 97,766 input tokens；Compaction 以 threshold 4000 最小探測；CodeMode `--enable`） |
| P6 | 能力宣告正常路徑 | P5 | builder capability_matrix 5 keys VERIFIED_REAL_HOST_NATIVE_PROBE、catalog_claim true、observe false；lock rebuild；install receipt；doctor 讀回 |
| P7 | Hermes binding root cause 修復 | — | `$HERMES_HOME/codex-home` 建立＋baseline；inspect available=true、availability_code empty；dry-run install ok |
| P8 | Watchdog 腳本＋乾跑 | P7 | happy/timeout/rollback/install_fail/sched/idempotence 全通過；狀態檔、closure、marker、重啟驗證、接續演練 |
| P9 | 看門員真跑（自體退出觸發） | P8 | Task Scheduler＋wscript 啟動；marker 可見；等待 Hermes 結束；backup→install hermes→inspect/doctor→relaunch→closure |
| P10 | 雙宿主＋Stage5 Hermes 探測＋git closure | P9 | post_stage5.py：兩邊 doctor/route 一致；Hermes 4 項行為 PASS；plugin readback；commit/push/clone readback（結果檔為準） |
| P11 | 文件回寫、scan、manifest、push、readback | P10/現在 | 指定文件更新；scan 0 PII；manifest；HEAD=remote |

## Failure branches
- P2/P8 失敗：停止，不啟用後續；保留現況與證據。
- P4 任一驗證失敗：立即 rollback 桌面並驗證舊線；停止。
- P9 install fail：watchdog 自動 `rollback --host hermes --to-lkg`，失敗回退備份；狀態 `rolled_back`；仍重啟 Hermes 並回報（不宣稱完成）。
- P9 等待逾時（300s）：寫 `wait_timeout`，嘗試重啟 Hermes 後結束；不安裝。
- P10 任何 fail：狀態/closure 記 degraded；認知驗收 PENDING，不宣稱完成。

## 真跑限制（寫死）
- Hermes 等待上限 300s、輪詢 1s；重啟嘗試 3 次、間隔 5s，每次驗證最多 10s。
- Watchdog 位於 Task Scheduler → wscript.exe → powershell.exe，非 Hermes 子樹。
- 確定性收尾：doctor/inspect 雙宿主＋Hermes 四項行為探測＋plugin readback＋git commit/push/clone readback；認知驗收標記 PENDING_CONTINUATION。
