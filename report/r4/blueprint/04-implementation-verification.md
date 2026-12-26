# PACK04 · 施工、驗收、LOOP 與交付（R4）

## 1. Stage plan

| Stage | Name | Execution | Receipts | Exit gate | Owner intervention |
|---|---|---|---|---|---|
| S0 | Authority + source/inventory baseline | Owner R4 authorization; R3 intact; toolchain readback; host/provider/route inventory; source hash map | r4-owner-authorization.json; toolchain-readback.json; host-readonly-inventory.json | no source/authority mismatch; no secret in evidence | owner_authorized_scope_only |
| S1 | Interface + catalog/auth/contracts + pre-rollout feasibility | CMITP tree, cmitp.ps1/cli schema, config/profile/catalog candidate, tool ledger, auth exclusivity, version floor, portable Responses/native Codex feasibility, capability spike and minimal LOOP skeleton before install | interface-contract.json; tool-ledger-audit.json; schema-report.json; auth-exclusivity.json; portable-responses-receipt.json; capability-spike.json; autonomy-dry-run.json | bundle/import/structural checks; no loopback selected; unsupported platform fail-closed; spike/portable probe passes or HOLD/Owner escalation | routine_automatic |
| S2 | Isolated management + lifecycle | Implement inspect/plan/install/doctor/rollback in isolated CODEX_HOME under minimal LOOP; destructive lock/interruption/conflict/rollback/LKG drills; preservation diff | install-receipt.json; transaction-drills.json; preserved-surface-diff.json; rollback-receipt.json | all transaction oracles exit 0; no secret-bearing backup; external edit preserved | routine_automatic |
| S3 | Capability qualification + native tools/session | Extend isolated spikes to full tool-result loop, Apply Patch diff, Code Mode, parallel, Subagent, Compaction/Resume, error/cancel; credential canary | capability-promotion.json; native-tool-loop.json; native-session.json; credential-canary.json | each claimed capability has real oracle; UNVERIFIED_PENDING stays observe; CONFIRMED_UNSUPPORTED HOLD/Owner revision | routine_automatic; paid calls within lease |
| S4 | Dual-host native activation | Per-host bindings and receipts for GPT Desktop and Hermes; effective provider/model/base_url/catalog readback; no Legacy route in direct sessions | desktop-binding.json; hermes-binding.json; direct-activation-receipt.json | two independent native task receipts; no loopback in effective direct route | routine_automatic; real host mutation only in authorized lease |
| S5 | A/B gain | Seal protocol; run paired interleaved real tasks; all attempts/failures/retries/cost; quality non-inferiority | ab-protocol.json; ab-gain-report.json; gain-raw-attempts.json | pre-registered threshold met or CANDIDATE/NO_GAIN; no post hoc change | routine_automatic; paid calls within lease |
| S6 | Independent assurance + release gate | AES / FDE local structural assurance and CKRS manifests; external formal J5/host attestation only if available; conjunctive release gate | aes-assurance-receipt.json; release-gate.json; secret-scan.json; fresh-clone-readback.json | all necessary v0.1 ACs PASS or explicitly UNAVAILABLE/HOLD; no OPEN HOLD; Owner release authorization; otherwise NOT_RELEASED | release_owner_reserved |
| S7 | Future-intent handoff (non-normative) | Preserve source long-term intents in future-intents.tsv without inventing AMBP/product versions or adding v0.1 gates | future-intents.tsv | every future item carries NON_NORMATIVE_FUTURE and source ref; no v0.1 expansion or silent drop | future_owner_authorization |

## 2. Work orders and DAG

