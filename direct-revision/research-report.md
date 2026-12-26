# CMITP v0.1.0 — 官方 OpenCode Go Responses 直連修正研究（Delta）

> 研究日期：2026-12-26（Asia/Taipei）  
> 本檔是 R2 修正研究的 canonical delta report；完整整合版仍以 `run/research-report.md` 為唯一主報告。  
> 修正來源：Owner 明確否決把 Legacy Loopback 當正式目標；v0.1 必須以 **OpenCode Go 官方 Responses 直連** 為主線，Legacy 只作 baseline A／手動 fallback。
> **R3 狀態註記：** 本 delta 報告及已通過的官方 direct 證據已由 Owner 授權升格為 `ADMITTED_FOR_AMBP_COMPILATION`，正式准入記錄見 `AMBP/ADMISSION.json`；execution scope 仍 `HOLD`，未跑項目見 `HANDOFF.md`。

## 1. 修正裁決與不重複研究範圍

- **正式目標：** Codex → `https://opencode.ai/inference/go/openai/v1/responses` → OpenCode Go 官方 Gateway → `deepseek-v4.1-flash`（DeepSeek V4.1 Flash 1214）。
- **Legacy Loopback：** 既有 `desktop_router`/OpenCodeX 已是現成 baseline，不再作為 v0.1 正式目標、預設 provider 或可自動 fallback；保留原狀供對照與 Owner 手動退回。
- **不重做：** 先前 Codex 0.180/DeepSeek 1214/OpenCode Go 全部公開研究、本地 config/catalog/router 盤點、兩輪 fresh-review 全部沿用。本次只補「官方直連」缺少的官方 Go 頁面／模型 metadata／非計費 auth 讀回、Owner 授權最小 `/responses` smoke 與 AMBP 修正。

## 2. 新補充證據

### 2.1 官方 Codex harness 文件直接指定 Go Responses

新取得的 OpenCode 官方 `codex.mdx` source 與渲染頁一致：

```toml
[model_providers.opencode-go]
name = "OpenCode Go"
base_url = "https://opencode.ai/inference/go/openai/v1"
env_key = "OPENCODE_API_KEY"
wire_api = "responses"
```

- Codex 對該 base URL 追加 `/responses`。
- Provider 只從 user `~/.codex/config.toml` 讀；專案層 `.codex/config.toml` 不可定義 provider。
- 官方建議用 `~/.codex/go.config.toml` profile 疊層切 Go；這與本地 Codex 0.180 `-p` 疊層機制一致。
- 官方明言 Console 會替不接受 Responses 的模型做協定轉換；不是要求模型原生支援 Responses。

### 2.2 官方 Go 頁面確認 Gateway、session 與 API

官方 `/docs/console/go` 新增證據：

- Go API 位於 `https://opencode.ai/inference/go`；每個 text model 可走其他 API，由 Console 轉換。
- `GET https://opencode.ai/inference/go/v1/models` 是官方模型 metadata endpoint。
- `GET https://opencode.ai/inference/go/v1/usage` 取得 rolling/weekly/monthly 狀態。
- **Codex 是官方 validated client**：Go 原生辨識 Codex session header；官方另警告「部分版本與 proxy setup 會漏掉 session header，proxy 轉送時需保留」。因此先前 Legacy 自訂代理確實多一層 session/cache 流失面；官方直連移除該自訂轉送層。
- `OPENCODE_API_KEY` 無效回 401；key 不涵蓋 Go 回 403。

### 2.3 官方 Go model metadata 補齊先前待證能力

公開無憑證 `GET /inference/go/v1/models` 回 200、42 models。`deepseek-v4.1-flash` 的官方 metadata：

