# CMITP v0.1.0 — R2 交叉比對：官方 Responses 直連 vs Legacy Loopback

> 2026-12-26 R2 修訂。R1 的 Legacy-primary 結論已 superseded；本檔只呈現修正後的四源比對（Owner 原意／方案／本地現況／R1+R2 公開證據）。

## 1. 最終裁決

1. **v0.1 正式路線唯一為 OpenCode Go 官方 Responses 直連。** Codex → `https://opencode.ai/inference/go/openai/v1/responses` → 官方 Go Gateway translation → `deepseek-v4.1-flash`。
2. **Legacy Loopback 已完成其歷史任務：** 它是現成可用 baseline A／Owner 手動 fallback；不應再作為 v0.1 的主基線、預設 provider、正式交付物或自動退回路徑。
3. **R2 Blueprint 可編譯但仍 HOLD。** 官方 direct 文件、Go model metadata、非計費 auth/usage preflight、Owner 授權最小計費 `/responses`（high 文字 OK；low 雙 function_call）已補證；Desktop/Hermes 實機、完整 tool loop、A/B gain 尚未跑。
4. **HTTP smoke 已證，但不宣稱完整產品 E2E 已完成。** 官方 model metadata recommended API = `chat-completions`；官方 `/responses` 回 HTTP 200 completed、model=`deepseek-v4.1-flash`、billing_source=go，已證官方 Gateway translation 與工具宣告可用；Desktop/Hermes native app/CLI、完整 tool-result loop 尚未跑。

## 2. 方案假設 vs 本地事實 vs R2 證據

| 主題 | 方案／R1 舊基線 | 本地事實 | R2 新證據與裁決 |
|---|---|---|---|
| 正式路徑 | R1 選保留既有 `desktop_router` loopback；官方 direct 延後 | 現行 root = `desktop_router`、`opencode-go/deepseek-v4.1-flash`、loopback URL、high；Legacy 已在用 | **Owner 更正：Legacy 已在用，正式目標改為官方 direct；Legacy 只 baseline/手動 fallback** |
| 官方 direct endpoint | 方案示例 `model_provider="opencode-go"`；舊 direct `/zen/go/v1` | 本機 underscore `opencode_go` 指 `/zen/go/v1`，環境變數未設 | 官方 Codex harness 新增明確配置：`opencode-go`、base `/inference/go/openai/v1`、`env_key=OPENCODE_API_KEY`、`wire_api=responses`、append `/responses`；舊 `/zen/go/v1` 不可用於 direct |
| Provider 寫入 | R1「零接觸既有 provider」 | 本地並無 hyphen `opencode-go` provider，只有 underscore Legacy 與 `desktop_router` | 必須在 user config 新增 managed `[model_providers.opencode-go]`；保留 Legacy blocks 不刪；不再用 zero-touch 逃避正式 direct block |
| Desktop activation | R1 只驗現有 loopback；Profile 待驗 | Desktop 無證實支援 profile picker | Direct profile 供 CLI/Hermes；Desktop 以交易式 root switch 或實測原生等價；兩者各自 readback |
| Auth / Responses | R1 只知 credential 檔存在、env 不在 process | 本地 credential 存在、51 bytes；先前 `/models` 上游未證 | R2 本地 auth probe：GET `/models` 200/42 models/DeepSeek 存在、`/usage` 200/all ok；Owner 授權 `/responses` smoke：high 文字 OK、low 同 response ping+echo 兩 function_call，model/billing_source=go |
| Model metadata | R1 只有 OpenCode Models 目錄名稱，無 Go effective 表 | local catalog 1M/95%/900k/low-high-max，parallel false、tool_mode null | 官方 Go models API：DeepSeek V4.1 Flash 1214、canonical `deepseek/deepseek-v4.1-flash-1214`、1M context/384k output、text+image input、tools true、reasoning low/high/max、system_updates true、effort_updates false、recommended chat-completions、base `/inference/go/openai/v1` |
| 能力宣告 | R1 把 donor parallel/code_mode 等列待驗；catalog 不直接改 | local parallel=false/tool_mode null/multi_agent null | 官方 Go metadata 可證 context/output/reasoning/tools/image metadata；仍未證 parallel/CodeMode/Subagent；必須真 native E2E 後才改 catalog，不從 donor 抄 |
| Session/cache | R1 担心 Go hosted cache 不穩、proxy 需 preserve reasoning | Legacy 自訂 proxy + router session 層 | 官方 Go guide 明列 Codex validated client、Go 辨識 Codex native session header；並警告部分版本/proxy setup omit header。Direct 移除 CMITP 自身 proxy 層是正確方向；長任務仍不 mid-session 改 effort/system instructions（effort_updates=false） |
| Legacy 風險 | R1 把 loopback listener/auth 信任列 v0.1 P0 主線 | desktop_router requires_openai_auth=true，手動 script 啟動 | 改為 fallback-only guard：direct profile 禁止 127.0.0.1:10102；只有 Owner 手動 fallback 才驗 listener PID/path/hash/user/commandline；取消 direct 主線以此阻擋官方遷移 |
| 憑證管理 | R1 v0.1 不碰 credential 管理 | 現有 key 由 Legacy start script 注入 env；一般 env 無 `OPENCODE_API_KEY` | v0.1 不建 vault，但必須完成 direct 的最小 env binding：Owner 受控 launcher 在 child process env 注入 `OPENCODE_API_KEY`，不入 config/argv/log/repo；缺 env/401/403 fail-closed |
| Rollback | R1 LKG rollback = 回 Legacy baseline | Legacy 已可用 | 保留為 direct rollback 目標；只 Owner 明確 rollback/fallback，不 auto fallback；備份 root/profile/provider/catalog 並偵測外部修改 |
| AMBP | R1 43 REQ/57 AC/22 WO；主線錯置 | — | R3 **46 REQ/61 AC/24 WO**；Owner admitted for AMBP compilation (`AMBP/ADMISSION.json`)，execution `scope_state=HOLD`；bundle revision r3 |