| WO | Depends | Write scope | Expected / oracle |
|---|---|---|---|
| WO-001 |  | run/host-inventory | 雙宿主唯讀盤點：binary/version/user/CODEX_HOME/profile/override，遮罩敏感值；CLI 僅列獨立驗證路徑，不新增第三正式宿主。 |
| WO-002 |  | run/provider-inventory | 盤點 Legacy baseline 與官方 Go direct：現有 desktop_router/opencode_go 舊設定、官方 endpoint https://opencode.ai/inference/go/openai/v1、wire_api responses、env OPENCODE_API_KEY、/models 與 /usage 非計費探測；不重用 /zen/go/v1 作 direct。 |
| WO-003 | WO-001,WO-002 | run/baseline-receipt | 凍結遮罩配置摘要與欄位 diff；CMITP backup/journal 不含 secret，rollback 只還原 managed fields。 |
| WO-004 | WO-003,R4-WO-04 | run/baseline-results | 在 R4-WO-04 通過後執行調校前真實工程基線與可得用量/耗時作為 A/B 的 A；Legacy baseline 的 listener trust preflight 必須先通過或隔離在已驗證 listener/auth 邊界，否則停止 A/B。 |
| WO-005 |  | run/donor-lock | 隔離下載 DeepSeek v1.7.0 donor、保存 SHA-256、審查 script 與允許欄位，不執行。 |
| WO-006 | WO-001,WO-005 | run/schema-report | 以目標 Codex 版本核對 catalog/profile schema、profile layer 與其他模型保留行為。 |
| WO-007 | WO-002,WO-005 | run/capability-contract | 以 OpenCode Go /inference/go/v1/models metadata 與 Codex schema 建 capability contract：1M context、384K output、low/high/max、tools/image/system_updates/effort_updates；平行/CodeMode/Subagent 留待 E2E。 |
| WO-008 | WO-006,WO-007 | run/candidate-catalog | 生成候選適配 Catalog；未證能力保守，不覆蓋其他模型。 |
| WO-009 | WO-008 | run/candidate-profile | 生成 official direct profile：model=deepseek-v4.1-flash、model_provider=opencode-go、官方 Responses base URL、自有 catalog；另定 Desktop root activation 與 Hermes profile 映射。 |
| WO-010 | WO-005,WO-008,WO-009 | run/lock-manifest | 建立版本鎖；正式發布不留必要版本/hash 空值，identity 無證據只能 DOCUMENTED_ALIAS。 |
| WO-011 | WO-003,WO-010 | run/readonly-tools | 實作 inspect/plan 唯讀與遮罩差異，零寫入、零祕密；顯示 direct provider/profile/root switch diff 與 Legacy fallback 分離。 |
| WO-012 | WO-011,R4-WO-06,R4-WO-07,R4-WO-14 | run/install | 在 capability spike、native tool-loop oracle 與最小 LOOP skeleton 通過後實作 direct install；以不含 secret 的遮罩 diff/journal 新增 managed provider/profile/root switch，保留 Legacy blocks，衝突停手。 |
| WO-013 | WO-012 | run/doctor-rollback | doctor 驗 direct endpoint/wire/env/catalog/model 與無 loopback；rollback 只還原 managed fields（遮罩 diff/journal，不建立 raw secret backup），測中斷/檔案鎖/外部修改/缺少 env。 |
| WO-014 | WO-013,WO-024,R4-WO-05 | run/static-ac | 配置/安全/靜態 AC 與 sentinel secret、ACL、官方 direct 身分測試。 |
| WO-015 | WO-014,R4-WO-07 | run/cli-e2e | CLI Native E2E：真實隔離工作區的模型、工具、錯誤、取消、resume。 |
| WO-016 | WO-014 | run/desktop-e2e | Desktop 本機 Codex Native E2E 真實任務 receipt。 |
| WO-017 | WO-015,R4-WO-08 | run/hermes-e2e | Hermes 實際 Codex 接線官方 direct profile Native E2E；不得以 CLI shell 結果替代。 |
| WO-018 | WO-015,WO-016,WO-017 | run/regression | AES/CKRS/PA-ASES 必要能力回歸與其他模型回歸。 |
| WO-019 | WO-004,WO-018,R4-WO-12 | run/gain-report | 預註冊分層交錯 A/B，計入全部失敗/重試/成本；至少一項可重現協作或效率增益且品質非劣。 |
| WO-020 | WO-013,WO-019 | run/lifecycle | 獨立安裝/升級/中斷/rollback/LKG 可回復驗收。 |
| WO-021 | WO-020 | run/acceptance | 由既有 AES Assurance 執行正式驗收，不借宿主結果。 |
| WO-022 | WO-021 | run/release-handoff | Release Grant/LKG 與 H&C handoff；未過閘門不得 RELEASED。 |
| WO-023 | WO-002,WO-007 | run/direct-auth-preflight | 官方 direct 非計費 preflight：/inference/go/v1/models 200 且 deepseek-v4.1-flash 存在、/v1/usage 200、啟動 env OPENCODE_API_KEY 注入可用且不外洩；無 env/401/403 fail-closed。 |
| WO-024 | WO-008,WO-009,WO-012,WO-013,WO-023 | run/direct-activation | 官方 direct 啟用與 readback：Desktop root／Hermes profile 都指向官方 provider 與 deepseek-v4.1-flash，direct session 無 127.0.0.1:10102；Legacy blocks 保留但 inactive；使用 WO-013 的一鍵 rollback 回 Legacy LKG。 |
| R4-WO-01 | WO-006,WO-011 | CMITP/scripts/cmitp.ps1; CMITP/config | 實作產品樹/CLI/狀態/回執契約：CMITP/、config/、scripts/cmitp.ps1、state/receipts、inspect/plan/install/doctor/rollback/launch、exit/JSON schema與 launcher。 |
| R4-WO-02 | WO-005,WO-008 | report/r4/acceptance/tools-technologies.tsv; CMITP/ | 建立版本化 Tool & Dependency Ledger，實作負向依賴閉包檢查；拒用/延後第三方不得成必要依賴。 |
| R4-WO-03 | WO-002,WO-023,R4-WO-01,R4-WO-04 | CMITP/scripts; CMITP/tests | 實作認證模式互斥與受控 launcher：host 啟動 child env 注入 OPENCODE_API_KEY；Console 只讀；缺 env/401/403/429 fail-closed。 |
| R4-WO-04 | WO-002,WO-007,WO-023 | CMITP/config; CMITP/tests | 先在隔離 native Codex 驗測 portable Responses：偵測 previous_response_id 是否被使用/拒絕；只可用原生 config/flag 讓 Codex 重播完整 conversation，保留 session header/prefix 與工具結果；若必須自建 adapter/proxy 才能運作，立即 STOP/HOLD 並回 Owner，不實作 gateway。 |
| R4-WO-05 | WO-007,WO-008,WO-023,R4-WO-04,R4-WO-06 | CMITP/config; CMITP/tests | 建立 capability promotion matrix、drift 偵測與重新資格化；UNVERIFIED_PENDING 保持 false/null/observe；CONFIRMED_UNSUPPORTED 必須 HOLD/Owner 新 revision。 |
| R4-WO-06 | WO-008,WO-009,WO-023,R4-WO-03,R4-WO-04 | run/r4/native-spike | 在 install/rollout 前完成隔離宿主 capability feasibility spike：Apply Patch、Code Mode、parallel、Subagent、Compaction/Resume、errors/cancel/image；不支援留 observe/waiver。 |
| R4-WO-07 | WO-008,WO-009,WO-023,R4-WO-03,R4-WO-04,R4-WO-06 | CMITP/tests/qualification | 在 install/rollout 前建 native tool-loop oracle harness：同回合多工具、tool-result 回送、Apply Patch diff、Code Mode、錯誤/取消/超時。 |
| R4-WO-08 | WO-001,WO-012,WO-024,R4-WO-03 | report/r4/evidence/host-binding | 實作 Desktop/Hermes Host Binding schema、per-host inventory 與 native receipt；各自 binary path/hash/version、masked user、CODEX_HOME、profile/override、launch method、env presence 與 effective config。Hermes install-state lock 權限不足時記錄 Owner/install-owner remediation gate 並 fail-closed，不捏造 receipt。 |
| R4-WO-09 | WO-003,WO-012,R4-WO-02 | CMITP/config; CMITP/tests | 實作 optional/vendor feature quarantine 與 preserved-surface baseline diff；MCP、Skills/Plugins、其他 provider/model、sessions、sandbox/approval、auth 保留。 |
| R4-WO-10 | WO-013,WO-020,R4-WO-03,R4-WO-09 | CMITP/state; CMITP/tests | 以獨立薄 controller（非常駐、與宿主內 Agent 行程分離）執行檔鎖、quiesce/重啟、中斷、崩潰、外部修改、三方衝突、冪等、rollback/LKG、無 secret 備份演練。 |
| R4-WO-11 | WO-011,R4-WO-03,R4-WO-08 | CMITP/scripts; report/r4/evidence | 執行 child/grandchild/MCP/hook credential canary 與 public privacy projector/PII-secret scan；命中即停手/禁止 push。 |
| R4-WO-12 | WO-004,R4-WO-07,R4-WO-08,R4-WO-11 | run/r4/ab | 封存 A/B protocol、Legacy baseline A listener-trust/auth 邊界與 per-arm 隔離 CODEX_HOME/session/cache trial harness：固定控制、交錯、全嘗試/失敗/重試/成本、品質非劣與不可事後改門檻。 |
| R4-WO-13 | WO-010,WO-021,R4-WO-02,R4-WO-10,R4-WO-12 | report/r4/verification | 整合 AES Assurance exact-set、決定性 manifest/cross-verifier、archive/R3 immutability 與 release gate receipts。 |
| R4-WO-14 | WO-011,R4-WO-01 | run/r4/autonomy | 在 install/rollout 前完成最小無人值守 LOOP skeleton：驗證 construction-lease、checkpoint/resume/stop/graceful abort/retry 與 receipt；之後用同一 LOOP 執行 S1→S5 dry-run，不以 S0-S2 充當。 |
| R4-WO-15 | R4-WO-02,R4-WO-03 | report/r4/acceptance/future-intents.tsv | 建立非規範 future-intents register，保留來源長期延展意圖與定位（Provider 收斂、Credential Binding/Rotation、OS-native store、更新/診斷/遷移、選配自然語言入口/Plugin-Skill、多模型 Profiles、自舉）；不虛構版本、不提升為 v0.1 驗收 gate、不冒稱實作。 |
| R4-WO-16 | WO-011,R4-WO-02,R4-WO-14 | report/r4/audits/governance-efficiency.md | 執行治理效率審查：每義務一機器 gate、digest 快取/局部重驗、移除重複人工關卡；保留秘密/安全/發布 fail-closed。 |
| R4-WO-17 | WO-006,WO-023,R4-WO-04 | CMITP/config; CMITP/tests | 建立版本/platform floor registry 與不支援版本/schema/路徑/編碼 fail-closed 測試矩陣。 |
| R4-WO-18 | WO-022,R4-WO-13,R4-WO-14,R4-WO-16 | report/r4/verification; GitHub | 發布與 fresh public clone readback：active R4、R3/archive 不可變、manifest/audit/bundle 全重驗、無秘密/PII。 |

