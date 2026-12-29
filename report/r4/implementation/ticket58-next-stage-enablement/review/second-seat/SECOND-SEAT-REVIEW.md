# 票58 第二席獨立審查（第二輪 fresh 複核 / same_model_bounded=true）

## 結論

- **verdict：PASS**
- **blocking_count：0**
- 宣稱上限：`TEST_ENV_ONLY`；`agent_signed=false`；未代簽 `owner_acceptance`。
- 本輪僅更新 `review/second-seat/SECOND-SEAT-REVIEW.json` 與 `.md`；未讀 keystore、未改其他檔。

## 三項 blocker 複核

1. **T58-B1（已關閉）**：新增 `canary/cap_guard.py`（`per_task_estimate=3`、`check_before_task`）與 `canary/test_cap_guard.py`（3 tests）；`canary/run_canary.py:406-410` 迴圈頭先 guard、`:491-493` task 後 `total_calls>=cap` 即 break；`:343-346` 改用唯一 `run-<UTC>` 目錄且已無 `rmtree`。`canary/evidence/cap-breach-disposition.json` 誠實記載 cap=8、實際 11、超額 3、`within_caps=false`、revert ALL_GO、不重跑、不改預登記；`trial-accounting.json:32-38` 增補 `cap_breached`、`overshoot_calls=3`、`disposition`，未掩蓋歷史超額。
2. **T58-B2（已關閉）**：`canary/evidence/revert-drill.json` 已存在，`action=one_click_revert_to_all_go`、`policy_forced_all_go=true`、`sample_decision.provider=opencode-go`、`state.mode=ALL_GO`；`state_sha256` 與現行 `canary/REVERT-STATE.json` 實檔一致（`d2d09f24…`）；`REVERT-STATE.json` 為 `ALL_GO`，且 `TASKS.tsv:9` 引用的 `revert-drill.json` 現已落地。
3. **T58-B3（已關閉）**：`delta/AMBP-DELTA-v0.2-REVERSE-GAP-18.md:32` 已改為實際 `RGP-04/RGP-07/RGP-10`，與 `definition/REVERSE-GAP-DEPENDENCY-GRAPH.tsv:4,6,7` 及 `REVERSE-GAP-18-FREEZE.tsv` 的 `true_gate_dependency` 三處一致。

## 全項驗證摘要

- **三清單**：批4 7 門、四欄完整、`pressed=False`、來源欄位逐列對齊；反向18 共18列、九維 ID 28/28 有效、孤兒0、dedup 0重複、逐項驗收齊備、相依圖與 freeze 一致；U1 需求 5 項、`status/reason` 文件已與 stub 對齊，負測覆蓋配置缺失零 dispatch、operator-fed 不升 DIRECT。
- **delta**：v0.2 僅增 D-19..D-24，不重編 v0.1／AMBP-FULL；31 個 baseline 引用全部有效；`owner_signed=false`、狀態 `CANDIDATE_FOR_OWNER_ACCEPTANCE`。
- **canary**：PREREGISTRATION 現檔 sha256 `0b603c0d…` 與 `enablement.json` 相符且早於任務；4 件收據 provider 對位；journal 4 條、每 session 一次、無中途切換；`content_signal_shadow.shadow_only=true`；`evaluation.json` 誠實載明誤派0、返工0、revert triggered（quota mismatch、Go quota 403／UNAVAILABLE、TRIAL_CAP_REACHED）、`NONE_REPORT_ONLY`。
- **測試**：獨立重跑 3 個測試檔共 22 passed（U1 9、routing 10、cap_guard 3），與 `evidence/pytest-all.txt` 相符；未在 ticket 目錄產生 `__pycache__`／`.pytest_cache`。
- **宣稱／秘密／衍生層**：所有 `claim_ceiling` 皆 `TEST_ENV_ONLY`；未見 publish、真錢新購、憑證輸入、U1 真配置、代簽、受保護原件刪除或批4真門執行；無 L2→L3/L4 冒充；ticket 文字掃描秘密型態 0 命中；衍生層維持 UNAVAILABLE／`ALL_UNVERIFIED_NOT_USED_AS_EVIDENCE`，未以衍生層自證。

## 非阻擋觀察（不影響 verdict）

- `scripts/02_reconcile.py:36` 已加入 `total_used` null 註記，但 `canary/evidence/quota-reconciliation.json` 尚未重新產生，現檔仍無該行；建議日後重跑 `02_reconcile.py` 更新證據（本次只讀，未執行）。
- `TASK-LIST.md` 狀態欄仍多為 `PENDING`/`IN_PROGRESS`，與 `TASKS.tsv` 的 `DONE` 不一致；封存前建議同步。
- `canary/evidence/revert-drill.json` 的樣本 provider 位於 `sample_decision.provider`（無頂層 `sample_provider` 欄）；語義已足，如下游有固定欄位契約可補別名。
- `canary/run_canary.py` 仍宣告 `--skip-revert-reset` 但未使用，且啟動時會先重設 `REVERT-STATE`；本次未重跑，建議後續避免誤跑覆蓋 `ALL_GO`。
