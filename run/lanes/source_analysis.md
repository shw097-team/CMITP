# CMITP v0.1.0 Lane M1：來源文件分析

## 0. 文件角色、閱讀範圍與證據標籤

- **主文件 A**：`source/CMITP v0.1.0_方案.md`（共 1,652 行；以下寫 `A:Lx–Ly`）。其本體標示為 `# chatgpt response`（`A:L17–21`），文件狀態為「**候選施工藍圖，待 OWNER 核定**」（`A:L38`）；方案識別 `CMITP-MVP-BP-001`、版本 `v0.1.0`（`A:L24–38`）。
- **設計史 B**：`source/CMITP v0.1.0_討論.md`（共 6,410 行；以下寫 `B:Lx–Ly`）。B 是多輪 `## Prompt:`（用戶原文）與 `## Response:`（GPT 系列回覆）串接的歷史，不能把回覆中的提議當作用戶核定。
- **本 Lane 的證據邊界**：已完整本地閱讀 A、B 全文；本報告只做文字交叉分析。**未**另行連網核對連結、查驗 GitHub/arXiv、盤點本機 Codex/Hermes/OpenCode Go 配置、安裝或執行測試。文內所有外部版本、Benchmark、來源日期與功能宣稱，均只表示「文件如此陳述」，不是本 Lane 的實測或獨立驗證。
- **標籤**：
  - `[OQ]`：位於 A 的 `# you asked`（`A:L1–15`）或 B 的 `## Prompt:` 區塊的 OWNER 原文。
  - `[AI-P]`：GPT 回覆中的分析、命名、需求、架構、工作單或推薦；即使使用「OWNER」「裁定」等字樣，仍是 AI 提案。
  - `[TXT]`：文件本身的狀態聲明或引用外部資料的文本宣稱。

**核心判讀**：A 已把前序 B 的討論收斂成一套 **native-first、MVP-first、獨立於 AES 核心的候選工程方案**；但 A 自述仍是 `DRAFT`，且 `IMPLEMENTATION_STATUS = NOT_RUN`、`QUALIFICATION_STATUS = NOT_RUN`、`RELEASE_STATUS = NOT_RELEASED`（`A:L1586–1590`）。本 Lane 沒有證據可把它升級為已核定、已實作或已驗收。

---

## 1. OWNER 原意與 AI 提案的區分

### 1.1 可追溯到 OWNER 提問的原意 `[OQ]`

| 主題 | OWNER 原文（短引）與定位 | 可合理提煉的要求 |
|---|---|---|
| 摩擦稅與現成方案 | 「CODEX HARNESS畢竟是專為OPEN AI自家模型寫的，使用DEEPSEEK的模型，是否會有摩擦稅?」；「或是網路上已經有很多專為…最佳協作接入的調校、方案、套件可用」`B:L17–19` | 想確認 Codex×DeepSeek 的適配摩擦，以及是否已有可重用方案，不要先假設要自造。 |
| 研究證據與決策品質 | 要求查 2026-12-01 後 GitHub/arXiv/網站/影片/教學/研究，並「研究分析+交叉比對」「客觀、中立、不帶預設立場」`B:L26–28` | 需要來源、反證、比較與明確裁決；不接受空泛或帶預設立場的答案。 |
| 供應鏈前提 | 「我是用『OPENCODE GO』的模型供應方案，並非使用DEEPSEEK的原廠API」；「但是尚未經過『DEEPSEEK 1214 & CODEX』最佳協作工程調校」`B:L1162` | 保留已成功的 OpenCode Go→Codex 實況；不可誤當成 DeepSeek 原廠 API 設定題。 |
| 工程順序 | 「那是否先對現版的AES，先進行『DEEPSEEK 1214 & CODEX』的最佳協作工程調校?」；其後先「工程收斂（Engineering Convergence）、鏈路高效優化」，再重構為 GENIE MAKER H&C `B:L1159–1160` | 將模型協作調校、工程收斂、產品重構分成可歸因的階段；維持現有能力是前提。 |
| 薄包與雙宿主 | 「應該做成對CODEX額外的小插件或薄契約包，而非對AES的升級或修補，對嗎?」；「我希望這個…設置，對GPT桌面應用程式的CODEX，和HERMES連接用的CODEX CLI都生效。」`B:L3747–3749` | 不是 AES 修補包；Desktop Codex 與 Hermes 連接的 Codex CLI 都要受益。 |
| 完整長期接入範圍 | 詢問是否能整合本機 OpenCode Go 的「相關套件、設置、契約、路由...等等，以及更換opencode GO模型方案API KEY的相關路由」`B:L4611` | 長期產品責任包含 provider 接入與憑證更換管理，但不表示要容納真秘密或第一版就做完。 |
| 命名與 MVP-first | 「是否要…更正確、更符合其原始意圖的命名?」；「是否要先規劃整合…初版、最小版或MVP版，並予以實作→驗收後，再進行後續相關完整原始意圖的升級。」`B:L5406–5409` | 名稱要避免 AI/Agent 誤解；先做可驗收的 MVP，再擴充完整意圖。 |
| 最終方案委託 | 要求整合前回合的「鑑定、分析、評估、規劃」，查 2026-12-15 後資料，依成熟技術者共識、不要重造外部輪子並匯入高熱工具/方案，產出可執行方案 `A:L8–13` | MVP 方案需有研究選型、工程評估與可施工結構，同時受期限與外部成熟度要求約束。 |

### 1.2 哪些不是 OWNER 直述，而是 AI 提案 `[AI-P]`

