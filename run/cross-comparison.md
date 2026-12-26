# CMITP v0.1.0：來源 × 本地實況 × 公開研究交叉比對

## 1. 裁決摘要

**架構方向：有條件 GO。** 以 Native-first、薄配置管理包、MVP-first、保留既有 OpenCode Go 鏈路、不修改 AES 核心為方向，與官方文件、近期研究及本地實況一致。

**研究狀態：COMPLETE_FOR_RESEARCH / LIMITED_ON_EMPIRICAL_QUALIFICATION。** 本輪完成來源整合、直接公開資料讀回、本地唯讀盤點、工程評估和 AMBP 編譯；沒有實作 CMITP、沒有做模型 inference、沒有 Desktop/Hermes E2E、沒有 A/B gain。

**Blueprint 狀態：DRAFT / scope_state=HOLD。** 本地盤點推翻方案的數個假設（Provider ID、既有 catalog、OpenCode CLI 不存在、Desktop 版本獨立），且缺 Owner 正式核定、Hermes 實錄、OpenCode Go 有效能力證據。這不是實作失敗，而是防止把 DRAFT 誤當 ACCEPTED 的正確閘門。

**不宣告：** 不宣告「CMITP 已可用」、不宣告「最佳協作調校」、不宣告遠端權重已固定為 1214、不宣告任何 20/30% 增益。

## 2. 四方對照矩陣

