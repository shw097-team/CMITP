# 雙宿主完成票 — 完成定義十項對照（證據導向；誠實標記）

| # | 項目 | 狀態 | 證據 / 限制 |
|---|---|---|---|
| 1 | quiesce 四格測試＋回歸全 PASS | PASS | target-host-only + name/path 雙重核對 + 明文豁免清單；`cli-qualification.json` 51/51 PASS |
| 2 | Desktop 啟用三驗證 | PASS | install receipt ok；text/shell/apply_patch 三項 PASS（`ACTIVATION-REPORT.md` §2） |
| 3 | 六項能力逐項結果＋宣告只開通過者 | PASS | 六項 probe 全 PASS（parallel/code_mode/subagents/compaction-resume/image/long-context）；5 capability_matrix keys 正常路徑開啟；long_context 無 key 僅記錄；`evidence/capability-probes.json` |
| 4 | Hermes lock 根因與修復、綁定可用 | PASS | `$HERMES_HOME/codex-home` 建立+baseline；inspect available=true；hermes install 由 watchdog 真跑 ok；doctor hermes ok |
| 5 | watchdog 乾跑全項通過 | PASS | happy/timeout/rollback/install_fail/scheduled-wscript/idempotence；`WATCHDOG-DRYRUN-RESULTS.json` |
| 6 | watchdog 真跑 log 完整、Hermes 重啟接續（或確定性收尾誠實標記） | PASS（確定性收尾） | 真跑 log：waiting→quiesced→backed_up→installing→installed→install_verified→relaunched→closure_written；Hermes 重啟路徑驗證 true；post_stage5 完成雙宿主 doctor/route；cognitive_acceptance=PENDING_CONTINUATION（未宣稱認知全完成） |
| 7 | 一份設定兩入口 doctor 雙綠 | PASS | desktop doctor 23/23 ok、hermes doctor ok、effective_route 皆 official_direct；`WATCHDOG-DUAL-HOST-CONSISTENCY.json`、`STAGE5-HERMES-RESULTS.json`；credential-fix 後 Owner 直開 Codex 3/3 PASS |
| 8 | 雙宿主真任務實測（四項行為一致） | PASS | Desktop capability-probes PASS；Hermes rerun four PASS（parallel/code_mode/subagents/compaction-resume）；`stage5-hermes-rerun.json` consistency_vs_desktop 四項全一致 |
| 9 | AES/CKRS plugin 雙宿主可見/可用 readback | PASS | Hermes plugins aes/ckrs + Codex plugins cache aes/ckrs manifests 存在；`plugin-rollback-evidence.json` |
| 10 | 雙邊獨立 rollback 證明 | PASS | Desktop 實測 rollback→install（restored LKG, doctor green）；Hermes 乾跑 rollback rc0 restored baseline bytes；state/config 分離；`plugin-rollback-evidence.json` |

## 附加（credential-fix 票）
- 根因/修復：見 `CREDENTIAL-FIX-REPORT.md` §1-2；Owner 路徑 3/3 PASS、Hermes 入口 3/3 PASS、沙盒 seeding 零彈窗 PASS、$env 移除/還原乾跑 PASS、rollback 無錯誤指向。
- 產品狀態不變：`NOT_RELEASED`/`CANDIDATE_HOLD`、44 PASS/47 HOLD、`NO_GAIN` 保留、無 AMBP/REQ/AC/WO 變更。
- 仍 PENDING/HOLD：cognitive acceptance `PENDING_CONTINUATION`；Hermes baseline `[windows] sandbox` 未寫入產品 template（probe 以 `-c windows.sandbox="elevated"` 對齊）；正式 AES/CKRS/J5 與 late security blockers 未變；acknowledged `GIT-CLOSURE-READBACK.json` 先前 untracked 現補入本 commit。
