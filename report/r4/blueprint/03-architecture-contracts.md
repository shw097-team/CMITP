# PACK03 · 架構、契約與宿主（R4）

## 1. Components

| Component | Role |
|---|---|
| Owner | 意圖、授權、配置選擇與發布權 |
| CMITP Thin Management Pack | 唯讀盤點、差異計畫、受控安裝、doctor、rollback、lock/receipts；非常駐 runtime |
| Codex Native Host | agent loop、tools、session、subagents、compaction 與 native config/profile/catalog 載入 |
| OpenCode Go Official Responses Gateway | v0.1 正式模型接入路徑：Codex 以 Responses 呼叫 https://opencode.ai/inference/go/openai/v1；OpenCode 官方 Gateway 將請求轉為模型原生 API |
| Legacy Loopback Route | 既有 desktop_router/OpenCodeX 路由；只保留為 baseline A 與 Owner 手動 fallback，不由 direct profile 選用 |
| DeepSeek 1214 Standard | DeepSeek V4.1 Flash 1214；官方 Go metadata canonical_id=deepseek/deepseek-v4.1-flash-1214、API id=deepseek-v4.1-flash |
| AES / PA-ASES / CKRS | 工程施工、Blueprint/FDE/Assurance 與研究證據旁支，不進入每次模型推理路徑 |
| R4 Acceptance & Evidence Ledgers | 唯一意圖→需求→AC→WO→oracle→receipt trace、tool/risk/future-intent/autonomy governance |
| Independent Reviewer / AES Assurance | fresh-context read-only review 與 local exact-set structural assurance；不得自簽.product release |

## 2. Contracts