| 主題 | 用戶/方案 | 本地證據 | 公開證據 | 交叉裁決 |
|---|---|---|---|---|
| 原始目的 | 降低 Codex×DeepSeek 摩擦，先調校，後續才重構 AES→H&C | 目前確有 Desktop/CLI 與 router 資產 | harness 設定會影響表現；DiffScope 顯示同 model 不同 harness 越權率顯著不同 [S20, arXiv 2612.39844]；無單一主導套件 | **同意方向；禁止預先承諾倍率**。以自身 baseline 配對量測 |
| 產品邊界 | CMITP 是獨立薄配置/調校包，不是 AES 升級、不是 proxy/runtime | 本機已有 `desktop-model-router` + `opencodex` 遺產，但屬既有鏈路，不应複製為 CMITP 核心 | Codex 原生已吸收 reasoning/session/MCP 控制；OpenCode Go 官方提供 provider | **Native-first 成立**；v0.1 只管理配置/文件/lifecycle，**不新增常駐代理**；既有 router 保留為被盤點/依賴的 legacy LKG 對象，不在 v0.1 重構 |
| 供應鏈 | 保留 OpenCode Go、既有 auth；不換原廠 API | 實際 root provider 是 `desktop_router`，不是 `opencode-go`；official Go 範例如 `/inference/go/openai/v1`，本機 direct provider 是舊 `/zen/go/v1`；自訂 router 使用 `openai-chat` adapter | OpenCode 官方 Go endpoint 支援 Responses；Codex 只在 user config 讀 providers | **不能硬編碼 provider ID/URL/auth**。先 `inspect` 解析實際 Host→Provider binding；v0.1 優先零接觸既有 `desktop_router`，不擅自遷 endpoint |
| 模型 ID / 1214 | Standard `deepseek-v4.1-flash`；Fast 分開、非預設；別名非不可變 | 本機 catalog/config 無 `1214`；router alias 為 `opencode-go/deepseek-v4.1-flash`；上游未查詢 | OpenCode 目錄列 Standard/Fast/Ultra Fast/Free 不同 ID；DSH #15966 與 Codex #68873 都顯示顯示名≠實際模型 | **接受 Standard ID；identity 只能 `DOCUMENTED_ALIAS`**。一次最小 inference/usage 讀回才能提升為 resolved 證據；禁止 Fast fallback |
| 既有 Catalog | 方案將 Go 有效 context/parallel/code mode 等方法列待驗 | 本機已有 `opencode-go/deepseek-v4.1-flash`：context 1,000,000、effective 95%、auto_compact 900,000、freeform patch、low/high/max、`supports_parallel_tool_calls=false`、`tool_mode=null`、`multi_agent_version=null`、text-only | DeepSeek donor：1,048,576、freeform、parallel=true、code_mode_only、multi_agent=v2、text+image；但屬 direct API | **本地已部分調校，不是空白 baseline**。CMITP 是候選 diff：先保留既有值做 A；不要直接抄 donor 把 parallel/code_mode 改 true。是否合併/擴充既有 catalog 須先 qualification |
| Profile/Catalog 隔離 | 方案要求優先 profile-scoped catalog，否則 merge | Codex 0.180 `-p` 實測會將 `$CODEX_HOME/<name>.config.toml` 疊在 base user config；root `model_catalog_json` 現指向 36-model catalog | DeepSeek 官方 manual 以 root `model_catalog_json`；OpenCode manual 以 `--profile` 檔切 provider | **候選 Profile 疊層路徑成立**；但 `model_catalog_json` 在 profile 中覆蓋是否保留其他 models 尚未測試。先隔離 `CODEX_HOME` 做 readback/other-model regression，不直接全域覆蓋 |
| 官方 Setup 供體 | 適配 v1.7.0 catalog、不執行一鍵安裝 | 本地未下載/執行前由本研究改為直接保存 official script 快照與 hash；無修改 | 文件與 script 默認 direct DeepSeek、API key 欄位、Alpha Search、Computer Use、Node REPL 等 | **供體鎖定成立**：保存 raw/hash、只抽 allow-list 欄位；不搬 auth/search/repl/desktop policy |
| 雙宿主 | 同一 canonical 調校來源，Desktop + Hermes Codex CLI 均受益 | 目前只證實 GPT Desktop 的 Codex 0.180.0-alpha.5.1 環境；Hermes binary/config/CODEX_HOME 未證；CLI npm 是 0.180.0 | 官方稱共用 config 檔，但 Desktop/CLI 可有不同版本/選模 bug（#68873）；不保證 runtime 一致 | **共用 canonical，不一定共用運維狀態**。GPT Desktop 與 Hermes 各自 binary/version/config/effective readback/native task receipt；兩者不可互代 |
| Reasoning / Effort | 初始 High；Low/High/Max 只在 Go 證實才提供；不做永久 Max | 本機已設 high、catalog 列 low/high/max；router config 把 medium→high、xhigh→max | Codex 0.180 原生 `--effort`；One 12/15 video 的 creator benchmark low 69.7/high 70.7/max 83.5 且成本耗時非單調 [S22] | **將 effort 當 experimental variable 而非永久最佳化**。Low 用於盤點/精度、High 預設施工、Max 僅難題；必須以任務/配額/品質實測，不在 v0.1 自動 router |
| Code Mode / Parallel / Subagent | 保留原生並做真實工具驗收；AC-015/016/021 不可只看欄位 | 本機 catalog parallel=false、tool_mode null，subagent 尚未驗；router 有 preserve reasoning | donor parallel/code_mode 是 direct-API 設定；LeanZero Forge 幾乎不平行；Codex #69386 回報 custom-model subagent 問題 | **三個能力都是 `UNVERIFIED`**。GT/AC 必須用 native session trace / oracle；未證實不宣告，不急著把 false/null 改 true |
| Context/Compaction/Session | 依原生 compaction；不自建 context OS；不中途換 model/provider | 本機 1M/95%/900k compact；未做 compaction E2E | Codex #70411 回報 switch-model compaction 失敗；Hinge/Glass-Box 支持 compaction 可觀測/分界；Session Master Kit 支持 ledger/handover | **v0.1 不自建 compactor**；保留原生，但加長任務中不切換 selector、record context 邊界、保留 handover/證據；把 #70411 類情境列入 probe |
| KV cache / prompt 穩定 | 保留 session；不自製 proxy 重寫 reasoning replay | router 有 `preserveReasoningContentModels`；no vision | OpenCode #75994/#76312 顯示 hosted cache miss 與 `systemUpdates` 可降 cache；arXiv KV serving 顯示供應端複雜 | **只要求穩定 prefix、不注入 mid-session system update**；cache 是 provider best-effort，不寫 release gate 必達比例；記錄用量 |
| 安裝生命週期 | inspect/plan/install/doctor/rollback、備份/冪等/衝突停手 | 尚未有 CMITP 實作；本地 config 註解與有效值已嚴重漂移；router 由 manual script 啟動 | 無現成成熟 CMITP 輪子 | **Build 限最小 PowerShell 管理殼**；模型設定/秘密備份分離；優先零接觸 provider，任何 merge 需 isolated CODEX_HOME 驗證；rollback 不能覆蓋使用者新改動 |
| API key / 安全 | v0.1 不改認證、不輸出 secret；v0.3 才 credential 管理 | 憑證檔存在且 51 bytes；路由以 env template/start script 注入；本研究未讀內容 | 官方 donor 會寫 key 到 config；OpenCode/Codex docs 多用 env | **Credential preservation 是 P0**；可用「檔案存在/大小/ACL metadata」或 masked source 報告，但 receipts/logs/plan/公開 repo 絕不含 key；不改 auth、不繞 quota |
| 工程增益 KPI | 不先承諾 20/30%；配對、全嘗試分母、至少一項可重現增益 | 無 baseline 跑分/用量 | LeanZero/Kodus 結果方向不同且 harness-specific；arXiv 顯示 harness 影響大 | **採預註冊分層 A/B**；納入失敗/重試/排序/成本；只宣告本機 evidence-level 訊號；未達 gain 只可 `QUALIFIED_NO_GAIN`/candidate |
| 命名/產品 | CMITP = Codex Model Integration & Tuning Pack；AES Tuned alias only | 目錄與方案使用 CMITP | 搜尋未見同名成熟主導套件；但「uniqueness」不是全球商標證明 | **採用 CMITP/cmitp 作本專案候選識別**；不聲稱全球唯一或 Owner 已正式核定 |

