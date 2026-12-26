# CMITP v0.1.0 — DeepSeek 1214 Native Tuning MVP
## AMBP 編制研究報告（AES × CKRS LOOP）

| 項目 | 內容 |
|---|---|
| 產品識別 | **CMITP — Codex Model Integration & Tuning Pack**／Codex 模型接入與協作調校包 |
| 歷史暫定名稱 | AES Tuned（僅歷史 alias） |
| 目標版本 | v0.1.0 — DeepSeek 1214 Native Tuning MVP |
| 研究基準日 | 2026-12-26 |
| 主方案 | `source/CMITP v0.1.0_方案.md`（1,652 行；SHA-256 `833ad81a…44cbf5`） |
| 設計史 | `source/CMITP v0.1.0_討論.md`（6,410 行；SHA-256 見 `run/toolchain.json`） |
| 研究狀態 | **RESEARCH_AND_PUBLICATION_COMPLETE / LIMITED_ON_EMPIRICAL_QUALIFICATION** |
| 藍圖狀態 | **DRAFT / HOLD**（已完成可編譯候選 Blueprint，不是可發布產品） |
| 實作／資格化 | `NOT_RUN`（本研究不實作 CMITP、不改 config、不做推計費 inference） |
| 發布聲明 | `NOT_RELEASED`；不得稱「最佳協作調校已完成」 |

> **一句話裁決：** CMITP v0.1.0 的 Native-first、薄配置管理、MVP-first 方向成立，但本地實況證明方案必須先加入 **Host／Provider Binding 解析與既有 Catalog 差異化**；目前最安全且最有價值的交付是一份 **scope=HOLD 的可編譯 AMBP Blueprint＋證據索引＋施工閘門**，而不是直接覆寫配置或宣稱增益。

---

# 0. 研究範圍、方法與證據等級

## 0.1 研究問題

本研究回答五個工程問題：

1. 用戶真正要解決的是什麼，哪些只是 AI 提案而非 Owner 核定？
2. `方案` 對 Codex／OpenCode Go／DeepSeek 1214 的技術選型是否成立，與本地真實接入有哪些偏差？
3. 2026-12-15 以後公開的官方 Release、OpenCode／DeepSeek 文件、GitHub Issues、arXiv、獨立 benchmark、YouTube 與教學證據，支持哪些做法、否證哪些假設？
4. 應復用哪些外部輪子、只建哪些最小工程量，v0.1 的邊界和驗收閘門是什麼？
5. 如何把以上結論編譯為可被下游 AI/工程團隊直接使用的 AMBP Blueprint、traceability、DAG、tests 與 evidence，而不把 DRAFT 冒充 ACCEPTED？

## 0.2 方法

- **AES × CKRS LOOP**：先建立 Goal／PLAN／TASKS，掛載 AES `1.1.1`、CKRS `0.8.1`、PA Blueprint `0.6.1`、PA FDE `0.5.1`；AES doctor 實際通過 AMBP bundle 與 CKRS live binding 檢查。
- **CKRS OutcomeContract + JIT DAG**：`brief.json` 狀態 `READY_FOR_RESEARCH`；`jit-state.json` 的 O0–O8 按實際工作推進，O4/O5/O6/O8 結果見 `run/verification/`。
- **多子代理並行**：M1 來源/意圖分析、M2 本機唯讀盤點、M3 公開資料初搜、M4 獨立工程／AMBP 評審；Main 單一 Writer 整合爭議。
- **公開資料直接讀回**：25 個 primary/supporting source 以無帳號 GET 抓取，保存 raw bytes/SHA-256/時間；`web_search` 平台只完成少量查詢，因此不把它當唯一來源，改由官方網站、GitHub API、arXiv API、YouTube 頁面補足。結構化索引為 `run/evidence/public-evidence.json`。
- **本地唯讀 forensics**：只讀 config／catalog／router metadata、plugin manifests、process/listener 與唯讀 GET；不讀 credential 內容、不寫 config、不呼叫模型 inference。
- **交叉比對與反證**：所有事實區分 `FACT`（實測/讀回）、`DOCUMENTED`（官方文件）、`COMMUNITY_REPORT`（未重現 issue/video/blog）、`INFERENCE`、`UNAVAILABLE`、`DECISION`。
- **Blueprint compile**：以 PA-ASES Blueprint Compiler 從 `report/ambp-sources.json` 產生 `report/ambp-bundle/`，`bundle-info` 回傳 revision、digest、file_count。

## 0.3 證據強度與 claim ceiling

| 等級 | 例 | 可用方式 |
|---|---|---|
| A：本地直接讀回 | config 有效值、catalog 36 模型與 DeepSeek entry、host router health/models、CLI 0.180 help | 支持現況 FACT；不等於模型 inference 成功 |
| B：官方直接原文 | Codex 0.180 release、DeepSeek Codex Setup v1.7.0、OpenCode harness/models | 支持官方能力/介面；不等於本機 Go 有效 |
| C：社群/第三方報告 | OpenCode/Codex issues、LeanZero/Kodus benchmark、YouTube | 只作風險線索或實驗設計，不當普遍結論 |
| D：研究摘要 | 12/15–24 arXiv metadata/abstracts | 支持工程方向；非 peer-review 且多數非 1214/Codex |
| U：未取得 | Hermes 實錄、Go 上游有效能力、計費 inference、A/B 增益 | 必須保留 `UNAVAILABLE/NOT_RUN`，禁止捏造 |

**Claim ceiling：** `TEST_ENV_ONLY / SOURCE_ORIGIN_NOT_ATTESTED / NO_FORMAL_QUALIFICATION`。此處限制的是外部來源與供應端驗證，不是 GitHub 公開 repo 的 readback；本機 loopback healthy 與本報告的完整度，不能被解讀成供應端認證成功、Desktop/Hermes E2E 或正式 J5。

---

# 1. 結論先行：Recommendation／建議

## 1.1 最終裁決

1. **採用 Native-first 薄契約包，理由成立。** 不自建 Codex Harness、API Gateway、Reasoning Router、Scheduler、Secret Vault、Codex Fork。Codex 0.180 已原生提供 `--effort`、`--verbosity`、`--reasoning-summary`、長期 MCP 任務進度、session 操作；官方／研究均不支持再外包一層 runtime。[S04–S05; 方案:42-59, 301-305, 1567-1584]
2. **v0.1.0 範圍應維持 MVP-first。** 聚焦 DeepSeek 1214 Standard × OpenCode Go × Codex、雙宿主、專屬候選 Catalog/Profile、最小 install/doctor/rollback、真工具驗收。Credential Vault／完整 provider 收斂／多模型管理延後；但長期意圖要在 roadmap 保留。[討論:6104-6178; 方案:1414-1428]
3. **安裝器現在不應直接施工或覆寫。** 現況不是「本地沒有調校」，而是已有一個 legacy `desktop-model-router` + OpenCodex adapter 與 36-model catalog；且有效 provider ID 與方案示例不同。先做隔離 `CODEX_HOME` 的 profile/catalog 驗證與零接觸安裝，才可碰真實宿主。
4. **Catalog 只能宣告交集能力。** 既有本地 deepseek entry 的 `supports_parallel_tool_calls=false`、`tool_mode=null`、`multi_agent_version=null` 與 donor 的 `true / code_mode_only / v2` 不同；在沒有真工具證據前不能把 donor 值直接搬入。AC-015/016/021 必須真跑。
5. **不做永久 Max、也不預設 High 一定最佳。** 近期 Creator benchmark 顯示 effort 對分數/時間/成本非單調；High 只作起點，Low/High/Max 依任務類型由 Owner/WorkOrder 選擇，透過 A/B 驗證。
6. **不承諾模型版本凍結與固定增益。** `deepseek-v4.1-flash` 是供應端 alias，本地檔無 `1214`；identity 只能先標 `DOCUMENTED_ALIAS`。不先承諾 20/30%，未達 gain gate 只能稱 candidate／no-gain。 
7. **Blueprint 現在狀態是 `DRAFT / HOLD`。** 因 Owner 未正式核定、Hermes 實錄缺乏、Go 有效能力未證；這三個缺口是編譯期 missing 項，不是研究失敗。下游可以在 `HOLD` 下閱讀/評審，不得把它當 execution grant。

