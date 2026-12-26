# CMITP v0.1.0 — 獨立工程評估與 AMBP 編制審查（Lane M4）

> **R2 supersession note：** 此 M4 lane 是 R1 的歷史工程評審，保留作證據；其「保留 Legacy Loopback 作 v0.1 主基線」建議已被 Owner 更正與 `run/research-report.md` R2 superseded。正式路線改為 OpenCode Go 官方 Responses 直連，Legacy 僅 baseline A／手動 fallback；R2 AMBP 為 46 REQ／61 AC／24 WO。

| 項目 | 內容 |
|---|---|
| 評審角色 | Lane M4 — independent engineering / AMBP evaluator |
| 主要輸入 | `source/CMITP v0.1.0_方案.md`（主）、`source/CMITP v0.1.0_討論.md`（輔） |
| 評審範圍 | 工程可行性、邊界、外部輪子、MVP 切法、配置／憑證安全、驗證與 KPI、故障模式、AMBP 包覆蓋率、交付優先序 |
| 評審限制 | **僅文件與架構評審**；本 Lane 未執行網路搜索、本機盤點、配置寫入、E2E 或供應端能力探測。來源文件中的外部事實均是待本機 qualification 的**文件主張**，不是本 Lane 已驗證事實。 |
| 總判定 | **架構方向有條件 GO；v0.1.0 目前仍為 DRAFT／NOT_RUN，實作與發布暫為 NO-GO。** |

## 1. 執行結論

1. **贊成 Native-first 薄契約包，不支持另造平台。** Codex 原生配置、Profiles、Model Catalog、Apply Patch、Code Mode、平行工具、Subagents、Session 與 OpenCode Go Responses Endpoint 已覆蓋主要需求；CMITP 應只承擔「盤點、適配、安裝、診斷、回復」。自製 Gateway、Agent Runtime、Model Router、Scheduler、Secret Vault 或 Codex Fork 均應否決。
2. **方案的正確性目前是「設計層高、證據層低」。** 35 項 REQ、40 項 AC、22 項 WO、故障分類與發布狀態切分具良好骨架；但沒有本機 Host/Provider 證據、Schema/Capability 證據、工具級 E2E、配對實驗資料或任何已編譯 AMBP 證據，不能把文件完成度誤讀為可發布性。
3. **最需要補強的不是更多功能，而是不確定性閘門。** 現有方案已把 Credential Vault、完整 Provider 遷移與 Plugin 延後，這是正確 MVP 切法；真正阻塞點是：Desktop/Hermes 實際調用的 Codex 與 `CODEX_HOME` 未知、現有 Provider ID 未知、官方 Catalog 欄位在目標 Codex 版本是否可按 Profile 載入未知、OpenCode Go 實際支援哪些 Reasoning／Context／工具語義未知。
4. **先盤點與證偽，再施工。** 第一優先應是只讀盤點、上游快照固定、Schema／能力探測與零接觸安裝路徑驗證；在這些 P0 證據完成前，直接寫安裝器或宣告「最佳協作調校」均屬過早。
5. **部分計畫文字須在施工前收斂。** 特別是：`cmitp.lock.json` 的 Provider ID 硬編碼與「保留現有 Provider ID」之間的不一致、遠端模型不可凍結、Desktop/CLI 不代表版本一致、local management plane 不等於 local inference、備份可能含秘密、以及單一 PowerShell 腳本進行 TOML 合併的脆性。

### 成熟度記分板

| 領域 | 判定 | 說明 |
|---|---|---|
| 問題定義與產品邊界 | 強 | 「模型接入／Harness 調校」與 AES 工程治理分離清楚；非目標明確。 |
| 外部輪子採用策略 | 強 | 官方優先、拒絕多數自建基礎設施，符合成熟工程共識；仍需本機證實供應端能力。 |
| MVP 範圍控制 | 強 | v0.1 聚焦 DeepSeek 1214 Standard、雙宿主、最小生命週期；Credential Vault 與完整 Provider 收斂延後正確。 |
| 架構可落地性 | 中強 | 管理面／執行面分離合理；受限於實際 Host 拓撲、Profile/Catalog Schema 與 Provider ID 未知。 |
| REQ／AC／WO 結構 | 中 | 數量與分類充足，但缺正式追溯矩陣、證據格式、並發／中斷／別名／模型漂移等細項。 |
| 驗證與 KPI | 中 | A/B、全嘗試成本計入、工具能力驗收、無預設百分比均正確；實驗營運定義與統計判準仍需補強。 |
| 配置／憑證安全 | 中 | 原則完整；備份 ACL、秘密掃描、Plan 輸出遮罩、原配置可能含秘密等控制尚未細化。 |
| 維護與升級 | 中弱 | 上游 Codex／Catalog／Provider Alias 都在移動；版本鎖與重資格化策略需明文化。 |
| 實作與發布證據 | 無 | 本輪僅文件評審；來源方案自述 `IMPLEMENTATION_STATUS=NOT_RUN`。 |