## 3. Acceptance cases

| AC | Expected | Phase |
|---|---|---|
| AC-001 | 產品識別正確，AES Tuned 僅 history，無 AES 核心依賴。 | IMPLEMENTATION_QUALIFICATION |
| AC-002 | 版本及官方供體來源/摘要可追溯。 | IMPLEMENTATION_QUALIFICATION |
| AC-003 | Catalog JSON 合法且符合實際目標 Codex schema。 | IMPLEMENTATION_QUALIFICATION |
| AC-004 | Native Profile 合法，profile layer 與 catalog 隔離行為已讀回。 | IMPLEMENTATION_QUALIFICATION |
| AC-005 | Provider Model ID 為核定 Standard，實際 requested ID 可證，非 Fast/Free。 | IMPLEMENTATION_QUALIFICATION |
| AC-006 | 既有認證未被改寫或輸出。 | IMPLEMENTATION_QUALIFICATION |
| AC-007 | Sandbox/Approval 政策未降低。 | IMPLEMENTATION_QUALIFICATION |
| AC-008 | 其他模型/既有 provider/session 未因安裝消失或退化。 | IMPLEMENTATION_QUALIFICATION |
| AC-009 | 未新增 CMITP 常駐 Runtime。 | IMPLEMENTATION_QUALIFICATION |
| AC-010 | CMITP direct install 不新增或改寫 Legacy proxy；Legacy 僅盤點、作既有 baseline A 或 Owner 手動 fallback；direct route 不經 loopback。 | IMPLEMENTATION_QUALIFICATION |
| AC-011 | 模型請求成功、路由正確並留下 Model Identity Receipt。 | IMPLEMENTATION_QUALIFICATION |
| AC-012 | 核定 Reasoning effort 在真實請求有效；未證等級不宣告。 | IMPLEMENTATION_QUALIFICATION |
| AC-013 | 多輪工具呼叫正常且 session 保持。 | IMPLEMENTATION_QUALIFICATION |
| AC-014 | Native Apply Patch 正確修改目標工件並由 diff/oracle 驗證。 | IMPLEMENTATION_QUALIFICATION |
| AC-015 | Native Code Mode 實際執行核定工具；不可只檢 catalog 欄位。 | IMPLEMENTATION_QUALIFICATION |
| AC-016 | Parallel tools 真同回合呼叫、結果完整無遺漏；不可只檢 boolean。 | IMPLEMENTATION_QUALIFICATION |
| AC-017 | 工具錯誤正確回傳且不默默丟失。 | IMPLEMENTATION_QUALIFICATION |
| AC-018 | 取消、超時、中斷可處理且不留下未知效果。 | IMPLEMENTATION_QUALIFICATION |
| AC-019 | Session Resume 保留核定 model/provider/effort 並可續做。 | IMPLEMENTATION_QUALIFICATION |
| AC-020 | Compaction 後保留必要任務/安全約束，不因切換 selector 失敗。 | IMPLEMENTATION_QUALIFICATION |
| AC-021 | Native Subagents 真實 parent→child 任務完成；不可只檢欄位。 | IMPLEMENTATION_QUALIFICATION |
| AC-022 | GPT Desktop 真實本機 Codex 生效並成立 Native task receipt。 | IMPLEMENTATION_QUALIFICATION |
| AC-023 | CLI Native Profile 在真實 CODEX_HOME 生效。 | IMPLEMENTATION_QUALIFICATION |
| AC-024 | Hermes 實際 Codex 接線生效並成立獨立 receipt。 | IMPLEMENTATION_QUALIFICATION |
| AC-025 | 雙宿主使用同一 canonical 工件 digest，但各自有效配置讀回一致。 | IMPLEMENTATION_QUALIFICATION |
| AC-026 | 重複安裝冪等，無不必要重寫。 | IMPLEMENTATION_QUALIFICATION |
| AC-027 | 安裝失敗/中斷可清理或回復，狀態可辨識。 | IMPLEMENTATION_QUALIFICATION |
| AC-028 | 原始 LKG 配置可恢復。 | IMPLEMENTATION_QUALIFICATION |
| AC-029 | 外部/使用者後續修改不被 rollback 盲目覆蓋。 | IMPLEMENTATION_QUALIFICATION |
| AC-030 | Doctor 正確辨識版本/schema/hash/provider/router/權限/秘密異常；區分 sandbox loopback 限制。 | IMPLEMENTATION_QUALIFICATION |
| AC-031 | AES 必要能力無新增回歸。 | IMPLEMENTATION_QUALIFICATION |
| AC-032 | CKRS 既有接入正常。 | IMPLEMENTATION_QUALIFICATION |
| AC-033 | PA-ASES Blueprint/FDE 接入正常。 | IMPLEMENTATION_QUALIFICATION |
| AC-034 | 真實工程任務通過既定 Oracle。 | IMPLEMENTATION_QUALIFICATION |
| AC-035 | Plan/log/backup/receipt/public repo 無 API key/Token 洩漏。 | IMPLEMENTATION_QUALIFICATION |
| AC-036 | 無未授權付費路由、Fast fallback 或 quota evasion。 | IMPLEMENTATION_QUALIFICATION |
| AC-037 | 調校前後配對可重現，所有嘗試/失敗/重試納入。 | IMPLEMENTATION_QUALIFICATION |
| AC-038 | 至少一項可重現協作或效率增益達預註冊門檻。 | IMPLEMENTATION_QUALIFICATION |
| AC-039 | 無不可接受的品質/精度/穩定度退化。 | IMPLEMENTATION_QUALIFICATION |
| AC-040 | Release 工件、receipts、lock 與 digest 一致。 | IMPLEMENTATION_QUALIFICATION |
| AC-041 | inspect 唯讀盤點零寫入、零秘密：Desktop/Hermes 真實 binary/version/user/CODEX_HOME/profile/override、canonical role→resolved provider/endpoint/auth 引用與代理依賴均留下 masked readback。 | IMPLEMENTATION_QUALIFICATION |
| AC-042 | direct plan/preflight 在任何寫入前產生完整遮蔽 diff 與影響範圍；零寫入、零秘密；驗 direct provider/profile/root/env/route，不以 Legacy listener 健康作通用前置。只有 Owner 明確啟用 Legacy baseline/fallback 時才驗 listener trust。 | IMPLEMENTATION_QUALIFICATION |
| AC-043 | 保留 OpenCode Go 訂閱與既有憑證來源；新增官方 direct provider block，舊 Legacy provider blocks 保留不刪；不得把舊 /zen/go/v1 或 desktop_router 當作官方 direct；root/profile managed fields 變更可經遮罩 diff/journal readback 回退。 | IMPLEMENTATION_QUALIFICATION |
| AC-044 | 有效 Context/Compaction 契約有證據：候選 context 宣告、auto-compact 行為與壓縮後必要任務/安全約束保留均通過；不得超過已證有效上限。 | IMPLEMENTATION_QUALIFICATION |
| AC-045 | 非 CMITP 管理欄位（MCP、trusted projects、其他 providers/models、sandbox/approval、sessions、auth.json）以 baseline diff 證明未被改寫；無法證明即停手。 | IMPLEMENTATION_QUALIFICATION |
| AC-046 | Model Identity Receipt 必要欄位完整：requested/canonical/documented/可得 returned、catalog digest、host/version、reasoning effort、時間、identity_status；缺任一必要欄位或狀態不明即 fail-closed。 | IMPLEMENTATION_QUALIFICATION |
| AC-047 | 既有 AES Assurance 已實際獨立執行並產生 receipt，綁定當前 subject bundle digest、Oracle 與 exact set；無 receipt 或自簽替代均不得通過。 | RELEASE_GATE |
| AC-048 | Release gate 合取：全部必要 AC 通過、AES Assurance PASS、無 OPEN HOLD、lock/receipt/digest 一致；任一未過只能 CANDIDATE/HOLD/REJECTED，不得 RELEASED。 | RELEASE_GATE |
| AC-049 | Legacy Loopback 只作 baseline/手動 fallback；direct profile 不得選用。只有 Owner 明確啟用 fallback 時才檢查 listener PID/path/hash/user/commandline/127.0.0.1，不符/佔用/缺失 fail-closed，且不得把 OpenAI auth 送往未驗證 loopback。 | IMPLEMENTATION_QUALIFICATION |
| D-AC-01 | Host/Provider Binding 缺任一必要欄位時不可生成可安裝 release。 | IMPLEMENTATION_QUALIFICATION |
| D-AC-02 | 錯誤 alias/Fast 請求被拒絕或阻止；Standard 路由與 identity 狀態可追溯。 | IMPLEMENTATION_QUALIFICATION |
| D-AC-03 | Alias/版本漂移可觸發 doctor 警示與重資格化，舊 LKG 仍可回退。 | IMPLEMENTATION_QUALIFICATION |
| D-AC-04 | 檔案鎖、Stage/Apply/Readback 中斷與外部變更衝突注入皆可安全停手。 | IMPLEMENTATION_QUALIFICATION |
| D-AC-05 | Sentinel secret 不出現在 CMITP 輸出/journal/備份/receipt/公開證據；CMITP 不建立含 secret 的原始檔備份；rollback 只還原 managed fields。 | IMPLEMENTATION_QUALIFICATION |
| D-AC-06 | A/B 協定、原始有序資料、分層統計與預註冊門檻齊備；否則只可 no-gain candidate。 | IMPLEMENTATION_QUALIFICATION |
| D-AC-07 | Donor/Codex/Provider 版本或 schema 改變不能靜默沿用舊 qualification。 | IMPLEMENTATION_QUALIFICATION |
| D-AC-08 | Legacy Loopback fallback 與 direct route 隔離；fallback 非預設/非自動，只有 Owner 手動啟用時 listener 身分/執行檔 hash/使用者/命令列/綁定位址/port 所有權符合預期；不符即 fail-closed。 | IMPLEMENTATION_QUALIFICATION |
| D-AC-09 | 官方 direct provider contract：managed [model_providers.opencode-go] 的 base_url=https://opencode.ai/inference/go/openai/v1、env_key=OPENCODE_API_KEY、wire_api=responses；resolved direct profile/root 的 effective provider=opencode-go、model=deepseek-v4.1-flash；effective selection/request trace 不得使用 /zen/go/v1、desktop_router 或 127.0.0.1:10102；config 內未選用 Legacy provider 定義允許保留。 | IMPLEMENTATION_QUALIFICATION |
| D-AC-10 | 官方 direct preflight 實跑：GET /inference/go/v1/models 200 且 deepseek-v4.1-flash 存在、GET /v1/usage 200 且 rolling/weekly/monthly 非 rate-limited；啟動環境有 OPENCODE_API_KEY 但無 secret 落盤；跑一次經 Owner 授權的 /responses smoke，requested model 為 Standard；response 有 model 欄位時須為 Standard/等價，無欄位則 returned=UNAVAILABLE，不得據缺欄位判 Fast/Free；Fast/Free 由 requested/usage/route 證據判定。 | IMPLEMENTATION_QUALIFICATION |
| D-AC-11 | Desktop 與 Hermes 均以官方 direct 生效並各自留下 native task receipt、effective provider/model/base_url/catalog digest；direct session 無 Legacy Loopback；Legacy provider blocks 仍保留但 inactive；OpenCode Go 官方 Responses translation 的唯讀 identity/trace 可得。 | IMPLEMENTATION_QUALIFICATION |
| D-AC-12 | Direct rollback：以不含 secret 的遮罩 diff/journal 交易式還原先前 managed root/profile/provider/catalog fields 後，Legacy baseline 可立即啟動；不複製整份原始檔；安裝後外部修改不被覆蓋；無自動 direct→legacy fallback；rollback receipt 不含 secret。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-01 | 意圖/需求/AC/WO/source map 100% trace；Owner question 與 AI recommendation 分級正確，無 AI 升格 Owner explicit；deferred full intent 無 SILENT_DROP。 | CONSTRUCTION_OPEN_AUDIT |
| R4-AC-02 | 完整可執行且自足的主藍圖存在：四 PACK、acceptance ledgers、tool ledger、oracle/receipt schema、autonomous loop 與 release gates 全具名；不以 post-build receipt 阻擋有效 AMBP 施工准入。 | CONSTRUCTION_OPEN_AUDIT |
| R4-AC-03 | 施工 LOOP 的 S0-S7 階段計畫、依賴與退出閘門存在且無循環；每階段只排序不縮小 CMITP v0.1.0 最終全量；來源長期延展意圖只在非規範 future-intents register 保留，無虛構版本、無 SILENT_DROP。 | CONSTRUCTION_OPEN_AUDIT |
| R4-AC-04 | Tool & Dependency Ledger 覆蓋全部來源具名項目；decision 與 closure_class 封閉且可機械驗證；無未決策 executable/package/provider/service；非 V01_PRODUCT_SCOPE 項目不出現在必要 install/runtime closure；所有 evidence locator 指向存在檔案。 | CONSTRUCTION_OPEN_AUDIT |
| R4-AC-05 | 認證模式互斥與控制面負向測試：只允許 env_key；無 auth-command/bearer-token/requires_openai_auth 衝突；Console CLI/MCP 未被內部自動執行；缺 env/401/403/429 fail-closed 且無重試放大。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-06 | Optional/vendor 功能隔離與保留面 baseline diff：CMITP 自有 Profile/Catalog 不宣告/不主動啟用/不搬入 Alpha/Node REPL/Computer/Browser/image；既有宿主 computer_use、MCP、Skills/Plugins、其他 provider/model、sessions、sandbox/approval、auth 的原值與啟用狀態不被關閉或降低。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-07 | Version/platform floor 測試：版本 registry 明列 Codex、donor、provider、OS、PowerShell、Python、TOML、編碼與 schema 地板；不支援 Codex 版本、schema、路徑、Unicode/空白、LF/CRLF、缺依賴或編碼不保真時，在 stage/validate 前停手或完整補償。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-08 | Portable Responses 契約實測：偵測 previous_response_id 不支援；以完整 conversation input 重送 tool calls/results 後 completed；session header/穩定 prefix 保留，不截斷工具結果。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-09 | Capability promotion matrix：每項能力有狀態/證據/oracle；未證為 false/null/observe；metadata/boolean 不得單獨升級；drift 可降級/重資格化並保留 LKG。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-10 | Native tool oracle：Apply Patch 真實檔案 diff、Code Mode 實際工具、同回合多工具無遺漏、工具錯誤正確回傳；不得只檢 catalog/欄位。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-11 | Native session oracle：parent→child Subagent 真任務完成；Compaction 保留必要任務/安全約束；Resume 保留 provider/model/effort；cancel/timeout/錯誤與未知效果對帳完整。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-12 | Desktop/Hermes Host Binding schema 完整；每個宿主有獨立 native task receipt，含 binary path/hash/version、masked OS user、CODEX_HOME、profile/override、launch method、env presence 與 effective provider/model/base_url/catalog digest；不以一般 CLI 代替 Hermes。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-13 | Credential launcher 兩宿主實測：secret 不入 config/argv/log/receipt/repo；missing env/401/403 fail-closed；child/grandchild shell、MCP、hook canary 無未授權取得；若用等價安全引用必須具名並有證據。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-14 | Direct effective route 負向測試：resolved provider/model/base_url/wire/request trace 不含 /zen/go/v1、desktop_router 或 127.0.0.1:10102；未選用 Legacy 定義允許保留。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-15 | Legacy manual fallback 為顯式交易且非自動路由：Owner 手動啟用才驗 listener PID/path/hash/user/commandline/127.0.0.1 trust；與 direct rollback 分離，外部修改不被覆蓋。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-16 | Transaction lifecycle 破壞測試：檔鎖、stage/apply/readback 中斷、崩潰、外部編輯、三方衝突、重複 install 冪等、rollback/LKG 成功；不建立含 secret 備份。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-17 | 產品介面可施工：CMITP/ artifact tree、config、scripts/cmitp.ps1、state/receipts 依 cli-interface.tsv 實作每個命令的 argv、stdout/stderr、JSON envelope、exit codes、receipt schema 與 launcher env 注入，並在隔離 CODEX_HOME 實跑。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-18 | Secret/PII 邊界：exact key/token 與 regex/sentinel 掃描 0 命中；raw host inventory 不公開發布；public evidence 經 allowlist 去識別化，命中即禁止 push。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-19 | A/B protocol 在 run 前封存：任務/commit/codex/oracle/權限/資源、配對交錯、主要終點、樣本/power、品質非劣界線、預算、停止/排除規則齊備；所有嘗試/失敗/重試/成本計入，禁止事後改 threshold。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-20 | Independent AES Assurance 實跑 receipt：exact set 與 oracle/subject tree digest 綁定，逐案 raw exit=0；無 receipt、skip、stale、foreign、self-signed 替代不得 PASS。 | RELEASE_GATE |
| R4-AC-21 | Release Gate 合取：全部必要產品 AC PASS、AES Assurance PASS、無 OPEN HOLD、lock/receipt/digest 一致、Owner 發布授權；任一未過只能 CANDIDATE/HOLD/REJECTED；R4 OPEN 不等於 RELEASED。 | RELEASE_GATE |
| R4-AC-22 | RACI/single-owner 實證：每階段唯一 canonical writer；maker/reviewer/publisher/controller 分離；共享路徑無並行寫入，角色與 receipts 可追溯。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-23 | 無人值守 dry-run 必須至少涵蓋 S1→S5（含隔離 install/readback、Desktop/Hermes Native E2E 或明示 UNAVAILABLE/HOLD、付費呼叫邊界、故障/超時/取消注入、checkpoint/resume、rollback/LKG），連續階段 routine Owner intervention=0 且有完整 receipt；僅跑 S0-S2 不得 PASS；scope/secret/safety/release/預算外變更會回 Owner。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-24 | Future-intents register 保留來源中全部長期延展意圖並標 NON_NORMATIVE_FUTURE、source_ref、boundary；不得為其虛構 AMBP 版本或提升為 v0.1 驗收 gate；CMITP v0.1.0 不冒稱已實作、無自建 Secret Vault/常駐 service、無多 Key 配額規避。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-25 | Receipt/observability 完整：命令、工具版本、輸入/輸出 hash、時間、exit、actor、phase、error class、evidence locator；RCA 修補後以同 oracle 回歸且關閉。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-26 | Additive revision/publication：R3 bytes 與 archive 未改、R4 active、manifest 決定性且跨 manifest/archive 不可變檢查通過、fresh public clone readback 可重現。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-27 | Governance efficiency audit：每一義務都有單一機器 gate，無重複人工同名關卡；以內容 digest 快取且只重驗受影響節點；routine Owner gate 數=0（不含預先授權/產品發布保留權）。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-28 | Two-axis gate：CONSTRUCTION_OPEN 以 AMBP 完整性、來源/工具鏈/可行性/授權證據決定；PRODUCT_RELEASE_READY 以全部 post-build AC 決定；兩狀態不互相冒充。 | CONSTRUCTION_OPEN_AUDIT |
| R4-AC-29 | 隔離 capability spike 在 rollout 前涵蓋 core capabilities；未證項目為 UNVERIFIED_PENDING（observe/false/null）；oracle 證實不支援必須 HOLD 並取得 Owner waiver 新 revision；不得以 observe/false 假裝 PASS，不存在無處理的永久 HOLD/沉默降級。 | IMPLEMENTATION_QUALIFICATION |
| R4-AC-30 | 所有 R4 findings/blockers dispositioned；fresh-context independent reviewer PASS 且無 OPEN blocking；來源/連結/Manifest/Secret 全部一致。 | RELEASE_GATE |