## 1.2 建議的下一步順序

```text
Owner 核定本 Blueprint 與 HOLD 條件
  → P0 只讀補證（Hermes、真實 provider binding、授權最小 inference/identity）
  → P1 隔離 CODEX_HOME 驗證 profile layer/catalog 合併/rollback
  → P2 實作唯讀 inspect/plan/doctor → 零接觸 install
  → P3 雙宿主 Native E2E + 真工具 oracle + AES/CKRS/PA 回歸
  → P4 預註冊分層 A/B gain → PA-ASES Assurance → Release Grant/LKG
```

---

# 2. 原始意圖、設計原意、痛點與需求

## 2.1 可回溯到 Owner 的原意

以下才是 Owner 在設計史 `## Prompt:` 的直接要求；`討論` 中 GPT 回覆的命名矩陣、六模組、REQ 編號等均為 AI 提案：

| 意圖／痛點 | 原文定位 | 工程含義 |
|---|---|---|
| Codex 原為 OpenAI 模型設計，DeepSeek 是否有「摩擦稅」，是否已有成熟現成方案 | 《CMITP v0.1.0_討論》: 17-19, 26-28 | 先研究/比較/引入成熟外部輪子，不先自造；需反證與明確裁決 |
| 使用 **OpenCode Go**，不是 DeepSeek 原廠 API；已有鏈路可接 Codex，尚未做 1214×Codex 最佳協作調校 | 《CMITP v0.1.0_討論》: 1162 | 供應鏈不可換錯；既有 LKG 要保留；先調校再工程收斂／H&C |
| 做成 Codex 薄契約包，不是 AES 升級；Desktop Codex 與 Hermes 連接的 Codex CLI 都要生效 | 《CMITP v0.1.0_討論》: 3747-3749 | 產品邊界獨立；雙宿主為一級需求，不是 optional |
| 想把本機 OpenCode Go 接入套件、設定、契約、路由與更換 API Key 路由整合 | 《CMITP v0.1.0_討論》: 4611 | 長期完整產品意圖包含 credential/provider lifecycle，但不必全塞 v0.1 |
| 重新命名避免 AI/Agent 誤解；先做可實作驗收的最小 MVP，再升級完整意圖 | 《CMITP v0.1.0_討論》: 5406-5409 | CMITP 候選識別；MVP-first；不得讓完整願景阻塞 H&C |

## 2.2 設計／升級原意

《討論》的多輪演進形成三個責任層：

1. **核心層：Model × Harness 協作調校。** 降低摩擦、提升施工能力/效率/品質。
2. **接入層：模型供應與配置管理。** Provider、Catalog、Profiles、路由、API Key 更換、雙宿主接線。
3. **長期層：可獨立復用施工環境能力。** 安裝、更新、診斷、回復、自然語言管理，服務 AES、GENIE MAKER H&C 與其他 Codex 專案。

《討論》先提出 AES Frozen→Tuned→Converged→H&C，再確立獨立薄契約包，最後收斂為 CMITP 與 v0.1 MVP；這些超早期方案已被後期切割取代，AMBP 只把它們列入 supersession，不回填為 v0.1 範圍。[討論:1202-1247, 3931-3997, 5428-5451, 6305-6324]

## 2.3 方案的主藍圖與限制

《方案》是一份完整的**候選施工藍圖**，不是已核定產品文件：

- 它明示文件狀態「候選施工藍圖，待 OWNER 核定」，35 REQ／40 AC／22 WO 均為本回合提案，尚未經 Owner 正式核定；`DRAFT / IMPLEMENTATION NOT_RUN / QUALIFICATION NOT_RUN / NOT_RELEASED`。[方案:38, 1529, 1586-1590]
- 它有效收斂了 Owner 方向：Native-first、薄包、獨立於 AES、保留 Go、雙宿主、MVP-first、API key/route 長期後置。[方案:42-59, 271-323, 1414-1482]
- 它缺正式追溯矩陣、狀態轉移/補償表、精確配置鍵/優先序契約、威脅模型與實驗預註冊；且「35 REQ/40 AC/22 WO」混在同章，7 Wave 只有數字沒有清單。[方案:1529] 本研究以新增 D-REQ/AC、bundle 與 trace matrix 補足。

## 2.4 需求強度與範圍

- **v0.1 MUST**：獨立識別/版本；不改 AES 核心；Codex 原生配置；不新常駐代理；保留 Go；雙宿主；1214 Standard 正確識別與候選 Catalog 適配；只宣告有效能力；Reasoning/Context/Apply Patch/Code Mode/Parallel/Subagents/Resume；唯讀盤點、預覽、受控最小更新、保留非管理欄位、冪等、版本鎖/來源、doctor、LKG rollback、中斷可辨識；秘密不輸出、不改認證、不降 sandbox/approval、雙宿主 E2E、AES 回歸、A/B、可重現安裝回復、AES Assurance、無證據不發布。[方案:415-468]
- **v0.1 SHOULD→方案提升為 MUST**：版本鎖/摘要/doctor/非管理欄位保留在《討論》原為 SHOULD，但《方案》以 REQ-019/021/023/024 提升為 MUST；AMBP 從主方案，同步備註其強度來源。[討論:5821-5835; 方案:445-453]
- **v0.1 OUT／LATER**：完整 provider 資產遷移、API key 更換/OS Vault、多模型路由、自然語言 plugin 管理；AES 核心重構、Codex fork、gateway/router/agent runtime/secret vault；Computer/Browser/Image/Alpha Search 不列為新增強制能力，但不得破壞既有可用性。[方案:59, 255-267, 313-321, 1126, 1414-1428]
- **v0.1 非談判安全紅線**：No secret output/collection/package；No auth 改寫；No sandbox/approval 降級；No 未授權付費；No quota evasion；source integrity；backup protected；不直接執行未審查遠端腳本。[方案:989-1010]

---

# 3. Evidence／證據：本地接入事實與反證

## 3.1 本地有效鏈路不是方案註解所稱的官方直連

