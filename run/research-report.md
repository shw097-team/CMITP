# CMITP v0.1.0 — DeepSeek 1214 Native Tuning MVP
## AMBP 編制研究報告（R3：准入 AMBP 編制／OpenCode Go 官方 Responses 直連）

| 項目 | 內容 |
|---|---|
| 產品識別 | **CMITP — Codex Model Integration & Tuning Pack**／Codex 模型接入與協作調校包 |
| 版本／研究修訂 | v0.1.0；**研究修訂 R2 — Official Go Responses Direct Correction；AMBP 准入修訂 R3** |
| AMBP 准入 | **ADMITTED_FOR_AMBP_COMPILATION（Owner explicit，`AMBP/ADMISSION.json`）；execution scope_state = HOLD** |
| 正式接入主線 | **Codex → OpenCode Go 官方 Responses 直連 → DeepSeek V4.1 Flash 1214** |
| Legacy Loopback 定位 | 僅既成 baseline A／Owner 手動 fallback；**不是 v0.1 正式目標、預設路由或自動 fallback** |
| 修正依據 | Owner 明確指出：Legacy 已在用，另外建立非閹割版 OpenCode Go 官方 Responses 直連才符合原始意圖；要求只補必要研究、不重做既有研究 |
| 主方案來源 | `source/CMITP v0.1.0_方案.md`（1,652 行）為主文件；`source/CMITP v0.1.0_討論.md`（6,410 行）為設計史；**Owner 原意與 R2 更正優先於 AI-blueprint 的舊基線** |
| R1 處置 | R1 報告把 Legacy Loopback 當主路線的基線已 **superseded**；R1 的資料盤點、官方/公開研究與證據保留重用，不再作決策基線 |
| 研究狀態 | **RESEARCH_AND_AMBP_CORRECTED / OFFICIAL RESPONSES TEXT+2-TOOL SMOKE VERIFIED / FULL NATIVE E2E & A-B NOT_RUN** |
| 藍圖狀態 | **R3 `ADMITTED_FOR_AMBP_COMPILATION / EXECUTION-HOLD`**；bundle revision `2026.12.26-cmitp-v010-r3-admitted` |
| 實作／資格化 | CMITP 尚未實作；已跑 Owner 授權最小計費 `/responses` 文字 smoke 與雙 function-call emission smoke；尚未 Desktop/Hermes native E2E、完整 tool-result loop/CodeMode/Subagent/Compaction、A/B gain、Release Grant |

> **R2 核心裁決：** v0.1 的正式技術路線必須是 **OpenCode Go 官方 Responses 直連**。Legacy Loopback 已經是現有可用資產，不需要再被當成研究/施工的主角；保留它只是為了 zero-risk baseline A 與 Owner 手動退回。官方 endpoint、模型 metadata、非計費 auth/usage，以及 Owner 授權的最小計費 `/responses`（high 文字回 OK；low 同 response 回兩個 function_call）均已實測；仍未跑的是 Desktop/Hermes native activation、完整 tool-result loop/CodeMode/Subagent/Compaction、A/B 增益與正式 Assurance。

---

# 0. 修訂紀錄與研究範圍

## 0.1 R1 錯在哪裡

R1 正確辨識本地有效設定是 `desktop_router → 127.0.0.1:10102 → OpenCode Go`，也正確指出它與方案示例不同；但 R1 把「不能破壞現有可用環境」錯讀成「保留 Legacy Loopback 為 v0.1 正式主基線」，並將官方 Responses 直連遷移延後。這使手段凌駕目的，與 Owner 的原始目標不符：

- 原始目標是**降低模型×Harness 磨合、取得最好可複用施工管線**；
- OpenCode Go 已可用，不等於要保留已落後的 Legacy 轉接實作；
- 保留 Go 訂閱與認證來源，應實作為**新增官方 Responses 直連**，而不是保護舊 proxy；
- Legacy Loopback 的價值只在現成 baseline 與退回路徑，不是正式目標。

## 0.2 R2 只補必要研究，不重複 R1

R2 沿用且不重跑：

1. 《方案》與《討論》全量意圖/需求/衝突分析（`source_analysis.md`）；
2. 本地 Codex/CKRS/AES、catalog、router、process、credentials metadata 的唯讀盤點（`local_integration.md`）；
3. Codex 0.180、DeepSeek 1214、OpenCode 官方頁、GitHub issues、LeanZero/Kodus benchmark、arXiv、YouTube 等既有公開研究（`public_research_direct.md`）；
4. 工程 reuse-vs-build 與 AMBP 缺口壓力測試（`engineering_evaluation.md`）。

R2 新增且只針對 direct-route 缺口：

- 官方 OpenCode `codex.mdx`、Go guide、Model List API 文件；
- 公開無憑證 `GET /inference/go/v1/models` 官方 Go model metadata；
- 本地既有 OpenCode Go 憑證的**非計費** GET `/models` 與 `/usage` preflight；
- AMBP R2 的 Provider/Direct Profile/Credential env/Activation/Rollback 修正。

## 0.3 方法與 claim ceiling