- B 的 `## Response:` 標記 `gpt-6-2-instant` 或 `gpt-6-2`（例：`B:L30–31`, `B:L2251–2252`, `B:L5418–5419`）。由 `R01–R12`、四層架構、Dual-official Native Integration、六模組產品、W0–W7、D01–D20、MUST/SHOULD/LATER 分類，到命名評分與 CMITP 推薦，都是這些回覆的提案，不是 OWNER 原話。
- B 自己反覆聲明：CMITP 名稱、版本號、MVP 功能邊界、驗收契約與 Roadmap「均為我根據你的原始意圖提出的候選設計決策，尚未經 Owner 正式核定」（`B:L6293`；亦見 `B:L4500`, `B:L5306`）。
- A 的 `UC01–UC10`、`痛點／解法` 表及 35 條 REQ 是 AI 對 OWNER 現況與需求的結構化轉譯（`A:L221–251`, `A:L415–468`），不應反向冒充逐字 OWNER 要求。A 也明示所有 REQ/AC/WO 等「尚未經 OWNER 正式核定」（`A:L1529`）。
- 因而本 Lane 的結論是：**OWNER 確實提出方向、邊界、偏好與 MVP 的先後順序；AI 則提出了 CMITP 名稱、MVP 技術規格、35 REQ/40 AC/22 WO 與整套 acceptance。核定狀態仍有明確缺口。**

---

## 2. 痛點與要解決的問題

### 2.1 OWNER 可追溯的痛點 `[OQ]`

1. 非 OpenAI 模型放進 Codex 可能有 harness 摩擦，且不知是否已有成熟套件（`B:L17–19`）。
2. 已在 OpenCode Go 上把 Codex 用於 AES 開發，但尚未做 1214 專屬最佳協作調校（`B:L1162`）。
3. 模型接入/設定/路由/API Key 更換若分散，後續維護與一致性成本高（`B:L4611`）。
4. 「AES Tuned」名稱可能讓其他 AI/Agent 誤認為 AES 升級或修補（`B:L5406`）。
5. 完整意圖過大，需避免阻擋 H&C 自舉（`B:L5408`）。

### 2.2 A 的痛點—解法表 `[TXT]`

A 在 `§03.2`（`A:L236–251`）列出十類痛點：通用模型配置未反映 1214→專屬 Catalog；模型/Harness 協作摩擦→原生工具與推理配置；Context 宣告落差→有效 Context 契約；平行工具未充分利用→Native Parallel Tools/Code Mode；Desktop/CLI 不一致→雙宿主驗收；怕破壞可用環境→非破壞安裝與 LKG 回復；原廠官方 Setup 與 Go 供應鏈不同→保留 Go Provider、只適配調校供體；名稱責任誤解→CMITP 獨立識別；完整範圍過大→MVP-first；H&C 自舉需要更好環境→MVP 後立即復用。

**重要限制**：A 緊接聲明「模型協作摩擦的具體程度仍須由本機基線證據量化，不能把所有潛在痛點都視為已發生的缺陷。」（`A:L251`）B 的歷史 Bridge 平行工具遺失、重試放大、Livelock、快取等研究（`B:L143–189`, `B:L2646–2666`, `B:L3125–3141`）也都不是本機已重現缺陷。

---

## 3. 命名、產品邊界與被後續推翻的提案

### 3.1 命名／定位演進

| 階段 | 來源與命題 | 狀態判定 |
|---|---|---|
| 早期 H&C-DS | AI 建議 `GENIE MAKER H&C - DeepSeek Native Optimized Profile`，簡稱 H&C-DS，定位為受版本控制的原生接線/config/契約（`B:L752–762`, `B:L929–954`） | 早期 AI 提案；未成最終產品名。 |
| AES Tuned 工程調校 | AI 提出 AES Frozen→Tuned→Converged→H&C 四階段（`B:L1202–1247`），及 AES v1.1.1/AMBP r19、Dual-official Native Integration（`B:L2337–2347`, `B:L2520–2526`） | 中間方案；後被薄包／獨立產品定位取代。 |
| 獨立薄契約包 | 因 OWNER 問「小插件或薄契約包」且要求雙宿主，AI 推薦「Codex 模型協作調校薄契約包（Model-Harness Tuning Pack）」；核心為 Provider/Catalog/Profiles/install/doctor/rollback，Plugin 僅選配入口（`B:L3771–3779`, `B:L3931–3997`） | 確立「不屬 AES 本體」與「不是純外掛」的界分。 |
| 擴充為接入＋憑證產品 | AI 同意納入本機 OpenCode Go 接入、路由、API Key 更換，擴為 `Native Model Integration & Harness Tuning Pack` 六模組（`B:L4635–4653`, `B:L4731–4754`） | 保留為**長期完整責任**；後被 MVP 分期限制，不是 v0.1.0 全部施工項。 |
| CMITP 與 MVP | AI 推薦 `CMITP = Codex Model Integration & Tuning Pack`、AES Tuned 作 legacy alias，並主張先做 `v0.1.0 - DeepSeek 1214 Native Tuning MVP`（`B:L5664–5694`, `B:L5779–5813`, `B:L6378–6403`） | 被 A 正式收斂為最終主命名與版本定位。 |

### 3.2 A 的最終 identity 與 non-goals `[AI-P/TXT]`