## 3. 關鍵反證與已修正假設

1. **「保留既有 OpenCode Go（ID=`opencode-go`）」→ 修正為先解析 Provider Binding。** 本機實際是 `desktop_router`；direct `opencode_go` 的 env 未設定。若照方案硬寫 `model_provider="opencode-go"`，會遠離真實 LKG 路線。
2. **「本地尚未有 1214/1214 調校、需新建 catalog」→ 修正為「部分已配置，只做受控 delta」。** 既有 catalog 已有 1M context、freeform patch、low/high/max 等；亦有 parallel=false、code_mode=null，這使 v0.1 更像是「能力標示與治理入口」而非從零補全。
3. **「catalog 可 profile-scoped」→ 保留為待驗能力。** CLI 確認 profile 是疊加 `<name>.config.toml`，但不保證覆蓋 `model_catalog_json` 時只影響當前 profile 而不丟其他模型；須先隔離 CODEX_HOME 驗證。
4. **「OpenCode CLI 可作 Console CLI 參考」→ 本地沒有 `opencode`。** 實際是 `opencodex`（npm 2.11.0 / vendor 2.92.0）與 legacy `desktop-model-router`。方案不得假設 OpenCode CLI 存在或執行 `npx @opencode/console` 重建接入。
5. **「模型是 1214」→ 只能 `DOCUMENTED_ALIAS`。** 本地檔無 `1214`；官方 OpenCode 目錄映射 Standard 命名、第三方 ToolAI/BetterToken 說 1214 live；但沒有從本機 Go 請求返還的版本證據。要麼做授權的最小 inference、usage/identity readback；要麼明確接受 alias 漂移風險。
6. **「Parallel/Subagent 是既定增益」→ 降為待證。** 本機 `supports_parallel_tool_calls=false`，且近期 #69386 與 LeanZero Forge 是反證；不能為了符合方案 donor 值直接改 true。
7. **「Desktop 是真實宿主且和 CLI 同版」→ 分開記錄。** 目前 Desktop 指標是 `0.180.0-alpha.5.1`，npm CLI 是 `0.180.0`；尚未驗 Hermes 實際 binary。版號不互代，發佈鎖要分 `qualified_desktop_version`/`qualified_cli_version`。
8. **「現有 router 已關閉」→ 假陰性修正。** 初次 sandbox GET timeout 不代表主機關閉；主機視角 `/router/health` 200、listener PID 15380、`/v1/models` 36 且 hash 等於 catalog。這揭示 sandbox loopback 探測限制，CMITP doctor 應區分 host vs sandbox 路徑。
9. **「官方設定一鍵可相容」→ 不可照搬。** donor 是 DeepSeek direct API，還預設 Alpha Search/Computer Use/Computer/Node REPL；必須 isolate 下載、hash、人工 review、allow-list 抽取，禁止遠端 `irm | iex`。
10. **「Effort 越高越好」→ 不成立為通則。** 12/15 creator video 描述 OpenCode benchmark 中 high < low 分數且更慢更貴、max 高分但更貴更慢；只作實驗線索。以工作任務 A/B 判定。