## 2. 外部既有輪子 vs 自建：裁決

| 能力 | 建議供體／做法 | 裁決 | 評語 |
|---|---|---|---|
| Codex 配置、Profiles、Catalog 載入、工具、Session、Subagents | Codex 原生能力 | **Adopt** | 不另造設定框架或 Agent Loop。 |
| OpenCode Go 接入、Responses 協定轉換、配額與帳號邊界 | OpenCode 官方 | **Adopt／保留** | 保留現有可用鏈路；不自動改用原廠 DeepSeek API 或付費 fallback。 |
| DeepSeek 專屬 Catalog／Reasoning／Tool 格式 | 官方 Setup v1.7.0 快照 | **Adapt，不下載即執行** | 僅作資料供體；須先固定版本與 SHA-256、人工審查、依目標 Codex Schema 驗證。 |
| 最小設定與生命週期管理 | 自製薄 PowerShell + 宣告式檔案 | **Build，限最小範圍** | 這是必要的新增工程量；不要再包成 Runtime／Daemon。 |
| 需求、DAG、FDE、Assurance、回歸 | 既有 AES／PA-ASES | **Reuse** | CMITP 不重建工程治理或證據平台。 |
| 第三方 Gateway／Proxy／模型目錄同步工具 | 如 `opencode-go-proxy` 等 | **Reference only** | 文獻列為候選供體；未有證據證明官方直連不足前，不列入必要依賴。 |
| CodexMM 類桌面啟動器 | 第三方工具 | **Defer／Reference** | 不解決核心 Catalog 契約與驗收；另有 Launcher 維護面。 |
| 自製 API Gateway、Router、Planner、Scheduler、Secret Vault | — | **Reject** | 重複造輪子、增加故障面與安全責任。 |
| Codex Fork | — | **Reject** | 目前無充分證據支持龐大維護成本。 |
| 以 Codex Plugin 作為核心安裝機制 | — | **Reject as core** | Plugin 適合 Skills／MCP；並不取代執行前就需生效的 Provider／Catalog／Profile 配置。 |

## 3. 架構邊界與配置契約壓力測試

### 3.1 管理面是本地，模型執行面不是

`local-only` 只能在以下嚴格定義下成立：CMITP 的管理程式、配置工件、狀態與備份都在本機執行，且在請求路徑上沒有常駐代理。**模型推理、提示與上下文資料仍會送往遠端 OpenCode Go**，因此不能宣稱「local-only inference」、「無資料外送」或「完全離線可用」。建議在 README 與 AMBP 介面契約固定寫成：

> **Local management plane + remote OpenCode Go inference plane; no CMITP request proxy.**

這也意味著：不能因模型遠端可用而自行放寬 Workspace 隱私／區域設定；不能宣稱 local rollback 可以撤銷遠端已失效的 API Key 或遠端模型變更。

### 3.2 Lock 不能先驗地硬編碼實際 Provider ID

方案 §9.1 正確要求先確認既有 Provider ID、Endpoint、認證與代理依賴，但 §11.1 的 `cmitp.lock.json` 又把 `provider.id` 固定成 `opencode-go`，而 Profile 與 Provider 區段依賴實際名稱。這是施工時容易造成 Session 中斷或重複 Provider 的具體風險。

**要求：**

- 分開記錄 `canonical_provider_role = opencode-go` 與 `resolved_local_provider_id = <inspect 所得>`；一律由後者生成 Profile／必要配置。
- 保留既有 Provider ID 與既有 Session 可恢復性；除非經明確遷移決策，不新增第二個同義 Provider。
- `inspect` 未取得實際 `CODEX_HOME`、實際 Codex binary/version、Provider ID、認證引用存在性之前，不得生成可安裝工件；lock 可先為 `UNRESOLVED`，但不可為可發布狀態。
- 不同宿主若指向不同 `CODEX_HOME` 或 WSL 環境，lock／receipt 必須按 Host 分錄；唯一 canonical 工件可以相同，但投影路徑與有效配置必須各自讀回。

