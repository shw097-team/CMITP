# PACK02 · 領域需求（R4）

> 本檔索引唯一 R4 source ledger；不自行縮小 R3 46 條需求。

## 1. Requirements

| ID | Stage | Intents | Requirement |
|---|---|---|---|
| REQ-001 | S1-S2 | I-03,I-11 | CMITP 必須具備獨立產品識別及版本。 |
| REQ-002 | S1-S2 | I-03,I-11 | 必須獨立於 AES 核心。 |
| REQ-003 | S1-S2 | I-03,I-07 | 必須採用 Codex 原生配置機制。 |
| REQ-004 | S1-S2 | I-03,I-11 | 不得新增常駐模型代理或 Agent Runtime。 |
| REQ-005 | S2 | I-02 | 必須保留 OpenCode Go 訂閱與既有憑證來源，但 v0.1 正式接入改為官方 Responses 直連，不是保留 Legacy Loopback 作正式路由。 |
| REQ-006 | S1-S2 | I-07 | 必須同時支援 GPT Desktop 本機 Codex 與 Hermes Codex CLI，且各宿主獨立讀回。 |
| REQ-007 | S1-S2 | I-05 | 正確識別 DeepSeek 1214 Standard 及實際 Provider Model ID，禁止與 Fast/Free 等混用。 |
| REQ-008 | S1-S2 | I-05 | 復用可追溯、已鎖定版本的 DeepSeek 官方 Model Catalog 供體。 |
| REQ-009 | S3-S5 | I-05,I-06 | 只宣告經 OpenCode Go 與 Codex 證實的有效能力，不得虛假宣告。 |
| REQ-010 | S3-S5 | I-06 | 提供有效 Reasoning Effort 配置；未證實等級不得宣告。 |
| REQ-011 | S3-S5 | I-06 | 提供有效 Context 與 Compaction 配置，保留原生機制。 |
| REQ-012 | S3-S5 | I-06 | 保留 Native Apply Patch。 |
| REQ-013 | S3-S5 | I-06 | 整合相容的 Native Code Mode，不另造工具 runtime。 |
| REQ-014 | S3-S5 | I-06 | 保留平行工具呼叫能力，但不能只憑 catalog 欄位宣稱。 |
| REQ-015 | S3-S5 | I-06 | 保留 Codex Native Subagents。 |
| REQ-016 | S3-S5 | I-06 | 保留 Session Resume 及長任務能力。 |
| REQ-017 | S1-S2 | I-02,I-08 | 不引入未授權模型、付費路由或自動 fallback。 |
| REQ-018 | S1-S2 | I-08,I-10 | 提供唯讀本機環境盤點。 |
| REQ-019 | S1-S2 | I-08,I-10 | 提供安裝前變更預覽及秘密遮罩差異。 |
| REQ-020 | S2 | I-08,I-11 | 提供最小範圍、受控的配置更新。 |
| REQ-021 | S1-S2 | I-08,I-10 | 保留非 CMITP 管理欄位。 |
| REQ-022 | S2 | I-08,I-10 | 安裝操作必須具備冪等性。 |
| REQ-023 | S1-S2 | I-05,I-08 | 提供版本鎖及供體來源證據。 |
| REQ-024 | S3-S5 | I-08,I-10 | 提供有效配置診斷。 |
| REQ-025 | S2 | I-08 | 提供 LKG 回復能力。 |
| REQ-026 | S2 | I-08 | 安裝中斷不得留下不可辨識的配置狀態。 |
| REQ-027 | S2 | I-08,I-10 | 不得輸出、收集、封裝或提交真實 API Key 或授權資料。 |
| REQ-028 | S2 | I-08 | 不得修改既有認證方式。 |
| REQ-029 | S1-S2 | I-08,I-11 | 不得降低 Sandbox 或 Approval 安全政策。 |
| REQ-030 | S3-S5 | I-07,I-09 | 必須完成 Desktop 與 Hermes 雙宿主 Native E2E。 |
| REQ-031 | S3-S5 | I-09,I-11 | 必須完成 AES、CKRS、PA-ASES 既有能力回歸。 |
| REQ-032 | S3-S5 | I-09 | 必須取得調校前後配對比較證據，納入全部失敗與重試。 |
| REQ-033 | S6-S7 | I-09,I-10 | 必須具備可重現的安裝及回復驗收。 |
| REQ-034 | S6-S7 | I-09,I-12 | 必須由既有 AES Assurance 執行正式驗收。 |
| REQ-035 | S6-S7 | I-09,I-12 | 未取得驗收證據不得宣告正式發布。 |
| D-REQ-01 | S0-S1 | I-02,I-11 | 正式目標 Provider Binding 固定為 OpenCode Go 官方 Responses 直連：base_url https://opencode.ai/inference/go/openai/v1、wire_api responses、env_key OPENCODE_API_KEY；Legacy Loopback 不得作為正式目標或預設路由，只可作 baseline A／手動 fallback。 |
| D-REQ-02 | S3-S5 | I-05 | 分離產品、Provider、API Model ID、canonical release、display name 與 Fast；別名只可 DOCUMENTED_ALIAS，除非具 upstream 證據。 |
| D-REQ-03 | S3-S5 | I-05 | 模型身份與 alias 漂移須可追蹤；receipt 記錄 requested/canonical/可得 returned、catalog digest、時間與 identity status。 |
| D-REQ-04 | S2 | I-08 | 配置交易須有並發保護、中斷恢復、readback、三方衝突停手；不得宣稱跨檔天然原子。 |
| D-REQ-05 | S2 | I-08 | Plan/log/journal/backup/receipt 均不得包含秘密值；CMITP 以遮罩欄位 diff 與 non-secret digest 保存可回復狀態，rollback 只還原 CMITP managed fields；不自行複製 auth.json 或整份可能含秘密的原始檔。 |
| D-REQ-06 | S3-S5 | I-09 | 增益判定須預註冊、可重播、全嘗試計入、按宿主分層；未達門檻不得稱最佳。 |
| D-REQ-07 | S3-S5 | I-05 | 上游 Codex/donor/Provider Schema/能力漂移須可偵測並重新資格化，保留舊 LKG 可回復。 |
| D-REQ-08 | S0-S1 | I-02,I-08 | Legacy Loopback 只保留為既有 baseline A／手動 fallback；不得由新 direct profile 選用或自動 fallback。若 Owner 明確使用 fallback，才需 listener PID/path/hash/user/commandline/127.0.0.1 信任驗證與 fail-closed。 |
| D-REQ-09 | S0-S1 | I-02,I-07 | v0.1 必須為 Desktop 與 Hermes 建立並啟用官方 Responses 直連 Provider/Profile：新增 managed provider 區塊 [model_providers.opencode-go]，建立 direct profile；Desktop 以交易式 root switch 或等效原生機制啟用，Hermes 以其真實 CODEX_HOME/Profile 接線；保留 Legacy provider 區塊供退回。 |
| D-REQ-10 | S0-S1 | I-08 | 官方直連認證只能由啟動程序環境變數 OPENCODE_API_KEY 或等價安全引用提供；可用現有憑證來源在 launcher 內注入 child process env，但不得寫進 config/repo/log/argv；缺少 env 或 401/403 必須 fail-closed 並提示修復。 |
| D-REQ-11 | S3-S5 | I-05,I-06 | 官方 Go Model Metadata 必須成為候選 Catalog 主供體：deepseek-v4.1-flash 對應 1214、context 1,000,000、output 384,000、tools/reasoning low/high/max、system_updates=true、effort_updates=false；官方直連的 Responses→Go translation 與未列能力（parallel/code_mode/subagent）須以原生 E2E 資格化。 |
| R4-REQ-01 | S0-S1 | I-01,I-04,I-11 | AMBP 必須是自足且可執行的主藍圖＋四 PACK＋acceptance/trace/tool/risk/oracle/autonomy ledgers；所有原意原子須有來源定位與 requirement/outcome 投影；任何延後項仍有版本、責任與退出條件，不得 SILENT_DROP。 |
| R4-REQ-02 | S0-S1 | I-01,I-04,I-09 | 施工必須在單一 LOOP 內分階段前進；每個階段只准收斂實作順序，不得縮小最終交付；本次 AMBP 的最終全量義務是 CMITP v0.1.0 全部 columns/requirements，不得以施工切片為由少做；來源中的長期延展意圖只作非規範 future-intents 記錄，不新增產品版本或本次驗收要求。 |
| R4-REQ-03 | S0-S1 | I-05,I-11 | 必須在版本地板 registry 鎖定 Codex、donor、provider、OS、PowerShell/Python/TOML/編碼與 schema 版本；不支援版本、schema、路徑或編碼不得生成可安裝工件，必須 fail-closed。 |
| R4-REQ-04 | S0-S1 | I-01,I-11 | 所有來源與方案提到的工具/技術/選型/工作流/開源項目必須進入具名 Tool & Dependency Ledger，decision 與 closure_class 使用封閉枚舉；只有 closure_class=V01_PRODUCT_SCOPE 可進入 v0.1 必要安裝或 runtime closure；DONOR_REFERENCE/FUTURE_NOT_V01/EVIDENCE_ONLY/OBSERVE_ONLY/REJECTED_NO_DEPENDENCY 不得隱性成為依賴。 |
| R4-REQ-05 | S0-S1 | I-05,I-06 | 能力資格必須由 model∩provider∩harness∩policy 的證據矩陣晉升；未證能力保持 false/null/observe；上游版本、schema 或 metadata 漂移必須觸發重新資格化並保留舊 LKG。 |
| R4-REQ-06 | S0-S1 | I-02,I-06,I-08 | 可攜 Responses 路由不得假定 previous_response_id；若官方 Gateway 要求完整對話，必須重放完整 conversation（含實際 tool calls/results）且不得截斷；保持 session header 與穩定 prompt prefix，長任務中不切 provider/model/effort、不注入 mid-session system updates。 |
| R4-REQ-07 | S0-S1 | I-07,I-09 | Desktop 與 Hermes 必須各自建立完整 Host Binding：binary/path/hash、version、OS user、CODEX_HOME、profile/override、launch method、env 注入存在性、effective provider/model/base_url/catalog digest、native task receipt；不得互相代替。 |
| R4-REQ-08 | S0-S1 | I-02,I-08 | v0.1 認證模式只允許 env_key=OPENCODE_API_KEY（或經明確定義並驗證的等價安全引用），不得同時配置 auth command、experimental bearer token 或 requires_openai_auth；Console API 只讀 preflight，Console CLI/MCP 不得自動改寫 user config；缺 env 或 401/403/429 必須停手，禁止重試放大、quota evasion、付費替代與自動 fallback。 |
| R4-REQ-09 | S0-S1 | I-06,I-09 | 必須以真實 oracle 驗證完整 tool-result loop、Apply Patch、Code Mode、同回合 parallel tools、Native Subagents parent→child、Compaction/Resume、錯誤/取消/超時與未知效果對帳；metadata、單次 HTTP emission 或 catalog boolean 不得升格。 |
| R4-REQ-10 | S0-S1 | I-05,I-08 | 非 CMITP 管理欄位（既有 MCP、Skills/Plugins、computer_use、其他 provider/model、trusted projects、sessions、sandbox/approval、auth.json）必須以 baseline diff 原值保留；CMITP 自有 Profile/Catalog 不主動啟用、不宣告、不搬入 donor 的 Alpha Search、Node REPL、Computer/Browser Use、image 等 vendor/optional 能力，也不得改寫既有宿主已啟用的同名能力或放寬權限。 |
| R4-REQ-11 | S0-S1 | I-08,I-09 | install/upgrade/rollback 必須是無 secret 的遮罩交易：Inspect→Freeze→Plan→Stage→Validate→Quiesce→Apply→Readback→Qualify→Commit/Rollback；驗鎖、崩潰/中斷、外部修改、三方衝突、冪等、LKG 一鍵回復；不得建立含 secret 的原始檔備份。 |
| R4-REQ-12 | S0-S1 | I-09,I-12 | 產品正式驗收必須由既有 AES Assurance 以 exact-set/raw/oracle 執行；Release Gate 係合取（全部必要 AC、無 OPEN HOLD、lock/receipt/digest 一致）；R4 construction OPEN 不得被呈現為產品 RELEASED。 |
| R4-REQ-13 | S0-S1 | I-09 | A/B 必須在執行前封存 protocol：固定任務/倉庫/commit/codex version/oracle/權限/資源，配對交錯，主要終點/樣本數/power 理由/品質非劣界線/預算/停止與排除規則；所有嘗試、失敗、重試、成本計入，禁止事後選題或改門檻。 |
| R4-REQ-14 | S0-S1 | I-10,I-11 | 單一 Owner／單一 canonical writer；maker、reviewer、publisher、controller 職責分離，任何共享檔案不得有並行 writer；自動化不得自行改寫 Owner 意圖或跳過獨立審查。 |
| R4-REQ-15 | S0-S1 | I-10 | 無人值守 LOOP 必須在機器可讀授權 envelope 內運作：固定授權範圍、路徑、路由、預算/重試上限、checkpoint、resume、stop/graceful abort、receipts；routine 步驟不得要求 Owner 逐步確認；secret/safety/release/scope-change 保留 Owner 決策。 |
| R4-REQ-16 | S0-S1 | I-04,I-08 | 必須分離 Provider Route、Model Route、Credential Route 與 Engineering Route；v0.1 僅以 env_key binding 實作，API Key 熱更換與 OS 原生憑證存放（例如 Windows Credential Manager、PowerShell SecretManagement、DPAPI；禁止自建 Secret Vault/常駐 credential service）為後續版本；禁止多 Key 配額規避、未授權 provider 或自動替換。 |
| R4-REQ-17 | S0-S1 | I-04,I-12 | R4 必須 additive：保留 R3 原檔與 archive bytes，不覆寫歷史收據；新舊 manifests 各自可驗、active R4 可追溯；發布後 fresh public clone 可重播 audit/manifest/bundle 驗證。 |
| R4-REQ-18 | S0-S1 | I-10,I-11 | 治理必須簡化但 fail-closed：每個義務一個機器可檢 gate，禁止同名重複人工關卡；自動化以內容 digest 快取只重驗受影響節點；治理成本不得阻止無人值守施工。 |
| R4-REQ-19 | S0-S1 | I-09,I-10 | 所有效果/命令/檢查必須留下可重播 receipt：actor、phase、輸入/輸出 digest、時間、exit、工具版本、錯誤分類與 evidence locator；失敗→RCA→修補→同 oracle 回歸→關閉，UNKNOWN 先對帳再重試。 |
| R4-REQ-20 | S0-S1 | I-04,I-12 | 來源中的長期延展意圖（Provider 接入收斂、Credential Binding/Rotation、OS-native credential store、更新/診斷/配置遷移、選配自然語言管理入口、選配 Codex Plugin/Skill、多模型 Profiles、跨工程自舉）必須以非規範 future-intents register 保留來源定位，不得誤植為本次 AMBP 或 CMITP v0.1.0 的版本號、不得提升為本次驗收 gate、也不得 SILENT_DROP。 |
| R4-REQ-21 | S0-S1 | I-03,I-10 | AMBP 必須定義可施工介面：產品根 CMITP/、config/、scripts/cmitp.ps1、state/receipts 路徑、命令 inspect\|plan\|install\|doctor\|rollback\|launch、每命令必要參數、stdout/stderr、exit codes、JSON envelope/receipt schema 與 launcher 環境注入責任；以 acceptance/cli-interface.tsv 與 cli-json-envelope.schema.json 為單一契約。 |
| R4-REQ-22 | S0-S1 | I-08,I-10 | Credential boundary 必須覆盖 child/grandchild shell、工具、MCP 與 hooks：以 canary 驗證 OPENCODE_API_KEY 不被非必要子程序取得；若原生宿主無法隔離，必須採用已驗證的安全引用/隔離措施或明列 residual risk 並 HOLD，不得假裝安全。 |
| R4-REQ-23 | S0-S1 | I-08,I-12 | 公開 repo 只能放 allowlisted 去識別化證據；raw host inventory（user/path/commandline/env metadata）保留私有本地或僅公開遮罩投影；push 前必做秘密與 PII scan，命中即阻擋。 |
| R4-REQ-24 | S0-S1 | I-09,I-12 | 所有 byte manifests/serialization 必須具決定性（無漂移 timestamp，或只以 subject digest 綁定）；manifest verify 必檢缺檔、未列檔、重複、unsafe path、bytes/hash、跨 manifest 與 R3/archive 不可變性。 |
| R4-REQ-25 | S0-S1 | I-09,I-11 | 閘門必須兩軸分離：CONSTRUCTION_OPEN 只由 AMBP 完整性/來源/工具鏈/可行性/授權證據決定；PRODUCT_RELEASE_READY 才由完整實作、Native E2E、A/B、AES Assurance 全數通過決定；不得以尚未實作的 post-build receipt 反向阻擋 AMBP 施工准入，也不得把 OPEN 當 RELEASED。 |
| R4-REQ-26 | S0-S1 | I-05,I-09 | 核心能力必須先做隔離可行性 spike：Apply Patch/Code Mode/parallel/Subagent/Compaction/Resume/image 等在安裝 rollout 前逐項測試；未證前狀態為 UNVERIFIED_PENDING，Catalog 保守 observe/false/null；若 oracle 證實 CONFIRMED_UNSUPPORTED，必須 HOLD 並由 Owner 明確新 revision/waiver，不得以 observe/false 視為通過、不得留下無處理方式的永久 HOLD 或默默降級。 |