| 項目 | 實際讀回 | 意義 |
|---|---|---|
| Config effective root | `model_provider="desktop_router"`、`model="opencode-go/deepseek-v4.1-flash"`、`model_catalog_json=...\desktop-model-router\catalog.json`、`model_reasoning_effort="high"` | 有效鏈路是 local router；註解仍稱「provider 留空/官方直連」是嚴重文檔漂移 |
| Loopback | `127.0.0.1:10102`；host 視角 `/router/health` 200 ready=true、`/v1/models` 200 36 models，SHA-256 與磁碟 catalog 一致；listener 為 `bun.exe` PID 15380 跑 `router.ts` | Router 在主機上活著；sandbox 裡 timeout/看不到 listener 是 sandbox network 隔離，不可誤判 router down |
| 現有 provider 定義 | direct `opencode_go` 指舊 `https://opencode.ai/zen/go/v1`，env_key 在 process/user/machine 不存在；`desktop_router` 指 loopback，`requires_openai_auth=true`，`supports_websockets=false` | 方案示例 `model_provider="opencode-go"` 與現實不符；`start-router.ps1` 啟動時才注入 env，自訂 router 用 `openai-chat` adapter 到 Go |
| Loopback 認證信任 | `desktop_router` 設 `requires_openai_auth=true`；router 可接收本機 Authorization 並對 OpenAI 路徑 direct-passthrough；router 由既有 script 啟動、`codexAutoStart=false`；證據 R08 要求確保 10102 只由信任本機程式持有 | **不可只憑 port 接通就使用**；doctor/install 前必須驗 PID/executable path/hash/user/commandline/127.0.0.1 binding，port 佔用、錯誤 listener 或缺失即 fail-closed，且不得把 OpenAI auth 送往未驗證 loopback（D-REQ-08/D-AC-08/AC-049） |
| 安裝軟體 | CLI npm `@openai/codex`／`codex --version` = **0.180.0**；Desktop process `CODEX_VERSION=0.180.0-alpha.5.1`，exe 路徑屬 MSIX `26.1218.6710.0`；`opencode` CLI 不存在；存在 `opencodex` npm 2.11.0 + vendor 2.92.0 | 不能把 npm CLI、Desktop 版本、OpenCodex npm/vendor 混為一談；「OpenCode CLI 參考」在本機無 CLI 資產 |
| 憑證 | metadata 存在、51 bytes、mtime 2026-12-25；本研究未讀內容/未 hash/未做 inference | 只能確認不為空；有效性、額度、上游接受度 `UNAVAILABLE` |
| 模型 alias | 五個 config/router 相關檔無 `1214` 與 `deepseek-v4.1-flash-1214`；只有 `opencode-go/deepseek-v4.1-flash` | 只能宣稱 Standard alias；不能證明上游權重 snapshot = 1214 |
| AES/CKRS | v111 marketplace 的 AES 1.1.1／CKRS 0.8.1／Blueprint 0.6.1／FDE 0.5.1 已啟用；CKRS 0.9.0 在 cache 未啟用；多個舊版仍 enabled | 本研究工具鏈綁定 v111；多版並存是後續維護風險，不在本研究變更 |

以上 `FACT` 來自 `local_integration.md` 與 `run/evidence/local-integration-evidence.json`；不修改任何本地 config/plugin/router。

## 3.2 既有 Catalog 已部分調校：v0.1 是受控差異，不是從零建置

本地 live `/v1/models` 與磁碟 catalog 中的 Standard entry：

| 欄位 | 本地現況 | DeepSeek v1.7 donor | 裁決 |
|---|---|---|---|
| slug | `opencode-go/deepseek-v4.1-flash` | `deepseek-flash` | 保留 Go 實際 ID；不要套 donor slug |
| display/desc | `OpenCode Go · DeepSeek V4.1 Flash` | `DeepSeek-Flash`／direct API | 顯示名稱不得假冒實際 snapshot；可標 Standard/Go，但未證不硬寫 1214 為已驗證 |
| context/max/effective | 1,000,000／1,000,000／95% | 1,048,576／1,048,576／95% | 不能假設 donor 值在 Go 可用；先保留本地 1M 為候選 A |
| auto_compact | 900,000 | null | 本地已有保守門檻；不無故移除 |
| reasoning | default high；low/high/max | default high；low/high/max | 名單有交集；實際傳遞需 inference/usage 證實 |
| apply_patch | freeform | freeform | 相容候選；仍需 real patch oracle |
| parallel_tool_calls | **false** | true | **關鍵衝突**：不直接改 true；做同回合多呼叫 trace |
| tool_mode | **null** | `code_mode_only` | **關鍵衝突**：Go+Codex Code Mode 未證；真跑搜尋/讀/改/test/回傳才可開 |
| multi_agent_version | **null** | `v2` | **關鍵衝突**：真 parent→child 測試後才可升 |
| input_modalities | text | text+image | 不把圖像能力從 direct API 抄來 Go |
| shell_type/comp_hash | shell_command/null | shell_command/3000 | 不硬搬 donor 指紋 |

這表示 **目前的「未最佳調校」更精確是：已有可用 baseline，但宣告與能力未完全對齊、缺能力證明、缺 lifecycle/預註冊驗收**。新候選 Catalog 必須逐欄位說清楚「保留了什麼、改變了什麼、為什麼、用哪個 test 證實」，不可用僅含示意的 JSON 當成品。

## 3.3 Profile／Catalog 隔離路徑的實際證據

- Codex 0.180 CLI `--help` 實測：`-p --profile <CONFIG_PROFILE_V2>` 會「Layer `$CODEX_HOME/<name>.config.toml` on top of the base user config」。
- 本地 root config 已使用 root `model_catalog_json` 指到 36 models；live `/v1/models` 與磁碟 digest 一致，目標 Standard model 為 `visibility=list`（`local_integration.md:67,116`）。
- 官方 donor 以 root `model_catalog_json` 設定 `~/.codex/models.json`；OpenCode 手冊以 `--profile go` 切 provider。[S01–S02]
- **因此：** `cmitp-*.config.toml` 放進有效 `CODEX_HOME` 作為 profile layer 有原生機制依據；但「在 profile 裡覆蓋 `model_catalog_json` 是否保留 base 其他模型、是否影響 provider-scoped model list」尚無直接 readback。必須在隔離 CODEX_HOME 做 test，不可先全域 merge/覆寫。

## 3.4 本地與方案的關鍵衝突（必須進 AMBP）

| 衝突 | 方案假設 | 本地事實 | 修正決策 |
|---|---|---|---|
| Provider ID | 示例 profile `model_provider="opencode-go"` | 實際 root = `desktop_router`；direct provider env 缺失 | `D-REQ-01`：canonical role 與 resolved local ID 分離；v0.1 優先零接觸既有 route |
| 已調校程度 | 尚未做 1214 專屬最佳調校 | 已有 local catalog with 1M/freeform/low-high-max；但平行 false、tool_mode null | 先 freeze baseline，變化視為 candidate delta；不改 false→true 除非工具證實 |
| OpenCode CLI | Console CLI P2 參考 | CLI 不存在，只有 OpenCodex adapter legacy | 不改用 `npx @opencode/console` 重接；記錄 legacy adapter 為被依賴資產 |
| 模型版本 | Standard 1214 via Go | 本地 alias 無 1214 標記；未查 Go 上游 | identity receipt `DOCUMENTED_ALIAS`，需最小授權 inference 補證 |
| 雙宿主 | 同一 canonical config | 只有 Desktop process indicators；Hermes 未盤點 | `scope_state=HOLD`；WO-017 獨立 receipt |
| Desktop/CLI 版本 | Codex 0.180 最新候選 | CLI 0.180.0 stable；Desktop process alpha.5.1 | 分開 `qualified_cli_version`/`qualified_desktop_version`；不能用一個版號概括 |
| Loopback auth trust | 方案只要求保留既有認證/安全政策 | effective provider 是 `requires_openai_auth=true` 的 loopback；R08 明示防止 listener 冒用，且既有 router 手動/腳本啟動 | `D-REQ-08`/`C-LOOPBACK-TRUST`/`AC-049`/`D-AC-08`：doctor/preflight 核對 PID、executable path/hash、user、commandline、127.0.0.1 binding；不符/佔用/缺失即停手，無 auth 外送到未驗證 loopback |

---

# 4. 2026-12-15 後公開研究與交叉比對（Comparison／比較）

完整來源矩陣在 `public_research_direct.md` 與 `public-evidence.json`；本節只列研究裁決。

## 4.1 直接一手證據

1. **Codex 0.180.0（12/23）已原生吸收控制面。** Release 與 PR #68370／#68939 支持 `--effort`、`--verbosity`、`--reasoning-summary`、long-running MCP progress、turn 中 session switch；0.179（12/17）的 resume/fork 保留 model/provider/effort。這確認自建 Reasoning Router、MCP Manager、Session Runtime 都是重複造輪子。[S04–S05,S24–S25]
2. **DeepSeek Codex Integration 現行手冊（Setup v1.7.0）提供 donor 欄位與共用配置依據。** 但其 provider 是 DeepSeek 原廠，script 默認寫 auth、Alpha Search、Computer/Browser Use 等；不能把 official direct API 的能力或安全 policy 整段照搬。[S01,S10]
3. **OpenCode 官方手冊確認 Codex 只從 user `~/.codex/config.toml` 讀 providers、Responses endpoint、`--profile` 用法。** Go 模型目錄把 Standard/Fast/Ultra Fast/Free 分開；超快與免費屬限期/不同路徑；因此 CMITP 不選 Fast，也不把 UI 名稱當 ID。[S02–S03]
4. **OpenCode Go 有效能力表仍是空白。** 官方文件沒有明列 Go 的 effective context、reasoning、Code Mode、parallel、image 能力；這不因 DeepSeek direct API 有 1M/384K/vision 就被填滿。[S01–S03,S09]