- 產品：`Codex Model Integration & Tuning Pack`／中文「Codex 模型接入與協作調校包」；舊名僅 `legacy_alias: AES Tuned`；release `DeepSeek 1214 Native Tuning MVP`（`A:L23–38`, `A:L277–323`）。
- 本質不是重造 Codex Harness，而是讓既有原生 Harness 正確理解/使用 OpenCode Go 的 1214；核心任務為模型接入配置與 Harness 調校（`A:L46`, `A:L401`）。
- 架構聲明：`native_first: true`、`independent_of_aes: true`、`persistent_runtime: false`、`request_proxy: false`（`A:L301–305`）。
- 非責任：AES 核心升級/工程收斂、Codex core fork、Agent runtime、Task orchestrator、自製 API gateway、自製 model router、自製 secret vault（`A:L313–321`）。
- **管理鏈／執行鏈分離**：「CMITP 只存在於配置管理及生命週期管理鏈路，不介入每次模型推理。」「CMITP 不新增模型請求中繼節點。」（`A:L370`, `A:L390`）
- 交付／驗收仍**使用**既有 AES：施工 `existing_aes`、正式驗收 `existing_aes_assurance`（`A:L307–311`），MUST 由既有 AES Assurance 驗收（REQ-034），但產品不依賴 AES 核心。這兩者不可混為一談。

### 3.3 明確 supersede 的前案

1. **H&C-DS first／把調校視為 AES 專案的一環**（`B:L752–762`, `B:L929–954`, `B:L1202–1247`）→ 被「獨立於 AES 核心的 CMITP」取代（`A:L271–323`, `A:L1562–1584`）。
2. **AES Tuned 作為正式名稱**（`B:L1`, `B:L4559`）→ 否決；AES Tuned 僅留歷史 alias（`B:L6305–6308`, `A:L282`）。
3. **v0.1 一次納入 API Key 更換、路由、完整接入收斂**（`B:L4639–4653`, `B:L5209–5218`）→ 後續 MVP 切割將 API Key 管理、OS Vault、完整 Provider 資產收斂、多模型／Plugin 管理放入後續（`B:L5833–5835`, `B:L6104–6178`；A `A:L255–267`, `A:L1418–1428`）。
4. **早期將 Fast 列為低風險平行任務候選**（`B:L1554–1564`）→ A 明確「第一版採用 Standard Flash 作為唯一預設施工模型，Fast 不納入自動路由」（`A:L107–114`）。
5. **早期 B 曾提出 Low/High/Max 三個獨立 Profile 檔**（例：`B:L5092–5096`）→ A 最小套件只列單一 `deepseek-go.config.toml`（`A:L476–502`），推理等級另由原生設定／`--effort`／WorkOrder 管理（`A:L668–678`, `A:L688–702`）；AMBP 不應自行把三個 profile 檔當成 A 的必要工件。
6. **B 最後 MVP 的四個管理命令**（`B:L6035–6042`）→ A 增列 `plan` 成為五個（`A:L876–891`），以滿足 A 的變更預覽 REQ-019。B 更早的六命令版（`B:L4273–4282`）亦已被取代。

---

## 4. 需求強度：MUST／SHOULD／OUT／延後

### 4.1 A 的 35 條 REQ：方案內全部以「必須」表述

以下 `MUST-equivalent` 只忠實映射 A 表格的「必須實現的責任」，不是宣稱 OWNER 已核准的 RFC2119 規格。

| 範圍 | REQ 與要求（摘要） | A 定位 |
|---|---|---|
| 產品／架構 | `REQ-001–006`：獨立產品識別與版本；獨立 AES core；Codex 原生配置；不得新增常駐代理／Agent Runtime；保留 Go 訂閱接入；同時支援 Desktop 與 Hermes CLI。 | `A:L415–424` |
| 模型／調校 | `REQ-007–017`：識別 1214 與 provider ID；復用可追溯官方 Catalog；只宣告 Go 有效能力；Reasoning；Context/Compaction；Native Apply Patch；相容 Code Mode；平行工具；Native Subagents；Session Resume/長任務；不引入未授權模型或付費路由。 | `A:L426–440` |
| 安裝／生命週期 | `REQ-018–026`：唯讀盤點；變更預覽；最小更新；保留非 CMITP 欄位；冪等；版本鎖與來源；有效配置診斷；LKG 回復；中斷後不得留下不可辨識狀態。 | `A:L442–454` |
| 安全／驗收 | `REQ-027–035`：不輸出/收集/封裝真 API Key；不改認證；不降 Sandbox/Approval；雙宿主 Native E2E；AES 回歸；調校前後配對證據；可重現安裝／回復；既有 AES Assurance 正式驗收；無證據不得宣告正式發布。 | `A:L456–468` |

### 4.2 B 最後 MVP 分級，以及 A 對其強度的調整

B 的 `§8.1` 明列：

- **MUST**：既有接入盤點、模型映射、官方 Catalog 適配、Reasoning、原生工具配置、備份、回復、雙宿主驗收（`B:L5821–5823`）。
- **SHOULD**：版本鎖、配置摘要、診斷、非管理欄位保留、安裝證據（`B:L5827–5829`）。
- **LATER**：API Key 安全更換、OS Vault、Provider 資產收斂、多模型管理、自然語言管理入口（`B:L5833–5835`）。
- **NEVER**：AES 核心重構、自製 Gateway、Agent Loop、Scheduler、工程驗收平台、通用模型路由引擎（`B:L5839–5841`）。

B 的 `M01–M21` 再細分：`M01–M16` 納入；`M17` API Key 系統重構、`M18` 全部接入資產遷移、`M19` 多 Provider、`M20` Plugin/Skill 入口延後；`M21` AES 收斂不屬本產品；`M13` Computer/Browser Use 只納入供應商已確認部分（`B:L5843–5869`）。

**強度差異須在 AMBP 編制中明記**：A 將版本鎖、診斷、保留非管理欄位等 B 原列 SHOULD 的項目，寫成 REQ-021/023/024 的「必須」（`A:L445–453`）；A 另加入安裝前 `plan` 預覽（REQ-019、`A:L447`, `A:L878–888`）。因 A 為主方案，AMBP 應以 A 的較強約束為準，但需留下「由 B SHOULD 提升為 A MUST」的追溯註記。

