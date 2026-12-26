# CMITP v0.1.0：2026-12-15 後公開資料直接研究（Main 補充 M3）

> **R2 note：** 本 lane 保留 R1 完成的公開研究；R2 只在其上補充官方 OpenCode Go/Codex direct-route 證據（見 `run/direct-revision/research-report.md` 與 `official-go-evidence.json`），不重做本 lane。

> 擷取日：2026-12-26（Asia/Taipei）  
> 方法：以**無帳號、無 Cookie、無憑證的公開 HTTPS GET** 抓取原始頁面/API，保存 raw bytes、SHA-256、狀態碼與擷取時間；結構化索引見 [`../evidence/public-evidence.json`](../evidence/public-evidence.json)。這是研究讀回，不是 host attestation 或正式驗收。  
> 與 M3 的關係：M3 初次 `web_search` 因平台額度只完成 3 個查詢，屬 `LIMITED`；本補充以直接 HTTP 讀回官方/ GitHub/ arXiv/ YouTube/獨立博客後補齊，但仍不宣稱「全網完備」。

## 1. 覆蓋與證據分級

| 類型 | 已讀來源 | 實際覆蓋 |
|---|---|---|
| OpenAI 官方 Release / PR | Codex 0.180.0（12/23）、0.179.0（12/17）、PR #68370（12/16）[S04–S05,S24] | 有明確日期、可計入門檻後；證明原生控制面存在 |
| DeepSeek 官方 | Codex Integration 現行文件、Setup v1.7.0 原始腳本快照、Models/Pricing、12/14 release [S01,S08–S10] | 官方能力與供體欄位可核對；設定頁無明確日期，12/14 發布屬門檻前基線 |
| OpenCode 官方 | Codex harness、Models 目錄 [S02–S03] | 確認 Go endpoint、Standard/Fast/Ultra Fast/Free 為不同 ID；有效 context/reasoning/tool 表未在頁面明列 |
| GitHub 社群 Issues / Discussion | DSH #15966、OpenCode #75994/#76312/#76080、Codex #69386/#68873/#70411 [S06,S13–S18] | 可作為近期摩擦與回歸線索；皆為個別報告/未重現 |
| 獨立/廠商 Benchmark | LeanZero 12/16、Kodus 12/15 [S07,S19] | 一個 agentic coding、一個 code review；皆顯示 harness/任務形態影響大且樣本有限 |
| arXiv | 12/15–12/24 metadata/abstracts：DiffScope、Harness Transferability、RSI-Galaxy、Hinge、Glass-Box compaction、Session Master Kit、Spec Decay 等 [S20] | 可支持研究方向；非 peer-reviewed，且 RSI-Galaxy 使用 1017 而非 1214 |
| GitHub repo 搜尋 | `codex deepseek 1214` 13 筆、`codex deepseek tuning` 5 筆 [S11–S12] | 抽樣內未見成熟、可跨專案重用的 CMITP 等價套件；多為低星/免費/本地部署/無關項目 |
| YouTube / 教學 | 搜尋結果 20 筆、兩支相關影片 metadata [S21–S23] | 多為免費/本地部署；有一支 low/high/max effort 簡短 benchmark 線索；沒有可證實的 Codex×OpenCode Go 調校共識 |
| 技術部落格 | BetterToken、ToolAI（輔助）與 Kodus/LeanZero | 二手/商業內容只作線索，未升格為一手事實 |
| Reddit | JSON 與 old.reddit 直接 GET 均未取得可讀正文 | 記錄 `UNAVAILABLE`，不以方案轉述冒充直接讀回 |

## 2. 門檻後一手事實

### 2.1 Codex 原生能力已吸收多項原構想

- **0.180.0（2026-12-23）**：`codex exec` / `review` 新增 `--effort`、`--verbosity`、`--reasoning-summary`；長時 MCP 任務顯示進度；TUI 可在 turn 執行中切換/新建 session；另有 diagnostic logs。[S04]
- **0.179.0（2026-12-17）**：官方 changelog 指出 `exec resume`/`fork` 會保留已儲存的 model、provider、reasoning effort，除非顯式覆寫。[S05]
- 本地 `codex --version` 為 **0.180.0**；`codex --help` 實測顯示 `-p --profile <CONFIG_PROFILE_V2>` 會把 `$CODEX_HOME/<name>.config.toml` 疊加在 base user config 上；`exec --help` 實際列出 `--effort`、`--verbosity`、`--reasoning-summary`、`--subagents`、`--approvals-reviewer`。[Local CLI readback]
- GitHub repo 搜尋未見同等成熟度的第三方 CMITP 等價套件；重用的「輪子」应是 Codex Native、OpenCode Go endpoint、DeepSeek Catalog then 自製最小管理殼，[S11–S12]。

