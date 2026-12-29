# 【票58】PLAN（JIT＋HARNESS＋LOOP＋動態 DAG）

## DAG（節點→前置）

| 節點 | 內容 | 前置 |
|---|---|---|
| T00 | goal/plan/tasks/task-list 建置 | — |
| T01 | Preflight：真相層 rehash／衍生層核銷／衝突登記／對窗核銷 | T00 |
| T02 | 清單一 批4逐門盤點＋逐門呈請清單 | T01 |
| T03 | 清單二 反向18凍結分母＋研究＋delta AMBP v0.2 停呈 | T01 |
| T04 | 清單三 U1 需求＋fail-closed stub＋負測 | T01 |
| T05 | Canary 預登記＋routing policy 實作＋單測 | T01 |
| T06 | Canary 真任務（Vercel 研究/審查 lane、Go 施工 lane）＋journal＋額度前後快照對帳 | T05 |
| T07 | Canary 評估（誤派/返工/成本/延遲）＋一鍵回全Go 演練 | T06 |
| T08 | 真 provider trial 有界記帳與上限檢查（綁 canary） | T06 |
| T09 | 第二席 fresh-context 審查（blocking 0）＋修補回歸 | T02,T03,T04,T07,T08 |
| T10 | 封存／讀回／restore／Owner acceptance request／結案報告 | T09 |
| T11 | 最終驗證：secret scan、manifest verify、唯讀原件不變、AES subject 不變 | T10 |

## 判準（預登記，T05 前凍結）

- lane 規則：`research|review|document` → Vercel；`construction|patch|repair` → Go；未匹配／低信心 → Go。
- 決策時點：session 啟動判一次；session 進行中不可切換。
- 內容訊號層：shadow（只記預測，不影響派工）。
- 回退觸發（任一即回退全 Go 並停）：誤派 ≥1 件；返工 ≥1 件；Vercel 429/403/5xx 任一；抽查 latency 超 Go 基線 2×；額度快照對不上；達 trial 上限。
- 達標定義：4/4 真任務收據 PASS、誤派 0、返工 0、無回退觸發 → 只回報、逐類擴大另呈 Owner。
- 預登記上限：canary 真任務 Vercel ≤4 件、Go 施工 ≤2 件；trial 付費 calls 上限 8（Vercel 4＋Go 2＋餘裕 2）。

## LOOP 規則

- 無額度、無 LOOP 輪次上限；每輪未收斂先自我 RCA 再續跑。
- 宣稱逐級升；缺真任務收據不得升 L3。