### 4.3 OUT 與延後

- **v0.1 OUT／Non-goals**：AES core 升級、Codex fork、應用 runtime、task orchestrator、自製 gateway/model router/secret vault（`A:L313–321`）；`REJECT_*` 再明列拒絕付費 fallback 等（`A:L1572–1581`）。
- **延後至 v0.2–v1.0**：Provider 接入資產收斂、API Key 安全管理/更換、統一 Model Routing/Profiles/完整生命週期、自然語言管理入口；`v1.0` 才是完整原始意圖（`A:L59`, `A:L255–267`, `A:L1414–1428`）。
- **非 v0.1 強制驗收**：Computer Use、Browser Use、Image Input、Alpha Search 不列新增強制能力，但既有可用能力不得被 CMITP 破壞（`A:L1126`）。

---

## 5. 技術選型與適配內容

### 5.1 主要選型（A `§02.3`、`§08–11`）

| 責任 | 選型／供體 | 邊界與理由 | 定位 |
|---|---|---|---|
| 執行宿主 | GPT Desktop 本機 Codex；Hermes 連接的 Codex CLI／App Server | Desktop 必須真是本機 Codex，不是普通雲端對話；Hermes 要確認真實 binary/config，不只看互動 shell 的 `codex --version`。 | `A:L926–986` |
| 模型供應 | 既有 OpenCode Go、既有認證、Responses API | 保留已運作鏈路；官方 `base_url = "https://opencode.ai/inference/go/openai/v1"`、`wire_api = "responses"` 僅供核對；**不直接覆寫現有 Provider**、不強迫搬 Endpoint、不存 Key。 | `A:L629–680`, `A:L838–850` |
| 模型 ID | Standard `deepseek-v4.1-flash` | 1214 Standard 為唯一預設；Fast `deepseek-v4.1-flash-fast` 分清且不自動路由；model alias 不等於不可變權重版本。 | `A:L103–114`, `A:L833–850`, `A:L288–291` |
| 調校供體 | DeepSeek Codex Setup v1.7.0＋官方 Model Catalog | 只作 Catalog/工具/Reasoning/Code Mode 的供體；最低 Codex 0.164；不執行一鍵安裝、不用原廠 URL/Key、不整段搬 Alpha Search/Node REPL；先隔離下載、SHA-256、審閱。 | `A:L83–101`, `A:L538–554`, `A:L989–1010` |
| Codex 能力 | Native Config、Profiles、Apply Patch、Code Mode、Parallel Tools、Subagents、Session/Compaction | 原生復用，能力僅在實際供應鏈可傳遞時宣告；不需自製較高層 Runtime。 | `A:L67–81`, `A:L194–215`, `A:L719–786` |
| 管理入口 | 單一 PowerShell `cmitp.ps1` | 第一版不做完整 CLI Framework／Python/Node 新 Runtime；提供 inspect/plan/install/doctor/rollback。 | `A:L472–504`, `A:L872–923` |
| 版本管理 | `cmitp.lock.json`＋digest＋receipts | 記錄模型映射、供體、Codex、catalog SHA；正式發布不得空值；未證實版本用 `DOCUMENTED_ALIAS`，不可虛構 `VERIFIED` 遠端權重。 | `A:L790–868` |
| 排除／低優先 | 第三方 Gateway、LangChain/LangGraph、OpenCode Console CLI、Computer/Browser | Gateway P3 非預設；LangChain 排除；Console CLI P2 參考不重置；Computer/Browser P2 非 MVP 強制。 | `A:L194–215` |

B 的第三方研究更細：Galaxy-Yearn gateway 被列 P2 參考（0 stars/0 forks/22 commits 的文本快照）、WiscOBKenobi MCP bridge 僅架構參考、Vercel 外部備援、DSH 原生 adapter 留 H&D（`B:L458–569`, `B:L564`, `B:L2672–2698`）。A 進一步收斂為「近期社群採用統計不足，不為熱門而增不必要依賴」（`A:L215`）。

### 5.2 Model Catalog 候選欄位（不是已驗證成品）

A 表示整份 Catalog 應由鎖定官方供體生成，示意 JSON 不可當成已驗證發布件（`A:L504`, `A:L599–613`）。核心候選包括：

- `slug → deepseek-v4.1-flash`，display 標明 Go/1214；`context_window` 與 `max_context_window = 1,048,576`、effective percent `95`、default reasoning `High`、levels Low/High/Max 均為**待依 Go 有效能力核定**的供體候選（`A:L558–577`）。
- `apply_patch_tool_type = Freeform`、`supports_parallel_tool_calls = true`、`tool_mode = Code Mode`、`multi_agent_version = v2`、`input_modalities = text/image` 等都須以宿主與 Go 驗收後才可保留/宣告；`node_repl_disabled`/`node_repl_auto_review_required` 不得無條件開啟或降低安全政策（`A:L567–577`）。
- **Catalog 不是能力增強器**：須取 Model ∩ Provider ∩ Harness ∩ Policy 交集（`B:L2878–2905`；A 的「不虛假宣告能力」`A:L432`）。
- **避免覆蓋既有模型**：優先 Profile-scoped Catalog；不能隔離時合併既有 Catalog，驗證原生模型仍可用；做不到就阻止全域部署並保留原配置（`A:L615–625`）。

---

## 6. 目標架構

