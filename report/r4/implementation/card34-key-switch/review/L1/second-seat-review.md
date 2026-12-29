# 第二席 fresh-context 唯讀審查（Round 1）

- Reviewer: Kierkegaard（fresh-context read-only subagent）
- Date: 2026-12-29
- Scope: actual bytes of `CMITP/scripts/cmitp_key_switch.py`, `CMITP/scripts/cmitp_key_switch_gui.py`, `CMITP/tests/qualification/test_cmitp_key_switch.py`, `report/r4/implementation/card34-key-switch/**`, VT-02 contract, accepted lock/standing policy.
- Constraints honoured: no file edits; no `API KEY` directory access; no real KEY values; no push; tick/apply not run.

## Verdict

**CONDITIONAL_PASS** — core/GUI/fake-key tests/lock invariance/shortcut主體大致成立；修完下列 Medium 與證據一致性項目並複核前，不宣告最終 PASS。

## Findings

| ID | Severity | Finding |
|---|---|---|
| M-1 | Medium | 程式在 `after_temp_ready` 後被終止時會留下含明文 KEY 的同目錄 `.cmitp-ks-write-*` 暫存檔，原 recovery/cleanup 未清除；`atomic_write_secure` 的 `.<name>.*` 同類檔案亦同。 |
| M-2 | Medium | GUI 啟動只 refresh，不自動 recover pending journal；若上次中斷於 replace 後，GUI 仍顯示就緒且「切回上一把」可能因 backup 未索引而停用。 |
| M-3 | Medium | 測試 harness 在 GUI import 失敗時以 `skipIf` 跳過 GUI 測試，可能 false-green；故障注入缺 `after_temp_ready` process exit、`after_env_sync`/`after_probe`/`after_commit`、GUI startup recovery；proxy 實測與 timeout/body-too-large 覆蓋不足。 |
| L-1 | Low | `after_commit` in-process fault 直接刪 journal 並回成功，導致 backup 未進 undo index，留下 orphan backup。 |
| L-2 | Low | LocalAppData/Tcl bootstrap 部分 `is_file()` 在 try 外，權限異常可能令 pythonw 靜默不開窗；`main()` Tk 失敗只回 2。 |
| L-3 | Low | 無帳號身分驗證；符合不建多帳號輪替，但「同帳號」屬邊界不是硬性拒收，需文件明示。 |
| L-4 | Low | `.txt` 輸入檔未驗 owner-only ACL。 |
| D-1 | Low-Medium | TASK 狀態未更新、缺 review/closeout、lane_count 收據不一致、既有 82 筆含 4 個重複名稱（實際 78 unique）需註記。 |

## Verified passes (Round 1)

- Accepted lock SHA-256 `d2428ea4…c1166` and all four lock-managed files unchanged; `git diff` tracked protected set empty.
- Fake-key core tests: 28/28 PASS at time of Round 1 (25.014s), including atomic write, rollback, real process kill, lock, ACL, backup retention, Go file+HKCU, GUI, and secret-hygiene checks.
- Core transaction shape: backup → journal → same-dir fsync/replace → per-key readback → live probe/minimal session → rollback on failure; monitor key never sent to inference.
- GUI contract: tkinter, one role-labelled dropdown, masked paste/.txt path choice, three buttons, single status line, no usage display, background worker + busy guard.
- Shortcut: desktop `.lnk` exists, target is runtime `pythonw.exe`, arguments point to GUI script, working directory correct; readback matches; screenshot PNG 576×309 non-empty.
- Secret hygiene: no real key value in report/UI/CLI; tests use fake keys only.

## Reviewer limitation

Round 1 reviewer aborted a long existing CLI regression run on instruction; existing CLI suite was later run by main to completion (82 recorded entries, exit 0; 4 duplicate names → 78 unique).