| 欄位 | 官方 Go metadata | 對 v0.1 的含義 |
|---|---|---|
| name / canonical | `DeepSeek V4.1 Flash 1214` / `deepseek/deepseek-v4.1-flash-1214` | 對應關係有官方 API 證據，不再只是二手說法；但 remote weight digest 仍不存在，Receipt 保留 `DOCUMENTED_ALIAS` |
| release / last_updated | `2026-12-14` / `2026-12-14` | 官方 Go 目錄宣稱 1214 |
| context / output | `1,000,000` / `384,000` tokens | Codex catalog `context_window=1,000,000` 有直接 Go 證據；output cap 另列，不與 Codex field 混用 |
| modalities | input text+JPEG/PNG/GIF/WebP；output text | Image 是 Go model metadata 支援；是否經 Codex direct E2E 可用仍需逐項測試 |
| tools / reasoning | tools true；reasoning low/high/max | Catalog 可列 low/high/max；實際傳遞仍以真 invoke/usage 驗證 |
| structured/temp/top_p/top_k | true | 只代表 model metadata；CMITP v0.1 不新增 sampler 管理 |
| system_updates / effort_updates | **true / false** | 長任務中不更新 effort；避免 mid-session system updates 以護 prompt cache |
| recommended_api / api | `chat-completions`；只列 chat-completions 與 base `/inference/go/openai/v1` | **官方直連 Responses 是官方 Go Gateway 的 Responses→native chat 轉譯**，不是 DeepSeek 原生 Responses；需以官方 Codex harness contract + 實際 `/responses` smoke 驗收 |
| Go plan usage | monthly_usage go=100、go-plus=200、go-teams=105；training=false、zdr=true | 屬 Go 方案與隱私 metadata；CMITP 不修改配額/訓練/隱私設定 |

**重要限制：** 官方 model metadata 的 `api` 段沒有 `responses`，而官方 Codex harness 文件說 Codex 可指向 Go base URL 並用 Responses；兩者由官方 Gateway 轉換連接。不能因 metadata 沒列 responses 就宣稱直連不存在；R2 已再做 §2.5 的 `/responses` smoke 確認 HTTP 層可用，但不把它膨脹為產品 native E2E。

### 2.4 本地非計費 auth/usage 實測

以本地既有 OpenCode Go 憑證只在記憶體內組 Authorization header，沒有印出或寫入憑證：

- `GET https://opencode.ai/inference/go/v1/models` → **200**、42 models、`deepseek-v4.1-flash` 存在。
- `GET https://opencode.ai/inference/go/v1/usage` → **200**；rolling/weekly/monthly 均 `status=ok`（公開 artifact 已移除百分比與時間）。
- 此 auth probe 本身只送 GET；`/responses` smoke 另於 §2.5 在 Owner 明確授權下執行。
- 這補上了先前「憑證有效性、Go 可用模型」的 `UNAVAILABLE`。

### 2.5 Owner 授權：官方 `/responses` 最小計費 smoke

`direct-revision/evidence/official-responses-smoke.json`：

- **Text/high：** HTTP 200、response `completed`、`model=deepseek-v4.1-flash`、message 文字 `OK`；input 38 / output 12（reasoning 10）/ total 50；`billing_source=go`，list_cost `$0.0000129`、allowance `$0.00000774`。
- **Two tools/low：** HTTP 200、response `completed`、`model=deepseek-v4.1-flash`；同一 response 回兩個 `function_call`：`ping {}`、`echo {"value":"a"}`，無 prose；input 354 / output 70（reasoning 22）/ total 424；`billing_source=go`，list_cost `$0.0000951`、allowance `$0.00005706`。
- 呼叫前後 `/usage` 200、三窗口 status ok（公開 artifact 不記百分比）；response hash/usage/headers allowlist 已存；Authorization 未記錄。
- **已證：** 官方 Responses direct 文字推理 high、工具宣告/同 response 多 function-call emission low、model identity、Go billing 均可用。
- **未證：** 完整 tool-result 回送再推理、Code Mode、Native Subagent、Compaction/Resume、Desktop/Hermes app/CLI 配置生效、A/B 增益。

## 3. 修正後正式架構

```text
OWNER
  └─ CMITP Thin Management Pack（本地、間歇）
       ├─ managed [model_providers.opencode-go] in user $CODEX_HOME/config.toml
       ├─ cmitp-deepseek-go.config.toml (direct profile)
       └─ cmitp-models.json (候選 direct catalog)

Desktop Codex / Hermes Codex
  └─ official direct route: https://opencode.ai/inference/go/openai/v1/responses
       └─ OpenCode Go official Gateway (Responses → native API translation)
            └─ deepseek-v4.1-flash (1214, context 1M, reasoning low/high/max)

Legacy desktop_router/OpenCodeX = baseline A / Owner manual fallback only
```

### 3.1 配置修正契約

