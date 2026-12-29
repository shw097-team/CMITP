# 票58 第二席 blocker 修補與回歸紀錄

第二席第一輪：`FAIL`、`blocking_count=3`（T58-B1/B2/B3）。
第二席第二輪 fresh 複核：`PASS`、`blocking_count=0`、`14/14 checks PASS`（見 `second-seat/SECOND-SEAT-REVIEW.json`）。

| blocker | 問題 | 修補 | 回歸驗證 |
|---|---|---|---|
| T58-B1 | trial 預登記付費呼叫上限 8 被 11 次請求超過；`run_canary.py` 只在整件任務後才檢查 | 新增 `canary/cap_guard.py`（`check_before_task`，dispatch 前守門，per_task_estimate=3）＋接進 `run_canary.py` 迴圈頭與 task 後 `>= cap` break；改用唯一 `run-<UTC>` 目錄（移除 `rmtree`）；新增 `canary/evidence/cap-breach-disposition.json` 誠實載超額 3、不重跑、不改預登記、revert ALL_GO、呈報 Owner；`trial-accounting.json` 增補 `cap_breached/overshoot/disposition`（`within_caps` 保持 false 不掩蓋） | `canary/test_cap_guard.py` 3 tests＋全量 22 passed（`evidence/pytest-all.txt`）；第二席複核確認 |
| T58-B2 | `TASKS.tsv` 宣稱 T07 完成一鍵回全 Go 演練但無 `revert-drill.json` | 執行 `canary/revert_all_go.py` 產生 `canary/evidence/revert-drill.json`（`policy_forced_all_go=true`、`sample_decision.provider=opencode-go`、state sha256 對齊）；`REVERT-STATE.json` 維持 `ALL_GO` | 第二席複核 PASS |
| T58-B3 | delta D-22 稱 TRUE_GATE 相依列含 RGP-03/04/07/10/12，與相依圖僅 RGP-04/07/10 不一致 | 重新產生 `delta/AMBP-DELTA-v0.2-REVERSE-GAP-18.md`，D-22 改為實際 `RGP-04/RGP-07/RGP-10`（與 `REVERSE-GAP-DEPENDENCY-GRAPH.tsv`／freeze 一致） | 第二席複核 PASS |

## 非阻擋順手修正

- `U1-ENDPOINT-AND-CREDENTIAL-NEEDS.md`：對齊 `status=NOT_CONFIGURED` 與細分 `reason`。
- `quota-reconciliation.json`：加註 `/v1/credits` 的 `total_used` 為 null，改用 `remaining` 差額＝`window_used` 差額對帳。
- `TASKS.tsv` / `TASK-LIST.md`：狀態與 evidence 檔名對齊實物。
- `run_canary.py`：不再使用 `rmtree`，改唯一新目錄（尊重「不刪檔」字面邊界）。

## 覆核後補註（post-review amendments）

- 依第二席非阻擋觀察，在第二輪 review 後重新執行 `02_reconcile.py` 以把 `total_used null` 註記寫入 `canary/evidence/quota-reconciliation.json`；已記於 `second-seat/POST-REVIEW-AMENDMENTS.json`。
