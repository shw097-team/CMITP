# 本 session 結案紀錄（2026-12-27T02:48:11Z）

## 結案狀態標記
- **機械驗收完成**：雙宿主啟用（Desktop 官方直連 + Hermes watchdog install/relaunch）、憑證交付（HKCU OPENCODE_API_KEY + WM_SETTINGCHANGE，Owner 直開 3/3 PASS）、Stage5 確定性探測（Hermes 四項重跑 4/4 PASS，與 Desktop 一致）、沙盒預種（Hermes codex-home 與桌面 sandbox 狀態一致，零彈窗）、證據回寫與 fresh clone readback 均完成。
- **仍 PENDING / 移交下一票（不得標記為已完成）**：
  1. 認知驗收 `PENDING_CONTINUATION`；
  2. Hermes 真機 rollback（目前僅隔離乾跑 `DRYRUN_ROLLBACK_PATH_OK`）；
  3. AES/CKRS 雙入口實呼叫（目前僅 plugin manifest/快取讀回與 doctor 檢查）；
  4. Hermes `[windows] sandbox` 正式寫入產品 baseline/template（目前 Stage5 以 per-invocation `-c windows.sandbox="elevated"` 對齊）；
  5. 密鑰檔 ACL 收緊（目前 `BUILTIN\Users:(RX)`／`Authenticated Users:(M)`／`CodexSandboxUsers:(M)` 等過寬，已列稽核殘留）。
- **產品狀態不變**：`NOT_RELEASED` / `CANDIDATE_HOLD`；91 AC 仍 44 PASS / 47 HOLD；A/B `NO_GAIN`、`gain_certified=false` 原樣保留；未改 AMBP、未新增 REQ/AC/WO。
- **憑證紀律**：憑證值不回顯、不寫入 config/repo/log/evidence；User env 值自 Owner 密鑰檔讀入。

## 交付基線
- Repo commit：`8d4d6d0`（local=remote，fresh clone manifest verify ok 424 files）；機械完成前置 commit：`57355ca`。
- 證據索引：`credential-fix/CREDENTIAL-FIX-REPORT.md`、`COMPLETION-CHECKLIST.md`、`evidence/*.json`、`activation/` 全量報告。
- 移交：下一票請由此 `PENDING` 清單接續；本 session 關閉，不再改動。
