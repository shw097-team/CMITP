# PLAN — 卡34 CMITP 快捷換 KEY 小視窗

## 執行形狀

- 單一 canonical writer：main；原生子代理只做唯讀研究／審查／驗證回報，寫域互斥。
- AES 全棧：GoalCard → PlanRevision/LaneMatrix/HostReceipt → activation M2 → orchestrate/LOOP audit；AES 狀態在 `report/r4/implementation/card34-key-switch/aes/`。
- JIT 動態 DAG：先鎖定不可變邊界（accepted lock/standing）→ 機械核心 → GUI → 假 KEY 全套／故障注入 → 既有回歸與 standing gate 檢查 → 第二席審查 → 修補→回歸→封存→捷徑雙擊→結案。
- HARNESS：`CMITP/tests/qualification/test_cmitp_key_switch.py`（假 KEY、temp key store、mock HTTP/fake Codex、故障注入）＋既有 `test_cmitp_cli.py` 82 項回歸。LOOP：每輪執行→檢查→RCA→限次修補→同 Oracle 回歸，直到全綠或如實 HOLD。

## 切片與依賴

| ID | Depends | 工作 | 驗收 |
|---|---|---|---|
| P0 | — | 治理檔、AES goal/plan/lanes/activation、工具鏈 receipt、baseline 守門 | GOAL/PLAN/TASKS/TASK-LIST + AES receipts + 工具鏈 receipt |
| K34-01 | P0 | 機械核心：憑證單一來源解析、ACL、備份/清理、防重入鎖、原子寫入＋fsync＋逐鍵讀回、live probe、最小 session smoke、自動/手動回滾、報告遮罩 | 核心模組＋CLI；先 RED 後 GREEN 單元/整合測試 |
| K34-02 | K34-01 | tkinter GUI（pythonw）：下拉、遮罩輸入／.txt 二選一、三鈕、單行狀態列、不顯示用量、背景執行不凍結 | GUI widget/流程測試；無秘密回顯 |
| K34-03 | K34-01,02 | 假 KEY 全流程與故障注入：寫入失敗、實測失敗、程序中斷注入、回滾失敗、ACL/鎖/掃描/清理/路徑遮罩/agent 僅交 .txt | 測試 raw+summary；零秘密外洩 |
| K34-04 | K34-03 | 回歸：既有 82 CLI tests、lock digest 不變、standing gate/state 不變、無 host config 改寫 | 全綠 receipts + hash 對照 |
| K34-05 | K34-02 | 桌面捷徑建立＋實際雙擊開啟（pythonw，無主控台）＋關閉；不按換 KEY | .lnk 屬性＋程序/window 讀回 |
| K34-06 | K34-04,05 | 第二席 fresh-context 唯讀審查；finding RCA/修補/回歸；證據封存與讀回 | 審查報告、修補 diff、封存 manifest+readback |
| K34-07 | K34-06 | 結案報告：白話摘要、證據、殘餘、最壞情況、真 KEY 在場實測步驟、停點 | closeout-report.md；task list 全完成/如實 HOLD |

## 失敗分支

- 單元/整合 FAIL → 保存 raw → RCA → 同根因最多兩種策略修補 → 同 Oracle 回歸；不得放寬門檻。
- live probe 失敗 → 自動回滾＋狀態列原因，退出非零；不得留下半套用狀態。
- 寫入後讀回失敗／中斷注入 → 由備份原子還原並逐鍵讀回；未知狀態 fail-closed。
- 既有回歸或 standing gate 受影響 → 立即停止新效果、還原新增檔、RCA。
- 真 KEY 或真實宿主操作觸及邊界 → HOLD，交 Owner。

## 回滾

- 新增檔可逐步刪除；不覆寫既有 lock 內檔案。
- 真實換 KEY 的產品回滾：每次操作前備份；「換上並實測」失敗自動還原；「切回上一把」可手動回復上一份備份。
- 不在本票執行任何真 KEY 寫入；真 KEY 失敗的最壞狀態由自動回滾與手動上一把雙層保護。

## 限制與殘餘策略

- Go key 的單一真相來源鏈：owner key file＋HKCU `OPENCODE_API_KEY`（baseline 契約）；更新時兩者一起備份/寫入/讀回/回滾，任何一步失敗皆還原。若未來新增第三處 Go 來源，需 Owner 新裁決。
- 真供應端最小 session 成本／配額與 Owner 在場確認留待最後一步；本票只以假 KEY/mock 驗證程式路徑。
- 「同帳號」屬操作邊界而非身分驗證：核心不做帳號清單或跨帳號判斷，任何通過 live probe 的 KEY 會被接受；不建多帳號輪替／撞牆自動換帳號／路由。