- 使用 AES `1.1.1`／CKRS `0.8.1`／PA Blueprint `0.6.1`／PA FDE `0.5.1`；R2 修正研究在 `direct-revision/` 建立新的 CKRS brief/JIT 與 delta report，主報告唯一 canonical 仍為本檔。
- 公開請求只 GET、無 Cookie/憑證（Go models API public）；本地 auth probe 只在記憶體讀既有憑證，未記錄值，僅 GET 非生成端點。R2 後段在 Owner 明確授權下，另以同一憑證發送最小計費 `POST /inference/go/openai/v1/responses` 文字 smoke 與雙 function-call smoke；金鑰值未落盤/輸出。
- `claim_ceiling = TEST_ENV_ONLY / SOURCE_ORIGIN_NOT_ATTESTED / DIRECT_HTTP_SMOKE_ONLY / NO_FORMAL_QUALIFICATION`。
- **官方直連目前等級：** 官方文件 contract + 官方 Go model metadata + 本地 key `/models` `/usage` 200 + 官方 `/responses` HTTP 200 completed 文字/雙工具呼叫 smoke；**尚未** Desktop/Hermes native E2E、完整 tool-result loop、A/B gain，故不得稱產品 E2E 已完成。

---

# 1. Recommendation／建議（R2 正式裁決）

1. **把 OpenCode Go 官方 Responses 直連列為 v0.1 唯一正式目標。** Provider 必須使用官方 user-config base URL `https://opencode.ai/inference/go/openai/v1`、`wire_api="responses"`、`env_key="OPENCODE_API_KEY"`；Codex 追加 `/responses`。
2. **新增，而不是保留 Legacy：** CMITP 的交易式安裝需在 user `$CODEX_HOME/config.toml` 新增 managed `[model_providers.opencode-go]` 區塊，生成 direct profile `cmitp-deepseek-go.config.toml` 與 direct catalog；Desktop 以交易式 root switch（或等效原生機制）啟用，Hermes 用 direct profile。
3. **保留 Legacy 區塊不動，只作 baseline A／手動 fallback。** Direct profile 不得選 `desktop_router`，active direct session 不得見 `127.0.0.1:10102`；禁止自動 direct→legacy fallback。
4. **憑證走環境引用，不落 config：** `OPENCODE_API_KEY` 由 Owner 受控 launcher 注入 child process env（或等效安全引用）。本地非計費 GET 已證 key 可用；一般 shell/user/machine env 目前未設，因此 v0.1 必須把 launch binding 做對，缺少即 fail-closed。
5. **以官方 Go model metadata 為主供體：** `deepseek-v4.1-flash` 官方 ly 對應 `DeepSeek V4.1 Flash 1214`，context 1,000,000、output 384,000、tools、reasoning low/high/max、image input metadata、system_updates=true、effort_updates=false。不要再用 Legacy catalog 當正式 catalog 基線。
6. **但不要虛構 Responses 原生或未證工具能力：** Go model metadata 的 recommended/native API 是 `chat-completions`，未列 `responses`；官方 Codex harness 文件說明 Codex 以 Responses 指向 Go base URL，由 OpenCode 官方 Gateway 做轉換。這是合法官方 direct route，但仍需一次授權 `/responses` smoke 與真工具 trace。
7. **R3 准入與執行分離：** Owner 已授權將 R2 研究報告／官方證據升格為 **ADMITTED_FOR_AMBP_COMPILATION**（`AMBP/ADMISSION.json`）；但 execution HOLD 仍須補 (a) Hermes/Desktop 實機 direct activation 與 env binding，(b) 完整 tool-result loop/CodeMode/Subagent/Compaction、雙宿主 E2E、A/B gain，(c) 正式 Assurance/Release grant。官方 endpoint contract、`/models`、`/usage`、最小 `/responses` 文字與雙工具 emission smoke 已通過。

---

# 2. 原始意圖、設計原意與 R2 修正

## 2.1 Owner 原意（優先）

| 原意／痛點 | 證據定位 | R2 解讀 |
|---|---|---|
| Codex 原為 OpenAI 設計，接 DeepSeek 有摩擦稅；是否已有成熟方案可重用 | 《CMITP v0.1.0_討論》: 17-19, 26-28 | 目標是降低磨合；不自造輪子，但也不把舊自製 proxy 神聖化 |
| 使用 OpenCode Go，不是 DeepSeek 原廠 API；已可接入 Codex，尚未做最佳協作調校 | 《CMITP v0.1.0_討論》: 1159-1162 | 保留 Go 訂閱/認證來源；但接入實作應升級成官方 Responses direct |
| 做 Codex 薄契約包，Desktop 與 Hermes CLI 都生效 | 《CMITP v0.1.0_討論》: 3747-3749 | 兩個正式宿主都要走官方 direct，各自 native receipt |
| 長期想整合本機 Go 接入套件、路由與 API Key 更換 | 《CMITP v0.1.0_討論》: 4611 | 長期收入 roadmap；v0.1 要先把 direct provider/credential env binding 做正確 |
| 先命名清楚、MVP-first、再升級完整意圖 | 《CMITP v0.1.0_討論》: 5406-5409 | MVP 是最小完整 direct 管線，不是保留舊 proxy 的 MVP |
| **R2 Owner 明文：Legacy 已在用；另外建立非閹割版官方 Responses 直連才符合原意** | `source/CMITP...` 外之 R2 Owner turn；Blueprint `OWNER-06/07` | **直接否決 R1 的 Legacy-primary 基線** |

## 2.2 設計原意的正確層級

1. **核心目的：** 最佳低磨合模型×Harness 管線、可獨立復用、可驗證。
2. **手段約束：** 不破壞既有可用環境、保留 OpenCode Go 供應與認證、非破壞可逆。這些只是約束，不能凌駕目的。
3. **MVP 邊界：** 減去完整 credential vault、多模型治理與自然語言管理，但**不能減去官方 Responses direct 本身**。
4. **Legacy 角色：** 既有現成 baseline A 與手動退路；不是正式架構、不是預設 provider、不是自動 fallback。