## 4. Autonomous loop

| Node | Action | Required input/effect | Fail-closed condition | Receipt |
|---|---|---|---|---|
| L0 | Bind + authorize | Owner explicit envelope + hashes + available tools | Deny if scope missing/secret/unauthorized route | r4-authorization-and-toolchain.json |
| L1 | Plan + validate | DAG acyclic, requirements→AC→WO→oracle mapped, source/schema/toolchain valid | Hold if unmapped requirement/AC/WO or unsupported platform | r4-trace-audit.json |
| L2 | Execute bounded stage | Single writer; time-boxed command; secret-free env; paid call lease | Stop/branch on failure, timeout, budget, locked file, conflict | stage-execution.json |
| L3 | Readback + test | Real outputs/diffs, oracle exit codes, raw receipts, secret/PII scan | Fail if no raw or mismatch; no self-assert PASS | stage-readback.json |
| L4 | RCA + repair | Root-cause record, at most 2 strategies per root cause, same oracle regression | Escalate/block after limit; UNKNOWN reconcile first | rca-and-regression.json |
| L5 | Independent gate | Fresh reviewer/AES Assurance bound to subject digest | No PASS without raw exact-set; no self-signed substitute | independent-review.json |
| L6 | Commit/publish or rollback | Semantic commit/push only after all gates; fresh clone readback | Fail closed on secret/manifest drift; rollback to LKG | publish-or-rollback.json |