**工程含義：** 不自行造 Reasoning Router、MCP Manager、Subagent Orchestrator 或 Session Runtime；CMITP 只生 configuration、version lock、inspect/plan/install/doctor/rollback 與 qualification。

### 2.2 官方 Catalog 是供體，不是可直接部署件

DeepSeek 官方 Codex 文件與 v1.7.0 donor 內容 [S01,S10]：

- CLI、ChatGPT Desktop、IDE extension 可共用 Codex 配置；更新文件稱 Setup 需 Codex **0.164+**。
- donor `deepseek-flash` entry：`apply_patch_tool_type="freeform"`、`tool_mode="code_mode_only"`、`supports_parallel_tool_calls=true`、`multi_agent_version="v2"`、context `1,048,576`、effective `95%`、default high、levels low/high/max、input text+image、`prefer_websockets=false`。
- donor 是 **DeepSeek direct API**，setup 會寫入 DeepSeek provider、API key 欄位，默認開 Alpha Search，並配置 Code Mode / Computer Use / Browser Use；它還有 `preferred_auth_method`、`forced_login_method`、`show_raw_agent_reasoning`、Node REPL 相關偏好。
- 因此 CMITP 只能抽取與 Go 供應鏈相容的 catalog 欄位；不得直接執行官方一鍵腳本，也不得預設 image、web search、computer use 或 node repl 都是 Go 可用。

### 2.3 OpenCode Go 的模型名與能力邊界

OpenCode 手冊 [S02]：

- Codex 只從 `~/.codex/config.toml` 讀 model providers；Project 的 `.codex/config.toml` 不能設 providers。
- 官方 Go 範例 provider 是 `base_url="https://opencode.ai/inference/go/openai/v1"`、`wire_api="responses"`、`env_key="OPENCODE_API_KEY"`。
- Codex 對自身 catalog 之外的模型使用通用 default，並印 warning；因此自訂 catalog 有必要。

OpenCode Models 目錄 [S03]：

- Standard：`deepseek-v4.1-flash`
- Fast：`deepseek-v4.1-flash-fast`
- Ultra Fast：`deepseek-v4.1-flash-ultra-fast`（文件註明 temporary/limited time）
- Free：`deepseek-v4.1-flash-free`（文件註明限時/不同供應路徑）
- 這些都必須分開；Standard 之外不得自動 fallback。

但 OpenCode 頁面沒有給出 Go 的 effective context、有效 reasoning effort、Code Mode 或 tool 能力表；DeepSeek Models/Pricing 的 1M/384K 屬原廠 API [S09]，不能直接移用。**Go 有效能力仍需本機/供應端 qualification。**

### 2.4 官方文件的一致性不等於本地鏈路一致

本地有效 config 是 `desktop_router → http://127.0.0.1:10102/v1`，並不是 OpenCode 官方範例或 config 中另一段 `opencode_go` 直連；詳見 `local_integration.md` F01–F12。官方 config 共用機制只證明「可從一個 CODEX_HOME 讀取」，不證明本機 Desktop、Hermes、router 三層已對齊。

## 3. 社群與獨立證據：摩擦真實存在，但不是固定倍率

### 3.1 模型目錄/識別落差

DSH #15966 [S06]：12/17 提問稱 DeepSeek 12/14 發布、OpenCode 12/15–16 加入 Go 與 Fast，但 DSH 的 `opencode-go` provider 仍只列舊模型；12/18 回覆把原因指向上游依賴 `earendil-works/pi-ai` 的靜態模型表與本機 override。這是 **DSH** 問題，不是 Codex 已重現缺陷；它證明「provider 有模型、harness 能呼、harness catalog 有能力」是三件事。

Codex #68873 [S17]：Windows Desktop 在 custom provider 無 local catalog 時，model/list 可默認 GPT、connection test 可送 GPT 名；強化「不能只看 picker，需讀 requested model ID 與 catalog digest」。

### 3.2 Session/cache/subagent/context 的近期反證

