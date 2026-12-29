# TASK LIST — 卡34 CMITP 快捷換 KEY 小視窗

Updated: 2026-12-29

Goal: `G-CMITP-KEYSW-20261229` / Mission: `M-CMITP-KEYSW-20261229`

| Task | Status | Owner | Depends | Title | Evidence |
|---|---|---|---|---|---|
| P0 | DONE | main | — | 治理檔、AES goal/plan/lanes/activation、工具鏈 receipt、baseline 守門 | `aes/activation-m2-final.json`、`aes/lanes-validate.json`、`evidence/toolchain-receipt.json`、`evidence/lock-standing-invariance.json` |
| K34-01 | DONE | main | P0 | 機械核心（備份/原子寫入/逐鍵讀回/鎖/probe/最小 session/回滾/中斷復原/清理） | `CMITP/scripts/cmitp_key_switch.py`、`evidence/test-summary.json`、`evidence/key-switch-tests-raw.txt` |
| K34-02 | DONE | main | K34-01 | tkinter GUI（pythonw、角色下拉、遮罩/.txt、三鈕、單行狀態列、startup recovery） | `CMITP/scripts/cmitp_key_switch_gui.py`、`evidence/shortcut-doubleclick-readback.json` |
| K34-03 | DONE | main | K34-01, K34-02 | 假 KEY 全流程＋故障/中斷注入＋秘密/ACL/清理驗證（35 tests） | `evidence/test-summary.json`（35/35）、`evidence/review-remediation.md` |
| K34-04 | DONE | main | K34-03 | 既有 CLI 回歸、lock/standing 不變性 | `evidence/regression-readback.json`、`evidence/lock-standing-invariance.json`、`evidence/standing-gate-readback.json` |
| K34-05 | DONE | main | K34-02 | 桌面捷徑建立＋實際開啟讀回（ShellExecute 對 `.lnk`，等同雙擊） | `evidence/shortcut-doubleclick-readback.json`、`evidence/shortcut-gui-window.png` |
| K34-06 | DONE | reviewer | K34-04, K34-05 | 第二席 fresh-context 唯讀審查、finding 修補回歸、封存讀回 | `review/L1/second-seat-review.md`、`review/L1/re-review-verdict.md`、`evidence/review-remediation.md`、`evidence/sealed-evidence.json` |
| K34-07 | DONE | main | K34-06 | 結案報告、殘餘、真 KEY 在場實測步驟 | `closeout-report.md`、repo 根 `CARD34-SEALED-READBACK.json` |

Status vocabulary: `NOT_STARTED / IN_PROGRESS / BLOCKED / DONE / FAILED / HOLD`.

## 證據備註
- 既有 `test_cmitp_cli.py` 未修改；其輸出 82 筆中 `corrupt_state_*` 有 4 個重複名，即 78 unique case names、82 recorded entries，全部 PASS / exit 0。
- 所有新測試只用執行期隨機假 KEY；未讀取 API KEY 目錄任何內容、未用真 KEY 連線。
- accepted lock SHA-256 全程維持 `d2428ea4928f085fca64f075b634e497f2e3d54b45639dc96cbe6ff64f1c1166`；standing gate 仍 `WAIT`、未執行 tick/apply。