```text
OWNER（意圖、授權、配置選擇、發布權）
│
├─ 管理鏈：CMITP（安裝/診斷/版本/回復；只在管理時執行）
│          → Codex native config（config.toml / profile / catalog / lock / receipts）
│          → 以同一 canonical 版本投影至 Desktop 與 Hermes 的實際 CODEX_HOME
│
└─ 執行鏈：GPT Desktop 本機 Codex ─┐
             Hermes Codex CLI/App Server ─┴→ 既有 OpenCode Go（auth + Responses）
                                               → DeepSeek V4.1 Flash 1214

旁支責任：AES（工程治理/施工/Assurance）、CKRS（研究證據）、PA-ASES（Blueprint/FDE）
          —— 不在模型每次推理路徑內；CMITP 不兼作它們的 Runtime。
```

來源：`A:L330–407`, `A:L506–532`。

### 6.1 關鍵架構約束

- **一份 canonical 調校來源、兩個宿主投影**：不能直接假設兩者都用 `%USERPROFILE%\\.codex`；必須盤點實際 user、WSL、`CODEX_HOME`、process override；同版本與摘要才叫一致（`A:L506–532`）。
- **雙宿主一致性不是 UI/功能完全相同**：需一致的是 release、canonical 來源、Standard 1214、Go、有效且不虛假的 capability contract、安全基線、共同 Oracle；Desktop/CLI 功能版本可不同（`A:L971–985`）。
- **共用調校契約、隔離任務狀態**：B 明確把 provider/catalog/reasoning/code mode/context 定義列 SSOT，把實際 reasoning effort、session、worktree、write scope、approval、grant/lease 列獨立；共用模型契約不等於共用所有施工權限與狀態（`B:L4055–4076`）。A 以各自宿主有效配置與實測 receipt 承接（`A:L926–986`）。
- **責任不重疊**：CMITP 不接管 AES/Hermes/Codex/OpenCode Go/DeepSeek 的原有責任；拒絕重複 Planner 鏈（`A:L392–407`, `A:L757–773`）。
- **遠端不確定性**：Session ID/Resume 保留、不得自製代理重寫 Reasoning Replay；遠端 KV Cache/Replay 是否生效，須依 Go 有效供應與可觀測資料判定（`A:L775–786`）。

---

## 7. MVP 範圍、工件與使用介面

### 7.1 MVP 功能邊界

- 核心成果：在既有 OpenCode Go×Codex 可用鏈上，補上經供應鏈約束的 1214 專屬 Catalog、原生 Reasoning/Tools/Context/Compaction、雙宿主生效、最小管理/回復與驗收（`A:L48–59`, `A:L411–468`）。
- 明確**不做**：API Key 管理重構、OS Vault、完整 Provider 資產收斂/遷移、多模型路由、自然語言管理介面、AES 核心改造（`A:L59`, `A:L255–267`, `B:L5833–5841`）。
- 第一版仍要求最小生命週期：盤點、變更預覽、受控套用、診斷、LKG 回復，不是只有手改 `config.toml`（`B:L5809–5813`；A REQ-018–026）。

### 7.2 最小交付結構 `[AI-P/TXT]`（`A:L472–504`）

```text
CMITP/
├── README.md                  # 唯一產品識別/責任/用法
├── cmitp.lock.json            # 版本、供體、模型映射、配置所有權
├── config/
│   ├── models.json            # 適配後完整 Catalog
│   └── deepseek-go.config.toml
├── scripts/cmitp.ps1          # inspect/plan/install/doctor/rollback
└── tests/qualification/
```

安裝位置候選是 `%LOCALAPPDATA%\\CMITP\\{releases,state,backups,receipts}`；真正生效配置在實際宿主 `<effective CODEX_HOME>` 的 `config.toml`、`cmitp-deepseek-go.config.toml`、`cmitp-models.json`（`A:L506–532`）。

### 7.3 管理命令與交易

A 最終命令：`inspect`（唯讀盤點）、`plan`（差異/變更範圍）、`install`、`doctor`、`rollback`（`A:L874–891`）。  
A 的 10 步交易：Inspect → Freeze → Plan（遮蔽秘密）→ Stage → Validate（TOML/JSON/version）→ Quiesce（確認無執行中受影響任務）→ Apply → Readback → Qualify → Commit/Rollback；單檔用同磁碟暫存/安全替換，跨檔只稱最小交易記錄＋補償式回復，**不宣稱天然原子性**（`A:L894–911`）。

冪等/外部變更：已符合則不重寫；CMITP 管理欄位變更顯示差異；非管理欄位保留；使用者自行修改後 rollback 不得盲目覆蓋，衝突時停止並輸出可核對差異（`A:L913–923`）。

---

## 8. AMBP／工程施工規劃（候選）

### 8.1 方案在工程體系中的位置

- A 自我定位是「候選施工藍圖」，不是已編譯／已執行的 AMBP；它說 REQ 可直接作後續 PA-ASES Blueprint Compiler 輸入，正式施工應復用 AES 既有需求、追溯與驗收工件，不平行造第二套治理系統（`A:L38`, `A:L411–413`）。
- A 自述共有 **35 REQ、40 AC、22 WorkOrder、7 Wave**，但皆為規劃；本 Lane 在 A 的可得正文只看見明確 WorkOrder 表，未看見獨立列出的 7 個 Wave 清單（`A:L1529`；`§15.1` 標題後直接進 `15.2`，`A:L1016–1019`）。B 雖曾多次有 T0–T4、T0–T3、T0–T5、W0–W7（`B:L2014–2092`, `B:L3310–3362`, `B:L4396–4432`, `B:L5209–5218`），也已被 A 的 WO/DAG 取代，不能回填成 A 已定稿的 wave。
- 執行分工：Main/Integration 唯一正式 config 寫入與整合；Research 查官方供體/Schema/Go 能力；Build 產 Catalog/Profile/script；Assurance 獨立驗收、回歸、Oracle；唯讀可平行，正式本機配置單一寫入者（`A:L1047–1058`）。

