```text
追加需求邊界（雙房對帳，不改 VT-01～VT-10 範圍、不重做已完成工單）：

1. 切換房已結案並經 Owner 實證：約 11:32–11:51 另一房已把 Codex 從官方管道切換為 OpenCode Go，現行 Go 憑證來源為 C:\Projects\Agent_Workspace\API KEY\shw0968_OPENCODEGO_KEY.txt，config.toml 現為 model_provider=opencode-go。Owner 已確認 Codex 正常運作且吃到新 KEY。該房自身 E2E 實測曾因 stdin 等待 timeout，記錄為 owner-verified 取代，不重跑干擾性測試。
2. VT-02 憑證盤點基線改以 11:51 切換後狀態重新對帳：確認現行注入值與 shw0968 檔一致（只比對雜湊、全程不回顯值）、未被本票寫入覆蓋；ACL 收斂範圍納入 shw0968 檔與整個 API KEY 目錄，連同 Vercel 雙 key 一併收斂。
3. 真宿主寫入區分兩件事：已生效的 Go 切換不得回滾；Vercel profile 的 Desktop 真宿主寫入維持 quiesce 紀律（Desktop 運行中不中斷，待 quiescent 交易式寫入或依方案分支 B 降級並列殘餘），Hermes 宿主走看門員自我重啟。延後不得寫成完成。
4. VT-06 雙池額度預警的 Go 側以 shw0968 新 KEY 的三窗用量為準讀回。
5. 清理 scratch/test_toml_helpers*.ps1 臨時檔（或封存排除並註明）；確認 Orca/驗證 lane 有實際產出落盤，空轉則在結案報告降級揭露 verifier 獨立性。
6. 其餘照原工單與方案 §七/§八推進，Q1–Q8 門檻不放寬；結案報告新增雙房對帳一節（切換時序、基線重對帳結果、衝突收斂證據）。
```
