# 憑證交付修復票（接續雙宿主完成票）
- Owner 指令：2026-12-27T02:01:12Z；Owner 實測直接開 Codex Desktop 被要求 API KEY；根因：config env_key=OPENCODE_API_KEY，驗證經 cmitp.ps1 launch 注入環境變數，但 Owner 直接開程式時無 env。
- 目標：讓 Owner 直接開 Codex Desktop/CLI 零操作可用官方直連（env_key OPENCODE_API_KEY 來自 Windows 使用者環境變數，值自密鑰檔讀取，不回顯/不入 repo/log/evidence）；廣播 WM_SETTINGCHANGE；Owner 路徑三項驗證（不使用 launch、不手動注入）；Hermes 入口同驗；重跑 Stage5 Hermes 四項探測（修正沙盒子權限）；AES/CKRS plugin 雙宿主可見、雙邊獨立 rollback 證明、完成定義逐項比對。
- 不變量：不改 AMBP、不新增 REQ/AC/WO、不宣稱增益或發布、產品維持 CANDIDATE_HOLD/NOT_RELEASED、NO_GAIN 不變、憑證值零外洩。