---

# 3. 修正後目標架構

## 3.1 正式執行鏈與管理鏈

```text
OWNER（核定、授權、手動 fallback 決定）
  │
  ├─ CMITP Thin Management Pack（本地、間歇，非 proxy/runtime）
  │    inspect → plan → install → doctor → rollback
  │    managed [model_providers.opencode-go] in user CODEX_HOME/config.toml
  │    direct profile + direct model catalog + lock/receipts
  │
  └─ 正式執行鏈
       GPT Desktop Local Codex ─┐
       Hermes Connected Codex ──┴─→ https://opencode.ai/inference/go/openai/v1/responses
                                      → OpenCode Go 官方 Gateway（Responses → 模型原生 API）
                                      → deepseek-v4.1-flash（1214；1M context；low/high/max）

Legacy desktop_router/OpenCodeX（既有） = baseline A／Owner 手動 fallback
  └─ 不由 direct profile 選用；不自動 fallback；不被重構
```

管理面與推論面分離：CMITP 只在管理時執行，不新增 proxy/runtime。**但正式 runtime path 也不再經 Legacy Loopback，而是直連官方 Go Gateway。**

## 3.2 配置契約（R2）

### A. User config 的 managed direct provider block

在實際 `$CODEX_HOME/config.toml`（user scope）新增／更新：

```toml
[model_providers.opencode-go]
name = "OpenCode Go"
base_url = "https://opencode.ai/inference/go/openai/v1"
env_key = "OPENCODE_API_KEY"
wire_api = "responses"
```

規則：

- 不得用舊 `https://opencode.ai/zen/go/v1`、`desktop_router`、`http://127.0.0.1:10102/v1` 冒充 direct；
- 不刪除既有 `desktop_router` 或 underscore `opencode_go` Legacy 區塊；
- 寫入前保存遮罩欄位摘要／diff（CMITP backup/journal 不含 secret），只管理 direct 區塊與 root/direct profile keys；rollback 只還原 managed fields；
- 保留 MCP、trusted projects、sandbox/approval、其他 providers/sessions、auth.json 不動。

### B. Direct profile

`$CODEX_HOME/cmitp-deepseek-go.config.toml`：

```toml
model = "deepseek-v4.1-flash"
model_provider = "opencode-go"
model_reasoning_effort = "high"
model_catalog_json = "<effective CODEX_HOME>/cmitp-models.json"
```

- CLI/Hermes 可用 Codex 0.180 原生 `-p cmitp-deepseek-go` 疊層；
- Dialog Desktop 若不接受 profile picker，採交易式 root switch（`model`、`model_provider`、`model_catalog_json`、`model_reasoning_effort`）或經實測的原生等價機制；
- 雙宿主共用同一 canonical direct 契約與 catalog digest，但各自 binary/version/config readback/native receipt，不能互代。

### C. Credential env binding

- `OPENCODE_API_KEY` 只在啟動 Codex 的 child process env 中可以取得；官方文件亦以此 env 名。
- Owner 受控 launcher 從既有憑證來源在記憶體注入 env；不得寫入 config、命令列、log、receipt、repo。
- 目前一般 shell/user/machine env 未設；direct profile 單獨存在不等於可認證。v0.1 `doctor` 必須以存在性布林＋非計費 `/models` 或 `/usage` 驗證 auth，401/403/缺 env fail-closed。
- Desktop Store app 是否繼承 launcher env、或需要原生 user env/其他 auth 路徑，需實機 qualification；未證不得宣告 Desktop direct 生效。

### D. Rollback／Legacy fallback

- `rollback` 以不含 secret 的遮罩 diff/journal 只還原安裝前的 managed root/profile/provider/catalog fields，不複製整份原始檔；若使用者之後修改過，衝突停手。
- Direct→Legacy 不由 CMITP 自動 fallback；只有 Owner 明確切回才使用 Legacy。
- Legacy 手動 fallback 仍保留原來 listener trust 防護（PID/path/hash/user/commandline/127.0.0.1），但不再列 v0.1 正式主線的前置阻塞。

---

# 4. Evidence／官方直連新證據

新來源 raw/hashes 與結構化索引：`direct-revision/evidence/official-go-evidence.json`（來源 D01–D06）。

## 4.1 官方 Codex harness 的 exact Go Responses 配置

OpenCode 官方 `codex.mdx`（D01/D02）明確給出：

- Codex 說 Responses API；
- Console 對不接受 Responses 的模型做 protocol translation；
- 配置 `[model_providers.opencode-go]` 如 §3.2；
- Codex 追加 `/responses`；key 從 `env_key` 讀；
- Provider 只能放在 user config，不符 project `.codex/config.toml`；
- 官方 profile 是 `~/.codex/go.config.toml` 加 `--profile go`；
- 官方明言 Codex 不知道 catalog 外模型的 context/reasoning，會用通用 defaults；
- 官方 Go 頁列出 Codex 為 **validated client**，Go 辨識 Codex 原生 session header；但「some versions and proxy setups still omit it; preserve session header when forwarding」，支持移除 Legacy 自訂 proxy 以減少多一層 session/header 風險。

## 4.2 官方 Go guide／API

官方 Go guide（D03）與 Model List API 文件（D04）確認：