### 8.2 22 個 WorkOrder 與依賴（`A:L1018–1045`）

| 階段 | WorkOrders | 交付 |
|---|---|---|
| 基線盤點 | `WO-001–004`：雙宿主版本、Go 接入、凍結原配置、跑原始工程 baseline | Host/Provider Inventory、Baseline Receipt/Results |
| 供體與能力 | `WO-005–010`：取得官方供體、核 Codex Schema、核 Go 能力、產 Catalog/Profile、lock | Donor Lock、Schema/Capability Contract、Candidate Catalog/Profile、Lock |
| 管理能力 | `WO-011–013`：Inspect/Plan → Install → Doctor/Rollback | Script、Install/Recovery capability |
| 驗證 | `WO-014–017`：配置/安全靜態驗收 → CLI → Desktop → Hermes Native E2E | 各 Receipt |
| 回歸／增益／生命週期 | `WO-018–020`：AES 回歸、A/B 增益、獨立安裝回復 | Regression/Gain/Lifecycle Receipt |
| 正式收斂 | `WO-021–022`：AES Assurance → Release Grant/LKG 與 H&C handoff | Acceptance Report、Release Grant／LKG |

依賴鏈並非自由並行：`WO-001/002 → 003 → 004`；`005` 與 `001/002` 匯入 `006/007 → 008 → 009 → 010`；`010 → 011 → 012 → 013 → 014 → 015/016 → 017 → 018`；`004+018 → 019`；`013+019 → 020 → 021 → 022`（`A:L1022–1043`）。A 明言這是供 AES/PA-ASES 編譯的候選 DAG，不需要 CMITP 自己跑 DAG（`A:L1045`）。

### 8.3 故障、發布狀態與後續路線

- FDE 不重造：可直接復用 AES／PA-ASES FDE；`F01–F15` 類分 Catalog、Model ID、401/403、429/Quota、Reasoning、Tool Schema、Parallel 遺漏、Code Mode、Context、Desktop、Hermes、Resume、install conflict、security/quality regression，並走 Observed Failure→Evidence→Root Cause→Minimal Fix→Discriminating Verification→Regression→Independent Assurance→Accept/rollback（`A:L1299–1334`）。
- 發布工件（`A:L1340–1357`）：Source、說明、完整 Catalog、Native Profile、腳本、Lock、Qualification、雙宿主 Receipt、AES Regression、Gain Report、Rollback、Release Grant；由 AES 工件機制管理，不必全部放進 runtime package。
- 狀態機文字：`DRAFT→BUILT→CANDIDATE→QUALIFIED→ACCEPTED→RELEASED/LKG` 或 `REJECTED`；目前 `DRAFT`（`A:L1359–1372`）。
- 路線：`v0.1.0 Native Tuning MVP` → `v0.2.0 Provider 接入收斂` → `v0.3.0 API Key 安全/更換` → `v0.4.0 統一 Routing/Profiles/Lifecycle` → `v1.0 完整意圖`（`A:L1414–1428`）；MVP 驗收後即可投入 GENIE MAKER H&C，不等 v1.0（`A:L1432–1482`）。

---

## 9. 驗收、KPI、安全與限制

### 9.1 A 的 40 條 AC（`A:L1062–1126`）

| 群組 | AC 摘要 |
|---|---|
| 靜態／配置 `AC-001–010` | 產品識別且無 AES core 依賴；來源可追溯；Catalog JSON/Schema；TOML；Provider Model ID；不改認證；不降安全；不損其他模型；不增常駐 Runtime；不增模型代理。 |
| Native Tool `AC-011–021` | 模型請求/路由；Reasoning；多輪工具；Apply Patch；Code Mode；平行工具結果完整；Tool error；取消/中斷；Session Resume；Compaction 保約束；Native Subagents。 |
| 宿主／生命週期 `AC-022–030` | Desktop 真實本機生效；CLI Profile；Hermes 真接線；雙宿主 canonical 一致；冪等；失敗可回復；原可用配置可恢復；外部變更不盲覆蓋；Doctor 正確辨異常。 |
| 工程／安全 `AC-031–040` | AES/CKRS/PA-ASES 不新增回歸；真實工程通過 Oracle；無 Key 洩漏；無未授權付費路由；A/B 可重現；至少一項明確協作/效率增益；無不可接受品質退化；Release artifacts/receipts/lock 一致。 |

**不得把配置欄位存在當功能 PASS**：`AC-015/016/021`（Code Mode、Parallel Tools、Native Subagents）不能僅以 `tool_mode`、`supports_parallel_tool_calls` 等欄位存在判定（`A:L1124`）。B 早期 `AT01–AT12`／`AT01–AT16` 及 `G01–G14` 均被 A 的正式 40 AC 取代（例：`B:L4371–4392`, `B:L5224–5245`, `B:L6054–6071`）。

### 9.2 A/B 增益設計與發布門檻

- Corpus：`GT-01–GT-10`（平行讀取、小型 bug、跨模組實作、重構、RCA、長 context、中斷續接、Subagent、CKRS/PA 保真、AES Native E2E），優先復用 AES 真任務/測試/Oracle（`A:L1130–1149`）。
- A/B：Baseline 原 Codex/Go/1214/原設定 vs Candidate 同鏈/CMITP 調校；固定 Provider、Model、Codex 版本、repo commit、WO、Oracle、權限、資源、cache（記錄/控制）；唯一主要變因 CMITP 調校。若本機 Codex 低於最低版本，先升級後建立未調校中間 baseline（`A:L1151–1196`）。
- 每個主要配對任務「至少重複三次，交錯 A/B 執行順序」，但聲明這只是候選採樣策略，不足以建立普遍統計結論（`A:L1198`）。
- 發布 Gates 七項：Capability、Quality、Safety、Host、Gain、Regression、Lifecycle；**不先承諾 20/30%**；須至少一項可重現協作/效率增益；只有配置正確而無增益證據者僅是 candidate，不得宣稱最佳協作調校完成（`A:L1279–1295`）。

