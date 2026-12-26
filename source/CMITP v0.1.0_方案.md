# you asked

message time: 2026-12-26 17:34:23

你必須掛載使用「[$ckrs-0-8-1](app://Plugin_2bf5fa808f588191ba24d56e370a5795) 」，再執行以下研究任務。\
\
任務目標：\
你必須整合前回合的「 鑑定、分析、評估、規劃 」，並整合本篇對話關於「**CMITP v0.1.0 — DeepSeek 1214 Native Tuning MVP**    &  AES Tuned」相關規劃，再依照「用戶現況、原始意圖、設計/升級原意、需求/痛點、技術選型、目標、要求」，最後產出「**CMITP v0.1.0**」完整可執行工程方案。\
任務要求：

你必須針對以上項目，進行網路搜索"2026年12月15日"以後的最新資料，搜索「CODEX、DEEPSEEK V4.1 FLASH 1214」相關主題的「技術社群論壇(例如：GitHub 、ARXIV)、網站、影片、教學、專欄、部落格、專業研究」，並對「搜索資料」、「用戶原意、需求、痛點、要求、目標」、「本篇對話全部相關規劃資料」進行「研究分析+交叉比對」，再對任務目標進行符合「技術社群成熟技術者共識、不自己重複造外部現有可用輪子、整合導入近2周討論熱度高的開源工具/方案/教學」的工程評估 / 鑑定 / 規劃。

最後你必須直接以文字產出「**CMITP v0.1.0**」完整可執行工程方案。\

---

# chatgpt response

# CMITP v0.1.0 — DeepSeek 1214 Native Tuning MVP

## 完整工程設計與可執行施工方案

| 文件屬性 | 定義 |
|--------|--------|
| 工程方案識別 | CMITP-MVP-BP-001 |
| 產品名稱 | Codex Model Integration &amp; Tuning Pack |
| 產品縮寫 | CMITP |
| 中文名稱 | Codex 模型接入與協作調校包 |
| 歷史暫定名稱 | AES Tuned |
| 目標版本 | v0.1.0 |
| 設計日期 | 2026-12-26 |
| 產品定位 | 獨立、原生優先、最小化配置與調校薄契約包 |
| 初始模型 | DeepSeek V4.1 Flash 1214 |
| 模型供應商 | OpenCode Go |
| 執行宿主 | GPT Desktop 本機 Codex、Hermes 連接的 Codex CLI |
| 工程施工方 | 現有 AES × Codex |
| 後續使用方 | AES、GENIE MAKER H&amp;C、其他 Codex 專案 |
| 文件狀態 | 候選施工藍圖，待 OWNER 核定 |

---

# 01. 執行摘要與核心工程裁決

主人，本方案將前面所有關於 AES Tuned、DeepSeek 1214 × Codex 協作調校、OpenCode Go 接入管理、CMITP 重新命名及 MVP-first 的規劃，收斂為一套可以交付現有 AES 工程系統施工的方案。

**CMITP v0.1.0 的本質，不是重新製作一套 Codex Harness，而是讓現有 Codex 原生 Harness 更正確地理解及使用 OpenCode Go 所供應的 DeepSeek 1214。**

第一版工程應達成以下結果：

- 保留本機已成功運作的 OpenCode Go × Codex 接入鏈路。
- 復用 DeepSeek 官方 Codex 專屬 Model Catalog 與調校方案。
- 適配 OpenCode Go 的實際模型識別、API 協定及有效能力。
- 充分利用 Codex 原生 Reasoning、Context、Code Mode、Tools 及 Subagents。
- 讓 GPT Desktop 與 Hermes Codex CLI 兩個使用環境共同受益。
- 提供最小必要的安裝、診斷、版本鎖定、驗收及回復能力。
- 不修改 AES 核心，不新增常駐 Runtime，不自行重建 API Gateway。
- 完成驗收後，直接投入 GENIE MAKER H&amp;C 自舉開發。

完整的 Provider 資產收斂、API Key 統一更換、OS Vault、多模型路由管理及自然語言管理入口，全部保留於 CMITP 長期產品範圍，但不阻塞 v0.1.0。

# 02. 最新技術研究與工程選型依據

## 02.1 官方原生能力重新鑑定

本回合重新取得 DeepSeek 與 OpenCode 的 Codex 官方整合文件，確認兩者的責任可以互補。

| 技術責任 | 原生能力供體 | CMITP 處置 |
|--------|--------|--------|
| OpenCode Go 訂閱接入 | OpenCode | 保留 |
| Responses API 接入 | OpenCode | 保留 |
| API 協定轉換 | OpenCode Console | 復用，不重建 |
| 模型 ID | OpenCode 模型目錄 | 適配 |
| Model Catalog | DeepSeek 官方 Setup | 主要調校供體 |
| Reasoning Levels | DeepSeek／Codex | 相容性適配 |
| Context Window | Model Catalog／Provider | 有效能力約束 |
| Apply Patch | Codex | 原生復用 |
| Code Mode | Codex | 原生復用 |
| Parallel Tool Calls | 模型／Provider／Codex | 相容性適配 |
| Subagents | Codex | 原生復用 |
| 配置備份及回復 | 官方 Setup | 復用設計 |
| Desktop／CLI 配置 | Codex | 原生接線 |

### S01 — DeepSeek 官方 Codex Integration

[官方原始文件](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/)

截至本回合取得的官方文件，DeepSeek Setup 為 v1.7.0，要求 Codex 0.164 或以上，提供專屬 Model Catalog、Reasoning、Code Mode、工具格式及配置驗證。

官方亦明確說明 Desktop、CLI 與 IDE Extension 可以共用 Codex 配置。 [DeepSeek API Docs](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com)

\*\*工程裁決：\*\*將官方 Setup 與 Catalog 作為主要技術供體，但不直接執行其一鍵安裝，不導入原廠 API Key，不替換現有 OpenCode Go Provider。

### S02 — OpenCode 官方 Codex Integration

[官方原始文件](https://opencode.ai/docs/console/harnesses/codex/)

OpenCode 已提供 Go 專用 Responses Endpoint，並在供應端處理必要的協定轉換。

官方文件同時指出，Codex 對自身 Catalog 之外的模型使用通用的 Context 與 Reasoning 預設值。 [OpenCode](https://opencode.ai/docs/console/harnesses/codex/?utm_source=chatgpt.com)

這直接支持 CMITP 的核心設計：**保留原生供應鏈，補足專屬模型能力宣告，而不是增加另一層模型代理。**

### S03 — OpenCode 官方 Model Catalog

[官方模型目錄](https://opencode.ai/docs/console/models/)

| 模型 | Model ID |
|--------|--------|
| DeepSeek V4.1 Flash 1214 | `deepseek-v4.1-flash` |
| DeepSeek V4.1 Flash 1214 Fast | `deepseek-v4.1-flash-fast` |

兩者必須明確區分，不得因為顯示名稱相似而混用。 [OpenCode](https://opencode.ai/docs/console/models/?trk=public_post_comment-text&utm_source=chatgpt.com)

第一版採用 Standard Flash 作為唯一預設施工模型，Fast 不納入自動路由。

### S04 — DeepSeek 1214 官方模型升級資料

[官方 Changelog](https://api-docs.deepseek.com/updates/)

12 月 14 日的模型發布資料屬於本次指定日期以前的必要技術基線，而非 12 月 15 日以後的新研究。

官方資料指出，1214 的重要改善包含平行工具呼叫、長任務自主執行及完整專案建構能力。官方 Coding Benchmark 使用 Claude Code Harness，因此不能直接當作 Codex × OpenCode Go 的效能證據。 [DeepSeek API Docs](https://api-docs.deepseek.com/updates/?release=deepseek-coder&utm_source=chatgpt.com)

CMITP 應優先釋放這些模型原生能力，但不能宣稱已取得與官方 Benchmark 相同的效能。

## 02.2 12 月 15 日以後的社群反方證據

### S05 — 12 月 17–18 日 DSH 模型目錄問題

[GitHub Discussion \\#15966](https://github.com/deepseek-ai/deepseek-harness/discussions/15966)

社群回報 OpenCode Go 已更新模型，但 DSH 使用的靜態模型目錄尚未同步。12 月 18 日的回覆進一步指出相關上游依賴及模型覆寫機制。 [GitHub](https://github.com/deepseek-ai/deepseek-harness/discussions/15966?sort=old&utm_source=chatgpt.com)

這不是 Codex 已確認的缺陷，卻支持 CMITP 必須將以下三種狀態分離：

- Provider 實際提供的模型。
- Harness 所宣告的模型能力。
- 使用者介面顯示的模型名稱。

### S06 — 12 月 16 日 OpenCode Desktop 模型選擇問題

[Reddit 社群討論](https://www.reddit.com/r/opencode/comments/1ym66tj/opencode_desktop_not_showing_deepseek_v41/)

使用者回報 Standard Flash 未顯示，並曾誤用 Fast 版本。該案例最終涉及模型啟用設定，屬於個別社群經驗，不能視為普遍性缺陷。 [reddit.com](https://www.reddit.com/r/opencode/comments/1ym66tj/opencode_desktop_not_showing_deepseek_v41/?utm_source=chatgpt.com)

\*\*工程裁決：\*\*CMITP 驗收不能只檢查 Model Picker 的顯示名稱，必須檢查實際請求的 Model ID、Provider 路由及可取得的供應端證據。

### S07 — 12 月 16 日 DeepSeek 1214 獨立工程 Benchmark

[Leanzero：DeepSeek V4.1 Flash 1214 Benchmark](https://leanzero.net/blog/deepseek-v4-1-flash-1214-benchmark)

研究者 Mihai Perdum 使用自己的 Agent Harness，對 DeepSeek 不同模型版本進行工程比較。

模型請求數

# −56.5%

147 → 64

施工耗時

# −30.4%

23 → 16 分鐘

推理成本

# −28.6%

$0.21 → $0.15

| Category | 1017 基準 | 1214 |
| --- | ---: | ---: |
| 模型請求 | 100% | 43.5% |
| 施工耗時 | 100% | 69.6% |
| 推理成本 | 100% | 71.4% |

該研究同時指出，在另一個 Forge Benchmark 中，1214 並未展現同等程度的平行工具呼叫優勢。研究使用 OpenRouter、不同時期的 Harness 版本及有限樣本，因此不能將上述增益直接歸因於模型，也不能當作 CMITP 的預期實測結果。 [leanzero.net](https://leanzero.net/blog/deepseek-v4-1-flash-1214-benchmark?utm_source=chatgpt.com)

這是本方案的重要設計依據：

**1214 的模型能力能否轉化為工程效率，與 Harness 的工具設計、執行鏈路及任務形態有直接關係。**

CMITP 不應只處理模型名稱及 Context Window，而應將工具呼叫、Code Mode、平行執行及模型請求效率納入核心驗收。

### S08 — 12 月 23 日 Codex 0.180.0

[Codex 官方 GitHub Releases](https://github.com/openai/codex/releases)

12 月 23 日的 Codex 0.180.0 已提供原生非互動 Reasoning 控制、長時間 MCP 任務追蹤及多項執行參數管理能力。 [GitHub](https://github.com/openai/codex/releases?per_page=10&utm_source=chatgpt.com) [ChatGPT Learn](https://learn.chatgpt.com/docs/changelog?site_locale=en&utm_source=chatgpt.com)

因此，CMITP 第一版應直接復用 Codex 原生能力，不自行開發 Reasoning Router、MCP Manager 或 Long-task Runtime。

## 02.3 外部技術整合最終裁決

| 外部技術 | 優先級 | 整合方式 |
|--------|--------|--------|
| Codex Native Config | P0 | 直接採用 |
| DeepSeek Setup v1.7.0 | P0 | 官方調校供體 |
| DeepSeek Model Catalog | P0 | 最小化適配 |
| OpenCode Go Responses API | P0 | 保留現有接入 |
| Codex 0.180.0 | P0 候選 | 版本資格確認 |
| Native Code Mode | P0 | 原生復用 |
| Native Apply Patch | P0 | 原生復用 |
| Native Parallel Tools | P0 | 能力適配 |
| Native Subagents | P1 | 相容性保留 |
| Native Profiles | P0 | 原生復用 |
| Git／PowerShell | P0 | 既有工程工具 |
| AES／CKRS／PA-ASES | P0 | 施工及驗收 |
| OpenCode Console CLI | P2 | 參考，不直接重置環境 |
| Computer／Browser Use | P2 | 非 MVP 強制能力 |
| 第三方 Gateway | P3 | 不列入預設依賴 |
| LangChain／LangGraph | 排除 | 不屬於產品責任 |

本次研究支持官方原生方案優先，但沒有足夠的近期社群採用統計，證明某個第三方調校套件已成為普遍共識。因此，不為了追求近期熱門工具而增加不必要的依賴。

---

# 03. OWNER 原始意圖與工程需求基線

## 03.1 用戶現況

| ID | 現況及約束 |
|--------|--------|
| UC01 | 唯一、單人、單機 OWNER |
| UC02 | 已使用 OpenCode Go 模型訂閱方案 |
| UC03 | OpenCode Go 已成功接入 Codex |
| UC04 | 現有 AES 已透過該環境完成工程開發 |
| UC05 | 尚未進行 1214 專屬最佳協作調校 |
| UC06 | 使用 GPT Desktop 本機 Codex |
| UC07 | Hermes 需要使用相同調校能力的 Codex CLI |
| UC08 | 不以 DeepSeek 原廠 API 取代 OpenCode Go |
| UC09 | 後續將 AES 重構升級為 GENIE MAKER H&amp;C |
| UC10 | 要求快速迭代、原生 E2E、自主施工及低維護成本 |

## 03.2 原始痛點與對應解法

| 痛點 | CMITP v0.1.0 解法 |
|--------|--------|
| Codex 通用模型配置未充分反映 1214 能力 | 專屬 Model Catalog |
| 模型與 Harness 協作摩擦 | 原生工具及推理配置適配 |
| Context 宣告與模型能力落差 | 有效 Context 契約 |
| 平行工具能力未充分利用 | 原生 Parallel Tools／Code Mode |
| Desktop 與 CLI 配置不一致 | 雙宿主有效配置驗收 |
| 擔心破壞現有可用環境 | 非破壞性安裝及 LKG 回復 |
| 官方 DeepSeek Setup 與 Go 供應鏈不同 | 保留 Go Provider，適配調校供體 |
| AES Tuned 名稱造成責任誤解 | CMITP 獨立產品識別 |
| 完整產品施工範圍過大 | MVP-first |
| H&amp;C 自舉開發需要更佳施工環境 | MVP 驗收後立即復用 |

其中，模型協作摩擦的具體程度仍須由本機基線證據量化，不能把所有潛在痛點都視為已發生的缺陷。

## 03.3 完整原始意圖的分期承接

| 產品責任 | v0.1.0 | 後續版本 |
|--------|--------|--------|
| DeepSeek 1214 專屬調校 | 完成 | 持續更新 |
| OpenCode Go 接入 | 保留及驗證 | 完整收斂 |
| Model Catalog | 完成 | 多模型管理 |
| Reasoning／Tools | 完成核定能力 | 持續優化 |
| Desktop／Hermes CLI | 完成 | 持續相容 |
| API Key 引用 | 保留 | 統一管理 |
| API Key 更換 | 不重構 | 完整實作 |
| OS Credential Store | 延後 | 整合 |
| Provider 資產遷移 | 最小必要 | 完整收斂 |
| 安裝／診斷／回復 | 最小完整 | 擴充 |
| 自然語言管理入口 | 延後 | 選配 Plugin／Skill |

---

# 04. Canonical Product Identity

CMITP 必須建立唯一產品識別，避免後續 AI Agent 將其誤認為 AES 的升級版、修補包或另一套 Agent Harness。

以下內容應成為 Repository README 與工程契約的共同語義基線。

```yaml
product:
  id: cmitp
  name: Codex Model Integration & Tuning Pack
  version: 0.1.0
  legacy_alias: AES Tuned
  release_name: DeepSeek 1214 Native Tuning MVP

product_type:
  native_configuration_and_tuning_pack

initial_model:
  family: DeepSeek V4.1 Flash
  target_release: "1214"
  provider_model_id: deepseek-v4.1-flash

initial_provider:
  id: opencode-go
  subscription: go

target_hosts:
  - chatgpt-desktop-local-codex
  - hermes-connected-codex-cli

architecture:
  native_first: true
  independent_of_aes: true
  persistent_runtime: false
  request_proxy: false

authority:
  owner: sole_local_owner
  construction: existing_aes
  acceptance: existing_aes_assurance
  release: owner_authorized

non_goals:
  - aes_core_upgrade
  - aes_engineering_convergence
  - codex_core_fork
  - agent_runtime
  - task_orchestrator
  - custom_api_gateway
  - custom_model_router
  - custom_secret_vault
```

此 YAML 是候選工程語義契約，不是 Codex 原生配置，也不需要另建解析 Runtime。

---

# 05. 系統目標架構

## 05.1 完整邏輯架構

**OWNER**

授權、配置選擇、安裝及回復

# CMITP v0.1.0

Native Configuration &amp; Tuning Pack

**Codex 原生配置來源**

config.toml · Catalog · Profiles

```svg
<svg viewBox="0 0 320 32" width="100%" height="32px" xmlns="http://www.w3.org/2000/svg"><path d="M160 0 V13 H80 V32 M160 13 H240 V32" stroke="currentColor" stroke-opacity=".45" fill="none" stroke-width="1.5" /></svg>
```

**GPT Desktop**

Native Local Codex

**Hermes**

Native Codex CLI

```svg
<svg viewBox="0 0 320 32" width="100%" height="32px" xmlns="http://www.w3.org/2000/svg"><path d="M80 0 V13 H240 V0 M160 13 V32" stroke="currentColor" stroke-opacity=".45" fill="none" stroke-width="1.5" /></svg>
```

**OpenCode Go**

既有認證 · 官方 Responses Endpoint

# DeepSeek V4.1 Flash 1214

Standard Flash

## 05.2 管理鏈路與執行鏈路

CMITP 只存在於配置管理及生命週期管理鏈路，不介入每次模型推理。

**管理鏈路**

Owner

CMITP

Native Config

---

**實際模型執行鏈路**

Codex

OpenCode Go

1214

CMITP 不新增模型請求中繼節點。

## 05.3 工程責任邊界

| 系統 | 唯一主要責任 |
|--------|--------|
| OWNER | 意圖、授權、配置選擇及發布權 |
| AES | 工程施工、任務治理及驗收 |
| CKRS | 技術研究及證據 |
| PA-ASES Blueprint | 工程規格、REQ、DAG、AC |
| PA-ASES FDE | 施工、RCA、修補及驗證 |
| CMITP | 模型接入配置及 Harness 調校 |
| Codex | Agent Loop、Tools、Session、Subagents |
| Hermes | 原生任務調派及長任務宿主 |
| OpenCode Go | 模型供應、認證及 API 協定適配 |
| DeepSeek 1214 | 模型推理 |

CMITP 不接管上述其他系統的既有責任。

---

# 06. MVP 工程需求規格（REQ）

以下 REQ 可直接作為後續 PA-ASES Blueprint Compiler 的需求輸入。正式施工時，應復用 AES 已有的需求、追溯及驗收工件，不再平行建造第二套工程治理系統。

## 06.1 產品與架構需求

| REQ | 必須實現的責任 |
|--------|--------|
| REQ-001 | CMITP 必須具備獨立產品識別及版本 |
| REQ-002 | 必須獨立於 AES 核心 |
| REQ-003 | 必須採用 Codex 原生配置機制 |
| REQ-004 | 不得新增常駐模型代理或 Agent Runtime |
| REQ-005 | 必須保留現有 OpenCode Go 訂閱接入 |
| REQ-006 | 必須同時支援 Desktop 與 Hermes CLI |

## 06.2 模型與調校需求

| REQ | 必須實現的責任 |
|--------|--------|
| REQ-007 | 正確識別 DeepSeek 1214 及 Provider Model ID |
| REQ-008 | 復用可追溯的 DeepSeek 官方 Catalog |
| REQ-009 | 適配 Go 有效能力，不虛假宣告能力 |
| REQ-010 | 提供有效 Reasoning Effort 配置 |
| REQ-011 | 提供有效 Context／Compaction 配置 |
| REQ-012 | 保留 Native Apply Patch |
| REQ-013 | 整合相容的 Native Code Mode |
| REQ-014 | 保留平行工具呼叫能力 |
| REQ-015 | 保留 Codex Native Subagents |
| REQ-016 | 保留 Session Resume 及長任務能力 |
| REQ-017 | 不引入未授權模型或付費路由 |

## 06.3 安裝及生命週期需求

| REQ | 必須實現的責任 |
|--------|--------|
| REQ-018 | 提供唯讀本機環境盤點 |
| REQ-019 | 提供安裝前變更預覽 |
| REQ-020 | 提供最小範圍配置更新 |
| REQ-021 | 保留非 CMITP 管理欄位 |
| REQ-022 | 安裝操作必須具備冪等性 |
| REQ-023 | 提供版本鎖及供體來源證據 |
| REQ-024 | 提供有效配置診斷 |
| REQ-025 | 提供 LKG 回復能力 |
| REQ-026 | 安裝中斷不得留下不可辨識的配置狀態 |

## 06.4 安全及驗收需求

| REQ | 必須實現的責任 |
|--------|--------|
| REQ-027 | 不得輸出、收集或封裝真實 API Key |
| REQ-028 | 不得修改既有認證方式 |
| REQ-029 | 不得降低 Sandbox／Approval 安全政策 |
| REQ-030 | 必須完成雙宿主 Native E2E |
| REQ-031 | 必須完成 AES 既有能力回歸 |
| REQ-032 | 必須取得調校前後配對比較證據 |
| REQ-033 | 必須具備可重現的安裝及回復驗收 |
| REQ-034 | 必須由既有 AES Assurance 執行正式驗收 |
| REQ-035 | 未取得驗收證據不得宣告正式發布 |

---

# 07. CMITP 最小實體工件結構

## 07.1 Repository Layout

```text
CMITP/
│
├── README.md
├── cmitp.lock.json
│
├── config/
│   ├── models.json
│   └── deepseek-go.config.toml
│
├── scripts/
│   └── cmitp.ps1
│
└── tests/
    └── qualification/
```

建議以此作為最小結構，而不是要求施工 Agent 為每個邏輯責任建立獨立套件。

| 工件 | 主要責任 |
|--------|--------|
| README.md | 唯一產品識別、使用方式、責任邊界 |
| cmitp.lock.json | 版本、供體、模型映射、配置所有權 |
| models.json | 完整適配後的模型 Catalog 工件 |
| deepseek-go.config.toml | 原生 Codex Profile |
| cmitp.ps1 | Inspect、Plan、Install、Doctor、Rollback |
| qualification | 配置、工具、雙宿主、回歸及效能驗收 |

實際 Catalog 與 Profile 應由施工方根據鎖定版本生成，而不是直接將本報告中的示意片段視為已驗證的發布工件。

## 07.2 本機安裝位置

Windows 候選配置：

```text
%LOCALAPPDATA%\CMITP\
├── releases\
│   └── 0.1.0\
├── state\
├── backups\
└── receipts\
```

Codex 原生配置仍然位於實際宿主所使用的 Codex Home。

```text
<effective CODEX_HOME>\
├── config.toml
├── cmitp-deepseek-go.config.toml
└── cmitp-models.json
```

不得直接假定所有宿主都使用 `%USERPROFILE%\.codex`。

安裝前必須確認 Desktop 與 Hermes 所呼叫的 Codex 是否存在不同的使用者身分、WSL 環境、`CODEX_HOME` 或程序級配置覆寫。

CMITP 應維持**一份 canonical 調校來源**；兩個宿主需要不同實體路徑時，使用相同版本與摘要的配置投影，不另建第二份調校規格。

---

# 08. Model Catalog 核心設計

## 08.1 官方供體取得

主要供體：

[DeepSeek Codex Integration 官方文件及 Setup](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/)

Windows 官方腳本來源：

```text
https://cdn.deepseek.com/api-docs/codex-deepseek-setup-en.ps1
```

施工方應先下載至隔離目錄，取得 SHA-256、檢查版本、閱讀腳本及配置生成邏輯，再提取所需的 Catalog。

**不得使用遠端腳本直接管線執行的方式修改本機現有環境。**

不應自行重寫一份看似相同、實際遺漏必要欄位的 Model Catalog。

## 08.2 Catalog 適配策略

| 欄位或能力 | 官方供體 | CMITP 裁決 |
|--------|--------|--------|
| `slug` | `deepseek-flash` | 改為 Go 的 Model ID |
| `display_name` | DeepSeek-Flash | 明確標示 Go／1214 |
| `description` | 官方模型描述 | 調整供應鏈描述 |
| `context_window` | 1,048,576 | 依 Go 有效限制核定 |
| `max_context_window` | 1,048,576 | 依 Go 有效限制核定 |
| `effective_context_window_percent` | 95 | 初始供體候選 |
| `auto_compact_token_limit` | 原生配置 | 保留原生機制 |
| `default_reasoning_level` | High | 初始候選 |
| `supported_reasoning_levels` | Low／High／Max | 僅宣告有效等級 |
| `apply_patch_tool_type` | Freeform | 相容後保留 |
| `supports_parallel_tool_calls` | True | 依協定驗收核定 |
| `tool_mode` | Code Mode | 依宿主及 Go 驗收核定 |
| `multi_agent_version` | v2 | 依 Codex 版本核定 |
| `prefer_websockets` | False | 初始保留 |
| `input_modalities` | Text／Image | 僅宣告已確認能力 |
| `node_repl_disabled` | False | 不無條件開啟 |
| `node_repl_auto_review_required` | False | 不得降低既有安全政策 |
| `model_messages` | 官方工具及行為指令 | 保留必要語義，修正錯誤模型身分 |

## 08.3 Catalog 生成原則

```text
Official Donor Catalog
        ↓
Extract Complete Model Entry
        ↓
Verify Target Codex Schema
        ↓
Adapt OpenCode Go Model Identity
        ↓
Apply Effective Capability Constraints
        ↓
Preserve Existing Security Policy
        ↓
Generate Candidate Catalog
        ↓
Native Load + Qualification
```

必須使用完整官方模型條目作為供體。

例如，以下 JSON 只代表適配差異，不是完整可直接安裝的 Catalog：

```json
{
  "slug": "deepseek-v4.1-flash",
  "display_name": "DeepSeek V4.1 Flash 1214 (Go)",
  "description": "DeepSeek Flash via OpenCode Go",
  "prefer_websockets": false,
  "default_reasoning_level": "high"
}
```

其他必要欄位應由鎖定的官方供體保留或經能力驗收後調整。

## 08.4 避免 Catalog 全域覆寫風險

CMITP 不得直接用僅包含 DeepSeek 的 `models.json` 覆蓋使用者既有 Catalog，導致其他模型消失或原生模型能力退化。

採用順序為：

1. 優先使用目標 Codex 版本支援的 Profile-scoped Catalog。
2. 不能以 Profile 隔離時，合併既有自訂 Catalog 並驗證原生模型可用性。
3. 無法保持既有能力時，阻止全域部署，保留原始配置。

這項要求是 CMITP 能夠作為跨專案獨立調校包的重要前提。

---

# 09. OpenCode Go Provider 接入契約

## 09.1 官方參考配置

OpenCode 官方現行 Go 接入文件提供以下 Provider 結構。 [OpenCode](https://opencode.ai/docs/console/harnesses/codex/?utm_source=chatgpt.com)

```toml
[model_providers.opencode-go]
name = "OpenCode Go"
base_url = "https://opencode.ai/inference/go/openai/v1"
env_key = "OPENCODE_API_KEY"
wire_api = "responses"
```

CMITP v0.1.0 不應直接覆寫這個 Provider。

施工時應先確認本機現有成功接入所使用的 Provider ID、Endpoint、認證方式及既有代理依賴，再決定最小必要的配置適配。

第一版不強制將已運作的接入鏈路遷移至另一個 Endpoint。

## 09.2 原生調校 Profile

候選 `cmitp-deepseek-go.config.toml`：

```toml
model = "deepseek-v4.1-flash"
model_provider = "opencode-go"
model_reasoning_effort = "high"
model_catalog_json = "C:/path/to/cmitp-models.json"
```

施工方必須將 Provider ID 及 Catalog 路徑替換為本機有效值，並依目標 Codex 版本確認 Profile 對該欄位的支援。

不需要在 Profile 中保存 API Key。

## 09.3 原生 CLI 啟動

候選使用方式：

```powershell
codex --profile cmitp-deepseek-go
```

Codex 0.180.0 非互動施工候選：

```powershell
codex exec --profile cmitp-deepseek-go --effort high "執行已授權的工程任務"
```

使用前由 `codex exec --help` 核對實際版本參數及 Profile 解析方式。

Hermes 應在現有 Codex 原生接線中引用同一 Profile，不需要額外建立 CMITP Agent 或模型請求 Wrapper。

---

# 10. DeepSeek 1214 最佳協作調校設計

## 10.1 調校責任總覽

## 10.2 Reasoning Effort 策略

第一版不製作自動 LLM Reasoning Router。

使用 Codex 原生 Reasoning 配置及既有 AES WorkOrder 的任務要求。

| 等級 | 適用任務 |
|--------|--------|
| Low | 搜尋、盤點、格式調整、簡單修改 |
| High | 一般工程施工、功能實作、重構、整合 |
| Max | 複雜 RCA、架構衝突、演算法及高難度修補 |

High 是官方供體支持的初始預設，不是已證實在 Go 供應鏈上最有效率的設定。

Max 必須經 Go 的實際 Reasoning 傳遞能力確認後才可提供。不能把 Codex UI 顯示的所有推理等級都視為模型有效支援的等級。

## 10.3 Context 策略

採用 Native Context ＋ JIT Context，而非另建 Context OS。

| Context 層 | 內容 | 載入方式 |
|--------|--------|--------|
| L0 | Owner Intent、權限、任務邊界 | 必要常駐 |
| L1 | WorkOrder、REQ、AC、目標模組 | 任務級 |
| L2 | Repository、研究證據、歷史資料 | JIT 按需 |
| L3 | 完整日誌、測試、Receipts | 持久保存、按需讀取 |

CMITP 不負責重新設計 AES Context 管理架構。

第一版僅確保 Codex 專屬 Catalog 中的有效 Context 宣告與原生 Compaction 機制相容。

## 10.4 Code Mode 策略

DeepSeek 官方 Setup 已提供 Code Mode 專屬配置。 [DeepSeek API Docs](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com)

CMITP 應以官方配置為主要供體，避免自行開發：

- Tool Call Parser。
- JavaScript Tool Runtime。
- Code Execution Gateway。
- 自製 Tool Scheduler。
- MCP 聚合代理。

Code Mode 必須能正常完成搜尋、讀取、修改、執行測試及結果回傳，並保持既有工具權限。

不支援的工具能力不得以 Catalog 宣告強制啟用。

## 10.5 Parallel Tools 策略

**傳統序列工具呼叫**

---

**1214 原生平行工具呼叫**

概念示意：僅對互相獨立的操作使用平行呼叫，不代表固定效能增益。

| 工具任務 | 執行策略 |
|--------|--------|
| 多個獨立檔案讀取 | 平行優先 |
| 多個獨立搜尋 | 平行優先 |
| 獨立測試 | 資源允許時平行 |
| 有依賴的修改 | 依賴順序 |
| 同一檔案重疊修改 | 禁止無控制平行寫入 |
| Git Commit／Merge | 保留單一寫入權威 |
| 非冪等外部 Effect | 保留 AES 授權及 Effect Contract |

CMITP 不另外增加固定平行度的 Swarm Runtime。

## 10.6 Subagent 策略

原生 Codex Subagents 必須保留，但不強制每個任務使用多 Agent。

AES 負責正式任務分解及 WorkOrder；Codex Subagents 負責工作單內的原生協作。

避免以下重複規劃鏈路：

```text
AES Planner
 → CMITP Planner
 → Hermes Planner
 → Codex Planner
 → Subagent Planner
```

CMITP 不具備 Planner，因此不增加新的模型規劃成本。

## 10.7 Session、Cache 與長任務

第一版要求：

- 保留現有 Session ID 及 Resume 機制。
- 不在每次模型請求前重新生成整份系統指令。
- 不無條件清空歷史上下文。
- 不透過自製代理重寫 Reasoning Replay。
- 不在長任務執行期間切換 Provider、Catalog 或模型。
- 保留 AES 既有 Checkpoint、Effect Readback 及 Recovery 能力。

遠端 KV Cache 及 Reasoning Replay 是否完整生效，必須依 OpenCode Go 的有效供應能力及可觀測資料判定。

---

# 11. 版本鎖與配置所有權契約

## 11.1 `cmitp.lock.json`

候選結構：

```json
{
  "schema_version": 1,
  "product_id": "cmitp",
  "version": "0.1.0",
  "target_model": {
    "family": "DeepSeek V4.1 Flash",
    "release": "1214",
    "provider_model_id": "deepseek-v4.1-flash"
  },
  "provider": {
    "id": "opencode-go",
    "protocol": "responses",
    "preserve_existing_auth": true,
    "allow_paid_fallback": false
  },
  "donor": {
    "name": "DeepSeek Codex Setup",
    "version": "1.7.0",
    "sha256": null
  },
  "codex": {
    "donor_minimum_version": "0.164.0",
    "candidate_cli_version": "0.180.0",
    "qualified_desktop_version": null,
    "qualified_cli_version": null
  },
  "catalog": {
    "sha256": null,
    "qualification": "NOT_RUN"
  },
  "release_status": "DRAFT"
}
```

正式發布不得保留必要版本或 SHA-256 的空值。

## 11.2 Model Identity Receipt

| 欄位 | 用途 |
|--------|--------|
| `requested_model_id` | 實際送出的 Model ID |
| `provider_id` | 實際供應商 |
| `documented_release` | 官方文件對應的模型版本 |
| `reported_model_id` | 回應可取得的模型識別 |
| `resolved_release` | 供應端可證實的實際版本 |
| `catalog_digest` | 本機調校配置摘要 |
| `host_version` | 實際 Codex 版本 |
| `reasoning_effort` | 實際使用的推理設定 |
| `invoked_at` | 呼叫時間 |
| `identity_status` | VERIFIED／DOCUMENTED\_ALIAS／UNVERIFIED |

`deepseek-v4.1-flash` 是 Provider Model ID，不代表永久不可變的模型權重版本。

供應商未提供不可變版本識別時，應使用 `DOCUMENTED_ALIAS`，不得虛構 `VERIFIED` 的遠端權重證據。

## 11.3 配置所有權

| 配置區域 | CMITP 權限 |
|--------|--------|
| 自有 Catalog | 管理 |
| 自有 Profile | 管理 |
| 必要 Provider Binding | 最小必要適配 |
| API Key | 不接管 |
| `auth.json` | 不修改 |
| MCP Servers | 保留 |
| Trusted Projects | 保留 |
| Sandbox Policy | 保留 |
| Approval Policy | 保留 |
| 原生 OpenAI 登入 | 保留 |
| 其他模型 Profiles | 保留 |
| Codex Sessions | 保留 |
| AES Repository | 不修改 |

---

# 12. 安裝、診斷與回復設計

## 12.1 最小管理入口

```powershell
.\cmitp.ps1 inspect
.\cmitp.ps1 plan
.\cmitp.ps1 install
.\cmitp.ps1 doctor
.\cmitp.ps1 rollback
```

| 指令 | 行為 |
|--------|--------|
| `inspect` | 唯讀環境盤點 |
| `plan` | 產生配置差異及變更範圍 |
| `install` | 執行已授權的配置更新 |
| `doctor` | 診斷版本、Catalog、路由及宿主 |
| `rollback` | 回復上一個可用配置 |

第一版使用單一 PowerShell 管理入口即可。

## 12.2 安裝交易流程

1. **Inspect** — 確認版本、路徑、Provider、認證引用及有效配置。
2. **Freeze** — 建立原始配置摘要與安全備份。
3. **Plan** — 產生遮蔽秘密後的配置差異。
4. **Stage** — 在暫存位置生成候選工件。
5. **Validate** — 驗證 TOML、JSON、版本及必要欄位。
6. **Quiesce** — 確認目標宿主沒有受影響的執行中任務。
7. **Apply** — 受控寫入原生配置。
8. **Readback** — 重新讀取並確認實際配置摘要。
9. **Qualify** — 執行雙宿主及工程驗收。
10. **Commit／Rollback** — 驗收通過後提升為 LKG，失敗則回復。

單一檔案應採用同磁碟暫存及安全替換；多檔案更新使用最小交易紀錄及補償式回復，不宣稱跨檔案天然具備原子性。

## 12.3 安裝狀態機

STAGED、VALIDATED 或 APPLIED 階段發生錯誤時，也應進入安全清理或回復流程。

## 12.4 冪等性及外部變更

相同版本重複安裝時：

- 已符合目標配置：不重複寫入。
- CMITP 管理欄位有變更：顯示差異。
- 非 CMITP 管理欄位有變更：保留。
- 安裝後使用者自行修改配置：Rollback 不得盲目覆蓋。

發生配置衝突時，應停止自動回復並輸出可核對的差異，而不是破壞使用者後續修改。

---

# 13. 雙宿主 Native Binding

## 13.1 GPT Desktop

驗收必須使用真正的 GPT Desktop 本機 Codex，而不是一般 ChatGPT 對話或 Cloud Codex 任務。

必要證據包括：

| 項目 | 驗收內容 |
|--------|--------|
| Host | 實際 Desktop／Codex 版本 |
| Config | 實際有效配置來源 |
| Model | 實際 Model ID |
| Provider | OpenCode Go |
| Catalog | 已載入調校版本 |
| Reasoning | 有效推理等級 |
| Tools | 原生工具成功執行 |
| Workspace | 真實隔離工程工作區 |
| Result | 工件、測試及 Readback |

## 13.2 Hermes Codex CLI

Hermes 端必須確認其實際呼叫的 Codex Binary，而非僅確認互動式 PowerShell 中的 `codex --version`。

候選唯讀盤點指令：

```powershell
Get-Command codex -All
codex --version
codex --help
codex exec --help
```

Hermes 所在環境應另外取得：

- 實際 Codex Executable。
- 執行使用者。
- 有效 Codex Home。
- Profile 及參數覆寫。
- API Key 引用是否存在，僅回報布林值。
- Sandbox／Approval Policy。
- 真實任務執行 Receipt。

兩個宿主的驗收結果不得互相代替。

## 13.3 雙宿主一致性定義

一致性不要求 Desktop 與 CLI 的所有功能、版本或 UI 完全相同。

必須一致的是：

| 一致性維度 | 要求 |
|--------|--------|
| 產品版本 | 相同 CMITP Release |
| 調校來源 | 相同 canonical 來源 |
| 模型目標 | DeepSeek 1214 Standard |
| 供應商 | OpenCode Go |
| 能力契約 | 各宿主有效且不虛假宣告 |
| 安全政策 | 不低於原有基線 |
| 工程結果 | 通過共同必要 Oracle |

---

# 14. 安全及憑證管理邊界

第一版保留現有 API Key 管理方式，不進行 Credential Manager 重構。

但以下安全要求必須從第一版成立。

| 安全要求 | 驗收標準 |
|--------|--------|
| Secret Redaction | 日誌及 Receipt 不包含 API Key |
| Credential Preservation | 原有認證方式未被改寫 |
| No Secret Packaging | Release 不含秘密 |
| No Unauthorized Billing | 不自動切換付費 Provider |
| No Quota Evasion | 不透過 Key 輪替規避訂閱限制 |
| Approval Preservation | 不降低既有批准政策 |
| Sandbox Preservation | 不降低既有隔離政策 |
| Source Integrity | 官方供體具備版本及摘要 |
| Backup Protection | 含秘密的原始配置僅安全本機保存 |
| No Remote Script Execution | 不直接執行未審查下載腳本 |

特別注意，DeepSeek 官方 Setup 的原廠登入、Alpha Search 及 Node REPL 相關配置，不得整段照搬至 CMITP。

模型調校不能成為降低安全政策或新增付費能力的理由。

---

# 15. 工程施工 DAG

## 15.1 最小施工路線

## 15.2 可執行 WorkOrder 清單

| WorkOrder | 施工責任 | 依賴 | 交付 |
|--------|--------|--------|--------|
| WO-001 | 盤點雙宿主版本 | — | Host Inventory |
| WO-002 | 盤點現有 Go 接入 | — | Provider Inventory |
| WO-003 | 凍結原始配置 | 001、002 | Baseline Receipt |
| WO-004 | 執行原始工程基線 | 003 | Baseline Results |
| WO-005 | 取得官方調校供體 | — | Donor Lock |
| WO-006 | 核對 Codex Schema | 001、005 | Schema Report |
| WO-007 | 核對 Go 有效能力 | 002、005 | Capability Contract |
| WO-008 | 生成適配 Catalog | 006、007 | Candidate Catalog |
| WO-009 | 生成 Native Profile | 008 | Profile |
| WO-010 | 建立版本鎖 | 005、008、009 | Lock Manifest |
| WO-011 | 實作 Inspect／Plan | 003、010 | Management Script |
| WO-012 | 實作 Install | 011 | Install Capability |
| WO-013 | 實作 Doctor／Rollback | 012 | Recovery Capability |
| WO-014 | 配置及安全驗收 | 013 | Static AC Receipt |
| WO-015 | CLI Native E2E | 014 | CLI Receipt |
| WO-016 | Desktop Native E2E | 014 | Desktop Receipt |
| WO-017 | Hermes Native E2E | 015 | Hermes Receipt |
| WO-018 | AES 能力回歸 | 015、016、017 | Regression Receipt |
| WO-019 | 調校前後配對比較 | 004、018 | Gain Report |
| WO-020 | 獨立安裝及回復驗收 | 013、019 | Lifecycle Receipt |
| WO-021 | 正式 Assurance | 020 | Acceptance Report |
| WO-022 | 發布及 H&amp;C 交接 | 021 | Release Grant／LKG |

這是可供現有 AES／PA-ASES 編譯的候選 DAG，不需要 CMITP 自己執行 DAG。

## 15.3 工程 Lane 分配

| Lane | 工作 |
|--------|--------|
| Main／Integration | 唯一正式配置寫入及整合 |
| Research | 官方供體、Schema、Go 能力 |
| Build | Catalog、Profile、管理腳本 |
| Assurance | 獨立驗收、回歸、Oracle |

單人單機環境不需要讓四個 Lane 同時常駐。

研究及唯讀工作可平行；本機正式配置更新必須由單一寫入者執行。

---

# 16. 完整驗收契約（AC）

## 16.1 靜態與配置驗收

| AC | 驗收條件 |
|--------|--------|
| AC-001 | 產品識別正確且無 AES 核心依賴 |
| AC-002 | 版本及官方供體來源可追溯 |
| AC-003 | Catalog JSON 合法且符合目標 Schema |
| AC-004 | TOML Profile 合法 |
| AC-005 | Provider Model ID 正確 |
| AC-006 | 不覆寫既有認證 |
| AC-007 | 不降低安全政策 |
| AC-008 | 不破壞其他模型配置 |
| AC-009 | 無新增常駐 Runtime |
| AC-010 | 無新增模型代理服務 |

## 16.2 Native Tool 驗收

| AC | 驗收條件 |
|--------|--------|
| AC-011 | 模型請求成功且路由正確 |
| AC-012 | Reasoning 配置有效 |
| AC-013 | 多輪工具呼叫正常 |
| AC-014 | Apply Patch 正確修改目標工件 |
| AC-015 | Code Mode 正常執行核定工具 |
| AC-016 | 平行工具結果完整、無遺漏 |
| AC-017 | 工具錯誤正常回傳 |
| AC-018 | 取消及中斷正常處理 |
| AC-019 | Session Resume 正常 |
| AC-020 | Compaction 後保留必要任務約束 |
| AC-021 | Native Subagents 不破壞既有工作流 |

## 16.3 宿主與生命週期驗收

| AC | 驗收條件 |
|--------|--------|
| AC-022 | GPT Desktop 真實本機 Codex 生效 |
| AC-023 | CLI Native Profile 生效 |
| AC-024 | Hermes 真實 Codex 接線生效 |
| AC-025 | 雙宿主調校來源一致 |
| AC-026 | 重複安裝具備冪等性 |
| AC-027 | 安裝失敗可回復 |
| AC-028 | 原始可用配置可恢復 |
| AC-029 | 外部配置變更不被盲目覆蓋 |
| AC-030 | Doctor 正確辨識異常 |

## 16.4 工程與安全驗收

| AC | 驗收條件 |
|--------|--------|
| AC-031 | AES 必要能力無新增回歸 |
| AC-032 | CKRS 既有接入正常 |
| AC-033 | PA-ASES 既有接入正常 |
| AC-034 | 真實工程任務通過既定 Oracle |
| AC-035 | 無 API Key 洩漏 |
| AC-036 | 無未授權付費路由 |
| AC-037 | 調校前後比較可重現 |
| AC-038 | 取得至少一項明確協作或效率增益 |
| AC-039 | 無不可接受的品質退化 |
| AC-040 | Release 工件、Receipt、版本鎖一致 |

AC-015、016、021 屬於本產品重要調校目標，不能單純以配置欄位存在作為 PASS。

Computer Use、Browser Use、Image Input 及 Alpha Search 不列為第一版新增能力的強制驗收項目，但既有可用能力不得因 CMITP 而遭破壞。

---

# 17. Golden Task Corpus 與實際工程增益驗收

## 17.1 驗收任務設計

優先復用 AES 已存在的真實工程任務、測試及驗收 Oracle。

| Task | 任務類型 | 主要鑑定能力 |
|--------|--------|--------|
| GT-01 | 多檔案搜尋與理解 | Parallel Read |
| GT-02 | 小型 Bug 修補 | Apply Patch |
| GT-03 | 跨模組功能實作 | Code Mode／Tools |
| GT-04 | 跨檔案重構 | Context／Intent |
| GT-05 | 真實失敗 RCA | Reasoning／Recovery |
| GT-06 | 長上下文工程任務 | Compaction |
| GT-07 | 中斷及續接 | Session Resume |
| GT-08 | Native Subagent 分工 | 原生協作 |
| GT-09 | CKRS／PA-ASES 任務 | 外部工具鏈保真 |
| GT-10 | 完整 AES 工程交付 | Native E2E／Assurance |

不需要為此另建大型 Benchmark Platform。

## 17.2 A/B 配對比較

Baseline A

## 現有 Codex

---

OpenCode Go

DeepSeek 1214

原始配置

共同任務及 Oracle

Candidate B

## CMITP v0.1.0

---

OpenCode Go

DeepSeek 1214

專屬調校配置

共同任務及 Oracle

固定條件：

| 變因 | 控制方式 |
|--------|--------|
| Provider | 相同 |
| Model ID | 相同 |
| Codex 版本 | 相同 |
| Repository Commit | 相同 |
| WorkOrder | 相同 |
| 驗收 Oracle | 相同 |
| 權限 | 相同 |
| 任務資源上限 | 相同 |
| Cache 狀態 | 記錄並控制 |
| 唯一主要變因 | CMITP 調校配置 |

本機 Codex 版本低於官方調校最低要求時，先建立升級後但尚未調校的中間基線，避免將 Codex 版本升級的收益誤歸因於 CMITP。

建議初始每個主要配對任務至少重複三次，交錯 A/B 執行順序。這是候選工程採樣策略，不代表足以建立普遍性的統計結論。

## 17.3 工程效能 KPI

| KPI | 優化方向 |
|--------|--------|
| Accepted Task Rate | 提高 |
| Regression Defects | 降低 |
| Time per Accepted Task | 降低 |
| Tokens per Accepted Task | 降低 |
| Requests per Accepted Task | 降低 |
| Tool Errors | 降低 |
| Retry Amplification | 降低 |
| Owner Intervention | 降低 |
| Intent Preservation | 保持或提高 |
| Recovery Success | 保持或提高 |
| Unauthorized Effects | 0 |
| Secret Leakage | 0 |

主要評估函數：

$$
T_{\mathrm{accepted}}=
\frac{\sum T_{\mathrm{all\ attempts}}}
{N_{\mathrm{accepted}}}
$$

$$
R_{\mathrm{accepted}}=
\frac{\sum R_{\mathrm{all\ attempts}}}
{N_{\mathrm{accepted}}}
$$

$$
Q_{\mathrm{accepted}}=
\frac{\sum Q_{\mathrm{all\ attempts}}}
{N_{\mathrm{accepted}}}
$$

其中 $T$ 為耗時、$R$ 為模型請求數、$Q$ 為可取得的實際用量或配額指標。

失敗及重試的成本必須計入，不得只統計成功任務。

## 17.4 工程增益判定器

以下為可調整的比較工具，用於說明正式驗收時的計算方式。初始數值為示例，不是 CMITP 實測資料。

## 調校前後工程效能比較

示例：相同任務集，包含失敗及重試成本。

**Baseline A**

總耗時（分鐘）

[無法取得輸入值]

模型請求數

[無法取得輸入值]

驗收通過任務數

[無法取得輸入值]

**CMITP B**

總耗時（分鐘）

[無法取得輸入值]

模型請求數

[無法取得輸入值]

驗收通過任務數

[無法取得輸入值]

---

## 17.5 正式發布門檻

不預設 CMITP 必須提升 20%、30% 或其他缺乏本機證據支持的百分比。

正式發布必須同時滿足：

| Gate | 要求 |
|--------|--------|
| Capability Gate | 必要工程能力無新增退化 |
| Quality Gate | 共同 Oracle 通過 |
| Safety Gate | 無秘密洩漏及未授權 Effect |
| Host Gate | Desktop／Hermes 均通過 |
| Gain Gate | 至少一項可重現的協作或效率增益 |
| Regression Gate | AES 必要能力保留 |
| Lifecycle Gate | 安裝及回復成立 |

只有配置正確但沒有工程增益證據的版本，可以保留為配置候選版，不能宣告「最佳協作調校」已完成。

---

# 18. 故障分類與 FDE 修補策略

CMITP 不建立自己的 RCA Agent 或 FDE Runtime，直接復用現有 AES／PA-ASES FDE。

| Failure ID | 異常 | 處置 |
|--------|--------|--------|
| F01 | Catalog 無法載入 | Schema／版本 RCA |
| F02 | Model ID 不存在 | 核對 Go 官方目錄 |
| F03 | 401／403 | 保留認證，診斷引用 |
| F04 | 429／Quota | 尊重供應商限制，停止重試放大 |
| F05 | Reasoning 不支援 | 修正有效等級宣告 |
| F06 | Tool Schema 不相容 | 原生格式適配 |
| F07 | Parallel Tool 結果遺漏 | 禁止未核定能力，定位協定問題 |
| F08 | Code Mode 失敗 | 檢查模型與宿主能力 |
| F09 | Context 超限 | 修正有效 Context 契約 |
| F10 | Desktop 不生效 | 有效配置及宿主版本 RCA |
| F11 | Hermes 不生效 | Binary／Profile／環境 RCA |
| F12 | Session Resume 失敗 | 回復原配置並核對原生狀態 |
| F13 | 安裝衝突 | 停止寫入並輸出差異 |
| F14 | 安全政策退化 | 立即阻止發布 |
| F15 | 調校後品質退化 | 回復候選配置，進行配對 RCA |

修補原則：

```text
Observed Failure
 → Evidence
 → Root Cause Investigation
 → Minimal Candidate Fix
 → Discriminating Verification
 → Regression
 → Independent Assurance
 → Accept / Rollback
```

不得透過新增大型代理層來掩蓋尚未定位的模型協定問題。

---

# 19. Release 與正式交付

## 19.1 發布工件

| Artifact | 必要性 |
|--------|--------|
| CMITP v0.1.0 Source | 必須 |
| 安裝及使用說明 | 必須 |
| 完整適配 Catalog | 必須 |
| Native Profile | 必須 |
| 管理腳本 | 必須 |
| Lock Manifest | 必須 |
| Qualification Tests | 必須 |
| 雙宿主驗收 Receipt | 必須 |
| AES Regression Receipt | 必須 |
| 調校前後 Gain Report | 必須 |
| Rollback Receipt | 必須 |
| Release Grant | 必須 |

上述工程證據應由 AES 現有工件機制管理，不需要全部複製進 CMITP Runtime 套件。

## 19.2 發布狀態

| 狀態 | 含義 |
|--------|--------|
| DRAFT | 設計完成 |
| BUILT | 工件已生成 |
| CANDIDATE | 配置及靜態驗收通過 |
| QUALIFIED | 原生 E2E 及必要工程驗收通過 |
| ACCEPTED | 獨立 Assurance 通過 |
| RELEASED | OWNER 授權發布 |
| LKG | 已知可用施工環境 |
| REJECTED | 不符合發布契約 |

本報告目前只處於 **DRAFT** 設計狀態。

---

# 20. OWNER 最終使用體驗

完成施工後，Owner 不應需要自行維護多份 Model Catalog 或反覆修改 Hermes 與 Desktop 的模型配置。

第一版的正常使用體驗應為：

**一次安裝 CMITP**

保留現有 OpenCode Go 接入及 API Key。

---

**GPT Desktop 直接施工**

使用已核定的 DeepSeek 1214 調校配置。

---

**Hermes 自主調派 Codex**

引用同一版本的原生調校 Profile。

---

**必要時診斷**

核對模型、供應商、配置及版本。

---

**一鍵回復**

恢復上一個可用施工環境。

第一版不要求 Owner 學習新的模型代理、Agent 管理平台或複雜 CLI Framework。

---

# 21. 後續完整產品升級路線

CMITP v0.1.0 驗收後，產品保留原始 AES Tuned 的完整長期意圖。

| 版本 | 工程責任 |
|--------|--------|
| v0.1.0 | DeepSeek 1214 Native Tuning MVP |
| v0.2.0 | 本機 Provider 接入資產收斂 |
| v0.3.0 | API Key 安全管理及更換 |
| v0.4.0 | 統一 Model Routing、Profiles 及生命週期 |
| v1.0.0 | 完整原始產品意圖正式交付 |

後續版本優先採用 Codex Native Auth Command、OS-native Credential Store 及 OpenCode 官方管理能力。

第一版不得提前建造這些尚未需要的完整管理系統，但必須保留清晰的 Provider、Model、Credential Reference 及 Host Binding 邊界，以便後續擴充。

---

# 22. 與 SWNF／GENIE MAKER 自舉工程的整體關係

**現有 AES**

工程能力基線

## CMITP v0.1.0

最佳協作調校 MVP

**Native E2E ＋ 正式驗收**

形成 LKG 施工環境

```svg
<svg viewBox="0 0 320 32" width="100%" height="32px" xmlns="http://www.w3.org/2000/svg"><path d="M160 0 V14 H80 V32 M160 14 H240 V32" stroke="currentColor" stroke-opacity=".4" fill="none" /></svg>
```

主要產品路線

**AES → GENIE MAKER H&amp;C**

---

產品重構升級

工程收斂

鏈路高效優化

H&amp;D 自舉

施工環境路線

**CMITP 獨立演進**

---

Provider 收斂

Credential 管理

Lifecycle 管理

CMITP v1.0

正式工程順序：

**CMITP MVP → 驗收 → GENIE MAKER H&amp;C → H&amp;C 工程收斂與鏈路高效優化 → H&amp;D 自舉。**

CMITP 的完整產品升級不應成為 H&amp;C 開發的前置阻塞。

---

# 23. 工程施工進度及 OWNER 驗收 Checklist

以下 Checklist 可作為後續 AES 工程施工的人工核對入口；勾選狀態不代替正式 AC Receipt。

## CMITP v0.1.0 施工驗收

## /7

---

[複製施工進度]

---

# 24. CKRS 0.8.1 研究狀態與證據限制

(LIMITED) **完整候選施工方案已形成，尚未完成本機工程資格驗證。**

| 研究及工程項目 | 狀態 |
|--------|--------|
| CKRS Research Skill | 已掛載讀取及使用 |
| CKRS Technical Investigation Skill | 已掛載讀取及使用 |
| 本篇對話原始意圖整合 | 已完成 |
| 12 月 15 日以後網路搜尋 | 已執行 |
| DeepSeek 官方 Integration | 已直接取得 |
| OpenCode 官方 Integration | 已直接取得 |
| Codex 12 月 23 日 Release | 已取得 |
| 12 月 16 日獨立 Benchmark | 已取得 |
| 12 月 17–18 日社群反方證據 | 已取得 |
| 產品責任與技術選型 | 已形成 |
| REQ／AC／DAG 候選設計 | 已形成 |
| 本機 Codex／Hermes 配置盤點 | 未執行 |
| 官方腳本實體下載及 SHA-256 | 未執行 |
| AES Repo 最新版本完整稽核 | 未執行 |
| CMITP 實作 | 未執行 |
| 本機 Native E2E | 未執行 |
| CKRS CLI／JIT DAG／Evidence Ledger／Report Audit | 未執行 |

本次研究的主要限制：

- 部分官方資料為截至 12 月 26 日取得的現行文件，沒有明確發布日期；12 月 14 日模型發布資料屬於必要背景基線。
- 已取得近期官方 Release、GitHub 討論、Reddit 經驗及獨立 Benchmark，但沒有取得足夠的近期 arXiv 論文、影片、KOL 教學及開源採用統計，不能宣稱完成全部來源類型的全面覆蓋。
- 尚未取得你本機實際的 Codex、Hermes、OpenCode Go 接入拓撲，因此本報告不擅自指定現有代理套件的退役，也不宣稱 Desktop 與 Hermes 已經共用同一配置。
- 35 項 REQ、40 項 AC、22 項 WorkOrder、7 個 Wave、候選 PowerShell 結構及採樣策略，均為本回合提出的工程設計決策，尚未經 OWNER 正式核定。

本方案是可交付工程施工方的完整候選規格，不是已完成實作及驗收的軟體產品。

---

# 25. 最終正式候選工程裁決

```text
PRODUCT_ID = CMITP
TARGET_VERSION = 0.1.0
RELEASE_NAME = DEEPSEEK_1214_NATIVE_TUNING_MVP

ADOPT_NATIVE_FIRST
ADOPT_THIN_CONFIGURATION_PACK
ADOPT_MVP_FIRST

PRESERVE_EXISTING_AES
PRESERVE_OPENCODE_GO
PRESERVE_EXISTING_AUTH
PRESERVE_OWNER_AUTHORITY
PRESERVE_SANDBOX_AND_APPROVAL
PRESERVE_EXISTING_NATIVE_CAPABILITIES

ADAPT_OFFICIAL_DEEPSEEK_SETUP_V1_7_0
ADAPT_OFFICIAL_MODEL_CATALOG
ADOPT_NATIVE_CODEX_PROFILE
ADOPT_NATIVE_CODE_MODE
ADOPT_NATIVE_APPLY_PATCH
ADOPT_NATIVE_PARALLEL_TOOLS
PRESERVE_NATIVE_SUBAGENTS
PRESERVE_NATIVE_SESSION_RESUME

QUALIFY_DESKTOP_LOCAL_CODEX
QUALIFY_HERMES_CODEX_CLI
QUALIFY_ENGINEERING_GAIN
QUALIFY_AES_REGRESSION

ADOPT_VERSION_LOCK
ADOPT_NON_DESTRUCTIVE_INSTALL
ADOPT_IDEMPOTENT_CONFIGURATION
ADOPT_LKG_ROLLBACK

REJECT_CODEX_CORE_FORK
REJECT_AES_CORE_MODIFICATION
REJECT_CUSTOM_API_GATEWAY
REJECT_CUSTOM_MODEL_ROUTER
REJECT_NEW_PERSISTENT_RUNTIME
REJECT_UNAUTHORIZED_PAID_FALLBACK

DEFER_FULL_PROVIDER_CONVERGENCE
DEFER_CREDENTIAL_MANAGEMENT
DEFER_NATURAL_LANGUAGE_MANAGEMENT_PLUGIN

REUSE_AES_FOR_CONSTRUCTION_AND_ASSURANCE
REUSE_CMITP_IN_GENIE_MAKER_HC

BLUEPRINT_STATUS = DRAFT
RESEARCH_STATUS = LIMITED
IMPLEMENTATION_STATUS = NOT_RUN
QUALIFICATION_STATUS = NOT_RUN
RELEASE_STATUS = NOT_RELEASED
```

---

# 26. 最終產品規格總結

目標交付產品

# CMITP v0.1.0

### DeepSeek 1214 Native Tuning MVP

Codex Model Integration &amp; Tuning Pack

---

初始施工模型

## DeepSeek 1214

模型供應商

## OpenCode Go

目標使用宿主

# 2

Desktop／Hermes CLI

管理入口

# 1

最小 PowerShell 工具

新增常駐 Runtime 目標

# 0

AES 核心修改目標

# 0

---

以上為目標發布規格，不代表目前已完成的功能。

## 最終施工建議

主人，我建議以本方案 **CMITP-MVP-BP-001** 作為後續 AES 工程施工的輸入基線。

由現有 AES 復用 CKRS、PA-ASES Blueprint Compiler、FDE、Codex 原生工具及既有 Assurance 能力，完成 CMITP v0.1.0 的實作、驗收及正式發布。

不再擴張 MVP 範圍，不提前重構 API Key 管理，不提前進行 AES 全域工程收斂。

**CMITP 第一版的成功標準，是用最少新增工程量，讓現有 DeepSeek 1214 × Codex × OpenCode Go 施工環境取得可證明的協作增益，並讓 GPT Desktop 與 Hermes Codex CLI 同時受益。**

完成後，即可直接利用這個已驗收的施工環境，推進 GENIE MAKER H&amp;C 的重構、自舉開發及後續工程收斂。

---
Powered by [AI Exporter](https://saveai.net)