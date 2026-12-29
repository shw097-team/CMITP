# 第二席審查 Finding → 修補 → 回歸對照

Round 1 reviewer verdict: **CONDITIONAL_PASS** (Kierkegaard, 2026-12-29).

| Finding | 修補 | 新增/更新測試與證據 |
|---|---|---|
| M-1 stale secret temp after process kill | `KeySwitchCore._cleanup_stale_temps()` 在取得 rotation lock 後清除精確前綴：store 同目錄 `.cmitp-ks-write-*` 與 `.<store-name>.*`、rotation/txn/backups 內 `.active.json.*`、`.index.json.*`、`.<backup>.keybak.*`；不碰未知檔；`_rotate_internal`/`rollback_last`/`recover_pending` 全部先清再復原。 | `test_real_process_crash_after_temp_ready_cleans_temp_on_recovery`（真實 process exit rc=76 → recover 後 temp 零殘留） |
| M-2 GUI didn't auto-recover pending txn | GUI 初始化加 `_startup_recovery_check()`：只讀偵測 pending journal，背景呼叫 `recover_pending`；狀態列顯示已自動復原／需復原，完成後刷新按鈕；`pending_transaction_present` 為唯讀檢查。 | `test_gui_startup_auto_recovers_pending_transaction`、`test_gui_startup_recovery_failure_requires_recovery` |
| M-3 GUI import silently skipped / coverage gaps | GUI import 失敗改為 TestGui `setUpClass` AssertionError（不再 skip）；補 after_temp_ready process exit、after_env_sync(Go)、after_probe、after_commit、HTTP timeout、body-too-large、HTTP(S)_PROXY 實轉（dead proxy 仍打 local stub）、GUI startup recovery。 | 全套由 28 → 35 tests，35/35 PASS；完整 raw 在 `key-switch-tests-raw.txt` |
| L-1 after_commit fault lost undo index | after_commit 後若 index 未完成，保留 COMMITTED journal 交由 recover 重建 index；index 完成後才刪 journal；committed 分支不再回滾。 | `test_after_commit_raise_keeps_committed_journal_for_recovery`（fault 後 journal COMMITTED / backup_available=false → recover 後 indexed=true / journal gone） |
| L-2 Tcl bootstrap could fail silently | bootstrap 全部包 try/except + `_safe_isfile`；tk import 失敗記錄 `TK_IMPORT_ERROR`；`main()` 以 MessageBoxW 顯示固定訊息後 exit 2；正常路徑已用 pythonw 實際開窗。 | 捷徑雙擊 readback + screenshot + 既有 GUI tests |
| L-3 same-account boundary not identity auth | 文件明示：本工具是「單槽同供應商換 KEY」邊界，不做帳號清單、多帳號輪替、自動換帳號或路由；任何通過 live probe 的有效 key 會被接受，不宣稱帳號身分驗證。 | closeout 殘餘/限制章節 |
| L-4 `.txt` input didn't check ACL | `read_key_input_file` 在任何內容讀取前先驗 reparse/hardlink/size/owner-only ACL；非 owner-only 回 `INPUT_KEY_FILE_ACL_INVALID`。 | `test_input_file_validation_and_hardlink_rejection` 新 loose ACL case |
| D-1 governance/evidence inconsistencies | 更新 TASKS/TASK-LIST；補 review/L1、review/L2、evidence review/closeout；重跑 3-lane `lanes validate`；82 紀錄標註 78 unique（4 個既有 harness 重複名）。 | `lanes-validate.json` lane_count=3/waves [3]；`regression-readback.json` unique=78；本表 |

## Round 2 re-review（Kierkegaard）新增 finding 與關閉

Round 2 verdict: **CONDITIONAL_PASS**（M-1/M-2/L-1 核心關閉、35/35 重跑綠；新發現清理前綴過寬、輸入檔 inherited ACL、recovery failure UI 仍可按、D-1 文件尚未補）。

| Round 2 ID | 修補 | 回歸 |
|---|---|---|
| M-1b 清理前綴過寬（會刪 `.cmitp-keys.env.notes` / `.swp`） | `atomic_write_secure` 全部改用專用 `.cmitp-ks-tmp-*`；`_cleanup_stale_temps` 只刪 `^\.cmitp-ks-(?:tmp|write)-[A-Za-z0-9_]+$`，不再掃 `.{store}.` 通用前綴；未知 owner 檔永不刪。 | `test_real_process_crash_after_temp_ready_cleans_temp_on_recovery` 新增 `.cmitp-keys.env.notes`/`.swp` decoy，recover 後仍在；全部 35/35 PASS。 |
| L-4b owner-only 目錄內新建 `.txt` 為 inherited ACE 被誤拒 | `is_owner_only(..., allow_inherited_ace=True)`：輸入檔要求父目錄 strict owner-only＋檔案單一目前 Owner Allow FullControl ACE（可為 inherited）；store/backup/lock 仍維持 strict（protected、不可 inherited）。 | `test_input_file_validation_and_hardlink_rejection` 新增 inherited owner-only 正測與 loose ACL 負測。 |
| M-2b `recovery_required` 時按鈕仍可按 | GUI 加 `_recovery_blocked`；startup recovery 失敗/需復原即停用 rotate/rollback/輸入，只留取消；狀態列顯示「請勿繼續操作，需復原」。 | `test_gui_startup_recovery_failure_requires_recovery` 加按鈕 state 斷言（rotate/rollback disabled、cancel normal）。 |
| D-1 文件/證據中間態 | 本檔、review、closeout、TASKS/TASK-LIST、test-summary 35、unique 78 註記、secret scan、final manifest/readback 全部更新。 | 見 closeout 與 `evidence/test-summary.json` / `regression-readback.json`。 |

## 新增覆蓋摘要

- 35 tests：core positive/negative × 14、fault injection × 8、real-process crash/recovery & lock × 6、GUI × 5（含 startup recovery）、CLI contract × 1、proxy/endpoint env × 1（同一 test 內另含 timeout/body）。
- 實際 process-exit injection points: `after_replace`（Vercel/Go）、`after_commit`、`after_temp_ready`。
- In-process raise injection points: `after_backup`、`after_journal`、`after_temp_ready`、`after_replace`、`after_store_readback`、`after_env_sync`(Vercel/Go)、`after_probe`、`after_commit`、`before_cleanup`、readback corruption、rollback corruption。