### 9.3 KPI 與計算口徑

A 列 `Accepted Task Rate↑`、`Regression Defects↓`、`Time/Tokens/Requests per Accepted Task↓`、`Tool Errors/Retry Amplification/Owner Intervention↓`、`Intent Preservation/Recovery↑`、`Unauthorized Effects=0`、`Secret Leakage=0`（`A:L1200–1215`）。核心 `T_accepted、R_accepted、Q_accepted` 均以**所有嘗試（含失敗與重試）之和 ÷ 正式驗收成功任務數**計算，不可只統計成功任務（`A:L1217–1239`）。B 另提 `Accepted Tasks / Go quota`、Tool Calls/Accepted、Retry/Accepted、Recovery 等，強調 Go 配額的實際計量單位不可自行換算（`B:L1597–1621`, `B:L3433–3467`）；A 保留 Q 為可得用量/配額指標。

### 9.4 安全硬邊界（`A:L989–1010`, REQ-027–035）

Secret redaction、credential preservation、no secret packaging、no unauthorized billing、no quota evasion、approval/sandbox preservation、source integrity（版本/摘要）、備份保護（含秘密備份只限安全本機）、no remote script execution。A 特別禁止整段照搬 DeepSeek 原廠登入、Alpha Search、Node REPL 配置；不以調校為由降低安全或新增付費能力。

### 9.5 文件自陳狀態與研究限制 `[TXT]`

- 最終狀態：`BLUEPRINT_STATUS = DRAFT`、`RESEARCH_STATUS = LIMITED`、`IMPLEMENTATION_STATUS = NOT_RUN`、`QUALIFICATION_STATUS = NOT_RUN`、`RELEASE_STATUS = NOT_RELEASED`（`A:L1586–1590`）。
- A 說已讀 CKRS skill、完成文件整合/部分網路研究/提出候選 REQ/AC/DAG；但本機盤點、官方腳本下載與 SHA-256、AES Repo 完整稽核、CMITP 實作、Native E2E、CKRS CLI/JIT DAG/Evidence Ledger/Report Audit **皆未執行**（`A:L1500–1531`）。
- 限制包括：部分官方頁無明確日期、12/14 資料屬門檻前背景；未取得足夠 arXiv／影片／KOL／開源採用統計；無本機 Codex/Hermes/Go 實際拓撲，故不宣稱 Desktop/Hermes 已共用配置，也不指定現有代理退役（`A:L1524–1529`）。
- A 最終定性：「本方案是可交付工程施工方的完整候選規格，不是已完成實作及驗收的軟體產品。」（`A:L1531`）

---

## 10. 未解衝突、缺口與 AMBP 編制時必須顯式處理的事項