1. **Provider 區塊（user config）：** CMITP managed 新增
   `[model_providers.opencode-go]`，name `OpenCode Go`、base_url `https://opencode.ai/inference/go/openai/v1`、env_key `OPENCODE_API_KEY`、wire_api `responses`；不覆寫既有 `[model_providers.desktop_router]` 或 underscore `opencode_go` Legacy 區塊。
2. **Direct profile：** `$CODEX_HOME/cmitp-deepseek-go.config.toml`：
   `model="deepseek-v4.1-flash"`、`model_provider="opencode-go"`、`model_catalog_json` 指自有 `cmitp-models.json`、初始 `model_reasoning_effort="high"`。
3. **Desktop 與 Hermes：** Hermes 以 `--profile cmitp-deepseek-go`（或實際 native 等價）啟用；Desktop 若不支援 profile 選擇，則以交易式 root switch 把 root `model`/`model_provider`/`model_catalog_json` 指向官方 direct；以不含 secret 的遮罩欄位 diff/journal 保存可回復狀態，rollback 只還原 managed fields。兩個宿主各自 readback native receipt，不能互相代替。
4. **Credential env：** `OPENCODE_API_KEY` 需存在於啟動 Codex 的 process env（由 Owner 受控 launcher 從現有憑證來源注入 child process，secret 不入 config/argv/log/repo）。目前 shell process/user/machine 未設此 env；v0.1 必須提供/驗證這條 launch binding，缺少即 fail-closed。
5. **Rollback/fallback：** 以不含 secret 的遮罩 diff/journal 只還原先前 managed root/profile/provider/catalog fields 到 Legacy baseline（不複製整份原始檔）；direct route 不自動 fallback 至 Legacy。只有 Owner 明確切回才啟用 Legacy，並保留其 listener trust 檢查。

### 3.2 候選 Catalog（直接以 Go 官方 metadata 為主供體）

| 欄位 | R2 裁決 |
|---|---|
| slug | `deepseek-v4.1-flash`（direct provider 的實際 model ID） |
| display_name | `DeepSeek V4.1 Flash 1214 (OpenCode Go Direct)` |
| context_window / max_context_window | `1,000,000`（Go official metadata） |
| effective_context_window_percent | 95（保守沿用，待 Compaction 實測） |
| auto_compact_token_limit | 900,000 候選（baseline 已有；native 行為需驗證） |
| default_reasoning_level / supported | `high`；`low/high/max`（Go metadata 明確） |
| apply_patch_tool_type | `freeform` 候選（DeepSeek donor；direct Responses smoke 證實） |
| supports_parallel_tool_calls | **false/observe 起始**，實測同回合多 tool 回傳完整後才可改 true |
| tool_mode | null/observe；Native Code Mode E2E 前不寫 `code_mode_only` |
| multi_agent_version | null/observe；真 parent→child 測試後才升 v2 |
| input_modalities | 最低 text；image 依 Go metadata 可作次階段 direct E2E，不在未測前列必要 |
| prefer_websockets | false 起始（官方 Codex 範例為 Responses HTTP；未要求 WS） |
| model behavior flags | effort_updates=false → 不改 effort mid-session；system_updates=true → CMITP 自己不注入 mid-session system updates；保留 session header/穩定 prefix |

## 4. AMBP R2 修訂

- `revision=2026.12.26-cmitp-v010-r2-direct`；`base_ref` 記錄 R1 bundle digest。
- requirements `35 + D-REQ-01..11 = 46`；新增 `D-REQ-09`（官方 direct provider/Desktop+Hermes 啟用）、`D-REQ-10`（env credential binding）、`D-REQ-11`（Go metadata 主供體與未證能力）。`D-REQ-01` 改為正式綁定官方 Responses direct；`D-REQ-08` 降為 Legacy fallback 防護。
- acceptance `49 + D-AC-01..12 = 61`；新增 `D-AC-09..12`，涵蓋 official endpoint/profile contract、非計費 preflight + 授權 Responses smoke、Desktop/Hermes direct readback、direct rollback。
- WorkOrders `WO-001..024`；新增 `WO-023` direct auth preflight、`WO-024` direct activation/readback/rollback；`WO-002/007/009/012/013/014` 改以 direct 為主、Legacy 保留不動。
- Blueprint 仍 `scope_state=HOLD`：最小 `/responses` 文字/雙工具 emission smoke 已通過；Hermes/Desktop host binding、完整 tool-result loop/CodeMode/Subagent/Compaction、A/B gain 與 Owner 逐項核定未完成。