- Go base：`https://opencode.ai/inference/go`；
- 公開模型清單：`GET https://opencode.ai/inference/go/v1/models`；
- 用量：`GET https://opencode.ai/inference/go/v1/usage`；
- 每個 text model 可透過 Console 翻譯的 APIs 呼叫（Responses 直連即此官方 Gateway 能力）；
- Go/Go Plus/Go Teams 共享/各自月度 allowance；5-hour/weekly/monthly 限制；
- Go model list 可帶 key 取得 workspace 可見模型，也可無 key 取公開清單；
- API list 若 models.dev 暫時不可用可能降為 OpenAI-only fields，故 receipt 要保存 digest/capture time。

## 4.3 官方 Go model metadata 對 DeepSeek 1214

公開 `GET https://opencode.ai/inference/go/v1/models` 回 HTTP 200、42 models。`deepseek-v4.1-flash`：

| Metadata | 值 | R2 用途 |
|---|---|---|
| name | DeepSeek V4.1 Flash 1214 | 官方 Go 目錄明示 1214 |
| canonical_id | `deepseek/deepseek-v4.1-flash-1214` | Receipt 存 canonical 映射；仍無不可變 weight digest |
| release / last_updated | 2026-12-14 / 2026-12-14 | 版本日期；不是新發布研究 |
| context / output | 1,000,000 / 384,000 | Codex catalog context=1,000,000 直接有 Go 證據 |
| input / output modalities | text + JPEG/PNG/GIF/WebP → text | 圖像 metadata 可用；Codex direct E2E 前不列必要 |
| tools | supported=true | 工具呼叫目標；不等於 parallel 或 Code Mode 已證 |
| reasoning | supported=true；low/high/max | Catalog levels 可列；真 invoke 仍需驗 |
| structured_output/temp/top_p/top_k | true/true/true/true | 模型 metadata；v0.1 不新增 sampler 管理 |
| system_updates / effort_updates | true / false | 不在 session 中改 effort；CMITP 不注入 mid-session system update |
| api.recommended_api | `chat-completions` | 模型原生/recommended 是 chat-completions；Codex direct Responses 是官方 Gateway translation，不是模型原生 Responses |
| api base_url | `https://opencode.ai/inference/go/openai/v1` | 與 Codex Go config base URL 完全一致 |
| go monthly_usage | Go 100 / Plus 200 / Teams 105；training=false、zdr=true、limited_regions=false | 供應方案 metadata；CMITP 不改方案/隱私設定 |

## 4.4 本地非計費 auth preflight 實測

`direct-revision/evidence/openai-go-auth-probe.json`：

- 憑證來源存在、51 bytes；只在記憶體組 Authorization，未記錄內容；
- `GET /inference/go/v1/models`：**200**、42 models、`deepseek-v4.1-flash` 存在；
- `GET /inference/go/v1/usage`：**200**、rolling/weekly/monthly 均 `status=ok`（公開證據不含百分比/重置時間）；
- 此 auth probe 本身只送 GET，未送 `/responses` completion；`/responses` 另於 §4.5 在 Owner 明確授權下執行。

這關閉了「key 是否有效／Go 方案是否有 DeepSeek 模型」的缺口。

## 4.5 官方 Responses 直連最小計費 smoke（Owner 授權）

`direct-revision/evidence/official-responses-smoke.json`；request header 只在記憶體中，response header/body hash、usage 與 sanitized output 保存，secret 未落盤：

| Smoke | HTTP / response | 實測輸出 | Usage / billing |
|---|---|---|---|
| `responses_text_high`：`model=deepseek-v4.1-flash`、`reasoning.effort=high`、max_output_tokens 64 | **200 / completed**；response `model=deepseek-v4.1-flash`；message「**OK**」；reasoning item 存在 | input 38、output 12（reasoning 10）、total 50 tokens | `billing_source=go`；list_cost `$0.0000129`、allowance `$0.00000774`；error=null |
| `responses_two_tools_low`：`reasoning.effort=low`、兩個 function tools `ping`/`echo`、max_output_tokens 128 | **200 / completed**；response `model=deepseek-v4.1-flash`；同一個 response 回 **兩個 function_call**：`ping {}`、`echo {"value":"a"}`；無 prose | input 354、output 70（reasoning 22）、total 424 tokens | `billing_source=go`；list_cost `$0.0000951`、allowance `$0.00005706`；error=null |

呼叫前後 `GET /inference/go/v1/usage` 均 **200**；rolling/weekly/monthly 狀態 ok，公開報告不記百分比；兩次 billing 均為 Go allowance，未出現 Fast/Free 或 Legacy loopback 證據。

**已證：** 官方 `/inference/go/openai/v1/responses` 對 `deepseek-v4.1-flash` 可用；high/low reasoning 被接受；回應 model id 正確；Responses function-tool schema 可回兩個 function_call items；billing_source=go；官方 Gateway Responses→native translation 對文字/工具宣告有效。

**未證：** 這不是完整 tool-result loop（未把 tool results 回送再讓模型總結）、不是 Code Mode、不是 Native Subagent、不是 Compaction/Session Resume、不是 Desktop/Hermes 實際 app/CLI 配置生效、也不是 A/B 工程增益或模型主觀品質。

## 4.6 與 R1 本地盤點的關鍵對照

