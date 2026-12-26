# PACK03 · 架構、契約與宿主（cmitp-v0.1.0-ambp-research）

## 組件

- **Owner**：意圖、授權、配置選擇與發布權
- **CMITP Thin Management Pack**：唯讀盤點、差異計畫、受控安裝、doctor、rollback、lock/receipts；非常駐 runtime
- **Codex Native Host**：agent loop、tools、session、subagents、compaction 與 native config/profile/catalog 載入
- **OpenCode Go / Existing Local Route**：模型供應、認證與 API 適配；本地 legacy desktop_router 為現況被盤點依賴，不在 v0.1 重構
- **DeepSeek 1214 Standard**：模型推理；由 Standard provider model ID 指定，版本身份按可得證據記錄
- **AES / PA-ASES / CKRS**：工程施工、Blueprint/FDE/Assurance 與研究證據旁支，不進入每次模型推理路徑

## 契約

- `C-IDENTITY`：所有機器介面用 cmitp；AES Tuned 僅歷史 alias，不出現在 provider/profile/catalog slug。
- `C-MANAGEMENT-EXECUTION`：CMITP 僅本地管理平面；不代理推理；OpenCode Go 為遠端 inference；不得宣稱離線推論。
- `C-PROVIDER-BINDING`：Profile/配置使用 inspect 的 resolved provider；優先零接觸既有 provider；不自動更換 endpoint/auth。
- `C-MODEL-SELECTION`：只選 Standard deepseek-v4.1-flash；Fast/Ultra Fast/Free 不以相似名稱自動路由或 fallback。
- `C-CAPABILITY`：Catalog 欄位只在模型∩供應商∩Harness∩政策證據支持時宣告；未證能力保持 false/null/observe。
- `C-CATALOG-ISOLATION`：優先自有 Profile 疊層+自有 Catalog；若需 merge 既有 catalog，先驗證其他模型/會話不退化；否則 fail closed。
- `C-OWNERSHIP`：CMITP 只管理自有 Profile/Catalog/state/receipt；不接管 API key、auth.json、MCP、trusted projects、sandbox/approval、sessions、AES repo。
- `C-SECRET`：Plan/log/backup/receipt/public repo 均不得出現 secret；sentinel test 為必要驗收。
- `C-TRANSACTION`：Inspect→Freeze→Plan→Stage→Validate→Quiesce→Apply→Readback→Qualify→Commit/Rollback；外部新修改衝突即停。
- `C-IDENTITY-EVIDENCE`：Model Identity Receipt 記錄 requested/provider/canonical/documented/returned(可得)/catalog digest/host/effort/time/identity_status。
- `C-SESSION-STABILITY`：長任務中不切換 provider/catalog/model；CMITP 不注入 mid-session instructions、不重寫 reasoning replay。
- `C-EXPERIMENT`：A/B 以 CMITP 配置為主要變因，控制 provider/model/host/codex version/repo commit/WO/oracle/權限/資源；全嘗試計入。
- `C-LOOPBACK-TRUST`：若有效 provider 指向 existing loopback router，doctor/install preflight 必須核對 listener PID/executable path/hash/user/commandline/bind address；不符、佔用或不可見時 fail-closed；不得將 OpenAI auth 送往未驗證 loopback。

## 宿主角色

- GPT Desktop 本機 Codex：正式施工宿主；需真實本機 Desktop/Native task receipt（PARTIAL_LOCAL_OBSERVED_VERSION_0.180.0-alpha.5.1_NO_NATIVE_E2E）
- Hermes 連接的 Codex CLI：正式施工宿主；需取得實際 binary、版本、CODEX_HOME、profile 與 receipt（UNVERIFIED_NO_LOCAL_READBACK）