## 5. Receipt contract

| Field | Required | Rule |
|---|---|---|
| schema_version | yes | integer 2 for CMITPReceiptV2 |
| kind | yes | named receipt type |
| subject_ref | yes | candidate/artifact path + digest |
| candidate_sha256 | yes | SHA-256 of complete candidate/tree (or explicitly UNAVAILABLE only for NOT_RUN) |
| run_id | yes | unique bounded execution id |
| captured_at | yes | UTC ISO-8601; never secret |
| phase/stage | yes | S0-S7 / L0-L6 |
| actor | yes | Owner/maker/lane/controller/tool/reviewer/publisher |
| producer | yes | exact command or role that produced the receipt |
| environment_ref | yes | host/version/CODEX_HOME masked ref; no credential content |
| tool_version | yes | exact toolchain/binary/plugin version where applicable |
| oracle_id | yes | ID from acceptance/oracles.tsv |
| test_id | yes | AC/test identifier or command id |
| command_or_operation | yes | semantic action, no secret in argv |
| input_digest | yes | SHA-256 of canonical inputs or artifact bytes |
| output_digest | yes | SHA-256 of output artifact bytes |
| observed_at | yes | UTC ISO-8601 observation time |
| exit_code | yes | integer; no exit means NOT_RUN/UNKNOWN |
| result | yes | PASS/FAIL/HOLD/UNKNOWN/NOT_RUN; never inferred from absence |
| raw_evidence | yes | relative path to readable raw; UNAVAILABLE only when result is NOT_RUN/UNAVAILABLE with reason |
| error_class | when_failed | fail-closed; RCA required |
| claims | yes | TEST_ENV_ONLY / OBSERVED / NOT_RUN / UNAVAILABLE; never upgrade |

## 6. Non-claims and stop conditions

- No product RELEASED claim from R4 OPEN.
- Any secret leakage, R3/archive overwrite, missing raw receipt, unsupported platform without fail-closed handling, effective route to loopback, or unverified capability promotion stops the stage.
- Unverified capabilities stay `UNVERIFIED_PENDING` (false/null/observe); confirmed unsupported core capabilities require HOLD plus an explicit Owner revision/waiver; no hidden permanent HOLD.