- OpenCode #75994（12/24，open）[S13]：單一 Desktop 2.6.7 使用者報告 1,526 次 Go/DeepSeek Flash 請求中 1,501 次 cache hit 99.15%，但有 25 次大上下文幾乎整段 cache miss；作者稱插件未改 prompt，bot 未能重現，疑似 hosted routing 而非本機可修。**含義：** 不要把 KV cache 100% 寫成可保證；保留 `preserveReasoningContentModels`、穩定 prefix，並在 A/B 記錄 cache/usage。
- OpenCode #76312（12/26，open）[S14]：報告 Chat Completions 的 `systemUpdates` 造成 DeepSeek prompt cache 大幅下降；bot 指需真帳號確認，已有社群願提交修正。**含義：** 避免執行中修改 system instructions；CMITP 自身不注入 mid-session prompt/instructions。
- Codex #69386（12/19，open）[S16]：Linux codex-cli 0.177.4 的 direct subagent delegation 對 custom model 回報 DeepSeek 未取得 `NEW_TASK`、Kimi 400；standalone call 正常。**含義：** Subagents 不接受為「有欄位即 PASS」，需在 0.180 另做真正 parent→child 測試。
- Codex #70411（12/23，open）[S18]：custom model 切到較小 context 後，pre-sampling compaction 使用前一個 model 的 stale selector 導致 `model_not_found`。**含義：** 長任務中不切模型/provider/catalog；版本鎖要含 context 與 selector 清理的 qualification。
- OpenCode #76080（12/25，open）[S15]：Go 月配額與 free limit 同時用盡時 UI 錯誤循環。**含義：** 不在 v0.1 處理 quota 管理；驗證時遇 429/limit 停手、不重試放大、不繞過。

這些是 issue 報告，不是本機重現；但足夠把相關項目列為 regression probe，而不是假設不存在。

### 3.3 Benchmark：任務與 harness 會改變結論

- **LeanZero（12/16）[S07]** 以自家 desktop harness + OpenRouter/Direct DeepSeek endpoint 跑 1214：
  - Gauntlet：1017 為 147 requests / 23 min / $0.21；1214 為 64 requests（63 benchmark+naming）/16 min/$0.15，並有更高分；1214 曾一個 response 發 8 個工具呼叫。
  - Forge：兩 builds 到 179/300 requests 自行停；31 min each；只有 25/178 與 16/178 的含工具 response 並行，最多 2 calls；兩者未 compact；仍出現少 1 筆 payment、sprint 行遺失等品質問題。
  - 作者自述 So two builds、跨 group、harness 版本改動，不能把增益歸因模型本身。
  - **含義：** 平行工具是條件能力，不是常數；CMITP 的 GT-02/03/08 需要真實 trace 驗證並行數、完整性與錯誤，不可只檢 `supports_parallel_tool_calls=true`。
- **Kodus（12/15）[S19]** 30 PR/245 confirmed bugs，1214 比 1017 找到更多 bug（Balanced + up to 20.4%）但 precision 下降（Balanced 71.7→66.2%，Heavy 60.6→59.6%）；Heavy 用 9 specialist parallel agents 提升 coverage，但 precision 降 6.6pp、comments 約 +50%、成本 2.37×。CI 重疊、樣本單一來源；只做 code review，不是 feature build。
  - **含義：** 增益 KPI 不能以「找到更多」單一指標判定，需品質/成本/誤報 tradeoff。
- **YouTube metadata（12/15）[S22]** 一支 73 秒影片描述 OpenCode 上 prague-bench batch 9：low 69.7/$0.36/56m、high 70.7/$0.29/1h12m、max 83.5/$0.57/1h54m（分數/成本/耗時）。這是 creator benchmark，未獨立驗證；但提醒 **effort 效果非單調**，High 未必在每任務都優於 Low，Max 也可能更慢更貴。不能把「永久 Max」或固定 High 當共識。
- **BetterToken/ToolAI** 提供快照與整理，但屬商業/聚合二手來源；只作找線索，未以其數值裁決。

## 4. arXiv（12/15–12/24）可轉移到 CMITP 的研究線索