| Contract | Rule |
|---|---|
| C-IDENTITY | 所有機器介面用 cmitp；AES Tuned 僅歷史 alias，不出現在 provider/profile/catalog slug。 |
| C-MANAGEMENT-EXECUTION | CMITP 僅本地管理平面；不代理推理；正式 runtime path 是 Codex → OpenCode Go 官方 Responses Gateway → DeepSeek；Legacy Loopback 僅 baseline/fallback。 |
| C-PROVIDER-BINDING | 正式 provider 為 [model_providers.opencode-go] name=OpenCode Go、base_url=https://opencode.ai/inference/go/openai/v1、env_key=OPENCODE_API_KEY、wire_api=responses；不得沿用舊 /zen/go/v1 或 desktop_router 冒充直連；Legacy blocks 保留不受管。 |
| C-MODEL-SELECTION | 只選 Standard deepseek-v4.1-flash；Fast/Ultra Fast/Free 不以相似名稱自動路由或 fallback。 |
| C-CAPABILITY | Catalog 欄位只在模型∩供應商∩Harness∩政策證據支持時宣告；未證能力保持 false/null/observe。 |
| C-CATALOG-ISOLATION | 優先自有 Profile 疊層+自有 Catalog；若需 merge 既有 catalog，先驗證其他模型/會話不退化；否則 fail closed。 |
| C-OWNERSHIP | CMITP 管理自有 direct provider block、profile、catalog、profile/root model keys、state/receipt，及不含 secret 的遮罩交易 journal；不接管 API key 值、auth.json、MCP、trusted projects、sandbox/approval、sessions、AES repo 或 Legacy provider blocks。 |
| C-SECRET | Plan/log/journal/CMITP backup/receipt/public repo 均不得出現 secret；CMITP 不建立含 secret 的原始檔備份；sentinel test 為必要驗收。 |
| C-TRANSACTION | Inspect→Freeze→Plan→Stage→Validate→Quiesce→Apply→Readback→Qualify→Commit/Rollback；外部新修改衝突即停。 |
| C-IDENTITY-EVIDENCE | Model Identity Receipt 記錄 requested/provider/canonical/documented/returned(可得)/catalog digest/host/effort/time/identity_status。 |
| C-SESSION-STABILITY | 官方 Go metadata effort_updates=false、system_updates=true；長任務中不切換 provider/catalog/model/effort；CMITP 不注入 mid-session instructions/system updates、不重寫 reasoning replay。 |
| C-EXPERIMENT | A/B 以 CMITP 配置為主要變因，控制 provider/model/host/codex version/repo commit/WO/oracle/權限/資源；全嘗試計入。 |
| C-DIRECT-ROUTE | v0.1 direct profile/root effective selection 的 model_provider 必須解析到官方 opencode-go provider，endpoint 必須是官方 /inference/go/openai/v1，wire_api=responses；effective route/請求紀錄不得使用 127.0.0.1:10102；config 中未選用的 Legacy provider 定義可保留。 |
| C-CREDENTIAL-ENV | OPENCODE_API_KEY 由啟動 child process 的環境注入或等效安全引用；不得寫入 config、command-line 或日誌；缺失/401/403 fail-closed。 |
| C-LEGACY-FALLBACK | Legacy Loopback profile 不列入 direct 預設；自動 fallback 禁止。只有 Owner 手動切回才可啟用舊 route，且需保留其 listener trust 防護。 |
| C-FULL-SCOPE-CONSTRUCTION | R4 AMBP 是 CMITP v0.1.0 的施工母約：S0-S6 只排序實作；v0.1 全量必須落地；來源長期延展意圖只在非規範 future-intents register 保存，不虛構版本、不作為本次驗收 gate、不得 SILENT_DROP。 |
| C-INTENT-CLASSIFICATION | Owner explicit / Owner question-context / AI recommendation / conflict / decision 分離；AI 建議不得冒充 Owner 原文；R4 Owner 授權取代 R3 execution HOLD。 |
| C-TOOL-LEDGER | 所有具名工具/技術/選型/工作流/開源項目都須有封閉 decision、closure_class、status/source/qualification；只有 closure_class=V01_PRODUCT_SCOPE 進入 v0.1 必要 install/runtime closure，其他類別不得隱性成為產品依賴。 |
| C-AUTH-EXCLUSIVITY | v0.1 僅 env_key=OPENCODE_API_KEY；auth command/bearer token/requires_openai_auth 互斥；Console API 只讀、CLI/MCP 不自動改 config；401/403/429 fail-closed。 |
| C-CAPABILITY-PROMOTION | capability 狀態 = 模型∩供應商∩Harness∩安全政策之證據交集；promotion 需真 oracle；drift 自動 demote/re-qualify，保留 LKG。 |
| C-PORTABLE-RESPONSES | 官方 Go Responses portable routing 若拒 previous_response_id，呼叫方必須帶完整 conversation（含 tool calls/results）；保留 x-opencode-session、穩定 prefix，不切 provider/model/effort。 |
| C-HOST-BINDING | Desktop/Hermes 各自讀回 binary/hash/version/user/CODEX_HOME/profile/override/env/effective provider-model-base_url-catalog；共享 canonical digest、不得共享未驗 receipt。 |
| C-UNATTENDED-LOOP | 以 construction-lease.json 機器可讀 envelope 為邊界，routine 零 Owner 介入；固定 allowed paths/route/budget/retry/timeout；checkpoint/resume/stop/retry 有界；secret/safety/scope/release/預算外決策保留 Owner。 |
| C-RACI-SINGLE-OWNER | 單一 Owner 與單一 canonical writer；maker/reviewer/publisher/controller 分離；controller 只寫 loop state/receipt、不改 artifact 內容；禁止並行 writer 改同一共享檔。 |
| C-GOVERNANCE-EFFICIENCY | 每項義務一個機器 gate；禁止重複人工關卡；以 digest 快取只重跑受影響節點；自動化不得移除安全/秘密/發布 fail-closed。 |
| C-RCA-REGRESSION | 失敗必留 raw；RCA→修補→同 oracle 回歸→關閉；UNKNOWN 先 reconcile；不得以新 PASS 掩蓋未解 finding。 |
| C-FUTURE-INTENTS | 來源長期延展意圖（OS-native credential store：Windows Credential Manager / PowerShell SecretManagement / DPAPI；自然語言入口/Plugin-Skill/多模型 Profiles/接入收斂）只可標 NON_NORMATIVE_FUTURE 並保留來源；本次不新增產品版本或驗收 gate；不自建 Secret Vault/常駐 service；禁止多 Key 配額規避或自動供應替換。 |
| C-CREDENTIAL-SOURCE | v0.1 受控 launcher 從 Owner 指定憑證來源在記憶體取得金鑰，只注入必要 child process 的 OPENCODE_API_KEY；不在 config、argv、log、receipt、backup 或 repo 落盤；Console 只讀；缺 env 或 401/403/429 即 fail-closed。 |
| C-CLI-INTERFACE | 產品命令 inspect\|plan\|install\|doctor\|rollback\|launch 的 argv/stdout/stderr/exit code/JSON envelope/receipt schema 以 acceptance/cli-interface.tsv 與 acceptance/cli-json-envelope.schema.json 為單一契約。 |
| C-CONTROLLER-QUIESCE | config 變更由獨立、非常駐的薄 controller 取檔鎖、確認目標宿主 quiesce、交易式寫入、啟動／重啟目標宿主、讀回、釋放鎖；controller 不在被修改的同一個 Codex/Hermes 推理行程內執行。 |
| C-EXPERIMENT-ISOLATION | A/B 每臂使用獨立 CODEX_HOME／session／cache 或可驗隔離方法，Legacy baseline A 的 listener PID/path/hash/user/commandline/127.0.0.1 trust 與 auth 邊界先通過；不得在共享 session 污染後聲稱因果增益。 |
| C-RECEIPT-V2 | Receipt 須綁定 subject_ref、candidate_sha256、run_id、phase/stage、actor/producer、environment_ref、tool_version、oracle_id、test_id、input/output digest、observed_at、exit_code、result 與可解析 raw_evidence；非 NOT_RUN 不得 UNAVAILABLE；UNKNOWN 先 reconcile。 |
| C-PROVIDER-DISPLAY-NAME | Direct managed provider id=opencode-go 顯示名為 OpenCode Go Official Direct，以區分既有 Legacy underscore opencode_go；effective route 解析仍以 provider id/base_url/wire_api/env_key 為準。 |

