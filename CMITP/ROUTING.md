# CMITP 分流規則與撞牆處置（VT-08 落地版，2026-12-29）

來源：`CKRS_Vercel-Token-Pass-5_CMITP導入完整可執行方案_2026-12-29.md` §九；本檔為 CMITP 運行分流口徑。

## 規則（新 session 選擇）
- **白天（TW 09–18 工作日）新 session**：先 Vercel Token Pass（高峰免疫）。`doctor --quota` 顯示 Vercel 5h 窗 ≥80% → 新 session 改 Go。
- **晚上／週末新 session**：Go（非高峰同為 10 倍，保留 Vercel 窗/月額給白天）。
- **進行中 session 永不遷移**：不中途改 provider/model/effort；不注入 mid-session system。
- **第二席**：永遠 Go，不進 Token Pass。**第三席**：不變。
- **長工作流**：Q6 PASS（59 req / max 904,664 tokens / 後半 cache 93.15%）→ 白天長工作流可綁 Vercel；Q8 429 撞牆未實測 → 長工作流先查 quota、撞牆依人工確認。
- **Desktop（分支 B 判定）**：Desktop 預設 provider 維持 `opencode-go`；Vercel 只供 CLI／Hermes lane 新 session 以 `codex exec --profile vercel-token-pass` + `cmitp.ps1 launch --provider vercel-token-pass` 選用。真 Desktop 宿主未在非 quiescent 狀態改寫，列殘餘。
- **工具限制**：Vercel provider 目前無 freeform `apply_patch` 與 `code_mode_only` exec（Q3/Q4 FAIL）；需此類自訂工具的任務留 Go 或改用 shell 編輯（`exec_command` 可用）；平行工具（支援 5 平行）與原生子代理（4 spawn）已驗可用。

## 撞牆處置
- Vercel **429**（5h 窗）：新 session 切 Go，依 `doctor --quota` 的 `window_resets_at` 等重置；不重試風暴；不自動購買。
- Vercel **403**（月額／範圍限制）：全回 Go 至 `monthly_resets_at`；專用 key 只限 Token Pass 模型，非 Token Pass 模型實測回 `403 RestrictedModelsError` 且 credits 不變（VT-08 演練已錄）。
- Go 撞週窗／月窗：新 session 改 Vercel（若窗有餘）或等 `resets_at`；Use balance 按量屬預算，須 Owner 定數字才開。
- **監控節奏**：`doctor --quota` 併入盯守；窗 80%／月 80% 只提示，不自動切換、不自動購買。exit code 契約：0 正常；10 達 80% 告警；3 查詢/檢查失敗（fail-closed）。
- 監控 key（`VERCEL_GATEWAY_MONITOR_KEY`，標準 key）只讀 `/v1/credits`，永不注入推理 child；推理 key（`AI_GATEWAY_API_KEY`，Restrict to Token Pass only）只用於 Vercel provider；兩者等值或誤用由 CMITP 負測 fail-closed。
