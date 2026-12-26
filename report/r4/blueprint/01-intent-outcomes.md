# PACK01 · 意圖、成果、衝突與非目標（R4）

> Scope: CMITP v0.1.0 full-scope executable-construction AMBP; activation state is read from `AMBP/ADMISSION.json`; product `NOT_RELEASED`; canonical writer = main agent.

## 1. Owner intent atoms（原文/定位/分類）

| ID | 意圖 | 說明 | 來源定位 | 分類 | Outcome |
|---|---|---|---|---|---|
| I-01 | 降低整合摩擦稅 | 辨識並降低 Codex × DeepSeek × OpenCode Go 的協作摩擦，先重用官方與成熟方案，不重造輪子。 | source/CMITP v0.1.0_方案.md:19-32,61-81; source/CMITP v0.1.0_討論.md:71-106,2299-2333 | OWNER_QUESTION + OWNER_R4_DIRECTIVE | O-01,O-02,O-03 |
| I-02 | 正式直連路線 | OpenCode Go 官方 Responses 直連為唯一正式路線；Legacy Loopback 僅 baseline A／Owner 手動 fallback，禁止自動 fallback。 | source/CMITP v0.1.0_方案.md:631-647; direct-revision/research-report.md:9-28; user:2026-12-26-r4-ambp-authorization | OWNER_EXPLICIT | O-01,O-04 |
| I-03 | 獨立薄契約包 | CMITP 是獨立 Native-first 薄管理包，Desktop 與 Hermes 都生效；不新增常駐 runtime/gateway/router/fork，不改 AES 核心。 | source/CMITP v0.1.0_方案.md:271-322,392-407; source/CMITP v0.1.0_討論.md:3747-3793,4290-4326 | OWNER_CONTEXT + R4_DIRECTIVE | O-02,O-04 |
| I-04 | 完整長期意圖 | 長期整合本機 Go 接入、Provider/Model/Credential route、API Key 更換、OS Vault 與生命週期；MVP-first 只分期，不取消完整意圖。 | source/CMITP v0.1.0_方案.md:59,253-267,1414-1428; source/CMITP v0.1.0_討論.md:4635-4653,5018-5142,6100-6178 | OWNER_LONG_TERM_INTENT + R4_FULL_SCOPE_LEDGER | O-02,O-07,O-08 |
| I-05 | 身份與能力誠實 | 正確識別 DeepSeek 1214 Standard 與實際 Model ID；只宣告 model∩provider∩harness∩policy 有證據的能力，未證能力保守。 | source/CMITP v0.1.0_方案.md:103-124,536-625; run/research-report.md:250-271 | OWNER_CONTEXT + OFFICIAL_DOCUMENT | O-03,O-05 |
| I-06 | 原生工具與長任務調校 | 調校 reasoning、Apply Patch、Code Mode、parallel tools、Native Subagents、Context/Compaction/Resume；必須真 oracle，session 期間不切換 provider/model/effort 或注入系統指令。 | source/CMITP v0.1.0_方案.md:688-786; source/CMITP v0.1.0_討論.md:3019-3141 | OWNER_CONTEXT + R4_DIRECTIVE | O-03,O-05 |
| I-07 | 雙宿主各自讀回 | 共用 canonical 工件，但 Desktop/Hermes 的 binary、version、user、CODEX_HOME、profile、override、env 與 native receipt 各自獨立。 | source/CMITP v0.1.0_方案.md:926-985; source/CMITP v0.1.0_討論.md:4003-4076,4371-4392 | OWNER_EXPLICIT | O-04,O-05 |
| I-08 | 憑證安全與可逆交易 | 秘密不得進 config/repo/log/argv/backup/receipt；憑證注入只到必要 child process；缺 env/401/403/429 fail-closed；不降 sandbox/approval；交易式 install/rollback/LKG。 | source/CMITP v0.1.0_方案.md:872-922,989-1010; source/CMITP v0.1.0_討論.md:4867-5061 | OWNER_EXPLICIT + R4_DIRECTIVE | O-02,O-06 |
| I-09 | 真實增益與獨立保證 | 以真實工程任務做配對 A/B，計入全部嘗試/失敗/重試/成本、品質非劣；由既有 AES Assurance 獨立驗收並採合取 Release Gate。 | source/CMITP v0.1.0_方案.md:1130-1295,1338-1372; source/CMITP v0.1.0_討論.md:3433-3467,6050-6096 | OWNER_EXPLICIT + R4_DIRECTIVE | O-06,O-07 |
| I-10 | 單一 Owner 自主施工 | 單一 Owner/單一 canonical writer；在明確授權 envelope 內可無人值守多階段施工，routine 不逐步問 Owner；超範圍/秘密/安全/發布才回 Owner。 | user:2026-12-26-r4-ambp-authorization; source/CMITP v0.1.0_討論.md:766-774,2010-2095 | OWNER_R4_DIRECTIVE | O-02,O-08 |
| I-11 | 治理恰當且不降安全 | 命名與介面清楚、單一產品身份；治理自動化、無重複人工蓋章，但安全/秘密/發布 fail-closed 邊界保留。 | source/CMITP v0.1.0_討論.md:5588-5758,6301-6350; user:2026-12-26-r4-ambp-authorization | OWNER_CONTEXT + R4_DIRECTIVE | O-01,O-08 |
| I-12 | 證據可重播與公開回讀 | 所有交付、證據、決策與回歸可由 manifest/digest/raw 重播；R3 歷史不可改，R4 additive，公開 repo fresh-clone readback。 | source/CMITP v0.1.0_方案.md:1299-1372; user:2026-12-26-r4-ambp-authorization | OWNER_EXPLICIT + R4_DIRECTIVE | O-07,O-08 |