## 2. Domain terms

| Term | Meaning |
|---|---|
| CMITP | Codex Model Integration & Tuning Pack；獨立模型接入與協作調校薄契約包，非 AES 本體。 |
| Native-first | 優先復用 Codex、OpenCode、DeepSeek 官方能力，不自建 Harness/runtime/gateway。 |
| Host Binding | 實際執行宿主的 binary、版本、CODEX_HOME、profile/參數覆寫與有效配置。 |
| Provider Binding | 正式 role=OpenCode Go 官方 Responses direct；解析實際 provider ID/endpoint/wire/auth 引用；Legacy Loopback 僅 baseline A/fallback。 |
| LKG | Last Known Good；已驗證且可回退的本機施工基線。 |
| DOCUMENTED_ALIAS | 供應商文件將模型 ID 對應到文件版本，但無不可變權重 digest；不得標為 VERIFIED 權重。 |
| Accepted Task | 在預定 Oracle、時限、資源與重試上限內通過驗收的任務；分母計入所有嘗試。 |
| Capability Intersection | 有效能力 = 模型 ∩ 供應商 ∩ Harness ∩ 安全政策；Catalog 宣告不能創造能力。 |
| 完整可執行 AMBP | 本 R4 操作化為：自足 MASTER-BLUEPRINT + 四 PACK + intents/requirements/acceptance/work-orders/trace/tools/risks/oracles/autonomy ledgers + 來源反查、破壞測試、fresh-context 獨立審查與可重播證據。 |
| CONSTRUCTION_OPEN | AMBP 施工准入狀態：藍圖、DAG、工具鏈、可行性、來源、授權 envelope 與必要開放契約齊備，允許在授權範圍內開始施工；非產品發布。 |
| PRODUCT_RELEASE_READY | 產品發布狀態：全部必要實作、Native E2E、A/B、獨立 Assurance、Owner 發布授權全通過；未達前不得 RELEASED。 |
| Capability Promotion | 能力只有由未證→候選→合格，且綁定 model/provider/harness/version/policy/evidence；drift 可將狀態降回候選/observe。 |
| Source Reverse Audit | 由 requirement/AC/交付物反查 Owner 原文、R3 證據、官方 raw/metadata 與 receipt；缺定位即 fail-closed。 |
| Authorization Envelope | 可機器讀取的授權範圍/路徑/路由/預算/重試/停止條件；routine 可在 envelope 內自主，超出即回 Owner。 |

## 3. Two-axis admission semantics

- `CONSTRUCTION_OPEN`：AMBP 自足、來源/工具鏈/授權/可行性與必要契約齊備，可在授權 lease 內實作施工。
- `PRODUCT_RELEASE_READY`：所有必要實作、Native E2E、A/B、獨立 AES Assurance 與 Owner release 授權通過；本 R4 不宣稱達成。
