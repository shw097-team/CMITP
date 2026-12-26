# CMITP v0.1.0 — A/B 增益驗證＋真宿主啟用票 最終報告

- 時間：2026-12-26T16:47:31Z（UTC）；Owner 授權票；Hermes 外部監工執行（3 條並行子代理 lane + 主代理判定/預算監督/啟用保留）。
- 結果：`a/b gateway/worker 配對執行完成` → **`NO_GAIN`**（`gain_certified=false`）；**真宿主未啟用、未改動**；產品維持 `NOT_RELEASED` / `CANDIDATE_HOLD`。

## 成功條件核對
| 條件 | 結果 |
|---|---|
| 前置（HEAD=remote、CANDIDATE_HOLD、44 PASS/47 HOLD、前 session 已結案） | PASS（HEAD f2c60fd…、remote f2c60fd…；ADMISSION OPEN/NOT_RELEASED；44/47） |
| listener 身分驗證（127.0.0.1/::1/localhost:10102、PID/path/hash/user/commandline） | PASS（PID 15380 bun.exe router.ts；127.0.0.1 LISTEN；::1 TIMEOUT；preflight trusted=true） |
| 沙盒彈窗修法（最多一次窗；不關沙盒） | PASS（根因 per-CODEX_HOME marker；template seed；單一非付費測試 lane 0 provisioning、shell tool OK、PasswordLastSet 未變） |
| 6 組配對交錯、隔離 CODEX_HOME、每 attempt ≤8 calls、512 輸出上限、0 retry、0 fallback、401/402/403/429 即停 | 執行完成；13 ledger rows（12 scored + 1 infra_invalidated original）；paid calls 上界 51；每 attempt ≤8；0 retry/fallback；429 事件查為 plugin-sync 誤報並留痕（INC-AB-02） |
| 門檻（B≥A 且至少一指標 ≥4/6 改善） | 未達：A 6/6=B 6/6；wall-clock 2/6、tokens 3/6、success 0/6、fail/retry 0/6 → **NO_GAIN** |
| 啟用分支 | 不適用（NO_GAIN）；真宿主 config sha 維持 29cac2e3…；未備份覆寫/未 rollback |
| 證據/帳目/文件回寫、commit/push、fresh clone readback | 見 `evidence/ab-attempts.json`、`evidence/ab-status.json`、`implementation-disposition.tsv`、`implementation-report.md`、`VERIFY.md` Revision 6 |

## 關鍵限制
- 6 組為協定最低工程訊號，非統計認證；Codex CLI 0.180 無法每請求送 max_output_tokens（以短任務＋用量包絡執行）。
- 沙盒事件曾使機器層 sandbox 帳號密碼輪替（00:06:31）；已用有效狀態修復主 `$USER_HOME/.codex` sandbox secrets（config.toml 未動、舊檔備份於 `$RUN_ROOT/main-host-sandbox-backup-20261227/`）。
- 剩餘 HOLD 不變：A/B gain 未達門檻、真宿主 Desktop/Hermes activation 與 native E2E、未證能力、credential shell-child canary、正式 Assurance/J5、Owner release authorization、late security review blockers。

## 剩餘 HOLD（依 disposition 單一權威）
91 AC → 44 PASS（37 PASS_ISO + 7 PASS_AUDIT）／47 HOLD（34 PARTIAL_HOLD + 13 NOT_RUN_HOLD）；本票更新 11 列備註與證據但不新增 PASS。