## 2. Outcomes

| ID | Outcome | Intent refs |
|---|---|---|
| O-01 | 官方 direct 契約與 Legacy 邊界在 AMBP 中一致且可機械檢查 | I-01,I-02,I-11 |
| O-02 | CMITP thin pack 的 artifact/CLI/交易/rollback 可直接實作 | I-01,I-03,I-04,I-08,I-10 |
| O-03 | 模型身份、Catalog 與 capability promotion 保守且可追溯 | I-01,I-05,I-06 |
| O-04 | Desktop/Hermes 各自 native binding 與 receipt 定義完整 | I-02,I-03,I-07 |
| O-05 | 完整工具/長任務/壓縮/子代理/續接 oracle 可執行 | I-05,I-06,I-07 |
| O-06 | A/B 協定封存、可重播、品質非劣的增益驗收 | I-08,I-09 |
| O-07 | AES 獨立 Assurance、合取 Release Gate 與產品無過度宣稱 | I-04,I-09,I-12 |
| O-08 | 自主 LOOP、全意圖覆蓋、published readback 可持續升級 | I-04,I-10,I-11,I-12 |

## 3. Source-attributed Owner context and constraints

| ID | Role | Text | Refs |
|---|---|---|---|
| OWNER-CONTEXT-01 | OWNER_QUESTION_OR_CONTEXT | CODEX HARNESS 專為 OpenAI 模型所寫，使用 DeepSeek 是否有摩擦稅；是否已有成熟可重用的最佳協作接入調校或套件？ | source/CMITP v0.1.0_討論.md:17-19; source/CMITP v0.1.0_討論.md:26-28 |
| OWNER-CONTEXT-02 | OWNER_CONTEXT | 使用 OpenCode Go 而非 DeepSeek 原廠 API；現有鏈路已可接入 Codex，尚未做 DeepSeek 1214 × Codex 最佳協作工程調校。 | source/CMITP v0.1.0_討論.md:1159-1162 |
| OWNER-CONTEXT-03 | OWNER_EXPLICIT_DIRECTION | 做成對 Codex 的薄契約包而非 AES 升級或修補，且 GPT Desktop 的 Codex 與 Hermes 連接的 Codex CLI 都要生效。 | source/CMITP v0.1.0_討論.md:3747-3749 |
| OWNER-CONTEXT-04 | OWNER_QUESTION_OR_LONG_TERM_INTENT | 長期要能把本機 OpenCode Go 接入套件、設定、契約、路由與更換 API Key 的路由整合進產品；MVP-first 分批，但不能取消完整意圖。 | source/CMITP v0.1.0_討論.md:4611; source/CMITP v0.1.0_討論.md:5406-5409; source/CMITP v0.1.0_討論.md:6100-6178 |
| OWNER-CONTEXT-05 | OWNER_QUESTION_OR_RECOMMENDATION_CONTEXT | 命名應避免 AI/Agent 誤解；MVP-first 為 AI 建議並須由 Owner 的 R4 明示授權鎖定，不得回寫成 Owner 原始逐字指示。 | source/CMITP v0.1.0_討論.md:5406-5409; source/CMITP v0.1.0_討論.md:5779-5813 |