- 本地有效 root 仍是 Legacy `desktop_router`，這是 **baseline A/安裝前現況**，不是 direct 證據；有效 config 細節見 `local_integration.md:9,60-67,103-104`。
- 舊 direct underscore `opencode_go` 指向 `https://opencode.ai/zen/go/v1`，不是官方現行 `/inference/go/openai/v1`；不得沿用。
- 本地既有 36-model catalog 是 Legacy baseline；direct catalog 要改由官方 Go metadata 主導，不沿用舊 slug `opencode-go/deepseek-v4.1-flash` 作 direct model id（direct provider 下應是 `deepseek-v4.1-flash`）。
- R1 已讀的公開研究（Codex 0.180 `--effort`、DeepSeek donor、Go benchmark/issues/arXiv）仍有效，不重跑；direct route 的官方配置優先序與 session header 證據是新補重點。

---

# 5. Direct Catalog 設計（官方 Go metadata 為主供體）

| Codex Catalog 欄位 | R2 候選 | 證據／邊界 |
|---|---|---|
| slug | `deepseek-v4.1-flash` | 官方 direct provider 的 model ID |
| display_name | `DeepSeek V4.1 Flash 1214 (OpenCode Go Direct)` | Go metadata name＋direct provenance |
| description | 1214 via OpenCode Go official Responses gateway | 不宣稱模型原生 Responses |
| context_window / max_context_window | 1,000,000 | 官方 Go models API |
| effective_context_window_percent | 95 | 保守工程設定，待 compaction 實測 |
| auto_compact_token_limit | 900,000 候選 | 沿用本地 baseline 的保守門檻；需有效 readback |
| default_reasoning_level | high | 起始施工值，非已證最佳 |
| supported_reasoning_levels | low/high/max | 官方 Go metadata；`effort_updates=false` |
| apply_patch_tool_type | freeform 候選 | DeepSeek donor；direct Responses smoke 需證 |
| supports_parallel_tool_calls | **false/observe 起始** | Go metadata 只說 tools true，未明示 parallel；真同回合 trace 後才改 true |
| tool_mode | null/observe（不先設 code_mode_only） | Go metadata 未提 Code Mode；真搜尋/讀/改/test trace 後才可開 |
| multi_agent_version | null/observe | 需 direct parent→child E2E 後才可升 v2 |
| input_modalities | 最低 text；image 作次階段 direct E2E | Go metadata 有 image；Codex direct 未證前不列必要 |
| prefer_websockets | false | 官方 Codex Go 範例用 Responses base URL，未要求 WS |
| node_repl_disabled / auto_review | 不降低既有安全 policy | 安全紅線 |
| model_messages | 保留必要工具指令並修正模型身份 | 不照搬 direct-API donor 全部提示 |

**Catalog 生成原則：** Go metadata 為主供體、Codex 目標 schema 為介面、DeepSeek donor 只補 schema 形狀；Capability = Model ∩ Provider ∩ Harness ∩ Policy。Unlisted 能力一律 observe/false/null，不能靠聲明創造。

---

# 6. Trade-offs／取捨與外部輪子

| 方案 | 優點 | 成本／風險 | 裁決 |
|---|---|---|---|
| **OpenCode Go 官方 Responses direct** | 官方 Go 文件明示 Codex 配置；移除 Legacy proxy；官方 validated client + native session header；官方 Go metadata 可對帳；Owner 授權文字 high 與雙 function-call low smoke 均 HTTP 200/completed，billing_source=go；符合最佳低磨合目標 | 要正確設 env/launcher、加 managed provider block/root switch；尚未跑 Desktop/Hermes native E2E、完整 tool loop 與 A/B；官方 Gateway 仍有 quota/cache 行為 | **v0.1 唯一正式路線** |
| Legacy Loopback 作正式 | 已在用、可作為 baseline | 自訂 proxy、認證轉送、舊 `/zen/go/v1`、版本漂移、多一層 session/header 风险；與目標背離 | **否決；只保留作 baseline A/手動 fallback** |
| 新建自製 proxy/gateway | 可自訂 header/retry | 重造官方 Gateway、增加故障與 secret 面 | **否決** |
| Codex Fork / 新 Agent Runtime | 可深度控制 | 維護成本大、官方更新快吸收能力 | **否決** |
| Credential Vault/API Key Rotation 全面重做 | 長期價值 | 非 v0.1 核心且擴大秘密面；目前只需 env binding safety | **v0.1 延後；保留安全 env binding** |
| 重用 Codex Native config/profile/tools/session | 已是官方能力 | 需要版本鎖與 direct E2E 驗證 | **Reuse** |
| 重用 OpenCode Go 官方 Gateway/responses translation | 官方承擔 protocol translation，免自製 | 需一次授權 smoke 证明 direct Responses | **Reuse/Qualify** |
| 重用 AES/PA-ASES/CKRS | 研究/Blueprint/Assurance 既有 | 不進推論路徑 | **Reuse** |

---

# 7. AMBP R2 編制與追溯

## 7.1 R3 准入與計數

- `report/ambp-sources.json`：15 turns（含 Owner R2 direct 更正、Owner R3 准入授權與 direct conflict）、2 input attachments hash、**46 REQ**（35 + D-REQ-01..11）、**61 AC**（AC-001..049 + D-AC-01..12）、**24 WorkOrders**、15 contracts、2 hosts。
- `report/traceability.json`：**46 rows**，就緒 assert 每個 REQ、每個 AC mapped、每個 WO 合法、tests/receipts 非空。
- `report/ambp-bundle/`：由 PA-ASES Blueprint Compiler generate，`revision=2026.12.26-cmitp-v010-r3-admitted`、`scope_state=HOLD`、`bundle_digest=8baeb7be…cb38d5fe`。
- **准入裁決：** Owner 已明確授權把 R2 研究報告、官方 direct 證據與已過測項目升格為 **ADMITTED_FOR_AMBP_COMPILATION**（可作為後續 AMBP 編制／施工輸入基線）；`AMBP/ADMISSION.json` 為正式准入記錄。
- **執行 HOLD：** Owner 對 R3 Blueprint 的准入不等於執行驗收；Hermes/Desktop direct native activation、完整 tool-result loop/CodeMode/Subagent/Compaction、A/B gain、正式 Assurance 未完成前，bundle 的 `scope_state` 保持 `HOLD`，不得宣告產品 RELEASED。

