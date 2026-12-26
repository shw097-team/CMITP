# PACK01 · 原意、成果與非目標（cmitp-v0.1.0-ambp-research）

## 原意 ledger（逐輪，不升格推論）
- `OWNER-01` [explicit] CODEX HARNESS 專為 OpenAI 模型所寫，使用 DeepSeek 是否有摩擦稅；是否已有成熟可重用的最佳協作接入調校或套件？
- `OWNER-02` [explicit] 使用 OpenCode Go 而非 DeepSeek 原廠 API；現有鏈路已可接入 Codex，但尚未做 DeepSeek 1214 × Codex 最佳協作工程調校；先調校再工程收斂與重構。
- `OWNER-03` [explicit] 應做成對 Codex 的薄契約包而非 AES 升級或修補，且 GPT Desktop 的 Codex 與 Hermes 連接的 Codex CLI 都要生效。
- `OWNER-04` [explicit] 長期要能把本機 OpenCode Go 接入套件、設定、契約、路由與更換 API Key 的路由整合進產品。
- `OWNER-05` [explicit] 評估更正命名避免 AI/Agent 誤解，並先做 Codex 接入 DeepSeek 1214 的最小 MVP，實作驗收後再升級完整意圖。
- `AI-PLAN` [inferred] CMITP-MVP-BP-001 是 AI 提案：Codex Model Integration & Tuning Pack v0.1.0、Native-first、薄配置管理包、MVP-first；仍為 DRAFT，REQ/AC/WO 未經 Owner 正式核定。
- `CONFLICT-NAMING` [conflict] 先前將 AES Tuned 作正式名稱的提案被取代：正式候選名為 CMITP，AES Tuned 僅保留歷史 alias。
- `CONFLICT-SCOPE` [conflict] 先前 v0.1 一次包含完整 provider 收斂與 API Key 更換的提案被 MVP 切割取代：credential 與完整接入移到 v0.2/v0.3，v0.1 只保留認證引用。
- `MISSING-OWNER-RATIFICATION` [missing] 尚未取得 Owner 對 CMITP-MVP-BP-001、命名、35 REQ、40 AC、22 WorkOrder 與發布條件的正式核定。
- `MISSING-HERMES-BINDING` [missing] Hermes 實際呼叫的 Codex binary、版本、使用者、CODEX_HOME、Profile 覆寫、auth 引用與有效配置尚未取得。
- `MISSING-GO-CAPABILITY` [missing] OpenCode Go 對 Standard Flash 的有效 context、reasoning levels、Code Mode、parallel tools、image 等能力尚未以授權 inference/usage 證據資格化。

## 已記錄衝突／取代

- `CONFLICT-NAMING` 取代 ['AI-PROPOSAL-AES-TUNED-FORMAL']: 先前將 AES Tuned 作正式名稱的提案被取代：正式候選名為 CMITP，AES Tuned 僅保留歷史 alias。
- `CONFLICT-SCOPE` 取代 ['AI-PROPOSAL-V01-FULL-CREDENTIAL']: 先前 v0.1 一次包含完整 provider 收斂與 API Key 更換的提案被 MVP 切割取代：credential 與完整接入移到 v0.2/v0.3，v0.1 只保留認證引用。

## 缺件（阻斷相依結論）

- `MISSING-OWNER-RATIFICATION` 尚未取得 Owner 對 CMITP-MVP-BP-001、命名、35 REQ、40 AC、22 WorkOrder 與發布條件的正式核定。
- `MISSING-HERMES-BINDING` Hermes 實際呼叫的 Codex binary、版本、使用者、CODEX_HOME、Profile 覆寫、auth 引用與有效配置尚未取得。
- `MISSING-GO-CAPABILITY` OpenCode Go 對 Standard Flash 的有效 context、reasoning levels、Code Mode、parallel tools、image 等能力尚未以授權 inference/usage 證據資格化。

## 非目標

- AES 核心升級或工程收斂
- Codex 核心 Fork
- 新增常駐 Agent Runtime / Task Orchestrator
- 新增模型 API Gateway / Model Router / Secret Vault
- v0.1 內重構 API Key 管理、OS Vault 或完整 Provider 資產收斂
- 未授權付費路由、Fast 自動 fallback、quota evasion
- 降低 Sandbox/Approval 或以 Plugin 取代核心配置