## 4. 工程選型裁決（Reuse / Adapt / Build / Defer / Reject）

| 選項 | 裁決 | 理由 |
|---|---|---|
| Codex Native config/profiles/runtime | **Reuse P0** | 已存在，0.180 有 `--effort`、session/MCP progress；不重造 |
| OpenCode Go endpoint/auth | **Preserve P0** | 用戶現實供應商；既有 router/adapter 是 LKG 被盤點對象；不遷 endpoint、不換原廠 |
| DeepSeek Setup v1.7.0 donor | **Adapt P0** | 可作 catalog schema/欄位供體，不執行 script、不帶 auth/search/repl/computer policy |
| PowerShell 管理殼 + lock/receipts | **Build P0/P1，小** | 新產品真正需要的新增面；優先零接觸 provider、只寫自有檔案；不是 runtime |
| AES/PA-ASES Blueprint/FDE/Assurance | **Reuse** | 工程施工/研究治理/驗收，不搬進 CMITP 核心 |
| 第三方 API Gateway / proxy / router | **Reject as v0.1 dependency** | 新增故障面/秘密面；現有 legacy router 只保留，不擴大 |
| Codex Fork | **Reject** | 官方更新快、成本高、沒有必要 |
| Credential Vault / Credential Rotation | **Defer v0.3** | 用戶長期意圖保留，但 v0.1 不重構；先不改 auth、不外洩 |
| 完整 Provider 資產收斂 / 多模型管理 / Plugin NL 入口 | **Defer v0.2/v0.4** | 不阻塞 DeepSeek 1214 調校 MVP |
| 第三方 generic provider switcher/gateway（如 repo 搜尋所見） | **Reference only** | 缺成熟度/測試/維護證據；不納入 CMITP v0.1 依賴 |

## 5. 風險清單（摘要）