### 3.3 優先「零接觸 Provider 配置」的安裝路徑

依方案的原則，若既有 OpenCode Go 接入已可用，v0.1 最安全的路徑是**不重寫 `config.toml` 的 Provider 區段**，只把 CMITP 自有 Profile、Catalog 寫入正確位置，並由 Profile 引用既有 Provider。這可同時降低 TOML 解析／序列化、既有註解遺失、秘密備份與 Session 破壞風險。

方案目前採「單一 PowerShell」實作；PowerShell 沒有內建 TOML parser，任意 TOML 合併是本計畫被低估的工程風險。施工前應先驗證目標 Codex 是否支援：

1. 獨立 Profile 檔與所選 Profile 的 `model_catalog_json`；
2. Profile-scoped Catalog 或等效隔離；
3. 只寫 CMITP 自有檔案、完全不動既有 Provider 配置的生效方式。

只有當上述路徑不成立時，才核可采用**模板化、受控、可備份**的 Provider 設定合併；不得以無界正則或純字串替換任意重寫 `config.toml`。若無法安全合併，正確行為是阻止全域部署，而不是猜測。

### 3.4 配置所有權與交易性

方案 §11.3 的所有權表方向正確。施工時需再落到「欄位／檔案」層級：

- CMITP 自有：`cmitp-*` Profile、`cmitp-*` Catalog、自有 state／receipt。
- 最小必要共享：實際 Provider 區段與 Profile 選擇；預設不改。
- 永不接管：`auth.json`、API Key 值、MCP、Trusted Projects、Sandbox／Approval、Sessions、AES Repo。
- 多檔案安裝不是天然原子交易；須保留交易紀錄、暫存路徑與中斷後可辨識狀態。若使用者於安裝後修改過檔案，Rollback 必須停在衝突而非盲目覆蓋。

## 4. 關鍵主張壓力測試

| 主張／設計 | 獨立評估 | 必要處置 |
|---|---|---|
| **Aliases：CMITP 取代 AES Tuned** | 產品改名解決人類可讀性，但若舊 alias 滲入機器介面，反而製造第二套識別。`AES Tuned` 只應出現在沿革與遷移說明。 | 產品一律 `cmitp`；檔名／Profile 用 `cmitp-*`；舊名不得作為 Provider、Profile、Catalog slug 或 CLI 選項。 |
| **Model alias／模型凍結** | `deepseek-v4.1-flash` 是可變的供應端 alias，不是不可變權重 digest；`deepseek/deepseek-v4.1-flash-1214` 是目錄 canonical 識別，不能當 API Model ID；`deepseek-v4.1-flash-fast` 是不同模型。 | lock 分開記錄 `api_model_id`、`canonical_release_id`、`display_name`；禁止以顯示名稱或相似 alias 自動解析。未取得不可變識別時，receipt 只能是 `DOCUMENTED_ALIAS`／`UNVERIFIED`，不得自稱 `VERIFIED` 權重。 |
| **Desktop／CLI 共用＝執行一致** | 共用 `CODEX_HOME` 只提供共用**配置來源**的可能，不保證兩者版本、Binary、環境變數、UI 選模、過程覆寫或 Session 狀態一致。歷史 issue 已顯示 Desktop picker、Provider 移除與 Session 恢復的落差。 | 一致性定義為「同一 canonical 契約、同一模型目標、各自有效、共同必要 Oracle」；每個宿主獨立取得實際 binary/version、有效配置、真實任務 receipt。不得用 PowerShell 的 `codex --version` 代替 Hermes 實際執行版本。 |
| **Local-only** | CMITP 本体可本地管理，但推理由 OpenCode Go 遠端完成；且既有 LKG 可能依賴本機既有 proxy。 | 明示 local management／remote inference；v0.1 可保留既有 proxy 作為 LKG 回復條件，但不得新增 proxy；將其列為待盤點／後續收斂資產。 |
| **Benchmark 增益** | 方案已避免任意百分比、要求配對與計入失敗成本，方向正確；但遠端 alias 漂移、Go 排隊／Cache／429、Desktop 與 CLI 版本差異、任務順序與小樣本均可污染結果。 | 見 §5：先預註冊協定與門檻，再執行；所有 timeout／失敗計入分母；按宿主分層；無統計把握時只宣稱工程訊號，不宣稱普遍最佳。 |
| **維護／升級** | Codex Desktop 可能自帶獨立版本並更新；DeepSeek Catalog 欄位、OpenCode Go 能力與遠端 alias 也會變。單次 pin 不能保證長期一致。 | lock 固定 donor 版本／SHA-256、schema 適用版本與 qualification 狀態；`doctor` 偵測版本漂移；升級走「新 Candidate Profile → 重資格化 → 切換 → 保留舊 LKG」，不自動追最新版。 |
| **Secret management** | v0.1 不重構憑證正確；但備份的 `config.toml` 可能含 token/header 等秘密，Plan 若直接 diff 原位檔案亦可能洩漏。Windows 環境變數對已啟動程序未必即時生效。 | Plan／log／receipt 全遮罩並以假秘密 sentinel 測試；禁止備份 `auth.json`；原始備份限本人 ACL、放本機安全路徑且不進公開 Repo；明確宣告 v0.1 不承諾熱更換 Key。 |
| **Plugin packaging** | 核心是「Agent 啟動前就需生效」的配置；Plugin／Skill 沒有足夠權限與時機接管 Provider／Catalog／認證。作為選配自然語言入口可接受，作為主交付不合格。 | v0.1 以薄契約包＋PowerShell 交付；Plugin 介面只列為可選、後續、薄包裝，不能成為安裝前提或第二套配置管理平面。 |