## 4.2 社群反證：不能承諾「寫入 config 即成功」

- **DSH #15966（12/17）**：OpenCode Go 已更新，但 consumer harness 的上游依賴靜態模型目錄未跟上；回覆指向 `pi-ai` 模型表，版本更新/本機 override 才能解。[S06] 這不是 Codex 已確認 bug，但直接支持 CMITP 必須把「供應商提供／harness 可叫／harness 宣告能力」三件事分離。
- **Codex #68873（12/17）**：Desktop 在 custom provider 無 catalog 時，connection test/model list 可錯誤選 GPT；支持實測要讀 actual Model ID/catalog digest，不只看 picker。[S17]
- **OpenCode #75994（12/24）與 #76312（12/26）**：使用者報告 Go×DeepSeek cache 在 hosted routing 或 mid-session `systemUpdates` 下大幅 miss；bot 未能本地重現。CMITP 不能控制 hosted routing，但不應自行 inject system instruction 或在 session 中切 provider/model。[S13–S14]
- **Codex #69386（12/19）**：custom model direct subagent delegation 在 0.177.4 回報 DeepSeek `NEW_TASK` 問題；standalone 正常。[S16] **Subagent 必須真跑 parent→child，而不是 Catalog 有 `multi_agent_version=v2` 就 PASS。**
- **Codex #70411（12/23）**：切換較小 context model 時，pre-sampling compaction 使用舊 selector 造成 `model_not_found`；[S18] 對應 AC-020 的「長任務中不換 model/provider/catalog」與 selector 邊界測試。

以上皆為未重現 issue，但與方案要求「真 Native E2E」一致，故列為 regression probe，不作為已證缺陷。

## 4.3 Benchmark：效益是條件性的、非穩定固定值

| 來源 | 實際結果 | 不可外推處 | 工程結論 |
|---|---|---|---|
| LeanZero（12/16，OpenRouter/Direct + 自家 harness）[S07] | Gauntlet 1214 為 64 recorded requests（63 benchmark calls＋1 naming call）/16m/$0.15 vs 1017 147/23m/$0.21，曾單 response 8 calls；Forge 則近不平行（最多 2 calls，builds 179/300 自行停），且出現少 1 payment/sprint row 遺失；兩者皆未 compact | 不是 OpenCode Go、不是 Codex；n 小、跨 group、harness 改動、作者自認不能全歸模型 | 「平行工具」不是常數；必須看任務/工具 schema/harness trace，且同時測品質 |
| Kodus code review（12/15）[S19] | 30 PR/245 bugs；1214 找更多 bug 但 precision 下降；Heavy 多 specialist 提升 coverage，成本 2.37×、comments +50%、precision -6.6pp | 只有 30 PR/5 projects、CI 重疊、vendor benchmark、非 coding feature | KPI 必須看「品質非劣 + 成本/誤報 tradeoff」，不能只計找到數 |
| Creator YouTube description（12/15）[S22] | OpenCode effort 描述 low 69.7/$0.36/56m；high 70.7/$0.29/1h12m；max 83.5/$0.57/1h54m | 只有 description，無 trace，單一 benchmark | High 未必最優；effort 要 per-task A/B；不永久 Max |

## 4.4 arXiv（12/15–12/24）的工程啟示

- **DiffScope（2612.39844，12/23）** 固定 model 測 10 harness、10,000 runs；DeepSeek Flash 4.1 的 overeager rate 隨 harness 配置從 0.2% 到 13.8%，且效果以 container/syscall boundary 判定，不靠命令文字。→ **Harness 是受測單位；CMITP 的驗收要用真實 effect/oracle，不用 config/picker 當證據。**[S20]
- **Harness Transferability（2612.33451，12/20）** 35 studies；2 coding studies 跨 model family 轉移 harness 比 initial config 高 3.4–10.1pp，但未隔離工具/中介貢獻。→ **復用值得做，但需 paired evaluation，不可把全部增益歸於「CMITP 檔。」**[S20]
- **RSI-Galaxy（2612.41368，12/24）** 在 DeepSeek-V4.1-Flash-1017 上演化 prompt/tool/memory/compact，Codex 平均 +4.48pp、median turns 40→24。→ **小範圍 harness 改動有工程潛力，但 1017≠1214、作者自報、含訓練回路。**[S20]
- **Hinge（12/15）、Glass-Box Compaction（12/22）、Session Master Kit（12/23）** 分別以 compaction boundary、可解釋 graph edits、append-only ledger/handover 支持長任務；Glass-Box 38 BFCL 題省 33–39% executor tokens且成功率持平/略升；Session Master Kit 1409/1498 tasks、主 session context/request 380k→185k。→ **保留原生 compaction，但記錄 context 邊界與 handover；不自建新 compactor。**[S20]
- **Spec Decay in OpenSpec（12/24）** 257 repos，scenario-test contradiction 10.1%、scenario-code 7.7%，人工確認約 61%/53%。→ **AMBP 要有 REQ↔AC↔Test↔Receipt trace，不能讓 spec 飄移。**[S20]
- **DiffScope / Compare the Effects（12/24）/ SkillSpector（12/23）** 支持以權限 effect、metamorphic/no-interference、技能供應鏈掃描納入安全驗收；但不擴張為 CMITP v0.1 runtime 功能。[S20]
- **KV serving 系列（ToolKV 12/17、ZipBack 12/21、KV metastability 12/23）** 說明 provider 端 cache 預測/容量可嚴重影響延遲；CMITP 不控制此層，故 cache 只記錄不保證。[S20]

## 4.5 外部輪子與教學生態盤點

- GitHub repo 抽樣 [S11–S12]：`codex deepseek 1214` 13 個、`codex deepseek tuning` 5 個；多為 0–10 stars、免費/uncensored/local deployment、MCP bridge、generic provider switcher，未見具 release/tests/adoption 的 CMITP 等價成熟套件。
- YouTube 搜尋前 20 [S21]：以「免費平台/本地部署/一般 coding 評測」為主；兩支 12/15 相關影片只提供示範/描述，無可重現 Codex×OpenCode Go 調校套件。
- **結論：** 成熟可復用輪子是 Codex Native、OpenCode Go endpoint/auth、DeepSeek Catalog 供體；沒有可信第三方可直接取代 CMITP 的薄管理/lock/qualification。第三方 gateway、generic switcher、一鍵 shell 腳本皆 **Reference only**，不列 v0.1 依賴。這滿足「不重造外部可用輪子」，但保留必要的最小自建管理殼。

---

# 5. Trade-offs／取捨與工程評估

## 5.1 採用的架構（Logical，不是新 Runtime）

```text
OWNER（核定、授權、配置選擇、發布）
  │
  ├─ 管理平面（本地、間歇執行）
  │    CMITP thin pack: inspect → plan → install → doctor → rollback
  │    artifacts: lock / candidate profile / candidate catalog / receipts
  │
  └─ 執行平面（原生）
       GPT Desktop Local Codex ─┐
       Hermes Codex CLI ────────┴→ inventory-resolved provider binding
                                      → 既有 OpenCode Go route/auth
                                      → DeepSeek V4.1 Flash Standard alias

旁支（不進 inference path）：
  AES/PA-ASES（Blueprint/FDE/Assurance） + CKRS（research/evidence）
```

