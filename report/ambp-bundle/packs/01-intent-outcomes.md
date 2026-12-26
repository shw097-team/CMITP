# PACK01 · 原意、成果與非目標（cmitp-v0.1.0-ambp-research）

## 原意 ledger（逐輪，不升格推論）
- `OWNER-01` [explicit] CODEX HARNESS 專為 OpenAI 模型所寫，使用 DeepSeek 是否有摩擦稅；是否已有成熟可重用的最佳協作接入調校或套件？
- `OWNER-02` [explicit] 使用 OpenCode Go 而非 DeepSeek 原廠 API；現有鏈路已可接入 Codex，但尚未做 DeepSeek 1214 × Codex 最佳協作工程調校；先調校再工程收斂與重構。
- `OWNER-03` [explicit] 應做成對 Codex 的薄契約包而非 AES 升級或修補，且 GPT Desktop 的 Codex 與 Hermes 連接的 Codex CLI 都要生效。
- `OWNER-04` [explicit] 長期要能把本機 OpenCode Go 接入套件、設定、契約、路由與更換 API Key 的路由整合進產品。
- `OWNER-05` [explicit] 評估更正命名避免 AI/Agent 誤解，並先做 Codex 接入 DeepSeek 1214 的最小 MVP，實作驗收後再升級完整意圖。
- `OWNER-06` [explicit] 目前 Legacy 本機 Loopback 轉接路由已經在用；另外建立非閹割版 OpenCode Go 官方 Responses 直連路由，才符合用戶原始意圖。
- `OWNER-07` [explicit] 必須以「OpenCode Go 官方 Responses 直連路由」路線，對本地 Codex 與 DeepSeek 1214 模型接入修正研究報告，並只補充相關所需研究，不重複已做研究。
- `OWNER-08` [explicit] 授權把新版研究報告升格為准入 AMBP 編制並發布、上推相關測試證據，重構 README 與 AGENTS，檢查過審項目是否晉升並併入主 manifest 與本地指定資料夾，完成工程衛生與 CLOSEOUT/HANDOFF。
- `AI-PLAN` [inferred] CMITP-MVP-BP-001 是 AI 提案：Codex Model Integration & Tuning Pack v0.1.0、Native-first、薄配置管理包、MVP-first；仍為 DRAFT，REQ/AC/WO 未經 Owner 正式核定。
- `CONFLICT-NAMING` [conflict] 先前將 AES Tuned 作正式名稱的提案被取代：正式候選名為 CMITP，AES Tuned 僅保留歷史 alias。
- `CONFLICT-SCOPE` [conflict] 先前 v0.1 一次包含完整 provider 收斂與 API Key 更換的提案被 MVP 切割取代：credential 與完整接入移到 v0.2/v0.3，v0.1 只保留認證引用。
- `CONFLICT-DIRECT-ROUTE` [conflict] Owner 明確否決先前把 Legacy Loopback 當 v0.1 正式目標的基線：v0.1 正式目標改為 OpenCode Go 官方 Responses 直連；Legacy Loopback 只保留為既有 baseline A／手動 fallback。
- `MISSING-OWNER-RATIFICATION` [missing] Owner 已明確給定官方 Responses 直連路線；但尚未對 R2 Blueprint 的完整 REQ／AC／WO 與發布條件作正式逐項核定。
- `MISSING-HERMES-BINDING` [missing] Hermes 實際呼叫的 Codex binary、版本、使用者、CODEX_HOME、Profile 覆寫、auth 引用與有效配置尚未取得。
- `MISSING-GO-CAPABILITY` [missing] R2 官方 direct /responses smoke 已通過：high 文字回 OK；low 同 response 回 ping/echo 兩個 function_call；model=deepseek-v4.1-flash、billing_source=go。尚未跑完整 tool-result loop、Desktop/Hermes direct native E2E、Code Mode／Subagent／Compaction 與 A/B gain。

## 已記錄衝突／取代

- `CONFLICT-NAMING` 取代 ['AI-PROPOSAL-AES-TUNED-FORMAL']: 先前將 AES Tuned 作正式名稱的提案被取代：正式候選名為 CMITP，AES Tuned 僅保留歷史 alias。
- `CONFLICT-SCOPE` 取代 ['AI-PROPOSAL-V01-FULL-CREDENTIAL']: 先前 v0.1 一次包含完整 provider 收斂與 API Key 更換的提案被 MVP 切割取代：credential 與完整接入移到 v0.2/v0.3，v0.1 只保留認證引用。
- `CONFLICT-DIRECT-ROUTE` 取代 ['AI-PLAN-LEGACY-LOOPBACK-PRIMARY-BASELINE']: Owner 明確否決先前把 Legacy Loopback 當 v0.1 正式目標的基線：v0.1 正式目標改為 OpenCode Go 官方 Responses 直連；Legacy Loopback 只保留為既有 baseline A／手動 fallback。

## 缺件（阻斷相依結論）

- `MISSING-OWNER-RATIFICATION` Owner 已明確給定官方 Responses 直連路線；但尚未對 R2 Blueprint 的完整 REQ／AC／WO 與發布條件作正式逐項核定。
- `MISSING-HERMES-BINDING` Hermes 實際呼叫的 Codex binary、版本、使用者、CODEX_HOME、Profile 覆寫、auth 引用與有效配置尚未取得。
- `MISSING-GO-CAPABILITY` R2 官方 direct /responses smoke 已通過：high 文字回 OK；low 同 response 回 ping/echo 兩個 function_call；model=deepseek-v4.1-flash、billing_source=go。尚未跑完整 tool-result loop、Desktop/Hermes direct native E2E、Code Mode／Subagent／Compaction 與 A/B gain。

## 非目標

- AES 核心升級或工程收斂
- Codex 核心 Fork
- 新增常駐 Agent Runtime / Task Orchestrator
- 新增模型 API Gateway / Model Router / Secret Vault
- 把 Legacy 本機 Loopback 當 v0.1 正式目標、預設路由或自動 fallback
- 沿用舊 https://opencode.ai/zen/go/v1（非 openai）或 desktop_router 冒充官方 Responses 直連
- v0.1 內重構 API Key 管理、OS Vault 或完整 Provider 資產收斂
- 未授權付費路由、Fast 自動 fallback、quota evasion
- 降低 Sandbox/Approval 或以 Plugin 取代核心配置