## 7.2 新增／修正需求（R2/R3）

| ID | R2 要求 |
|---|---|
| D-REQ-01（修正） | 正式 Provider Binding = 官方 Go Responses direct (`/inference/go/openai/v1`, responses, `OPENCODE_API_KEY`)；Legacy 不作正式目標/預設。 |
| D-REQ-08（修正） | Legacy 只 baseline/手動 fallback；direct profile 不得選；fallback 才需 listener trust fail-closed。 |
| D-REQ-09 | 為 Desktop/Hermes 建 official direct provider/profile/root activation；保留 Legacy 區塊；readback 可回退。 |
| D-REQ-10 | `OPENCODE_API_KEY` child-process env binding；不得入 config/repo/log/argv；缺 env/401/403 fail-closed。 |
| D-REQ-11 | 官方 Go model metadata 為主供體；Responses→native translation 與未列 parallel/code-mode/subagent 仍需 E2E。 |

## 7.3 新增驗收

| AC | 驗收 |
|---|---|
| D-AC-09 | provider/profile contract exact：official base URL、responses、env name、model id；resolved direct effective selection/request trace 無 `/zen/go/v1`、`desktop_router`、127.0.0.1；config 中未選用 Legacy provider 定義可保留。 |
| D-AC-10 | 非計費 `/models` 200＋DeepSeek 存在、`/usage` 200 非 rate-limited、env 存在；Owner-authorized `/responses` smoke 成功且 requested/returned 為 Standard。**R2 實測已通過：high 文字回 OK、low 同 response 回兩 function_call，model/billing_source=go；完整 tool-result loop 仍未跑。** |
| D-AC-11 | Desktop 與 Hermes direct native receipt；direct session 無 Legacy loopback；Legacy blocks preserved/inactive。 |
| D-AC-12 | Direct rollback 還原 Legacy baseline；外部修改不覆蓋；無自動 fallback；rollback receipt 無 secret。 |

## 7.4 WorkOrder 變更

- **新增 WO-023：** 官方 direct 非計費 auth/models/usage preflight 與 env binding；
- **新增 WO-024：** 官方 direct activation/readback/rollback（Desktop/Hermes）；
- **WO-002：** 同時盤點 Legacy baseline 與官方 direct endpoint/auth metadata，不重用舊 endpoint；
- **WO-007/008/009：** capability contract 與 candidate catalog/profile 以 Go official metadata/direct provider 為主；
- **WO-012/013：** 安裝以遮罩差異/交易 journal（不含 secret）新增 managed direct provider block、direct profile/Desktop root switch，保留 Legacy blocks；doctor 驗 effective direct 與無 loopback；rollback 只還原 managed fields；
- **WO-014 依賴 WO-024：** direct activation readback 後才做 static/security AC 與 E2E。

## 7.5 Traceability（分組總覽；逐條見 JSON）

| 群 | 驗收 | 主要 WO | Evidence / Gate |
|---|---|---|---|
| 產品/架構 REQ-001–006 | AC-001,003–010,022–025,D-AC-09,11 | WO-001,003,006,009,014–017,024 | identity/host/provider、direct activation | PARTIAL/HOLD |
| 模型/調校 REQ-007–017 | AC-002,005,011–021,034,036,038–040,D-AC-10 | WO-002,004–010,014–019,023 | donor/go metadata、capability、native trace、A/B | SMOKE PASS / HOST E2E NOT_RUN |
| 安裝/生命週期 REQ-018–026 | AC-003–004,008–010,026–030,033,040,D-AC-12 | WO-003,010–014,020,024 | masked plan、direct install、readback、rollback | NOT_RUN |
| 安全/驗收 REQ-027–035 | AC-006–007,030,035–040,047,048,D-AC-10 | WO-014,018–022,023 | sentinel secret、Assurance、Release gate | NOT_RUN |
| D-REQ-01 Official Direct | D-AC-01,09,11；AC-005,041,043 | WO-001–002,009,011–012,024 | official binding fail-closed | PARTIAL |
| D-REQ-02/03 Identity/Drift | D-AC-02/03/10；AC-030,040,046 | WO-002,007,010,013,019,023 | canonical/id documented alias drift | SMOKE PARTIAL |
| D-REQ-04/05 Transaction/Secret | D-AC-04/05/12；AC-026–029,035,042,045 | WO-003,011–014,020,024 | journal, conflict, sentinel | NOT_RUN |
| D-REQ-06 Experiment | D-AC-06；AC-034,037–039 | WO-004,018–019,021 | pre-registration, paired A/B | NOT_RUN |
| D-REQ-07 Re-qualification | D-AC-07/12；AC-030,040,048 | WO-005,007,010,013,021,024 | drift alarm, re-qual, rollback | NOT_RUN |
| D-REQ-08 Legacy Fallback | D-AC-08/12；AC-049 | WO-001–002,011,013–014,024 | fallback only, non-auto, listener trust if used | NOT_RUN |
| D-REQ-09 Direct Activation | D-AC-09/11/12；AC-043 | WO-001,006,009,011–012,024 | provider/profile/root direct readback | NOT_RUN |
| D-REQ-10 Credential Env | D-AC-09/10/12；AC-006,035 | WO-002,011–012,014,023 | env present, no secret persisted | PROBE VERIFIED/PARTIAL |
| D-REQ-11 Go Metadata / Unlisted | D-AC-10；AC-012,015–016,021,044,046 | WO-005,007–008,015,023 | Go metadata + tool oracle | METADATA+SMOKE / FULL E2E NOT_RUN |