| 論文 | 日期 | 與 CMITP 的關係 | 限制 |
|---|---|---|---|
| DiffScope: Differential Testing of Overeager Behavior in Coding-Agent Harnesses（2612.39844） | 12/23 | 固定 model，對 10 harness 各跑 10,000 次；DeepSeek Flash 4.1 與 GPT-5.6 Luna 的 overeager rate 隨 harness 配置顯著不同（Flash 0.2–13.8%）。支持「harness 是受測單位」、以容器/系統呼叫效果判定，不以命令字串 | 研究 harness 越權，不是 1214 或 Go 品質 benchmark |
| Harness Transferability in LLM Agents（2612.33451） | 12/20 | 回顧 35 studies; 2 coding studies 中，跨 model family 直接転移整套 harness 比初始配置高 3.4–10.1 pp；未隔離個別工具/中間件貢獻；建議 matched budget 的 FT-Eval | 二手綜合，不能證明 Codex harness 對 1214 的特定增益 |
| RSI-Galaxy（2612.41368） | 12/24 | 在 DeepSeek-V4.1-Flash-**1017** 上演化 harness 五模組，接上 Codex 平均 +4.48 pp、median turns 1.67× 降；支持「小範圍 prompt/tool/memory/compact 改動可有效但需量測」 | 用 1017、作者自報、含自我演化/訓練，不是 1214，不可外推 |
| Hinge（2612.23859） | 12/15 | 以 compaction boundary 做長程軟體代理訓練；顯示 compaction 是長任務核心但需要可區分 credit | 用 Qwen3.5-9B/64k、訓練方法，不是 CMITP 可直接套入 |
| Glass-Box Your Compaction（2612.37982） | 12/22 | 圖編輯控制 compaction，pilot 38 BFCL 題省 33–39% executor tokens，成功率持平/略升；支持記錄「保留/刪除/合併了什麼」 | pilot 小樣本，非 Codex 原生 compaction 實作 |
| Session Master Kit（2612.39690） | 12/23 | append-only ledger、handover gate、索引/短啟動負載，1,409/1,498 tasks 完成；主 session context/request 約 380k→185k；支持長 loop 用可審計 ledger，不另造 orchestrator | 一位開發者/四專案 snapshot，不是 controlled trial |
| Spec Decay in OpenSpec（2612.40537） | 12/24 | 257 repos：scenario-test contradiction 10.1%、scenario-code 7.7%（部分人工確認 61%/53%）；支持 changelog/規格/測試同步檢查 | 與 1214 無直接關係 |
| SkillSpector（2612.38115）/ Compare the Effects（2612.40396）/ Last Line of Code（2612.41096） | 12/23–24 | 技能供應鏈安全、以權限化 effect/metamorphic 比對測 prompt injection、工程師角色轉向監督授權；支持將 skill/工具注入與越權效果納入威脅模型 | 不是 CMITP v0.1 的 runtime 功能 |
| KV serving 系列：ToolKV（12/17）、ZipBack（12/21）、KV Metastability（12/23） | 12/17–23 | 遠端 serving 在 tool wait/KV capacity 下會影響 cache recompute/延遲；支持「不要把遠端 cache 當可保證本機控制」 | 屬 provider/serving 內部研究，不是 Codex/Go 端點 API 保證 |

**綜合裁決：** 近期研究共同指向「harness/模型/供應層要分開量測、tool effect 要看真實結果、context 要可觀測、長任務要有 ledger/停止條件」，而不是某個第三方 Codex+1214 套件已成為共識。

## 5. 影片、教學與開源輪子評估

- YouTube 關鍵字 `DeepSeek V4.1 Flash 1214 Codex` 前 20 筆 [S21]，主要為「免費/本地部署/越獄/一般 coding 評測」；沒看到針對 OpenCode Go × Codex 專屬調校並提供可重現 config/tests 的教學。
- 12/15 兩支相關影片：73 秒 effort 比較 [S22] 與 17.5 分鐘 coding task 實測 [S23]；僅 metadata/description，無法抽取原始 trace，不能升格為共識。
- GitHub repo 搜尋 [S11–S12] 的符合項大多 0–10 stars，包含免費 proxy、uncensored/local 部署、MCP bridge、或 generic provider switcher；沒有足夠 adoption、release/tests、維護紀錄可作為 CMITP 的現成核心依賴。
- 外部輪子採「**Reuse**」：Codex 0.180 native config/profile/tools/session；OpenCode Go 官方 endpoint/auth；DeepSeek v1.7.0 catalog 作供體。「**Build**」僅限薄 PowerShell 管理殼、lock/receipts、qualification tasks。「**Reference only**」：第三方 gateway、generic provider switcher、creator benchmark、社群 scripts；不新增 runtime/proxy/vault。

## 6. 限制

1. 部分官方頁（DeepSeek Codex manual、OpenCode harness/model、Codex MCP）沒有可證頁面日期，只能算 current baseline；不以「12/15 後新發布」計數。
2. arXiv 只讀 metadata/abstracts，未逐篇讀全文與 peer-review 品質；部分引用為作者自報。
3. Issue 與 video 是不能獨立重現的單點，Reddit 直讀 `UNAVAILABLE`；GitHub repo/YouTube search 是抽樣。
4. 沒有實際做 OpenCode Go 計費 inference，也沒有 desktop/Hermes E2E；所有 Go effective capability 和 CMITP gain 仍是 `NOT_RUN`。
5. 不能據 2 個 benchmark、1 支影片或 repo star 數宣稱普遍最佳、統一共識或固定 20/30% 增益。