## 3. Host bindings

| Host | Role | State |
|---|---|---|
| GPT Desktop 本機 Codex | 正式施工宿主；共用 canonical 工件但需獨立 native task receipt | STATIC_INVENTORY_RECORDED: npm CLI 0.180.0 + Store app codex.exe 0.180.0-alpha.5.1; root currently Legacy desktop_router; native E2E NOT_RUN |
| Hermes 連接的 Codex CLI | 正式施工宿主；主 Agent provider 不在治理內 | UNAVAILABLE_VERSION_PROBE_INSTALL_LOCK; binding/profile/override/env/native receipt NOT_RUN; 不得以一般 CLI 代替 |

## 4. Product interface contract

`CMITP/README.md`, `CMITP/cmitp.lock.json`, `CMITP/config/models.json`, `CMITP/config/deepseek-go.config.toml`, `CMITP/scripts/cmitp.ps1`, `CMITP/tests/qualification/`. State under `%LOCALAPPDATA%/CMITP/`; JSON receipts per `acceptance/receipt-contract.tsv`; deterministic exit codes 0/2/3/4/5. Launcher owns credential injection into the minimal child environment; no secret in config/argv/log/receipt.

Command arguments, stream behavior, write effects, receipt names, and exit codes are fixed by `acceptance/cli-interface.tsv`; the `--json` envelope schema is `acceptance/cli-json-envelope.schema.json`.

| Command | Required args | Optional args | Writes | stdout/stderr/JSON | Exit | Receipt |
|---|---|---|---|---|---|---|
| inspect | --host <auto\|desktop\|hermes> | --json | none (read-only) | stdout JSON envelope when --json; else masked text; stderr diagnostics | 0/2/3 | inspect-readback |
| plan | --host <auto\|desktop\|hermes> | --scope <path>; --json | none (read-only) | stdout JSON envelope with masked diff/impact; stderr diagnostics | 0/2/3/4 | plan-diff |
| install | --host <auto\|desktop\|hermes> | --lease <path>; --dry-run; --json | managed config fields; state; receipts; no raw secret backup | stdout JSON envelope; stderr diagnostics | 0/2/3/4/5 | install-receipt.json |
| doctor | --host <auto\|desktop\|hermes> | --json | none (read-only) | stdout JSON envelope; stderr diagnostics | 0/2/3 | doctor-report.json |
| rollback | --host <auto\|desktop\|hermes> | --to-lkg; --json | restore managed fields only; state; receipts | stdout JSON envelope; stderr diagnostics | 0/2/3/4/5 | rollback-receipt.json |
| launch | --host <auto\|desktop\|hermes> -- <child-program> [args...] | --json | state/receipts; with --json captures child stdout/stderr to files | without --json pass-through child stdout/stderr; with --json stdout JSON envelope with child capture paths; stderr diagnostics | 0/2/3/4/5 (or child exit on pass-through) | launch-receipt.json |

## 5. Architecture and data-flow constraints

- Management plane is local, intermittent, single-writer; execution plane is native Codex plus official OpenCode Go Gateway.
- No CMITP daemon, gateway, model router, task orchestrator, vault or Codex fork.
- Direct route = `[model_providers.opencode-go]`, base `https://opencode.ai/inference/go/openai/v1`, `env_key=OPENCODE_API_KEY`, `wire_api=responses`; Codex appends `/responses`.
- Portable Responses continuation uses full conversation input when `previous_response_id` is unsupported; preserve tool results, session header and stable prefix.
- Legacy provider definitions may remain in config, but effective direct route/selection/request trace must not use them; manual fallback is a separate trusted transaction.