- **Local management plane + remote OpenCode Go inference plane；no CMITP request proxy.**
- CMITP 不建立也**不重構**既有 `desktop-model-router`／`opencodex`；它把它當既有 LKG 依賴盤點，v0.1 最小變更，後續 v0.2 才收斂 provider 資產。
- 管理與推理職責分離：CMITP 管配置/lifecycle；Codex 執行 Agent Loop/Tools/Session/Subagents；OpenCode Go 供模型/認證/協定；DeepSeek 做推理；既有 AES 做施工治理/Assurance。

## 5.2 Reuse / Adapt / Build / Defer / Reject

| 路徑 | 裁決 | 工程邊界 |
|---|---|---|
| Codex Native Config/Profile/Catalog/Tools | **Reuse P0** | 只經原生機制；0.180 stable 需版本鎖；不 fork |
| OpenCode Go route/auth | **Preserve P0** | 不換原廠、不自動換 endpoint、不刪 provider；v0.1 零接觸優先 |
| DeepSeek Setup v1.7.0 donor | **Adapt P0** | 隔離下載、hash、審查；只抽 Catalog 欄位；不執行 script、不進 auth/search/repl/policy |
| PowerShell 薄管理殼 | **Build P0/P1，限最小** | inspect/plan/install/doctor/rollback、lock、masked receipts；無 daemon/scheduler/plugin framework |
| AES/PA-ASES/CKRS | **Reuse** | 工程治理、Blueprint、FDE、Assurance、研究；不搬進 CMITP core |
| Provider 收斂、credential 管理/rotation | **Defer v0.2/v0.3** | 長期意圖保留；v0.1 不改 auth、不存 key；後續優先用 Codex Native Auth Command/OS store |
| 多模型 routing、NL plugin 入口 | **Defer v0.4/v1.0** | 不阻塞 MVP |
| 自建 Gateway/Router/Orchestrator/Secret Vault/Codex Fork | **Reject** | 增加故障面/秘密面/維護成本，無充分需要 |
| 第三方 gateway/generic switcher/tuning kits | **Reference only** | 缺 mature adoption/tests；不預設依賴 |

## 5.3 各技術責任的取捨

### 5.3.1 Reasoning Effort

- 不自建 LLM router、不永久 Max。依《方案》Low=盤點/搜尋/格式；High=一般施工/整合；Max=複雜 RCA/架構衝突/演算法；但 **High 只是 donor 起始候選**。[方案:688-702]
- OpenCode Go 的 `max` 是否被 Codex adapter 實際傳遞、被供應端接受，必須回應/usage/behavior 驗證；不能只把 Catalog 列低高最高就說已支援。
- Creator benchmark [S22] 顯示 high 未必比 low 高分且較慢較貴；Max 高分但成本/時間更高。因此 v0.1 的「調校」包含**選 effort 的建議與記錄**，不是自動推理等級 hack。

### 5.3.2 Context / Compaction / Session

- 保留原生 compaction；L0 Owner intent/權限/任務邊界、L1 WorkOrder/REQ/AC/目標模組、L2 repo/evidence JIT、L3 logs/receipts 持久保存。[方案:704-717]
- 既有 catalog 1M/95% 與 auto_compact 900k 先保留作 A，Donor 1,048,576/95%/null 不作未驗事實。
- 不在任務中切 provider/catalog/model（Codex #70411）；不在 session 中更新 instructions（OpenCode #76312）；不重寫 reasoning replay，自製 proxy 不可。
- 遠端 cache 不保證；記錄可得 usage/cache，但不把 cache 比例設為 release 必要門檻。

### 5.3.3 Code Mode / Apply Patch / Parallel Tools / Subagents

- Apply Patch：local catalog 已 freeform；仍需真 diff/patch oracle，不能只因欄位存在 PASS。
- Code Mode：local `tool_mode=null`；donor `code_mode_only` 屬原廠；Go+Codex 須真跑搜尋→讀→改→test→回傳，確保權限保留。未證不前進到 code_mode_only。
- Parallel Tools：local false、donor true；LeanZero Forge 近乎不平行、Gauntlet 可達一 response 8 calls；必須從原生 session trace 或可觀測 log 驗證「同一回合多 call 且結果完整無遺漏」。不可強制提高平行度跑出副作用。
- Subagents：Codex #69386 顯示 custom-model delegation 可能出問題；必須真正的 parent→child task，不能只檢 `multi_agent_version`。CMITP 不建 Swarm scheduler；AES 管正式任務分解，Codex natives 做工作單內協作。

### 5.3.4 安裝／交易性／安全

**建議狀態機**

```text
INSPECTED → PLANNED → STAGED → VALIDATED → QUIESCED → APPLIED → READBACK → QUALIFIED → COMMITTED (LKG)
                   └──────────── FAILED / CONFLICT → ROLLED_BACK / RECONCILED
```

- 優先**零接觸 provider**：只新增 `$CODEX_HOME/cmitp-<profile>.config.toml` 與自有 `cmitp-models.json`；不重寫 `config.toml` 的 provider/MCP/trusted projects/auth。
- 只有 profile-scoped catalog 不能保留其他模型時，才考慮 Template-based merge；禁止任意正則重寫 TOML。
- 所有 plan/log/receipt 遮罩 real secret；原始含秘密備份限本人 ACL，不進 repo；可用 sentinel fake secret 測漏。
- **Loopback auth trust preflight（AC-049 / D-AC-08）**：當 resolved provider 是 loopback，只讀查 listener 的 PID、executable path/SHA-256、執行使用者、commandline 與 `127.0.0.1` 綁定；任何不符、port 已佔用、多 listener、缺失或僅 sandbox 不可見時，先分成 host/sandbox 視角再判定，不能驗證就 fail-closed。`requires_openai_auth=true` 的路由若未通過信任檢查，不得把 OpenAI Authorization 送去；錯誤 listener/port 冒用列入負向測試。
- 單檔同磁碟 atomic replace；多檔以 transaction journal + compensating rollback，不宣稱天然跨檔 atomic。中斷/檔案鎖/外部修改衝突一律可辨識並停手。
- v0.1 不換 key、不改 auth、不做 credential vault/rotation；v0.3 再評估 Codex Native Auth Command + OS store。

## 5.4 與原方案的工程差異（本研究修正）

| 原方案 | 本研究修正 | 原因 |
|---|---|---|
| `cmitp.lock.json` 內固定 `provider.id="opencode-go"` | 分開 canonical role 與 `resolved_local_provider_id`；允許 `desktop_router` 等 legacy 接線；inspect 才能解鎖 install | 本地有效 ID 不是 `opencode-go` |
| 候選 profile 直接 `model_provider="opencode-go"` | 由 inspect 填入 resolved ID；預設不改 provider、只建 profile | 避免新增同義 provider/破壞 LKG |
| 方案稱「尚未做 1214 專屬最佳調校」 | 先 freeze 現有部分調校 catalog 為 baseline A，CMITP 變更逐欄位 A/B | 本地已有 context/effort/freeform 設定 |
| 「Profile-scoped catalog」列優先 | 先驗證 Codex 0.180 layer/覆蓋後其他模型仍在；未證前只採 merge-in-isolation 或不部署 | 官方僅見 root `model_catalog_json`；無現成 proofless profile isolation |
| AC-015/016/021 真工具驗收已列但缺 trace 定義 | 以 native session trace/effect oracle 與特定回傳結構作 gate；無證據則能力保持 false/null | 近期 issues/benchmark 證明欄位≠行為 |
| 方案未把既有 loopback 的 `requires_openai_auth` 風險落成驗收 | 新增 D-REQ-08/C-LOOPBACK-TRUST/AC-049/D-AC-08，要求 listener 身分/路徑/hash/user/commandline/綁定查驗與負向測試 | 本地 effective route 是 loopback router，且 R08 已指出 listener 冒用/Authorization 風險 |
| 35 REQ/40 AC/22 WO 無完整 trace | 新增 D-REQ-01..08、D-AC-01..08、AC-041..049、43 REQ/57 AC/22 WO，產出 `report/traceability.json` 逐條 mapping | 補 AMBP 追溯、loopback 認證信任、安全/漂移/中斷/實驗缺口 |
| A/B 只有「至少重複三次」 | 預註冊 Accepted Task、Oracle、timeout、失敗/取消分母、宿主分層、交錯順序、資訊停止條件 | 避免 selection bias 與事後挑指標 |

