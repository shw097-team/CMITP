```text
使用AES。Hermes 主責、AES 治理：CMITP 導入 Vercel Token Pass $5 第二供應 profile 施工（工單 VT-01～VT-10）。
執行形狀：Hermes 為任務負責人（開工一次交清完整工單、運行中只傳追加需求邊界、不逐步指揮），透過 Orca 開 Codex＋AES 工作房施工（不用 CLI 父子式呼叫，避免 LOOP 互相傳染）；狀態與完成以 AES 帳本為準，Hermes 收已受理／需知情例外／已結案事件並做整合把關。先設置可用的 goal、plan、TASKS、TASK LIST；啟用原生多子代理並行協作與相關工具鏈；以 JIT orchestration＋HARNESS＋LOOP＋動態 DAG 高自動化自主循環「執行→審查/檢查→研究→RCA→修補→回歸→驗收」，直到完成 goal 與任務清單。每 N 輪未結案強制自我 RCA 後續跑，不設輪次上限停等授權；不設 token/時間/成本配額，成本只記錄回報。

做什麼：依 C:\Projects\Agent_Workspace\CMITP_Workspace\CKRS_Vercel-Token-Pass-5_CMITP導入完整可執行方案_2026-12-29.md §七工單清單 VT-01～VT-10 全量施工：修 3 HIGH 假完成級洞＋密鑰 ACL 收緊與憑證收斂→新增 vercel-token-pass provider（base_url https://ai-gateway.vercel.sh/codex/v1、wire_api=responses、env_key=AI_GATEWAY_API_KEY 專用 key）＋CLI profile 檔＋catalog 衍生條目→隔離 CODEX_HOME 資格測試 Q1–Q8（門檻照方案 §八凍結，不得自行放寬）→依證據定版 catalog 宣告與 Desktop 分流分支→雙池額度預警（Go 三窗＋Vercel /v1/credits 監控 key）→ccusage 釘版唯讀側車→分流與撞牆演練→標籤重整→封存推送讀回。開工先讀 CMITP HANDOFF.md 對帳，方案口徑與原件衝突以原件為準並在結案報告註明。quiesce 只擋目標宿主：施工前確認 Codex 目標宿主安靜、不得中斷 Owner 運行中 session，Hermes 以外部監工身分存活不構成阻擋；若需更動 Hermes 自身綁定，依既有看門員自我重啟路徑零人工完成。資格測試全程隔離 CODEX_HOME，預設 provider 全程維持 opencode-go 直到 VT-05 定版。
意圖錨點：私人自用、私人夠用標準（不假完成／功能實測綠／可追溯可回滾／殘餘誠實列清／宣稱不超標）；零裁決，範圍內自主決策不推回 Owner；宣稱上限私人運行版。
停哪：VT-01～VT-10 全量完成、全量測試綠、雙宿主 doctor 綠、資格測試報告與降級分支落盤、封存推送 fresh clone 讀回一致、結案報告（白話：做了什麼/證據/殘餘/放掉的東西最壞會怎樣）交付後即停，下一階段待 Owner 授權。停點＝結案條件全滿足，LOOP 修到過為止，誠實停工（HOLD/UNVERIFIED 當終點）不算結案；外部依賴轉 recheck 迴圈輸入並平行推進其他工單。
不做什麼：不建 router/proxy、不進推理路徑、不做多帳號/多 team 輪換拼額度、不引入 CC Switch、不盲跑 vercel ai-gateway setup、不動第二席（Claude Code 經 Go 硬門）與第三席、不動 AES 本體與帳本、不購買/訂閱/充值任何東西（訂閱已付費生效，帳期 2026-12-28～2027-01-28；兩把 key 已建好，推理專用 key cmitp-codex 在 C:\Projects\Agent_Workspace\API KEY\vercel_API KEY_shw097.txt、監控標準 key cmitp-monitor-readonly 在 C:\Projects\Agent_Workspace\API KEY\cmitp-monitor-readonly.txt，只讀取注入、全程不回顯值、不入 repo）、監控標準 key 永不用於推理、不回顯任何 key 值。
回報什麼：結案報告含 VT-01～VT-10 逐工單證據、Q1–Q8 原始數據與 PASS/FAIL、catalog 最終宣告對照表、Desktop 分流分支判定、雙池額度讀回、rollback 演練結果、殘餘四欄位表、實際成本記錄。僅意圖衝突／不可逆動作／預算支出／對外發布才升級 Owner。
```