## 5. Verification、KPI 與 Benchmark 有效性

### 5.1 方案中應保留的正確設計

- 工具能力不可只憑 Catalog 欄位或 Model Picker 判定；Apply Patch、Code Mode、Parallel Tools、Subagents、Compaction、Resume 必須有真實工程 Oracle。
- A/B 固定 Provider、Model ID、Codex 版本、Repo Commit、WorkOrder、Oracle、權限與資源上限；調校配置為主要變因。
- 失敗與重試成本計入 `T_accepted`、`R_accepted`；不以成功樣本平均粉飾。
- 不預承諾 20%／30% 等沒有本機證據的改善幅度。
- 復用 AES 真實工程任務、測試與 Oracle，不建大型 Benchmark Platform。

### 5.2 必須補強的可操作判準

1. **先定義 Accepted Task。** 須先固定每個任務的通過 Oracle、 timeout、資源上限、重試上限、環境重置／Repo 還原方式，以及失敗、取消、超時是否計入分母。未定義前，`Q_accepted` 之類指標可被解釋性操控。
2. **實驗門檻須在 Candidate 執行前預註冊。** 建議先做 baseline 校準，再由 OWNER 鎖定每個主要指標的「實務上重要改善量」與品質非劣界線。若未達門檻或結果不穩定，版本只能維持 `CANDIDATE／QUALIFIED without gain claim`，不能稱「最佳協作調校」。
3. **按宿主分層。** Desktop 與 Hermes 可能有不同 Codex 版本；應在各宿主內配對，並分開報告，再做分層彙總。不可把兩宿主混平均掩蓋其中一個失敗。
4. **控制遠端與時間混雜因子。** 交錯 A/B 順序、每任務至少 3 次重複；記錄請求時刻、429／Quota、首字延遲、總時長、Tool Error、模型回應中可得的 identity 證據；若有 access 則加做 A/A 以估噪聲。遠端 alias 或供應端明顯變動時，中止並重基線。
5. **分析透明度。** 保存每次嘗試的原始有序資料、納入／排除原因、逐任務中位數／IQR 與配對差異；可附 bootstrap 區間。小樣本只作工程決策證據，不誇稱統計普遍性。
6. **工具證據不得以 UI 代替。** 平行工具需要從原生 session log、Codex 執行紀錄或供應端可觀測證據證明「多工具呼叫同回合且結果完整」；若不可得，Catalog 宣告與 UI 顯示均不足以 PASS，應保留 `UNVERIFIED`。
7. **不新增 Benchmark Platform。** 以既有測試命令加上簡易、可重播的分析腳本即足。

## 6. 主要故障模式與必要控制