## 5. Trade-offs／取捨

| 選項 | 優點 | 成本/風險 | 裁決 |
|---|---|---|---|
| 官方 Responses direct | 少一層自訂 proxy；官方 validated client/session header；唯一正式鏈路；官方 metadata 可對照；文字+雙工具 emission smoke 已 200 | 需補 env credential launch 與雙宿主 native E2E；官方 Gateway 仍可能有 cache/配額限制 | **v0.1 正式目標** |
| 保留 Legacy 作正式 | 已能用、可立即工作 | 自訂 proxy/session header/認證轉送/舊 `/zen/go/v1` 與雙層維護；與最佳低磨合目標背離 | **否決作正式；只作 baseline A/手動 fallback** |
| 直接遷移所有既有設定 | 簡單 | 高風險、難回退、不可審計 | 否決；需遮罩交易 journal/readback/rollback |
| 為直連新增自製 proxy/runtime | 可改 header/retry | 重造輪子、增加故障/安全面 | 否決；用官方 Go Gateway，不自建 |

## 6. Limitations／未證

1. **最小 HTTP smoke 已過，但不是完整 E2E**：官方 `/responses` text/high 與 two-tool/low emission 成功；仍未跑完整 tool-result loop、Desktop/Hermes native task 或產品 A/B。
2. **官方 model metadata 的 recommended_api=chat-completions**：Codex direct Responses 依賴官方 Go Gateway translation；HTTP smoke 已支持，native Codex/Desktop/Hermes trace 仍需補。
3. **Desktop 啟動 env 未驗**：`OPENCODE_API_KEY` 目前不在一般 process/user/machine env；Desktop app 如何接收 child env / root switch 是否被 app 版本接受，尚需實機 qualification。
4. **Hermes 未驗**：binary/version/CODEX_HOME/profile/credential inheritance 仍缺。
5. **工具能力只有 HTTP 層證據**：同一 response 已回兩個 function_call items；完整 tool-result loop、Code Mode、Subagent、Compaction、image-direct 仍未以真工具 oracle 證實。
6. **無計費模型調校增益證據**：A/B 對 Legacy baseline 尚未跑，不能稱「最佳」或承諾 20/30%。
7. **不可把 smoke 當成調校增益**：auth/models 200 只證 key/模型可見；`/responses` smoke 只證 direct HTTP 路徑與最小文字/工具 emission，不是 A/B 品質或效能。

## 7. 新證據索引

完整 source matrix、raw hashes、auth probe 與 Responses smoke 在 `direct-revision/evidence/official-go-evidence.json`；摘要：

- D01 `https://opencode.ai/docs/console/harnesses/codex/`（原頁重讀；`local_integration.md:103-104` 提供舊 Legacy 對照）
- D02 raw `codex.mdx`：https://raw.githubusercontent.com/anomalyco/opencode/dev/services/site/src/docs/content/console/harnesses/codex.mdx
- D03 `https://opencode.ai/docs/console/go/`
- D04 `https://opencode.ai/docs/console/api/models/`
- D05 `https://opencode.ai/inference/go/v1/models`（公開無 auth GET 200）
- D06 `direct-revision/evidence/openai-go-auth-probe.json`（本地 key 非計費 GET `/models`、`/usage`；不含 secret）
- D07 `direct-revision/evidence/official-responses-smoke.json`（Owner 授權計費：high 文字 OK、low 雙 function_call、model/billing/usage/response hash）

先前上下文仍引用 `local_integration.md:1,9,15,103,104,116,129-132`、`public_research_direct.md:1`、`source_analysis.md:1`，不重複執行。

## Evidence locator index（validated against run/lanes）

`local_integration.md:9`, `local_integration.md:15`, `local_integration.md:60`, `local_integration.md:61`, `local_integration.md:62`, `local_integration.md:63`, `local_integration.md:64`, `local_integration.md:65`, `local_integration.md:67`, `local_integration.md:70`, `local_integration.md:71`, `local_integration.md:81`, `local_integration.md:103`, `local_integration.md:104`, `public_research_direct.md:1`, `source_analysis.md:1`, `engineering_evaluation.md:1`。