| ID | 衝突／缺口 | 證據定位 | 對後續 AMBP／研究的處理要求 |
|---|---|---|---|
| G1 | **尚無 OWNER 核定**：方案、35 REQ、40 AC、22 WO、命名與 MVP 範圍都是 AI 候選。 | `A:L38`, `A:L1529`, `A:L1586–1590`; `B:L6293` | 不得寫成已核定／已驗收；須有 OWNER 核定或把狀態保留 `DRAFT/UNVERIFIED`。 |
| G2 | **本機實況未知**：Desktop 與 Hermes 的 binary/version/CODEX_HOME/user/WSL/profile override/provider ID/認證/代理依賴皆未盤點。 | `A:L528–532`, `A:L643–647`, `A:L946–969`, `A:L1517–1523` | 先凍結雙宿主／現有 Go 鏈路基線；雙宿主結果不可互代，不可假定共享配置。 |
| G3 | **供體與版本未資格化**：Setup v1.7.0、Codex 0.164 min、0.180 candidate 都只是文本；lock 的 donor sha256、qualified desktop/cli version、catalog sha 為 `null` 或 `NOT_RUN`。 | `A:L87`, `A:L186–192`, `A:L812–827`, `A:L831` | 下載隔離、SHA、版本/行為鎖定；未取得 qualification 不得把候選升為正式發布。 |
| G4 | **Go 有效能力未證實**：1,048,576 context、95%、High 預設、Low/High/Max、Code Mode、parallel tools、image、session/cache/compaction 均待 Go+Codex 實測；不能把 DeepSeek 原廠能力直接套為 Go 能力。 | `A:L558–577`, `A:L700–702`, `A:L786`, `A:L848–850`; `B:L2878–2925` | 把每一能力拆成 model/provider/harness/policy 證據；未證實用 false/限縮或 blocked，不以 Catalog 宣告創造能力。 |
| G5 | **Catalog/Profile 範例不是成品**：`models.json` 只示範差異；profile 的 Catalog 路徑是 placeholder，且該 schema/欄位需依目標版本確認。 | `A:L504`, `A:L599–613`, `A:L649–660` | WO-006/008/009 必須鎖定實際 Codex schema 與 profile-scoped 行為；無隔離時 merge 並驗證其他模型；不能 blind overwrite。 |
| G6 | **驗收尚不可機械執行**：AC 多為定性（正確/有效/正常），GT 僅 10 類，未提供具體任務集、Oracle、環境凍結細節、增益判定的最小效果/一致性準則。 | `A:L1124–1128`, `A:L1130–1198`, `A:L1281–1295` | AMBP 需把 REQ/AC/WO/GT 對映為可執行 checks 與 evidence；不得杜撰 20/30% 或把「有欄位」當 PASS。 |
| G7 | **REQ→AC→WO 無完整追溯矩陣**：A 分列 35 REQ、40 AC、22 WO，但未見逐條 mapping；7 Wave 數字只見於自述，正文無獨立枚舉。 | `A:L415–468`, `A:L1018–1045`, `A:L1529` | 編譯期建立 trace matrix；wave 如非必要，移除或明確標 status/gap，不把 B 歷史 Wave 混作 A 已定案。 |
| G8 | **MVP／長期憑證責任張力**：OWNER 詢問整合 API Key 更換，AI 曾同意完整六模組與憑證；後來 MVP 明確延後 v0.3.0。 | `B:L4611`, `B:L4639–4653`, `B:L5833–5835`, `B:L6126–6133`; `A:L59`, `A:L1418–1428` | 保留長期目標與 v0.1 OUT 的分層，禁止真秘密入包／明文／對話；不要讓 v0.1 被 credential 膨脹。 |
| G9 | **B 與 A 的強度、命令、ID 細節漂移**：B SHOULD→A MUST；B 4 commands→A 5；B 曾用 3 個 reason profile→A 最小包 1 profile；B `deepseek-v4.1-flash-1214`、API `deepseek-v4.1-flash`、canonical `deepseek/deepseek-v4.1-flash-1214` 混用。 | `B:L2447–2453`, `B:L5710–5754`, `B:L6035–6042`; `A:L288–291`, `A:L476–502`, `A:L876–891`, `A:L445–453` | 以 A 為主并建 supersession ledger；lock 分開 API ID / documented release / 可得的 canonical/identity status。 |
| G10 | **名稱／repo slug 不一致**：B 推薦 repo slug `codex-model-integration-tuning-pack`，A 最小 layout 是 `CMITP/`；B 自身也稱 CMITP。 | `B:L5676–5694`, `A:L474–504` | 文件層以產品 ID `cmitp` 與 A 的 `CMITP/` layout 為準，B 的 slug 只是建議；需在 README/lock 固化，不假裝 OWNER 已核 slug。 |
| G11 | **遠端模型不可凍結**：`deepseek-v4.1-flash` 是 provider alias，不等於不可變權重；供應端更新會改工程行為，且未給可驗證 resolved release。 | `A:L833–850`; `B:L863–898` | 每次/每任務記錄 requested/provider/documented/canonical/identity status；無證據只能 `DOCUMENTED_ALIAS`，不得宣稱 weight verified。 |
| G12 | **Hermes 接入形態未定**：Hermes App Server Runtime 與直接 `codex exec`/CLI 的啟動參數/配置優先序不同；B 已指出需獨立管理，A 僅列 Hermes CLI/App Server 驗收。 | `B:L3845–3865`, `B:L4234–4265`; `A:L946–969` | WO-017 應鎖定 Hermes 實際使用 App Server 還是 CLI、binary、CODEX_HOME、profile/override，並各自留證。 |
| G13 | **官方供體安全雜訊**：Catalog 的 Node REPL/auto-review/Alpha Search 等原廠設定不可整段搬；備份可能含秘密；權限政策不可降。 | `A:L575–576`, `A:L1004–1010`; `B:L1533–1550`, `B:L3257–3261` | Catalog 生成需欄位 allow-list/deny-list 與安全 diff；sandbox/approval/auth/session/MCP/trusted projects 明確列 protected。 |
| G14 | **研究覆蓋不足**：A 自承未取得足夠 arXiv/影片/KOL/採用統計；外部 benchmark 來自不同 harness，不能外推；B 的熱度排名亦缺口。 | `A:L148–184`, `A:L215`, `A:L1524–1528`; `B:L2668`, `B:L6295–6297` | 後續研究可補，但在來源報告中必須保留 LIMITED，不可把文本宣稱寫成已證明共識或 CMITP 增益。 |
| G15 | **交易細節與能力證據未閉合**：A 僅有 10 步和狀態名，無完整狀態轉移/補償表；官方來源 hash、回讀 digest、commit/rollback 邊界與 receipt schema 尚未實例化。 | `A:L790–923`, `A:L1040–1043`, `A:L1182–1190` | 留在 WO-010–014/020；接受條件應包括 readback、衝突停止、失敗清理與 rollback receipt，不先宣稱跨檔原子性。 |

---

## 11. Lane M1 結論

1. **主方案的政治／工程權威層級**：A 是後出且較完整的 AI 候選主 Blueprint；B 是需求來源與設計史，不能用 B 較早的宏大方案覆蓋 A 的 MVP 收斂。OWNER 原話支持「保留 OpenCode Go、先調校、薄包、獨立於 AES、雙宿主、長期含憑證、先 MVP」的方向，但沒有在文件中核定精確 CMITP 規格。
2. **MVP 最小充分定義**：不改 AES 核心、不建常駐 proxy/runtime、保留真實 Go 認證與現行接入，只補 1214 專屬 Catalog/Reasoning/Tools/Context、雙宿主有效綁定、原生只讀盤點/preview/install/doctor/rollback、版本鎖與證據。
3. **工程成敗不在「config 寫入」**：A 明確要求真實 Native E2E、AC-015/016/021 功能證據、AES 回歸、無秘密/付費副作用、可重現 A/B 至少一項增益與 LKG 回復；目前全部未執行。
4. **最大前置風險**：G1（未核定）、G2（本機拓撲未知）、G3/G4/G5（供體、Codex 與 Go 能力未資格化）。這四項應優先作為後續研究的 P0 證據補強與 AMBP 編制閘門。
5. **證據結論**：本 Lane 只確認上述內容可從兩份來源文本定位並相互交叉；不新增任何實測、外部真實性、Owner 核定或完成度主張。