---

# 8. Qualification 與 A/B 實驗（R2）

## 8.1 Direct 必要序列

1. **Preflight（已完成）**：public `/models` 200/deepseek exists；local key `/models` `/usage` 200；已做，不再重跑。
2. **Direct Responses smoke（已完成）**：Owner 授權下以 `deepseek-v4.1-flash` 對官方 `/responses` 實測：high 文字回 OK、low 同 response 回 `ping`+`echo` 兩個 function_call；model `deepseek-v4.1-flash`、`billing_source=go`、usage 與 response hash 已存 `official-responses-smoke.json`；未出現 Fast/Free/Legacy loopback。
3. **Desktop/Hermes 生效**：Direct provider block/profile/root switch readback；Desktop 用實際本機 app process env 與 native task；Hermes 用其實際 binary/CODEX_HOME/profile；兩個 receipt 分開。
4. **真工具 oracle**：Apply Patch、Code Mode、Parallel Tools（同回合多呼叫且無遺漏）、Subagents（parent→child）、Context/Compaction、Resume、錯誤/取消；未證能力保持 false/null。
5. **A/B gain**：A = 既有 Legacy baseline；B = 官方 direct + candidate catalog/profile。固定 model Standard/Codex version/repo commit/WO/oracle/權限/資源，交錯順序、每主要任務至少 3 次、全失敗/重試/成本入分母；不預設 20/30%。

## 8.2 接受閘門

- **G0 證明鏈完整：** 官方 contract + Go metadata + auth preflight + Owner 授權 `/responses` 文字/雙工具 smoke 均完成；僅 Direct Text/2-tool-emission HTTP 層，不等於產品 native E2E。
- **G1 Blueprint/供體鎖：** R2 bundle digest、Go metadata digest、donor hash、schema、trace 46/61/24 完整；Owner 對 Blueprint 逐項核定仍為 missing。
- **G2 安全生命週期：** inspect/plan 零寫入零秘密；direct install/root switch/profile/rollback/injection/conflict 全通過。
- **G3 Direct Native Tools：** HTTP smoke 已證高/低 reasoning 與同 response 兩個 function_call emission；完整 tool-result loop、apply-patch/code-mode/subagent/compaction/resume/error/cancel 真工具 E2E 仍須跑，未證能力保持 observe/false。
- **G4 雙宿主回歸：** Desktop/Hermes 都 direct；Legacy blocks 保留/inactive；安全無退化；AES/CKRS/PA 回歸。
- **G5 增益/Assurance/Release：** A/B 達預註冊門檻、品質非劣、AES Assurance、Release Grant；未過只 candidate/HOLD。

---

# 9. 風險與取捨控制

| Risk | 影響 | 控制 |
|---|---|---|
| R2-01 又把 Legacy 當直連 | 回到舊代理/舊 endpoint | D-AC-09 檢查 exact official base URL/wire/model；direct session 禁止 127.0.0.1:10102 |
| R2-02 Provider 定義仍沿用舊 `/zen/go/v1` | 非官方現行 Go base；可能 404/錯誤 adapter | 隔離 managed block 重寫為 `/inference/go/openai/v1`；Legacy underscore `opencode_go` 保留不選用 |
| R2-03 官方 Responses 原生誤判 | model metadata 只列 chat-completions；若 Gateway translation 失效/行為差異 | 用官方 Codex harness docs 作 contract；必須跑 `/responses` smoke；在 Capability Contract 標 translation |
| R2-04 Credential env 缺失 | direct profile 無法認證 | WO-023 preflight；缺 `OPENCODE_API_KEY`/401/403 fail-closed；受控 launcher 注入，不落盤 |
| R2-05 Desktop 不讀 profile/root switch | UI/Desktop 仍走 Legacy | Desktop root switch 或實測原生等價；native Desktop task readback；失敗 rollback |
| R2-06 Catalog 未列能力虛構 | parallel/CodeMode/Subagent 不完整 | 只宣告 Go metadata 有據的 context/tools/reasoning；平行/code-mode/subagent 留 observe，真 trace 後才開 |
| R2-07 Direct catalog 覆蓋其他 36 models | 既有 OpenAI/其他 Go models 消失 | 自有 direct catalog + profile-scoped 隔離測試；必要時 merge；保留其他模型 native smoke |
| R2-08 長任務中更新 effort/system instructions | cache miss/不支援（effort_updates=false） | 不在 session 中改 provider/model/effort/system instructions；保留 session header/stable prefix |
| R2-09 Credential/Plan/Log/repo 洩漏 | 嚴重 | env-only launcher；sentinel secret；public evidence sanitized；secret scan |
| R2-10 自動 fallback 遮住 direct 失敗 | 假成功 | fallback 只 Owner 手動；receipt 記錄 route；不得 auto direct→legacy |
| R2-11 無 gain 宣稱最佳 | 工程失真 | A/B 預註冊；全嘗試分母；品質非劣；未達只 candidate/no-gain |