## 4. Explicit turns and supersession

| Turn | Role | Text | Refs |
|---|---|---|---|
| OWNER-06 | explicit | 目前 Legacy 本機 Loopback 轉接路由已經在用；另外建立非閹割版 OpenCode Go 官方 Responses 直連路由，才符合用戶原始意圖。 | user:2026-12-26-direct-route-corrective-clarification |
| OWNER-07 | explicit | 必須以「OpenCode Go 官方 Responses 直連路由」路線，對本地 Codex 與 DeepSeek 1214 模型接入修正研究報告，並只補充相關所需研究，不重複已做研究。 | user:2026-12-26-direct-route-revision-request |
| OWNER-08 | explicit | 授權把新版研究報告升格為准入 AMBP 編制並發布、上推相關測試證據，重構 README 與 AGENTS，檢查過審項目是否晉升並併入主 manifest 與本地指定資料夾，完成工程衛生與 CLOSEOUT/HANDOFF。 | user:2026-12-26-r3-admission-hygiene-closeout-authorization |
| OWNER-R4-01 | explicit | 整合 R3 AMBP 研究與《CMITP v0.1.0_方案》《CMITP v0.1.0_討論》，依 OpenCode Go 官方 Responses 直連、Legacy Loopback 僅既有 baseline A／Owner 手動 fallback 的路線，對齊原始意圖、設計/升級原意、需求/痛點、目標、要求，完成 CMITP v0.1.0 完整可執行 AMBP 編寫並自檢修補。 | user:2026-12-26-r4-ambp-authorization |
| OWNER-R4-02 | explicit | 先設置可用的 goal、PLAN、任務清單；AMBP 不可直接縮小施工範圍或切片，要求在施工 LOOP 內分施工階段，但最終必須是完整全量的版本被落地實作施工；使用多子代理並行協作、AES、AES-CKRS、AES-PA-ASES Blueprint Compiler 與完整對應工具鏈，採 JIT orchestration + HARNESS + LOOP + 動態 DAG，自動化編制升級→檢測/審查→研究→RCA→修補→回歸→驗收。 | user:2026-12-26-r4-ambp-authorization |
| OWNER-R4-03 | explicit | 授權使用 Owner 的 OpenCode Go API key 對官方 Responses 直連路由做必要實測；要求原意保真、破壞性缺漏、來源反向、整合/升級回歸、飄移、需求覆蓋、全部工具/技術/選型/工作流/開源項目具名與防降級、落地可行性、單一 Owner、Native E2E 自主執行閉環、無人值守高自動化、內部衝突、阻斷、鏈路、治理過重等檢查與修補；須收到獨立審查通知且無問題才可結案。 | user:2026-12-26-r4-ambp-authorization |
| OWNER-R4-04 | explicit | 授權使用本地 GitHub 憑證把執行過程內容、證據、產物與交付推上目標 repo；過程產物放在 CMITP_Workspace；預先授權把修補升級新版 AMBP 直接升格、授權、宣達為「主用 + 可執行施工」；要求最後產出完整可執行、可直接進入實作施工的新版定案 AMBP。 | user:2026-12-26-r4-ambp-authorization |
| AI-PROPOSAL-R3 | inferred | R3 的 46 REQ／61 AC／24 WO 與 MVP-first 屬研究與 AI 提案；R4 保留其全部覆蓋並以 Owner R4 授權升級為可施工修訂。 | report/ambp-sources.json; AMBP/history/r3-ADMISSION.json |
| CONFLICT-NAMING-R4 | conflict | 維持正式候選名稱 CMITP；AES Tuned 僅為歷史 alias，取代以 AES Tuned 作正式名稱的提案。 | source/CMITP v0.1.0_討論.md:6305-6308 |
| CONFLICT-SCOPE-R4 | conflict | R4 將完整長期意圖納入 full-intent coverage ledger 與後續版本 gates；v0.1 可分期施工，但不得把長期意圖從追蹤消失，也不得宣稱未實作能力已完成。 | user:2026-12-26-r4-ambp-authorization; source/CMITP v0.1.0_討論.md:6100-6178 |
| CONFLICT-DIRECT-ROUTE-R4 | conflict | OpenCode Go 官方 Responses 直連為唯一正式路線；Legacy Loopback 僅既有 baseline A／Owner 手動 fallback，禁止自動 fallback。 | user:2026-12-26-r4-ambp-authorization; direct-revision/research-report.md:9-28 |
| CONFLICT-EXECUTION-HOLD-R4 | conflict | Owner 本輪預先授權新版 AMBP 升格為主用＋可執行施工；R4 construction scope_state=OPEN，但產品仍非 RELEASED，至少一項產品 release gate 未過不得宣稱產品發布。 | user:2026-12-26-r4-ambp-authorization |

