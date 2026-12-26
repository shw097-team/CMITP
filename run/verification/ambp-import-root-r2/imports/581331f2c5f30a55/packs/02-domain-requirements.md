# PACK02 · 領域與需求索引（cmitp-v0.1.0-ambp-research）

本檔只索引唯一 OpenSpec delta；不另立行為規格。

- REQ-001 — CMITP 必須具備獨立產品識別及版本。
- REQ-002 — 必須獨立於 AES 核心。
- REQ-003 — 必須採用 Codex 原生配置機制。
- REQ-004 — 不得新增常駐模型代理或 Agent Runtime。
- REQ-005 — 必須保留 OpenCode Go 訂閱與既有憑證來源，但 v0.1 正式接入改為官方 Responses 直連，不是保留 Legacy Loopback 作正式路由。
- REQ-006 — 必須同時支援 GPT Desktop 本機 Codex 與 Hermes Codex CLI，且各宿主獨立讀回。
- REQ-007 — 正確識別 DeepSeek 1214 Standard 及實際 Provider Model ID，禁止與 Fast/Free 等混用。
- REQ-008 — 復用可追溯、已鎖定版本的 DeepSeek 官方 Model Catalog 供體。
- REQ-009 — 只宣告經 OpenCode Go 與 Codex 證實的有效能力，不得虛假宣告。
- REQ-010 — 提供有效 Reasoning Effort 配置；未證實等級不得宣告。
- REQ-011 — 提供有效 Context 與 Compaction 配置，保留原生機制。
- REQ-012 — 保留 Native Apply Patch。
- REQ-013 — 整合相容的 Native Code Mode，不另造工具 runtime。
- REQ-014 — 保留平行工具呼叫能力，但不能只憑 catalog 欄位宣稱。
- REQ-015 — 保留 Codex Native Subagents。
- REQ-016 — 保留 Session Resume 及長任務能力。
- REQ-017 — 不引入未授權模型、付費路由或自動 fallback。
- REQ-018 — 提供唯讀本機環境盤點。
- REQ-019 — 提供安裝前變更預覽及秘密遮罩差異。
- REQ-020 — 提供最小範圍、受控的配置更新。
- REQ-021 — 保留非 CMITP 管理欄位。
- REQ-022 — 安裝操作必須具備冪等性。
- REQ-023 — 提供版本鎖及供體來源證據。
- REQ-024 — 提供有效配置診斷。
- REQ-025 — 提供 LKG 回復能力。
- REQ-026 — 安裝中斷不得留下不可辨識的配置狀態。
- REQ-027 — 不得輸出、收集、封裝或提交真實 API Key 或授權資料。
- REQ-028 — 不得修改既有認證方式。
- REQ-029 — 不得降低 Sandbox 或 Approval 安全政策。
- REQ-030 — 必須完成 Desktop 與 Hermes 雙宿主 Native E2E。
- REQ-031 — 必須完成 AES、CKRS、PA-ASES 既有能力回歸。
- REQ-032 — 必須取得調校前後配對比較證據，納入全部失敗與重試。
- REQ-033 — 必須具備可重現的安裝及回復驗收。
- REQ-034 — 必須由既有 AES Assurance 執行正式驗收。
- REQ-035 — 未取得驗收證據不得宣告正式發布。
- D-REQ-01 — 正式目標 Provider Binding 固定為 OpenCode Go 官方 Responses 直連：base_url https://opencode.ai/inference/go/openai/v1、wire_api responses、env_key OPENCODE_API_KEY；Legacy Loopback 不得作為正式目標或預設路由，只可作 baseline A／手動 fallback。
- D-REQ-02 — 分離產品、Provider、API Model ID、canonical release、display name 與 Fast；別名只可 DOCUMENTED_ALIAS，除非具 upstream 證據。
- D-REQ-03 — 模型身份與 alias 漂移須可追蹤；receipt 記錄 requested/canonical/可得 returned、catalog digest、時間與 identity status。
- D-REQ-04 — 配置交易須有並發保護、中斷恢復、readback、三方衝突停手；不得宣稱跨檔天然原子。
- D-REQ-05 — Plan/log/journal/backup/receipt 均不得包含秘密值；CMITP 以遮罩欄位 diff 與 non-secret digest 保存可回復狀態，rollback 只還原 CMITP managed fields；不自行複製 auth.json 或整份可能含秘密的原始檔。
- D-REQ-06 — 增益判定須預註冊、可重播、全嘗試計入、按宿主分層；未達門檻不得稱最佳。
- D-REQ-07 — 上游 Codex/donor/Provider Schema/能力漂移須可偵測並重新資格化，保留舊 LKG 可回復。
- D-REQ-08 — Legacy Loopback 只保留為既有 baseline A／手動 fallback；不得由新 direct profile 選用或自動 fallback。若 Owner 明確使用 fallback，才需 listener PID/path/hash/user/commandline/127.0.0.1 信任驗證與 fail-closed。
- D-REQ-09 — v0.1 必須為 Desktop 與 Hermes 建立並啟用官方 Responses 直連 Provider/Profile：新增 managed provider 區塊 [model_providers.opencode-go]，建立 direct profile；Desktop 以交易式 root switch 或等效原生機制啟用，Hermes 以其真實 CODEX_HOME/Profile 接線；保留 Legacy provider 區塊供退回。
- D-REQ-10 — 官方直連認證只能由啟動程序環境變數 OPENCODE_API_KEY 或等價安全引用提供；可用現有憑證來源在 launcher 內注入 child process env，但不得寫進 config/repo/log/argv；缺少 env 或 401/403 必須 fail-closed 並提示修復。
- D-REQ-11 — 官方 Go Model Metadata 必須成為候選 Catalog 主供體：deepseek-v4.1-flash 對應 1214、context 1,000,000、output 384,000、tools/reasoning low/high/max、system_updates=true、effort_updates=false；官方直連的 Responses→Go translation 與未列能力（parallel/code_mode/subagent）須以原生 E2E 資格化。

## 領域概念

- **CMITP**：Codex Model Integration & Tuning Pack；獨立模型接入與協作調校薄契約包，非 AES 本體。
- **Native-first**：優先復用 Codex、OpenCode、DeepSeek 官方能力，不自建 Harness/runtime/gateway。
- **Host Binding**：實際執行宿主的 binary、版本、CODEX_HOME、profile/參數覆寫與有效配置。
- **Provider Binding**：正式 role=OpenCode Go 官方 Responses direct；解析實際 provider ID/endpoint/wire/auth 引用；Legacy Loopback 僅 baseline A/fallback。
- **LKG**：Last Known Good；已驗證且可回退的本機施工基線。
- **DOCUMENTED_ALIAS**：供應商文件將模型 ID 對應到文件版本，但無不可變權重 digest；不得標為 VERIFIED 權重。
- **Accepted Task**：在預定 Oracle、時限、資源與重試上限內通過驗收的任務；分母計入所有嘗試。
- **Capability Intersection**：有效能力 = 模型 ∩ 供應商 ∩ Harness ∩ 安全政策；Catalog 宣告不能創造能力。