| 故障模式 | 風險 | 最小控制 |
|---|---|---|
| 實際路由到 Fast、別名或錯誤 Provider | 高：調校證據全失效 | 記錄 requested Provider／Model ID；以原生請求紀錄／供應端證據核對；Fast 不作預設或自動 fallback。 |
| 遠端 alias 悄悄更新 | 高：版本不可重現 | 保存 `DOCUMENTED_ALIAS`、canonical 目錄快照與時間；定期 sentinel／重基線；不自動改本地配置。 |
| Desktop ignore Profile／picker 誤導／既有 Provider 被移除 | 高：UI 看似成功但無效，或舊 Session 壞 | 保留 Provider ID；獨立真實 Desktop 任務與 readback；不刪除他人 Provider；版本漂移先隔離。 |
| Hermes 實際呼叫另一 binary／`CODEX_HOME`／WSL | 高：只測 PowerShell 的假陽性 | 盤點實際 executable、user、env、Profile 覆寫；另取其真實 receipt。 |
| Catalog Schema 不相容或全域覆蓋 | 高：其他模型／Session 退化 | 先驗證 Profile-scoped 載入；否則備份合併並做原生模型回歸；不能保留就 fail closed。 |
| 寫入中斷、檔案鎖、同時有長任務 | 高：半套配置或任務中斷 | 單一 writer、作用中任務偵測、拒絕式 quiesce；stage→validate→replace→readback；交易紀錄與補償回復。 |
| 使用者安裝後手改配置 | 高：Rollback 覆蓋新修改 | 保存受管欄位基準與 digest；偵測三方衝突即停，輸出遮罩差異。 |
| 秘密洩漏至 Plan／log／receipt／備份／Git | 嚴重 | 輸出遮罩、禁止 `auth.json` 備份、備份 ACL 限本人、sentinel secret 測試、公開 Repo 前掃描。 |
| 過度宣告 Context／Reasoning／Parallel／Code Mode | 高：不穩定或無聲工具遺漏 | `C_admitted = C_model ∩ C_provider ∩ C_harness ∩ C_policy`；僅宣告實證能力，其餘保守或停用。 |
| 官方 donor 腳本供應鏈／Schema 漂移 | 高 | 下載至隔離目錄、人工審查、版本＋SHA-256 鎖定；不直接管線執行；差異需重新 qualification。 |
| 429／Quota 下重試放大或自動付費 | 高：成本與未授權 Effect | 尊重供應端限制、限制重試、禁止付費 fallback 與 quota-evasion key 輪替。 |
| PowerShell 任意 TOML 重寫／路徑編碼錯誤 | 高：配置文件損壞 | 優先零接觸 Provider；模板生成；除非必要不 merge；驗證引號、Unicode、空白路徑、CRLF/LF。 |
| 本地 Rollback 被誤認為遠端 Key 回滾 | 中：安全期待錯位 | 文件明定 native rollback 只恢復本機配置；已撤銷 Key 需供應端處理。 |

## 7. AMBP 包結構與覆蓋率

### 7.1 現有方案的覆蓋與缺口

**已有良好覆蓋：** 產品識別、非目標、REQ、責任邊界、配置所有權、AC、WorkOrder DAG、KPI 類型、故障分類 F01–F15、發布狀態機。

**AMBP 級缺口：**

1. 沒有正式的 `REQ → AC → WO → Test → Evidence/Receipt` 追溯矩陣；目前只有分散表格，容易漏接。
2. 沒有「假設與未知登錄表」：Desktop/Hermes 版本、實際 Provider ID、Profile Schema、Go 能力目前皆未登錄為阻塞假設。
3. 沒有精確的配置鍵／優先序契約：何版本支援外部 Profile、`model_catalog_json`、project override、profile-scoped catalog，仍是待驗事項。
4. 缺完整威脅模型與秘密流：哪些檔案被讀、備份、遮罩、保存多久、ACL 為何、公開證據如何清洗。
5. 缺交易狀態機的可測試失敗注入矩陣與並發保護規格。
6. 缺可重播的驗證協定：Accepted Task 定義、重置、順序、分母、預註冊門檻、宿主分層、遠端漂移中止條件。
7. 缺上游 provenance／capability matrix 與升級觸發條件（Codex 新版、donor 新版、Go 模型目錄變更、Desktop 自更新）。
8. 缺公開交付證據索引：哪些 receipt 可公開、哪些僅留存本機、如何以 digest 對應 Release manifest。

