# GOAL — 卡34 CMITP 快捷換 KEY 小視窗與機械核心

- goal_id: `G-CMITP-KEYSW-20261229`
- mission_id: `M-CMITP-KEYSW-20261229`
- ticket: 卡34 / `K34`
- owner: Owner（本票直接實作授權）
- executor: main（AES 全棧、單一 canonical writer）＋原生多子代理唯讀審查/研究車道
- claim ceiling: 私人自用／私人夠用運行版（`NOT_RELEASED / CANDIDATE_HOLD` 不變）
- baseline: CMITP HEAD `5c82d2c`；accepted lock sha256 `d2428ea4928f085fca64f075b634e497f2e3d54b45639dc96cbe6ff64f1c1166`

## 成功條件（停點）

1. 直接實作 tkinter 快捷換 KEY 小視窗（`pythonw` 無黑窗）＋共用機械核心；不改寫既有 VT-02 契約精神。
2. 介面只含：供應商/key-id 下拉、遮罩貼上或 `.txt` 路徑二選一、三鈕「換上並實測／切回上一把／取消」、底部一行狀態列；不顯示用量。
3. 機械程式不經 AI：讀 KEY 或 `.txt` → 備份舊值 → 原子寫入憑證單一來源 → 實測 → 失敗自動切回；狀態列寫原因。
4. 憑證安全：遮罩不回顯、秘密不進 log／報告／測試資料；備份同權限收緊＋定期清理；同目錄暫存＋fsync＋替換；寫後逐鍵核對；防重入鎖；回滾路徑涵蓋寫入失敗／實測失敗／程序中斷注入。所有測試使用假 KEY。
5. 不修改 `CMITP/cmitp.lock.json`、既有 lock 內列管檔案、現行 host config/profile、常設自動綁定狀態；accepted lock digest 與 standing gate 行為保持一致。
6. 假 KEY 全流程、GUI、CLI、負測、回滾、注入與既有 82 項 CLI 回歸全綠；第二席 fresh-context 唯讀審查完成；證據封存讀回。
7. 桌面捷徑建好並實際雙擊開啟（只開窗、不按換 KEY，不接觸真 KEY）。
8. 結案報告交付，殘餘誠實列清；真 KEY 在場實測一鍵流程與上推發布待 Owner 後續授權，會後即停。

## 約束／不做

- 不研究、不編藍圖、不讀取或記錄真 KEY 值；Owner 憑證目錄（`$API_KEY_DIR`）僅確認存在與結構。
- 不做多帳號輪換、撞牆自動換帳號、路由器、派工判別；不改預設 provider，不改 lock/profile，不上推。
- 「同帳號」是本工具的邊界而非帳號身分驗證：不建多帳號清單／輪替／自動換帳號；任何通過 live probe 的有效 KEY 都會被接受，不宣稱帳號身分核對。
- 不使用 PowerShell 後備 GUI 路徑；只複用 `owner_prompt.py` 的 tkinter 遮罩骨架概念。
- 真 KEY 實測留待結尾 Owner 在場執行；本票不消耗真實供應額度。

## 停損

- 若介面契約無法判定憑證單一真相來源，立即停止並回報 Owner（目前：Vercel 單一 `cmitp-keys.env`；Go 為 owner-controlled key file＋HKCU `OPENCODE_API_KEY`）。
- 若任何秘密值落入 repo/log/report/測試資料，立即停止並清除。
- 若 accepted lock digest 或 standing 常設授權狀態被改動，立即停止並回報。