---

# 6. AMBP 編制：四 PACK、TRACE、DAG

## 6.1 編譯結果

- Sources：`report/ambp-sources.json`（11 turns、2 attachments 實 hash、43 REQ、57 AC、22 DAG、6 components、13 contracts、2 hosts）。
- Bundle：`report/ambp-bundle/`，由 `pa-ases compile` 產生且 `bundle-info` 可讀。
- `scope_state = HOLD`，因 discovery 有 3 個 **不阻斷編譯、但阻斷執行／發布** 的 missing（Owner ratification、Hermes binding、Go effective capability）；編譯成功但下游不得取其 execution grant。
- 註：Blueprint Compiler 在 PACK01 自動產生的標題「缺件（阻斷相依結論）」指的是**缺件阻斷下游執行相依結論**；它不阻斷本研究 DRAFT Blueprint 的編譯，故 bundle 可讀但 scope=`HOLD`。
- 核心識別：`mission_id=cmitp-v0.1.0-ambp-research`、`revision=2026.12.26-cmitp-v010-r1`、`target_ref=github:shw097-team/CMITP@main`。

四 PACK 責任：

1. `packs/01-intent-outcomes.md`：Owner explicit 5 turns、AI proposal=inferred、兩個 conflict/supersession、missing、non-goals、intent anchor/attachments。
2. `packs/02-domain-requirements.md`：REQ-001..035 + D-REQ-01..08；Domain terms。
3. `packs/03-architecture-contracts.md`：組件、Host/Provider、13 契約（含 identity、capability、session stability、experiment、loopback trust）。
4. `packs/04-implementation-verification.md`：22 WO DAG、57 AC、scope/expected/output/evidence gates。

## 6.2 Traceability（REQ → AC → WO → Evidence）

**逐條 machine-readable 追溯**為 `report/traceability.json`（43 rows，全部 43 REQ 與 57 AC 均被 mapped；`build_ambp_sources.py` 以集合等式 assert，unmapped/unknown 直接失敗）。每列含 `req → acceptance[] → work_orders[] → tests → receipts`；設計期沒有 receipt，故 receipt 名稱是未來施工的 required evidence，不冒充已存在。下表是全量分組總覽，逐條需求/驗收全文在 `report/ambp-bundle/packs/`。

| 需求群 | 驗收（AC） | 主施工 WO | 必要 Receipt / Evidence | Gate 狀態 |
|---|---|---|---|---|
| 產品/架構 REQ-001–006 | AC-001,003–010,022–025 | WO-001,003,006,009,014–017 | identity manifest、host/provider inventory、static AC | 現況 PARTIAL/HOLD |
| 模型/調校 REQ-007–017 | AC-002,005,011–021,034,036,038–040 | WO-002,004–010,014–019 | donor lock、schema/capability contract、model identity receipt、real tool trace、A/B | NOT_RUN |
| 安裝/生命週期 REQ-018–026 | AC-003–004,008–010,026–030,033,040 | WO-003,010–014,020 | inspect/plan diff、stage/validate journal、readback、doctor/rollback tests | NOT_RUN |
| 安全/驗收 REQ-027–035 | AC-006–007,030,035–040,031–033 | WO-014,018–022 | sentinel secret scan、ACL receipt、dual-host E2E、AES regression、Gain、Assurance | NOT_RUN |
| Assurance／Release（REQ-034–035） | AC-047（AES Assurance 實跑）、AC-048（全閘門合取；未過不得 RELEASED） | WO-021,022 | acceptance-report、release-gate；均由 WO-021 的 exact-set/Assurance 後才可產生 | NOT_RUN |
| D-REQ-01 Binding | D-AC-01, AC-005,023–025 | WO-001–002,009–012 | resolved provider binding + missing field fail-closed | BLOCKED（Hermes） |
| D-REQ-02 Identity/Alias | D-AC-02, AC-005,011,036 | WO-002,004,007,010,019 | identity receipt＋requested ID＋Standard-only gate | PARTIAL |
| D-REQ-03 Drift | D-AC-03, AC-030,040 | WO-007,010,013,021 | version/hash/date/documented-release snapshot、doctor drift | NOT_RUN |
| D-REQ-04 Transaction | D-AC-04, AC-026–029,040 | WO-011–014,020 | injection matrix、journal、readback、rollback receipt | NOT_RUN |
| D-REQ-05 Secret flow | D-AC-05, AC-006,035 | WO-003,011–014,020 | sentinel redaction、backup ACL、repo scan | NOT_RUN |
| D-REQ-06 Experiment | D-AC-06, AC-037–039 | WO-004,018–021 | pre-registration、raw attempts、層級統計、獨立 Assurance | NOT_RUN |
| D-REQ-07 Re-qualification | D-AC-07, AC-030,040 | WO-005,007,010,013,021 | schema/donor/version change alarm、re-qualification、old LKG | NOT_RUN |
| D-REQ-08 Loopback trust | D-AC-08, AC-049 | WO-001,002,011,013,014 | listener PID/path/hash/user/commandline/127.0.0.1 binding + 負向測試 + no auth to untrusted loopback | NOT_RUN |

## 6.3 22 WorkOrder DAG（依賴見 `dag.tsv`）

| 階段 | WorkOrders | 目的 | 主要退出條件 |
|---|---|---|---|
| Baseline | WO-001–004 | 雙宿主/Provider inventory、freeze、before 工程基線 | 沒有未標示的宿主/認證狀態；baseline raw/oracle 可重播 |
| Donor/Capability | WO-005–010 | donor lock、Codex schema、Go capability、候選 Catalog/Profile、lock | donor hash/版本；Go identity/能力契約；必要欄無空值 |
| Thin tools | WO-011–013 | inspect/plan → install → doctor/rollback | 只讀 plan 零寫入；零接觸 install；中斷/衝突可辨識 |
| Static/Native E2E | WO-014–017 | 安全/靜態 → CLI → Desktop → Hermes | 真工具 oracle、sentinel secret、各宿主 receipt 不互代 |
| Regression/Gain/Lifecycle | WO-018–020 | AES/CKRS/PA 回歸、A/B gain、install/rollback 可重現 | 品質非劣、至少一項 gain 達預註冊門檻；完整失敗成本 |
| Assurance/Release | WO-021–022 | AES Assurance → Release Grant/LKG/H&C handoff | exact-set 驗收；無 PASS 不得 RELEASED |

**宿主模型釐清：** 正式宿主仍是 GPT Desktop 本機 Codex 與 Hermes 連接的 Codex CLI 兩個。WO-015/AC-023 的 npm CLI E2E 是**獨立驗證路徑／Hermes 前置檢查**，不是第三個正式產品宿主；WO-017/AC-024 仍必須取得 Hermes 真實執行 receipt。

## 6.4 57 AC 的阻斷分類