| ID | 風險 | 級別 | 控制/退出 |
|---|---|---|---|
| R-01 | 硬編碼 provider ID/endpoint 破壞真實 router 鏈路 | 高 | Inspect 解析 canonical role → resolved local provider ID；零接觸；isolated test |
| R-02 | Catalog 宣告超過 Go/Codex 有效能力（parallel/code_mode/image） | 高 | `C_admitted = C_model ∩ C_provider ∩ C_harness ∩ C_policy`；未證 false/null/observe；AC-015/016/021 真工具 oracle |
| R-03 | 模型 alias 漂移、Fast/Free 混入、版本不可重現 | 高 | 只用 Standard；identity receipt `DOCUMENTED_ALIAS`；記錄時間/catalog digest/usage；監控漂移 |
| R-04 | 覆蓋 36-model catalog/破壞原生模型 | 高 | Profile layer isolated test；merge 前 diff；other-model smoke；失敗 rollback / 停手 |
| R-05 | 寫入/備份洩露 secrets | 嚴重 | Sentinel secret、mask plan/log/receipt、排除 auth.json、備份 ACL、repo secret scan |
| R-06 | TOML 重寫/中斷留下壞 config | 高 | 零接觸 provider；同磁碟 stage/replace；state machine；readback；衝突停手；不宣稱跨檔 atomic |
| R-07 | Hermes 或 Desktop 實際 binary/config 不同、只測 CLI 假陽性 | 高 | 各宿主 inspect/effective config/native task receipt；分層 A/B；無法鎖定即 HOLD |
| R-08 | 成本/quota/rate limit/授權失敗，重試放大 | 中高 | 設 timeout/retry cap；遇 401/429 停；不改 auth、不繞 quota、不付費 fallback |
| R-09 | Cache 不穩定或 mid-session instruction/systemUpdate 導致重算 | 中 | 不自建 prompt rewriter；session 中不改 instructions/tools/model；記錄 usage/cache 可得值，不設保證門檻 |
| R-10 | 無 gain 卻宣告「最佳」 | 高 | 預註冊 A/B；全 attempt 分母；主 KPI 品質非劣 + 至少一項實務增益；否則只 candidate/no-gain |
| R-11 | Existing loopback `requires_openai_auth=true` 的 listener 被冒用、port 被佔用或路徑/hash/user/commandline 不符，導致認證外送或錯誤路由 | 高 | D-REQ-08 / C-LOOPBACK-TRUST / AC-049 / D-AC-08：doctor/install preflight 驗 listener PID、executable path/SHA-256、user、commandline、127.0.0.1 binding；不符/佔用/缺失 fail-closed；負向測試與 host/sandbox 視角分離 |

## 6. AMBP 編制決策

1. 以 35 條既有 REQ 為基線，新增 **D-REQ-01..08**（Binding 解析、Alias 角色分離、模型漂移 receipt、交易中斷、祕密流、預註冊 A/B、版本/Schema 重資格化、loopback auth trust）；並以 `report/traceability.json` 做 43 REQ→57 AC→22 WO 的逐條 mapping。
2. 以 40 條 AC 為基線，新增工具級/安全/漂移 acceptance；所有 AC 須映射到 WO/Test/Receipt。AC-015/016/021 是實證 gate，不接受欄位存在或 picker 顯示當 PASS。
3. 22 個 WorkOrder 保持順序，但在 WO-001/002/007 前加 evidence gate；compile bundle `scope_state=HOLD`，因 Owner 核定、Hermes 實況、Go 能力仍缺。
4. AMBP 文件分四 PACK：Intent/Outcomes、Domain/Requirements、Architecture/Contracts、Implementation/Verification；canonical report 另含 provenance/risk/decision/roadmap/traceability。
5. 發佈狀態只到 **DRAFT**（研究/blueprint draft）。任何後續實作完成也只先 `BUILT/CANDIDATE`；無 Native E2E/Assurance/Gain 不得 `ACCEPTED/RELEASED`。

## 7. 最終建議（給 Owner 的執行順序）

1. **先核可研究藍圖，不是直接 install**：確認 CMITP 命名、v0.1 邊界、v0.3 憑證後置與 HOLD 條件。
2. **P0 證據閘門**：取得 Hermes 實錄、確認 `desktop_router` 與 direct provider 哪個是 LKG、以授權的最小 inference 驗證 Standard alias/auth/usage（不可用本研究無計費邊界代替）；隔離 `CODEX_HOME` 驗證 profile 疊層/既有 36 模型保留。
3. **P1 薄管理殼**：先做只讀 `inspect`/`plan`/`doctor` 與遮罩，再做零接觸 install/rollback；不重寫 legacy router。
4. **P2 真工具資格化**：AC-015/016/021、context/compaction/resume、錯誤/取消、雙宿主與 AES/CKRS/PA 回歸；未過則把 catalog 能力值保持保守。
5. **P3 A/B gain**：用 AES 真實任務做分層交錯 A/B；needs pre-registration；無 gain 就誠實標 no-gain candidate。
