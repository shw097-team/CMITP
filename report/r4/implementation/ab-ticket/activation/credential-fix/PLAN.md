# PLAN — 憑證交付修復票
1. 現況查明（config env_key 名稱、密鑰檔路徑、launch 注入方式、Owner 缺的變數）→ 證據落盤（無值）。
2. 修復：User 環境變數 OPENCODE_API_KEY 自密鑰檔寫入；WM_SETTINGCHANGE 廣播；驗證 User 層存在。
3. 安全核對：環境變數暴露面 vs 密鑰檔；評估 auth.json/codex login 等更小暴露替代方案；文件化選擇理由。
4. 回退路徑：記錄移除變數步驟；乾跑移除→新程序讀不到→立即重建+廣播；rollback --to-lkg 對憑證指向影響（無錯誤殘留指向）。
5. Owner 路徑驗證（fresh registry-only env；無 cmitp launch、無手動注入）：純文字、real shell loop、Apply Patch 真改檔；任一失敗即停。
6. Hermes 入口驗證：Hermes CODEX_HOME 以 registry-only env 直跑（無 launch/注入）+ Hermes native lane；驗證官方直連。
7. Stage5 重跑：Hermes 入口四項（parallel/code_mode/native_subagents/compaction-resume），補 `-c windows.sandbox="elevated"` 修正上次 read-only 政策阻擋；逐項對照 Desktop 判定一致。
8. AES/CKRS plugin 雙宿主 readback；雙邊獨立 rollback 證明彙整。
9. 完成定義十項逐項對照（誠實標記未成立者）。
10. 收尾：credential-fix 報告、ACTIVATION-REPORT 補記、disposition 備註、implementation-report、VERIFY/CLOSEOUT/HANDOFF；secret/PII scan（憑證值零外洩）；manifest；commit/push；fresh clone readback；回報 Owner。