## 5. Non-goals / anti-downgrade boundaries

- AES 核心升級或工程收斂
- Codex 核心 Fork
- 新增常駐 Agent Runtime / Task Orchestrator
- 新增模型 API Gateway / Model Router / Secret Vault
- 把 Legacy 本機 Loopback 當 v0.1 正式目標、預設路由或自動 fallback
- 沿用舊 https://opencode.ai/zen/go/v1（非 openai）或 desktop_router 冒充官方 Responses 直連
- v0.1 內重構 API Key 管理、OS Vault 或完整 Provider 資產收斂
- 未授權付費路由、Fast 自動 fallback、quota evasion
- 降低 Sandbox/Approval 或以 Plugin 取代核心配置
- 不得將 R4 construction OPEN 宣稱為產品 RELEASED 或正式 J5
- 不得為降低施工難度而刪除 R3 原始需求／AC／歷史檔；變更必須新 revision
- 不得把 HTTP smoke 或 catalog boolean 升格為 Native E2E／Code Mode／Subagent／A/B 增益
- 不得把 API Key、Authorization header 或 token 寫入 config/repo/log/argv/receipt/backup
- 不得以多 Key 配額規避、自動供應替換或未授權付費路由維持可用性

## 6. Non-normative source future intents（非本次版本／驗收）

| ID | 來源意圖 | 說明 | 來源 | 處置 | 邊界 |
|---|---|---|---|---|---|
| FI-01 | Provider/接入收斂 | 整合本機既有 OpenCode Go 接入套件、配置、Provider／Model 路由與冗餘接線（來源長期延展）。 | source/CMITP v0.1.0_討論.md:6116-6123; source/CMITP v0.1.0_方案.md:253-267 | NON_NORMATIVE_FUTURE | 不屬於本次 CMITP v0.1.0 AMBP 驗收；不新增版本；禁止自動落成 runtime/gateway |
| FI-02 | Credential Binding & Rotation | API Key 安全儲存、更換、有效憑證引用、雙宿主生效及回復；OS-native credential store（Windows Credential Manager / PowerShell SecretManagement / DPAPI），非自建 Secret Vault。 | source/CMITP v0.1.0_討論.md:4996-5010,6128-6132 | NON_NORMATIVE_FUTURE | v0.1 只 env_key；本項非本次 gate；禁止多 Key 配額規避 |
| FI-03 | Unified Lifecycle Management | 更新、診斷、配置遷移、選配自然語言管理入口、選配 Codex Plugin/Skill、多模型 Profiles。 | source/CMITP v0.1.0_討論.md:6136-6143,6258 | NON_NORMATIVE_FUTURE | 本次不新增版本或驗收；選配入口不得成為默認 runtime |
| FI-04 | 完整原始意圖收斂 | 長期整合全部核定責任、能力保真與整體工程收斂；不以此擴大本次 CMITP v0.1.0 的既定 REQ/AC。 | source/CMITP v0.1.0_討論.md:6146-6154 | NON_NORMATIVE_FUTURE | 本 AMBP 僅驗收 v0.1.0；未來由 Owner 明確新授權/revision 決定 |