### 7.2 建議的 AMBP 編制包（文件與證據，不是 Runtime）

```text
blueprint/
├── cmitp.blueprint.md          # 產品／範圍／責任／非目標／發布狀態
├── requirements.md             # REQ（含 delta REQ）與配置所有權
├── architecture-and-hosts.md   # 管理面／執行面、Host Binding、Provider Binding
├── provenance-and-capabilities.md # Codex/OpenCode/DeepSeek donor 版本、hash、能力交集
├── verification.md             # AC、實驗協定、KPI、Gate、證據格式
├── security.md                 # 威脅模型、秘密流、備份 ACL、禁則
├── decisions-and-nongoals.md   # ADR、否決方案、延後項目、升級／退役條件
├── traceability.md             # REQ→AC→WO→Test→Receipt 全矩陣
└── operations-and-evidence.md  # Runbook、Rollback 限制、紅隊證據索引
```

以上可合併為少量文件；既有 AES 證據系統才是 Receipt 真實來源，公開 Repo 放紅隊化索引與 digest 即可。這組文件不新增 Runtime，也不要求 CMITP 解析執行。

### 7.3 建議納入 AMBP 的 Delta 需求／驗收項

| 建議 ID | 補充要求 | 對應驗收 |
|---|---|---|
| D-REQ-01 | Alias 與識別角色分離：產品、Provider、API Model ID、canonical release、display name、Fast 不得互換。 | Alias 隔離測試：錯誤 alias 被拒絕；所有機器介面使用 canonical 值。 |
| D-REQ-02 | Host／Provider Binding 必須由唯讀盤點解析後才可生成配置。 | 每宿主實錄 binary、版本、`CODEX_HOME`、Provider ID（遮罩敏感值）；lock 無未解析欄位才可進安裝。 |
| D-REQ-03 | 遠端模型 identity 與漂移可追蹤；不可用 alias 宣稱權重凍結。 | Receipt 含 requested/canonical/returned 可得資訊、digest、時間、可驗證等級；漂移或供應端更新不靜默通過。 |
| D-REQ-04 | 配置交易須有並發保護、中斷恢復與衝突停手。 | 注入 stage/apply/readback 中斷、檔案鎖、舊配置手改；可恢復且不覆蓋新修改。 |
| D-REQ-05 | Plan／log／backup／receipt 均不得洩漏秘密；原始備份受 ACL 保護。 | Sentinel secret 不出現在輸出／Repo；備份權限檢查；Console／Token 亦不進 receipt。 |
| D-REQ-06 | 增益判定必須基於預註冊、可重播、全嘗試計入的分層配對協定。 | 協定、原資料與分析齊備；未達門檻不得稱「最佳」或宣告 gain PASS。 |
| D-REQ-07 | 上游版本／Schema／能力漂移須可偵測並重新資格化。 | 模擬版本或 donor 變更後 `doctor` 報警；舊 LKG 仍可 rollback。 |

編號由 AMBP 正式版重新配置；原則是補缺口，不重複既有 REQ／AC。

## 8. 優先施工順序與接受閘門

### P0 — 只讀證據與路徑證偽（先於任何寫入器）

- 盤點 Desktop 與 Hermes 真實 Codex：binary 路徑、版本、實際 `CODEX_HOME`、WSL／使用者、Profile 覆寫、既有 Provider ID、認證引用布林值、既有本地 proxy 是否存在。
- 固定官方供體與目標 Schema：donor 版本／SHA-256、Catalog 全量條目、目標 Codex 版本；實測外部 Profile 與 Catalog 載入能力。
- 探測 OpenCode Go 有效能力：Model ID、Reasoning、Context、工具、平行呼叫、影像等；無證據者保守不宣告。
- 建立「零接觸 Provider」候選安裝路徑；若不可行，先設計受控合併與備份保護，不可先寫安裝器再補救。
- 建立原始 LKG 遮蔽快照與 baseline 工程結果。

### P1 — AMBP 與只讀管理面

- 完成 `blueprint/`、lock schema、追溯矩陣、威脅模型、實驗協定。
- 實作 `inspect`、`plan`、`doctor` 的唯讀部分與遮罩輸出；先證實不會修改任何文件或洩密。

### P2 — 受控生命週期

- 產生 Profile／Catalog 工件；先以零接觸方式安裝。
- 在可拋棄 `CODEX_HOME` 驗證：重複安裝冪等、外部修改衝突、檔案鎖／中斷恢復、唯讀權限、Unicode／空白路徑、Rollback。
- 才對真實宿主執行 staged install／readback／rollback。