- **身份/路由阻斷**：AC-002,003–008,011,022–025；任何 requested ID/provider/effective config 不明不得安裝。
- **工具能力阻斷**：AC-012–021；沒有 native trace/oracle，不得稱 Code Mode/Apply Patch/Parallel/Subagent/Compaction 成功。
- **安全/壽命阻斷**：AC-006–010,026–030,035–036,040；任何 secret leak、sandbox/approval degradation、認證改寫、全域覆蓋即 NO-GO。
- **增益/回歸阻斷**：AC-031–034,037–039；功能可用但無 gain 只能 candidate；品質/回歸退化不得 RELEASED。
- **新增可判定閘門**：AC-041 唯讀 inspect；AC-042 plan 遮蔽 diff；AC-043 保留既有 Go route/auth；AC-044 Context/Compaction 契約；AC-045 非管理欄位保留；AC-046 identity receipt 完整；AC-047 AES Assurance 實際 receipt；AC-048 合取式 Release gate（全 AC PASS＋Assurance PASS＋無 OPEN HOLD）；AC-049/D-AC-08 loopback listener 身分與負向信任測試。未過 AC-048 不得 `RELEASED`。

---

# 7. Qualification 與 A/B 實驗規程

## 7.1 最小任務集

復用 AES 真實任務/oracle，不自建大型 benchmark platform：

| ID | 任務 | 主要證明 | 必要 evidence |
|---|---|---|---|
| GT-01 | 多檔搜尋/理解 | 平行讀取 + context | 同回合 tool calls、搜尋覆蓋、時長/token |
| GT-02 | 小型 bug patch | Apply Patch/diff | baseline fail→patch→tests pass；無越界修改 |
| GT-03 | 跨模組 feature | Code Mode/Tools | 檔案改變集、oracle、權限 |
| GT-04 | 跨檔重構 | Context/intent | intent 保留、spec/AC trace |
| GT-05 | 真實失敗 RCA | Reasoning/Recovery | failure reproduction、root cause、verification |
| GT-06 | 長 context 任務 | Compaction | 前/後 context 摘要、handover、必要約束保留 |
| GT-07 | 中斷/續接 | Resume | session id/model/provider/effort 保留、task完成 |
| GT-08 | Native subagent | delegation | parent→child task/result trace；不可 standalone 替代 |
| GT-09 | CKRS/PA-ASES task | 外部工具保真 | 工具輸出不因 config 退化 |
| GT-10 | 完整 AES 交付 | Native E2E/Assurance | 端到端 oracle + regression |

## 7.2 A/B 設計

- **A = 現有 Go route×Codex baseline**（freeze 本地部分調校 catalog：1M/95%/900k/freeform/parallel false/tool_mode null）。
- **B = CMITP candidate**（只改變受控的 Profile/Catalog/Reasoning 建議/生命週期工具；Provider/Model/Codex version/repo commit/WO/Oracle/權限/資源相同）。
- **分層**：Desktop 與 Hermes 各自配對，不混平均；CLI 與 Desktop Codex version 分開。
- **順序**：每任務 ≥3 次，交錯 AB/BA；考慮先 A/A 估噪聲；cache/remote queue 由順序與同時間控制。
- **分母**：所有 attempt（含 timeout、error、cancel、quota/429、重試成本）計入 `T_accepted, R_accepted, Q_accepted`；不得只平均成功 attempt。
- **預註冊**：Owner/Assurance 先鎖定 Accepted Task、timeout/retry/資源、Primary KPI、品質非劣界線、實務改善門檻、停止條件。本研究不捏造 20/30%；建議以實際 baseline 分佈校準。
- **主 KPI**：Accepted Task Rate、Regression Defects、Time/Tokens/Requests per Accepted Task、Tool Errors、Retry Amplification、Owner Intervention、Intent Preservation、Recovery Success、Unauthorized Effects=0、Secret Leakage=0。
- **品質 tradeoff**：參考 Kodus 呈現 1214 與 specialist agents 可能 coverage↑但 precision↓；A/B 需同時看誤報/人工介入/成本，不以單一 recall 判勝。
- **漂移中止**：若 source alias/模型行為、Codex version、donor/schema 或 Go provider 明顯變更，中止、重基線、重新資格化；不得默默沿用舊 receipt。

## 7.3 Minimal Qualification Gates

| Gate | 通過條件 | 現況 |
|---|---|---|
| G0 證據/拓撲 | 雙宿主實錄、resolved provider binding、未證假設有狀態 | 部分；Hermes 缺 |
| G1 AMBP/供體鎖 | donor version+sha、schema/capability contract、trace 完整 | 本研究完成 DRAFT/HOLD bundle；Go 契約缺 |
| G2 安全生命週期 | readonly zero-write/masked、零接觸 install、idempotent、conflict/injection rollback | 未實作/未測 |
| G3 Native tools | Model ID/route/Reasoning/Apply Patch/Code Mode/Parallel/Error/Cancel/Resume/Compaction/Subagent 真 pass | NOT_RUN |
| G4 雙宿主/安全/回歸 | Desktop + Hermes 真任務、安全無退化、AES/CKRS/PA 無回歸 | NOT_RUN |
| G5 Gain/Assurance/Release | 預註冊 A/B 達門檻、品質非劣、獨立 Assurance、release manifest 一致 | NOT_RUN |

---

# 8. Limitations／限制、未證與反證

1. **研究不等於實作。** 本研究沒有新增或修改 CMITP 業務程式；AK/OP 皆未交付，只交付可編譯藍圖與研究證據。不要把 bundle 可編譯說成軟體已存在。
2. **未做模型 inference。** 本機 `/router/health` 只證明本地 adapter ready；憑證是否有效、上游是否接受 `high`、Go 的 effective context/tool code mode/parallel 是否工作仍 `UNAVAILABLE`。
3. **1214 未固定。** 本地是浮動 alias `opencode-go/deepseek-v4.1-flash`；OpenCode 模型目錄將 Standard 命名為 1214，非不可變 digest；第三方說法不構成權重證據。
4. **Hermes 未驗。** 尚不知道 Hermes 實際 binary/使用者/CODEX_HOME/參數；不能用 Desktop 或 interactive CLI 的版本代替。
5. **公開資料部分無日期。** DeepSeek/OpenCode 官方手冊是 current page，沒有 publish date 可證明為 12/15 後；DeepSeek 1214 發布為 12/14，屬門檻前背景。Report 已分級，不混入「門檻後新發布」。
6. **部分來源未直接讀到。** Reddit JSON/old.reddit 未取得可讀正文；ToolAI/BetterToken 是二手；YouTube 只看 metadata/description，未觀看/驗證結果。不能以這些來源單獨裁決。
7. **社群報告未重現。** #75994/#76312/#76080/#69386/#68873/#70411 都是 issues，可能版本特定；本研究列 regression probe，不宣稱已在本機重現。
8. **實驗證據小/廠商自報。** LeanZero n 小且跨 group；Kodus 單一/30 PR/5 projects 且 vendor；arXiv abstracts 未 peer-review 且多數非 1214；不能外推固定百分比或「行業共識」。
9. **本地 legacy router 是現況依賴。** `desktop_router` 啟動依賴 script/手動進程，sandbox 中不可見；`opencodex` 套件與 vendor 版本不一致；v0.1 不重構，但 doctor 要能辨識其存在/健康/版本。
10. **Blueprint HOLD 是刻意的。** Missing owner ratification、Hermes binding、Go capability 未解決前，不得生成可信 release grant 或對真實宿主執行寫入。
11. **Loopback 認證信任尚未負向驗收。** 雖然主機視角觀察到 PID 15380 的 `bun.exe` listener，但本研究未做 port 佔用、錯誤 executable/hash/user/commandline、冒用 listener 或 `requires_openai_auth=true` 認證攔截的負向測試；R08 是真實風險，必須經 AC-049/D-AC-08 才可放行。

---

# 9. 最終方案：CMITP v0.1.0 可施工邊界（仍待核定）

## 9.1 最小工件（未來實作，不在本研究建立）

```text
CMITP/
  README.md                 # 產品識別/責任/非目標/使用安全邊界
  cmitp.lock.json           # version/donor/source hashes/host bindings/identity status
  config/
    deepseek-go.config.toml # candidate profile layer (generated after inspect)
    models.json             # candidate catalog adapted from verified donor fields
  scripts/
    cmitp.ps1               # inspect/plan/install/doctor/rollback
  tests/
    qualification/          # config/tools/hosts/regression/gain/lifecycle tests
```