## 3. 新證據鏈（只補 direct 缺口）

| ID | 來源 | 關鍵事實 | 限制 |
|---|---|---|---|
| D01/D02 | OpenCode Codex harness page + raw `codex.mdx` | 官方 exact Go provider config；Codex 使用 Responses；append `/responses`；user config only；profile layering；Go validated client/session header | 官頁無日期；未證明本機 billed completion |
| D03 | OpenCode Go guide | `/inference/go` API；models/usage endpoints；Go text models through other APIs by official translation；Codex validated；proxy 可漏 session header | 未提供客製化 Responses 回應品質保證 |
| D04 | OpenCode Model list API docs | inference model list 欄位：limit/capabilities/api/release_date/go monthly_usage，沒有 key 也列 public models；with key workspace 可見 | metadata 可能暫缺；非 E2E 品質 |
| D05 | 公開 `GET /inference/go/v1/models` | 200、42 models、DeepSeek 1214 canonical metadata、1M/384k、low/high/max、tools/image/system_updates/effort_updates、recommended chat-completions | metadata ≠ Responses completion；native API 是 chat-completions，Responses 靠 Go Gateway translation |
| D06 | 本地非計費 GET `/models`、`/usage` | key auth 200；DeepSeek 存在；usage rolling/weekly/monthly status ok；無 secret 寫出 | 未跑 billed `/responses`；不能宣稱生成/工具已通過 |
| D07 | 本地授權 `POST /inference/go/openai/v1/responses` | high 文字 completed/model=deepseek-v4.1-flash/OK（50 tokens）；low 同 response 回 ping+echo 兩個 function_call（424 tokens）；billing_source=go；response hash/usage 保存 | HTTP smoke only；完整 tool-result loop、Desktop/Hermes native task、CodeMode/Subagent/Compaction/A-B 未跑 |

## 4. 仍需補的 HOLD 證據

1. Owner R3 AMBP 編制准入已取得；若要把 execution HOLD 提升，仍須另行取得執行授權與 E2E/A-B 證據。
2. Hermes 實機 Host Binding：binary/version/CODEX_HOME/profile/credential env/native task receipt。
3. Desktop 實機 direct activation：root switch 是否生效、process env 可否取得、native task receipt、無 Legacy loopback。
4. 完整工具 oracle：tool-result loop、Apply Patch/freeform、Code Mode、Subagents、Context/Compaction、Resume/error/cancel（同 response 兩 function_call emission 已由 D07 證）。
5. A/B：A=Legacy baseline vs B=official direct；預註冊、全嘗試、分層；不先承諾 20/30%。
6. 官方 direct catalog 與其他 36 models 共存/merge 驗證、rollback/injection/conflict/secret sentinel 測試。

## 5. 風險

| ID | 風險 | 控制 |
|---|---|---|
| R2-01 | 又把 Legacy Loopback 當正式路線 | D-AC-09 direct config exact；direct session 無 loopback；D-REQ-01/08 重新定義 |
| R2-02 | 使用舊 `/zen/go/v1` 或 underscore `opencode_go` | managed hyphen `opencode-go` block 寫官方 `/inference/go/openai/v1`；Legacy blocks 保留但 direct profile 不選 |
| R2-03 | 把 model metadata 當 Responses native 或 E2E pass | Capability/identity receipt 分開；須授權 `/responses` smoke + native trace |
| R2-04 | Credential env 未注入或 Desktop 不繼承 | 受控 launcher/child env；缺失/401/403 fail-closed；實機 Desktop 驗證 |
| R2-05 | Direct 安裝覆蓋其他模型/設定 | managed block + own profile/catalog；交易式備份、衝突停手、其他模型 smoke |
| R2-06 | 未證工具能力被 Catalog 虛構 | parallel/code-mode/subagent 初始 observe/false；真工具 oracle 後才升 |
| R2-07 | Cache/session header 退化 | 官方 validated direct；保留 session header/prefix；不自 inject system updates/effort；記錄 usage/cache |
| R2-08 | Auto fallback 假成功 | Legacy 只 Owner 手動 fallback；receipt 明確 provider/route |
| R2-09 | 秘密入 repo/config/log/argv | env-only launch binding、sentinel secret、public evidence sanitization、secret scan |
| R2-10 | 無 gain 宣稱最佳 | A/B 預註冊；品質非劣、失敗成本計入；未達 candidate/no-gain |