### P3 — 原生工具與雙宿主 E2E

- 以真實隔離工作區逐項驗收 Apply Patch、Code Mode、平行工具完整回傳、錯誤／取消、Session Resume、Compaction、Subagents。
- Desktop 與 Hermes 各自完成真實工程任務；再跑 AES／CKRS／PA-ASES 必要回歸。

### P4 — 增益、獨立 Assurance 與發布

- 以預註冊配對協定執行 A/B；保存全嘗試原資料與分析。
- 由既有 AES 獨立 Assurance 驗證；將紅隊化證據索引與 hash 發布到公開 Repo。未通過者僅能標 `CANDIDATE`。

### 接受閘門

| Gate | 必要通過條件 |
|---|---|
| **G0 — 證據與拓撲** | 真實宿主 Boolean／版本／路徑／Provider Binding 均已盤點；待驗假設有負責人與阻塞標記；未做網路外不相關寫入。 |
| **G1 — AMBP 與供體鎖定** | lock 無必要空值；donor 具版本＋SHA-256＋審查紀錄；REQ→AC→WO→證據矩陣完整；Schema／能力契約已對目標 Codex 與 Go 建立。 |
| **G2 — 安全生命週期** | 只讀 inspect/plan/doctor 零寫入、零秘密；零接觸安裝或受控合併已證明；冪等、衝突停手、中斷恢復、備份 ACL、Rollback 全通過。 |
| **G3 — 原生工具** | Model ID／Provider 真實路由可證；Reasoning、Apply Patch、Code Mode、平行工具結果、錯誤／取消、Resume、Compaction、Subagents 依 AC 通過；能力宣告無超出實證。 |
| **G4 — 雙宿主、安全與回歸** | Desktop 與 Hermes 各自真實任務 PASS；Sandbox／Approval／隱私／憑證未被改寫；無付費 fallback；AES／CKRS／PA-ASES 必要能力無回歸。 |
| **G5 — 增益與發布** | 分層 A/B 符合預註冊協定；全嘗試計入；品質／安全無退化且至少一主要 KPI 達預先門檻；獨立 Assurance PASS；Release manifest、receipts、hash 一致並保留 LKG。 |

### 立即停止／No-Go 條件

- 任何真實 API Key、Authorization、Token 或含秘密原檔進入公開輸出、log、receipt 或 Git。
- 降級 Sandbox／Approval、改寫認證、引入未授權付費路由或 quota evasion。
- 全域覆蓋 Catalog／Config 導致既有模型或 Session 退化，或無法安全合併。
- 實測到錯誤 Provider／Fast 路由、工具呼叫無聲遺漏、或多檔案中斷後不可恢復。
- 只能以 Model Picker、UI 顯示或單次成功運行當作能力／增益證明。
- 未驗證的 Profile/Catalog Schema 就強行寫入；或未過 G5 就宣稱「最佳協作調校已完成」。
- 將 Plugin 包裝、Credential Vault、完整 Provider 遷移或 Codex Fork 重新塞回 v0.1 發布阻塞路徑。

## 9. 最終建議

**建議 OWNER 核准的不是「立即建置完整安裝器」，而是「先執行 P0 證據閘門的 v0.1.0 薄契約包」。** 保留方案的 Native-first、零常駐 Runtime、不修改 AES、雙宿主共用契約、MVP-first 與延後憑證重構；但在進入正式施工前，補進：

1. 實際 Host／Provider Binding 先決條件與 lock 欄位修正；
2. 以零接觸 Provider 為首選的 PowerShell／TOML 安全策略；
3. Alias 角色分離與 `DOCUMENTED_ALIAS` 模型漂移記錄；
4. 秘密遮罩／備份 ACL／交易並發與中斷測試；
5. 預註冊的分層 A/B 與工具級證據判準；
6. 完整的 AMBP 文件包、追溯矩陣與升級／漂移重資格化規則。

在 G0–G5 全數通過前，CMITP v0.1.0 的正確狀態是 **DRAFT（設計候選）**，不是已驗證產品；通過後也只主張「對本機雙宿主與 DeepSeek 1214 Standard／OpenCode Go 供應鏈有效」，不外推為普遍最佳或遠端權重凍結。