---

# 10. Limitations／限制與尚未完成

1. **已有最小 HTTP smoke，但不是完整產品 E2E。** 官方 `/responses` high 文字與 low 雙 function-call emission 均 200 completed、billing_source=go；仍未跑完整 tool-result loop、Desktop/Hermes app/CLI native E2E、CodeMode/Subagent/Compaction 與 A/B。
2. **Codex Responses → Go Gateway → native chat translation 行為**已由官方 contract 與 HTTP smoke 支持；model metadata 本身 recommended=chat-completions，不等於 Responses native；native Codex client 的實際 end-to-end 仍需雙宿主驗證。
3. **Desktop 進程環境未證。** `OPENCODE_API_KEY` 如何注入 Store app/Desktop process 尚需實機驗；general process/user/machine env 目前沒有。
4. **Hermes 未驗。** binary/version/CODEX_HOME/profile/credential inheritance、native receipt 仍缺。
5. **工具能力只有部分證據。** HTTP smoke 已回兩個 function_call items；但完整 tool-result loop、Code Mode、Native Subagent、Compaction/Resume、Apply Patch、image direct 仍未跑；metadata tools/reasoning 不是完整工具 oracle。
6. **A/B 增益未跑。** 比較 A=Legacy baseline vs B=official direct 是下一步；不承諾固定百分比。
7. **Owner 准入不等於 execution release。** Owner 已授權 R3 **AMBP 編制准入**與 direct 路線；但 execution scope 仍為 `HOLD`，不代表 46 REQ/61 AC/24 WO 全數驗收或產品已 ACCEPTED/RELEASED。
8. **部分公開頁無日期、issues/benchmark 非普遍共識**：沿用 R1 限制，不作新發布證據以外推。
9. **本輪不修改真實 config/augment 執行**：只修正研究/Blueprint；本機實際 effective provider 仍是 Legacy baseline（待 Owner 實作/授權）。

---

# 11. 交付物、重現入口與 Evidence Index

| 產物 | 路徑 | 用途 |
|---|---|---|
| R2 canonical report | `run/research-report.md` | Owner 可直接裁決的完整修正版 |
| R2 delta report | `direct-revision/research-report.md` | 只含新 direct 研究、不重述 R1 |
| Direct evidence index | `direct-revision/evidence/official-go-evidence.json` | D01–D07、raw hash、Go model metadata、auth probe、Responses smoke |
| Local auth probe | `direct-revision/evidence/openai-go-auth-probe.json` | 非計費 `/models`、`/usage` 200；secret 不落盤 |
| Official Responses smoke | `direct-revision/evidence/official-responses-smoke.json` | Owner 授權：high 文字回 OK；low 同 response 兩個 function_call；model/billing/usage/response hash |
| Official raw snapshots | `direct-revision/evidence/raw/`, `go-models/` | 官方 codex mdx/go guide/api docs 與公開 models API raw |
| AMBP sources / trace | `report/ambp-sources.json`, `report/traceability.json` | 46 REQ / 61 AC / 24 WO，46 trace rows |
| AMBP bundle | `report/ambp-bundle/` | r2 direct 四 PACK，scope=HOLD |
| CKRS JIT | `direct-revision/brief.json`, `jit-state.json` | 本次修正的 OutcomeContract/JIT evidence |
| Verification | `VERIFY.md` | 最終 manifest/audit/remote readback |

## 來源清單

- D01 [OpenCode — Codex harness](https://opencode.ai/docs/console/harnesses/codex/)；D02 raw [codex.mdx](https://raw.githubusercontent.com/anomalyco/opencode/dev/services/site/src/docs/content/console/harnesses/codex.mdx)
- D03 [OpenCode — Go](https://opencode.ai/docs/console/go/)
- D04 [OpenCode — Model list API](https://opencode.ai/docs/console/api/models/)
- D05 [OpenCode Go public models API](https://opencode.ai/inference/go/v1/models)
- D06 local nonbillable auth/usage preflight：`direct-revision/evidence/openai-go-auth-probe.json`
- D07 authorized billed `/responses` smoke：`direct-revision/evidence/official-responses-smoke.json`
- 既有來源 D08+：R1 的 Codex 0.180/DeepSeek 1214/OpenCode/arXiv/GitHub/benchmark evidence 均保留於 `run/evidence/public-evidence.json`，不重複研究。

---

**Final R2 verdict：** 以 **OpenCode Go 官方 Responses 直連**為 v0.1 唯一正式路線；**Legacy Loopback 僅 baseline A／手動 fallback**。官方 contract、Go metadata、非計費 auth/usage，以及 Owner 授權最小計費 `/responses`（high 文字 OK；low 雙 function_call）均已驗證；AMBP R2 已修正並可編譯（scope=HOLD）。下一步是 Desktop/Hermes direct native activation、完整工具 loop/CodeMode/Subagent/Compaction 與 A/B gain，再談正式發布。

## Evidence locator index（R2 re-used lane sources）

已驗證的既有來源定位：`local_integration.md:9`, `local_integration.md:15`, `local_integration.md:60`, `local_integration.md:61`, `local_integration.md:62`, `local_integration.md:63`, `local_integration.md:64`, `local_integration.md:65`, `local_integration.md:67`, `local_integration.md:70`, `local_integration.md:71`, `local_integration.md:81`, `local_integration.md:103`, `local_integration.md:104`, `public_research_direct.md:1`, `source_analysis.md:1`, `engineering_evaluation.md:1`。