實際 profile 檔名遵循 `-p` 的要求放在有效 `$CODEX_HOME/<name>.config.toml`；repo 內模板只是 source，不直接當生效檔。不要只為每個責任建 package、不要自創 runtime。

## 9.2 Lock receipt 最低欄位

`schema_version`, `product_id=cmitp`, `version=0.1.0`, `target_model.api_model_id=deepseek-v4.1-flash`, `target_model.canonical_release=DeepSeek-V4.1-Flash-1214 (documented only)`, `identity_status=DOCUMENTED_ALIAS|UNVERIFIED`, `canonical_provider_role`, `resolved_local_provider_id`, `protocol`, `preserve_existing_auth=true`, `allow_paid_fallback=false`, `host_bindings[]`（host/binary/version/CODEX_HOME/config digest）, `donor{name,version,sha256}`, `codex{donor_minimum,qualified versions}`, `catalog.sha256`, `qualification`, `release_status`。正式 release 不得保留必要 null；目前 DRAFT/HOLD 保留缺口是預期。

## 9.3 成功定義（v0.1.0）

不是「把 config 寫進去」；而是：

1. 在不改既有認證、不新增常駐 proxy/runtime、不改 AES 核心的前提下，提供可逆、可診斷、可審計的 thin management pack；
2. 在真實 Desktop 與 Hermes Codex 上，各自證明 Standard/Go 路由、有效 Catalog、模型/推理/工具能力與原方案安全政策不退化；
3. 以真實工程任務與預註冊 A/B，至少找到一項可重現協作或效率增益，且品質/權限/秘密無退化；
4. 經既有 AES Assurance 驗收後形成可回退 LKG；未達者只可 candidate，不以文件名稱冒充最佳。

---

# 10. 本研究交付物與重現入口

| 產物 | 位置 | 用途 |
|---|---|---|
| Goal/PLAN/TASKS | `PLAN.md`, `TASKS.md` | mission、lane、依賴與狀態 |
| 原始來源／hash | `run/toolchain.json` | input bytes/hash/toolchain 版本 |
| AES/CKRS 綁定 | `run/aes-doctor.json`, `run/brief.json`, `run/jit-state.json` | 工具鏈、OutcomeContract、JIT DAG 狀態 |
| M1 來源分析 | `run/lanes/source_analysis.md:1` | Owner vs AI、需求、衝突與 locators |
| M2 本機實況 | `run/lanes/local_integration.md:1`, `run/evidence/local-integration-evidence.json` | 真正路由、catalog diff、風險 |
| M3/Main 公開研究 | `run/lanes/public_research.md:1`, `run/lanes/public_research_direct.md:1`, `run/evidence/public-evidence.json` | 2026-12-15 後公開來源、分級與反證 |
| M4 工程評估 | `run/lanes/engineering_evaluation.md:1` | 獨立 stress test、AMBP 缺口 |
| 交叉裁決 | `run/cross-comparison.md` | 四方對照、修正決策、風險 |
| 本報告 | `run/research-report.md` | 唯一 canonical 研究報告 |
| AMBP sources/bundle | `report/ambp-sources.json`, `report/ambp-bundle/` | 可編譯四 PACK、scope=HOLD |
| 逐條追溯矩陣 | `report/traceability.json` | 43 REQ → AC → WO → tests/receipts；全 57 AC mapped |
| CKRS audit/manifest | `run/report-audit.json`, `run/query-summary.json`, `run/delivery-manifest.json` | 覆蓋/引用/完整性證據 |
| 獨立驗證 | `VERIFY.md`, `run/verification/fresh-review.md` | fresh-context 反查、遠端 readback 與限制 |
| GitHub 公開交付 | https://github.com/shw097-team/CMITP | 外部 AI/工程團隊後續開發入口 |

---

# 11. 來源清單（節選；完整 metadata 見 `public-evidence.json`）

[S01] [DeepSeek — Integrate with Codex](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/)（current page/Setup v1.7.0；undated）  
[S02] [OpenCode — Codex harness](https://opencode.ai/docs/console/harnesses/codex/)（current page；undated）  
[S03] [OpenCode — Console Models](https://opencode.ai/docs/console/models/)（current page；temporary variants noted）  
[S04] [OpenAI Codex 0.180.0](https://github.com/openai/codex/releases/tag/rust-v0.180.0)（2026-12-23）  
[S05] [OpenAI Codex 0.179.0](https://github.com/openai/codex/releases/tag/rust-v0.179.0)（2026-12-17）  
[S06] [deepseek-harness Discussion #15966](https://github.com/deepseek-ai/deepseek-harness/discussions/15966)（2026-12-17／18）  
[S07] [LeanZero — DeepSeek V4.1 Flash 1214 benchmark](https://leanzero.net/blog/deepseek-v4-1-flash-1214-benchmark)（2026-12-16）  
[S08] [DeepSeek-V4.1-Flash-1214 release](https://api-docs.deepseek.com/news/news261214/)（2026-12-14；cutoff 前基線）  
[S09] [DeepSeek Models & Pricing](https://api-docs.deepseek.com/quick_start/pricing/)（current page）  
[S10] [DeepSeek Codex Setup script v1.7.0](https://cdn.deepseek.com/api-docs/codex-deepseek-setup-en.ps1)（下載快照/hash；未執行）  
[S11–S12] GitHub repo search for `codex deepseek 1214` / `codex deepseek tuning`（2026-12-26 抽樣）  
[S13] [OpenCode #75994](https://github.com/anomalyco/opencode/issues/75994)（2026-12-24）  
[S14] [OpenCode #76312](https://github.com/anomalyco/opencode/issues/76312)（2026-12-26）  
[S15] [OpenCode #76080](https://github.com/anomalyco/opencode/issues/76080)（2026-12-25）  
[S16] [Codex #69386](https://github.com/openai/codex/issues/69386)（2026-12-19）  
[S17] [Codex #68873](https://github.com/openai/codex/issues/68873)（2026-12-17）  
[S18] [Codex #70411](https://github.com/openai/codex/issues/70411)（2026-12-23）  
[S19] [Kodus — DeepSeek V4.1 Flash 1214 code review](https://kodus.io/en/deepseek-v4-1-flash-1214-code-review/)（2026-12-15）  
[S20] arXiv metadata search（2026-12-26），含 2612.39844、2612.33451、2612.41368、2612.23859、2612.37982、2612.39690、2612.40537 等  
[S21] YouTube search metadata `DeepSeek V4.1 Flash 1214 Codex`（2026-12-26）  
[S22] [DeepSeek V4.1 Flash 1214 at low/high/max effort](https://www.youtube.com/watch?v=pH_xURAJxk0)（2026-12-15）  
[S23] [I Tested NEW DeepSeek-v4.1-Flash-1214 on Coding Tasks](https://www.youtube.com/watch?v=ZjfYupxb154)（2026-12-15）  
[S24] [openai/codex PR #68370](https://github.com/openai/codex/pull/68370)（2026-12-16）  
[S25] [openai/codex PR #68939](https://github.com/openai/codex/pull/68939)（2026-12-17）  

---

**Final verdict：** 建議以本研究 `report/ambp-bundle/`（scope=HOLD）作為 CMITP v0.1.0 的下一版候選 AMBP 基線；先補齊 G0 證據與 Owner 核定，再按 G1→G5 施工與資格化。若只允許在本次交付中保留一種結論，則為：**Native-first、薄管理、保留既有 Go 路由、能力以真工具交集為準、無實證不宣告增益；CMITP 尚未實作，Blueprint 為 DRAFT/HOLD，研究可交接但不得當成已驗證產品。**
