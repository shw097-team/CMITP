# PACK03 · 架構、契約與宿主（cmitp-v0.1.0-ambp-research）

## 組件

- **Owner**：意圖、授權、配置選擇與發布權
- **CMITP Thin Management Pack**：唯讀盤點、差異計畫、受控安裝、doctor、rollback、lock/receipts；非常駐 runtime
- **Codex Native Host**：agent loop、tools、session、subagents、compaction 與 native config/profile/catalog 載入
- **OpenCode Go Official Responses Gateway**：v0.1 正式模型接入路徑：Codex 以 Responses 呼叫 https://opencode.ai/inference/go/openai/v1；OpenCode 官方 Gateway 將請求轉為模型原生 API
- **Legacy Loopback Route**：既有 desktop_router/OpenCodeX 路由；只保留為 baseline A 與 Owner 手動 fallback，不由 direct profile 選用
- **DeepSeek 1214 Standard**：DeepSeek V4.1 Flash 1214；官方 Go metadata canonical_id=deepseek/deepseek-v4.1-flash-1214、API id=deepseek-v4.1-flash
- **AES / PA-ASES / CKRS**：工程施工、Blueprint/FDE/Assurance 與研究證據旁支，不進入每次模型推理路徑

## 契約

- `C-IDENTITY`：所有機器介面用 cmitp；AES Tuned 僅歷史 alias，不出現在 provider/profile/catalog slug。
- `C-MANAGEMENT-EXECUTION`：CMITP 僅本地管理平面；不代理推理；正式 runtime path 是 Codex → OpenCode Go 官方 Responses Gateway → DeepSeek；Legacy Loopback 僅 baseline/fallback。
- `C-PROVIDER-BINDING`：正式 provider 為 [model_providers.opencode-go] name=OpenCode Go、base_url=https://opencode.ai/inference/go/openai/v1、env_key=OPENCODE_API_KEY、wire_api=responses；不得沿用舊 /zen/go/v1 或 desktop_router 冒充直連；Legacy blocks 保留不受管。
- `C-MODEL-SELECTION`：只選 Standard deepseek-v4.1-flash；Fast/Ultra Fast/Free 不以相似名稱自動路由或 fallback。
- `C-CAPABILITY`：Catalog 欄位只在模型∩供應商∩Harness∩政策證據支持時宣告；未證能力保持 false/null/observe。
- `C-CATALOG-ISOLATION`：優先自有 Profile 疊層+自有 Catalog；若需 merge 既有 catalog，先驗證其他模型/會話不退化；否則 fail closed。
- `C-OWNERSHIP`：CMITP 管理自有 direct provider block、profile、catalog、profile/root model keys、state/receipt，及不含 secret 的遮罩交易 journal；不接管 API key 值、auth.json、MCP、trusted projects、sandbox/approval、sessions、AES repo 或 Legacy provider blocks。
- `C-SECRET`：Plan/log/journal/CMITP backup/receipt/public repo 均不得出現 secret；CMITP 不建立含 secret 的原始檔備份；sentinel test 為必要驗收。
- `C-TRANSACTION`：Inspect→Freeze→Plan→Stage→Validate→Quiesce→Apply→Readback→Qualify→Commit/Rollback；外部新修改衝突即停。
- `C-IDENTITY-EVIDENCE`：Model Identity Receipt 記錄 requested/provider/canonical/documented/returned(可得)/catalog digest/host/effort/time/identity_status。
- `C-SESSION-STABILITY`：官方 Go metadata effort_updates=false、system_updates=true；長任務中不切換 provider/catalog/model/effort；CMITP 不注入 mid-session instructions/system updates、不重寫 reasoning replay。
- `C-EXPERIMENT`：A/B 以 CMITP 配置為主要變因，控制 provider/model/host/codex version/repo commit/WO/oracle/權限/資源；全嘗試計入。
- `C-DIRECT-ROUTE`：v0.1 direct profile/root effective selection 的 model_provider 必須解析到官方 opencode-go provider，endpoint 必須是官方 /inference/go/openai/v1，wire_api=responses；effective route/請求紀錄不得使用 127.0.0.1:10102；config 中未選用的 Legacy provider 定義可保留。
- `C-CREDENTIAL-ENV`：OPENCODE_API_KEY 由啟動 child process 的環境注入或等效安全引用；不得寫入 config、command-line 或日誌；缺失/401/403 fail-closed。
- `C-LEGACY-FALLBACK`：Legacy Loopback profile 不列入 direct 預設；自動 fallback 禁止。只有 Owner 手動切回才可啟用舊 route，且需保留其 listener trust 防護。

## 宿主角色

- GPT Desktop 本機 Codex：正式施工宿主；需真實本機 Desktop/Native task receipt（PARTIAL_LOCAL_OBSERVED_VERSION_0.180.0-alpha.5.1_NO_NATIVE_E2E）
- Hermes 連接的 Codex CLI：正式施工宿主；需取得實際 binary、版本、CODEX_HOME、profile 與 receipt（UNVERIFIED_NO_LOCAL_READBACK）
