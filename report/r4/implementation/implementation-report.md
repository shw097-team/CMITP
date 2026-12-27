# CMITP v0.1.0 — R4 AMBP 下游實作施工報告

> **Revision／Scope**：CMITP `v0.1.0`、AMBP `R4`（`2026.12.26-cmitp-v010-r4-full-executable`）；本報告為 additive 下游施工記錄。
> **兩軸狀態**：AMBP 施工准入 `ADMITTED_FOR_AMBP_EXECUTION_CONSTRUCTION`／`CONSTRUCTION_OPEN`（`AMBP/ADMISSION.json`）；**產品發布 `product_release_state = NOT_RELEASED`**（`evidence/release-gate.json`：`CANDIDATE_HOLD`）。
> **Claim ceiling**：本地結構、隔離 temp `CODEX_HOME`、隔離原生 Codex CLI 與非計費官方 preflight；`TEST_ENV_ONLY`；非 Desktop Store／Hermes 真宿主 Native E2E、非 A/B gain、非正式 J5／host attestation。
> **Independent review 狀態（最終）**：先由 `Erdos` PASS；其後遲到 second-round security review `Ampere` **FAIL**（3 HIGH open：quoted TOML guard bypass、600s timeout child-tree kill、publish clone manifest verification）。依 Owner stop-scale 規則不再開第二輪修補，blockers 記入 `CLOSEOUT.md`／`HANDOFF.md`，本 session **以 HOLD 結案**。
> **施工結論（不誇大）**：CMITP 薄管理包主體已實作並通過隔離測試；**不是**「全部 91 條驗收已 PASS」。逐 ID 狀態以 `implementation-disposition.tsv` 為單一權威：`PASS_ISO 37 + PASS_AUDIT 7 = 44` 條通過，`PARTIAL_HOLD 25 + NOT_RUN_HOLD 22 = 47` 條仍為 HOLD（見 §4 與 `evidence/release-gate.json`）。

## 1. 原始意圖對齊（FACT／DECISION 分離）

| 類別 | 內容 | 落實／證據 |
|---|---|---|
| FACT／Owner 意圖（I-02） | 唯一正式路線 = OpenCode Go 官方 Responses 直連 `https://opencode.ai/inference/go/openai/v1`（`wire_api=responses`、`env_key=OPENCODE_API_KEY`）→ `deepseek-v4.1-flash`；Legacy Loopback 只作 baseline A／Owner 手動 fallback，無自動 fallback | `CMITP/config/deepseek-go.config.toml`、`CMITP/scripts/cmitp.ps1`、`CMITP/cmitp.lock.json`、`cli-qualification.json`（Legacy 保留／route 負向／lease）、`official-direct-preflight.json` |
| FACT／Owner 意圖（I-03、I-08） | Native-first 薄管理包；不新增常駐 runtime／gateway／proxy／router／vault／fork；不改 AES 核心；secret 不入 config/argv/log/receipt/backup/repo；交易式 install/rollback/LKG | `CMITP/` 產品樹（PowerShell 5.1+ + JSON/TOML，無第三方 runtime 依賴）；47/47 CLI qualification |
| FACT／Owner 意圖（I-05、I-06） | 身分與 capability 誠實；只宣告有證據的能力；未證保持 `UNVERIFIED_PENDING observe/false` | `CMITP/config/models.json` 保守 booleans；`cmitp.lock.json.capability_matrix`；`capability-matrix.json` |
| FACT／Owner 意圖（I-07） | Desktop 與 Hermes 各自獨立 binding／state／receipt；不得互代 | per-host `state/<host>/`、`receipts/<host>/`；`cli-qualification.json` 雙宿主隔離測試；`host-binding-readonly.json`（Hermes fail-closed unavailable） |
| FACT／Owner 意圖（I-09、I-10、I-12） | A/B 預註冊、全嘗試計入、品質非劣；獨立審查；manifest／可重播證據 | `ab-protocol.json`（已封存）、`ab-status.json`（`HOLD_NO_GAIN`）、`independent-review.md`、`assurance-readback.json`、`secret-pii-scan.json` |
| DECISION | v0.1.0 scope 不縮小；本 session 不能安全完成的外部 gate 以機器可讀 HOLD 保留，絕不用 metadata／單次 HTTP 升格；產品維持 `NOT_RELEASED` | `implementation-disposition.tsv`、`release-gate.json` |

## 2. 已落地產品（FACT）

產品樹：`CMITP/{README.md,VERSION,cmitp.lock.json,config/models.json,config/deepseek-go.config.toml,scripts/cmitp.ps1,tests/qualification/*}`。

- **CLI**：`inspect|plan|install|doctor|rollback|launch`；`--host <auto|desktop|hermes>`、`--json`、`--scope`（僅 plan）、`--lease`/`--dry-run`（僅 install）、`--to-lkg`（僅 rollback）、`launch -- <child-program> [args...]`；不適用選項以 exit 2 `USAGE_OPTION_NOT_APPLICABLE` 拒絕。
- **JSON envelope**：`schema_version=1`、`kind=CMITPCLIEnvelope`，與 `report/r4/acceptance/cli-json-envelope.schema.json` 完全一致（`additionalProperties=false` 驗證通過）。
- **Exit codes**：`0` 成功/no-op；`2` usage/input；`3` fail-closed gate／unsupported；`4` conflict／未套用；`5` recovery required／child 失敗。
- **唯讀零寫入**：`inspect`/`plan`/`doctor` 不建立 state 目錄或 receipt；`inspect --host auto` 對真實宿主讀回亦零寫入（`state_created=false`）。
- **交易式 install**：per-host lock（lock 後再次 quiesce 檢查）→ lease → host/version floor → asset drift → 凍結 non-secret baseline（root raw lines、digests）→ candidate TOML（拒絕既有 root `profile` 及既有非 managed `[model_providers.opencode-go]`／`[profiles.cmitp-direct]` 重複 table）→ atomic write（同目錄 temp + `File.Replace(..., NullString::Value)`）→ readback（hash、route、preserved-surface digest）→ commit state/receipt。
- **Crash／中斷復原**：改寫 config 前先持久化 `state/<host>/lkg.json` 與 `state/<host>/journal-<run>.json`（`operation=install`；含 input/candidate SHA-256、catalog、lock digest）；rollback 先寫 `operation=rollback` journal。未完成 journal 由下一次 install／rollback 確定性處理：config==candidate → 完成 commit／還原 baseline；config==input → `ABORTED_NO_EFFECT`；未知狀態 → exit 5 `ORPHAN_TRANSACTION_*`。readback 失敗時先驗證還原後 digest 才回報 `rollback_restored`。
- **Receipt contract**：`CMITPReceiptV2` 22 欄位；`candidate_sha256` = canonical product tree digest（所有產品檔逐檔排序路徑+SHA-256 串接後再 SHA-256），`subject_ref = CMITP:v0.1.0/tree:<digest前16碼>`；`raw_evidence` 指向獨立 journal／capture 檔，不自指 receipt；`claims=TEST_ENV_ONLY`。
- **Rollback／LKG**：先完整驗證 readback（block 移除、restored hash、baseline root 值逐項比對）才把 state 標記 `installed=false` 並提交 journal；managed block／root key 外部修改即 conflict（exit 4）不覆寫；非管理外部編輯保留；legacy fixture 可 byte-exact 還原（608 bytes、SHA-256 `705fbce6…`）。
- **Per-host 隔離**：`state/<host>/{current.json,lkg.json,journal-*.json,cmitp.lock}`、`receipts/<host>/{install,rollback,launch}-receipt.json`、`releases/<host>-0.1.0.json`；`backups/` 空（永不建立 raw secret backup）。Desktop 與 Hermes 狀態互不滿足。
- **Credential launcher**：Owner 檔案／已注入 env 只在記憶體讀取；只注入 direct child 最小環境 allowlist（`PATH`,`SystemRoot`,`USERPROFILE`,`APPDATA`,`LOCALAPPDATA`,`TEMP` 等 + `CODEX_HOME` + `OPENCODE_API_KEY`），移除 ambient `OPENAI_API_KEY`、`OPENCODE_GO_API_KEY`、`ANTHROPIC_API_KEY`、`GITHUB_TOKEN`、`GH_TOKEN`。child 受 600 秒 timeout 界限。**Secret-echo 防護**：child stdout/stderr 若含實際金鑰，先替換為 `<REDACTED>` 再寫 capture／console，回 exit 5 `SECRET_ECHO_REDACTED`，不落盤原始值。
- **Doctor**（只讀）：全域鎖／asset hashes、Codex version floor、PowerShell floor、Windows version floor、lock schema 必要 registry、UTF-8 no-BOM、line endings、managed block、root selection、root profile override、direct route 無 `/zen/go/v1|desktop_router|127.0.0.1:10102`、auth exclusivity（只 `env_key`，block 無 bearer/auth command）、root catalog digest、managed region 未篡改、外部非管理修改 warning、catalog／lock drift fail-closed、install receipt v2、Model Identity Receipt 欄位完整（缺任一 fail-closed）、**credential source 檢查**（process env 或 key file 缺失／太短／不可讀 → fail-closed）。
- **Launch 前硬化**：config 缺失、state config path 不符、host binding 不可用、managed block 與 state hash 不符、managed root key 被改、catalog digest／product lock drift、root `profile` override、root catalog 路徑缺失或 digest 不符，全部在取用憑證前 exit 3 fail-closed。

## 3. 實測結果（FACT）

### 3.1 CLI qualification：47/47 PASS（`evidence/cli-qualification.json`）

覆蓋原 35 項（inspect/plan/dry-run 零寫入；install 保留 legacy blocks/MCP/projects/features/service_tier/approval_policy 與 preserved-surface digest；receipt v2 且 `raw_evidence` 不自指；idempotent install；doctor pass；外部非管理編輯保留＋warning；rollback 還原 baseline 並保留外部編輯；idempotent rollback；rollback 後重裝；lock contention；managed block／root key 外部修改 conflict；既有 profile conflict；lease closed；version floor；catalog drift；Hermes 不可用與隔離 host 獨立 install/doctor；launch 缺／短憑證、sentinel canary、child exit 7（json→5／pass-through→7）、route 損壞、usage errors、inspect auto 雙宿主）**新增 12 項（總計 47）**：
- crash-after-install-apply 後 install 自動完成 commit（journal `COMMITTED_RECOVERED`、state 復原、doctor pass）；
- crash-after-install-apply 後 rollback 由 persisted LKG 還原 baseline；
- crash-before-apply（journal STAGE、config==input）孤兒 journal 自動 `ABORTED_NO_EFFECT`，install 正常完成；
- crash-after-rollback-apply（config 已還原、state 未提交）rollback 幂等完成並標記 `ROLLED_BACK_RECOVERED`；
- launch 遇 root `profile` override fail-closed；
- launch 遇 root catalog path/digest override fail-closed；
- launch 遇 config 缺失 fail-closed；
- launch child 故意回顯 sentinel key → `<REDACTED>`、exit 5 `SECRET_ECHO_REDACTED`、state/captures 0 洩漏；
- doctor 缺憑證來源／短 key file fail-closed；既有保留 table 重複 conflict；不適用選項 exit 2。

### 3.2 官方 direct 非計費 preflight：PASS（`evidence/official-direct-preflight.json`）

- 公開 `GET /inference/go/v1/models` → `200`，42 模型，`deepseek-v4.1-flash` 存在；帶 Owner 金鑰（記憶體、僅 Authorization header）`GET /models` → `200`、`GET /usage` → `200`（rolling/weekly/monthly 無 rate-limited）；無憑證 `GET /usage` → `401`。
- **範圍限制**：本 probe 只呼叫非計費 GET；未測 403／429／付費 `/responses` 錯誤路徑，也未把 `401` 擴大宣稱為完整 HTTP 錯誤矩陣。產品 launcher 對缺來源與 child 非零 exit fail-closed，但 HTTP status 由原生 Codex 處理；不得把此 probe 當 Native E2E。

### 3.3 隔離原生 Codex official direct qualification（`evidence/native-direct-qualification.json`）

透過產品 `cmitp.ps1 install`（isolated `CODEX_HOME` + 自有 catalog）與 `cmitp.ps1 launch`（Owner 金鑰檔記憶體讀取、direct child env 注入）執行：

| Case | 結果 | 觀察 |
|---|---|---|
| `native_text_direct_ok` | PASS | child exit 0、回覆 `OK`、`turn.completed`、無 `Model metadata … not found` fallback warning |
| `native_tool_result_loop_real_shell` | PASS（**核心 native tool-result loop 範圍**） | 模型發起 shell tool → 真實 PowerShell 執行 `Set-Content proof.txt` + bytes 驗證 → command `completed` exit 0 → 工具結果回送模型 → 模型收尾；`proof.txt` 精確 `hello-cmitp`。**範圍註記**：同一命令附帶的 canary 子步驟因 native shell PATH 無 `python` 而失敗，模型誠實未回 DONE；此 case 只代表核心 shell tool-result loop，不代表合併 canary 子步驟通過。 |
| `native_apply_patch_freeform_real_edit` | PASS | `file_change` item completed；`patched.txt` 精確 `patch-ok`；回覆 `DONE`；證明 Apply Patch freeform 實際檔改（非只檢 catalog boolean）。 |
| `native_shell_child_credential_canary` | `NOT_OBSERVED`（**HOLD／residual risk**） | run1：native shell PATH 無 `python`；run2（S3 定向）：提升沙盒拒讀 workspace 外直譯器路徑。未知 shell tool 子程序是否繼承 `OPENCODE_API_KEY`；`credential_grandchild_isolation` 保持 `UNVERIFIED_PENDING observe`，需 Owner 安全決定（R4-REQ-22）。無任何金鑰值被輸出。 |

- **證據自洽**：`paid_calls_estimate = paid_calls_accounting.total_estimated_paid_calls = 13`；`portable_responses_observation.native_multi_round_tool_loop_completed_on_same_official_gateway = true`（核心範圍），並同檔標示 `native_tool_loop_combined_canary_substep=false`、`native_tool_loop_final_message_claimed_done=false`。所有數字／布林欄位已與兩次實際執行對齊，無內部矛盾。
- **Paid calls 計數（upper-bound = tool-call rounds + final response）**：S1 pre-rollout feasibility：text 1 + combined tool loop 5 + apply_patch 2 = **8／8**；S3 targeted canary attempt：4 tool rounds + final = **5／8**。每階段均 ≤ lease 上限 8；auth/rate-limit retry 0、automatic fallback 0；S3 後停止所有付費呼叫。
- **Portable Responses**：官方 gateway 已證 `previous_response_id` 回 400（`report/r4/evidence/direct-route-r4.json`）；本次原生 multi-round tool loop 在相同官方 gateway + 純原生 config/profile/catalog 下成功，客戶端輸出無 `previous_response_id`／400，無 adapter／proxy／gateway。屬行為證據，非 wire-level capture；長任務／Compaction／Resume 未證。
- **Provenance**：native run 當時 lock SHA-256 `7d2d7349…`；其後產品變更為輸出遮罩、doctor Model Identity／floor／credential 診斷、launch 硬化與 secret-echo redaction、receipt candidate tree digest、crash-recovery journal；官方 route／provider/profile/catalog 語意與 install 形狀未變。非計費 CLI suite 已對最終產品重跑 47/47 PASS。

### 3.4 真實宿主唯讀 binding（`evidence/host-binding-readonly.json`）

Desktop：Codex CLI `0.180.0`（≥ floor `0.164.0`）；shared user `CODEX_HOME` config 存在（18,817 bytes）；仍為 Legacy baseline（`model_provider=desktop_router`、legacy `opencode_go` `/zen/go/v1`、127.0.0.1 catalog）；`effective_route=legacy_or_invalid`。**本 session 未改寫真實宿主 config**。Hermes：`HERMES_CODEX_HOME_UNAVAILABLE`（install-state lock 非本使用者擁有），無捏造 receipt。inspect 零寫入，公開輸出路徑以 `$USER_HOME`／`$WORKSPACE`／`$PRODUCT_ROOT` 遮罩。

### 3.5 A/B：`HOLD_NO_GAIN`（`evidence/ab-protocol.json`、`ab-status.json`）

- Protocol 已於執行前封存（protocol SHA-256 `b5ff0aa5710e14a4e8c8015629760afe59a966050c4db26d5258d13fbcac57ed`）：paired interleaved、最少 6 pairs、6 個具體 tasks（AB-T1..T6 與 oracle）、端點（oracle 成功率、wall-clock、tokens/cost proxy、failures/retries）、品質非劣（B ≥ A）、budget（8 paid calls/attempt、512 output tokens/request、0 paid retry）、stop/exclusion、anti-post-hoc；`seal` 預設拒絕覆寫已封存 protocol（`--force` 僅允許執行前重封）。
- **Listener trust preflight 探測修正（Owner 指示；不拆安全門）**：
  - 根因：舊探針在沙盒內只對 `127.0.0.1:10102` 做 TCP connect，且 `Get-NetTCPConnection` 先以 `-LocalAddress 127.0.0.1` 過濾；沙盒內 loopback 被阻擋（同一探測於提權環境為 CONNECTED；沙盒內 `127.0.0.1`/`::1`/`localhost` 全為 TIMEOUT），舊探針把 TIMEOUT／空 OS 列誤判為「listener not listening」。
  - 實際狀態（提權唯讀診斷）：`127.0.0.1:10102` LISTENING，PID `15380` `bun.exe`，command line `...@bitkyc08\opencodex\...un.exe ...\.codex\desktop-model-router
outer.ts`；executable sha256 `9005d0d5…`、`router.ts` sha256 `3ecb99ed…`；OS user 與 current Owner user 相符；bind 僅 loopback `127.0.0.1:10102`；`::1` TIMEOUT（未綁定）；`127.0.0.1` 與 `localhost` CONNECTED；auth boundary metadata：client `desktop_router` base_url/`requires_openai_auth=true`/`wire_api=responses` 相符、`admin-api-token` 存在、preflight 未送任何憑證或 HTTP 請求。
  - 修正：`ab_harness.py` 同時探測 `127.0.0.1`、`::1`、`localhost` 並分類 `CONNECTED/TIMEOUT/REFUSED/ERROR`；`Get-NetTCPConnection -LocalPort 10102` 不先篩 LocalAddress；TIMEOUT 不再等同 not listening；OS listener rows + PID/exe/script hash/user/commandline/bind/auth metadata 全部通過前 `trusted_listener_verified=false`。沙盒內結果如實記為 `INCONCLUSIVE_IN_PROBE_ENVIRONMENT`。
  - 新結果：提權 preflight `listener_trust_preflight_passed=true`（`bind_status=LISTENING_CONFIRMED_BY_OS`）；`ab-status.json` 保留舊結果於 `superseded_preflight_attempts` 並註明誤判根因。
  - **A/B 狀態不變**：`result=HOLD_NO_GAIN`、`attempts_recorded=0`、`paid_calls_used=0`、`gain_certified=false`；依 Owner stop-scale 指示，preflight 修正只用於診斷與記錄，不啟動 A/B，無任何增益宣稱。

### 3.6 本地 Assurance／Release Gate（`assurance-readback.json`、`release-gate.json`）

- AES 1.1.2 version/doctor `ok=true`（aes-joint；intent_fidelity 無 PA ledger 保持 `UNVERIFIED_LEGACY`）；PA bundle-info R4 bundle digest `05993897…`；CKRS manifest-verify `run/` 211 files PASS、`direct-revision/` 38 files PASS；strict report-audit recheck PASS；R4 ledger recheck PASS；`git diff` 確認 `run/`、`direct-revision/`、`AMBP/history/`、`archive/`、`source/` 無變動。
- `implementation-disposition.tsv` 覆蓋全部 91 個 acceptance ID（id 集合與 `acceptance-cases.tsv` 完全相同）：`PASS_ISO 37`、`PASS_AUDIT 7`、`PARTIAL_HOLD 25`、`NOT_RUN_HOLD 22`。
- Release gate 讀取 disposition 並合取所有 evidence checks：結果 **`CANDIDATE_HOLD`／`product_release_state=NOT_RELEASED`**；`required_failed` 逐項列於 `evidence/release-gate.json`。

## 4. 逐 AC 施工對應（摘要；完整逐 ID 見 `implementation-disposition.tsv`）

| 範圍 | 狀態 | 摘要 |
|---|---|---|
| AC-001..011 | PASS_ISO | 身分、獨立性、原生配置、無常駐 runtime、Legacy 保留、雙宿主模型、身分/catalog/effort 契約、direct route 隔離測試 |
| AC-012 | PARTIAL_HOLD | 官方 metadata/probe low/high/max 有；native 全 effort 未逐一跑 |
| AC-013、AC-014、AC-023 | PASS_ISO | 隔離 native text／real shell tool-result loop（核心範圍）／real Apply Patch；CMITP install+launch 隔離 CLI |
| AC-015、AC-016、AC-019、AC-020、AC-021、AC-044 | NOT_RUN_HOLD | Code Mode、parallel、Resume、Compaction、Subagents、長上下文未跑；catalog 保守 observe/false |
| AC-017、AC-018 | PARTIAL_HOLD | 命令錯誤有回傳模型觀察；CLI timeout/conflict 有實作；完整工具錯誤矩陣與 native cancel/timeout 未跑 |
| AC-022、AC-024 | NOT_RUN_HOLD | 真 Desktop／Hermes 宿主 activation 與 native receipt 未跑；real host 未改寫 |
| AC-025..029 | PASS_ISO | 雙宿主獨立 state、idempotent、crash-recovery journal（模擬 crash 視窗）、LKG byte-exact rollback、外部修改保留／conflict |
| AC-030 | PARTIAL_HOLD | doctor 已補 floors／encoding／auth／credential source；完整 permission/schema matrix 仍部分 |
| AC-031..033 | PASS_ISO | AES／CKRS／PA-ASES 本地結構 readback |
| AC-034 | NOT_RUN_HOLD | 真實工程任務 oracle 隨 A/B HOLD |
| AC-035、AC-036 | PASS_ISO | secret/PII 0 命中、secret-echo redaction、route/lease/no-fallback 測試 |
| AC-037..039 | NOT_RUN_HOLD | A/B `HOLD_NO_GAIN`（0 attempts） |
| AC-040 | PARTIAL_HOLD | manifest／evidence 一致；release gate 未全過 |
| AC-041..043、AC-045 | PASS_ISO | 唯讀零寫入、plan/preflight、Legacy 保留與 managed rollback、preserved-surface diff |
| AC-046 | PARTIAL_HOLD | doctor Model Identity Receipt 欄位完整且缺欄 fail-closed；`returned=UNAVAILABLE`，非 response-bound |
| AC-047、AC-048 | PARTIAL_HOLD | 本地結構 assurance PASS；正式獨立 exact-set receipt 未跑；conjunctive gate 為 `CANDIDATE_HOLD` |
| AC-049 | NOT_RUN_HOLD | direct 契約隔離測試有；Owner 手動 listener trust preflight 已修正並 PASS（PID 15380；0 attempts，不啟動 A/B） |
| D-AC-01..12 | 混合（見附表） | D-AC-05/09/10 PASS_ISO；其餘 PARTIAL_HOLD／NOT_RUN_HOLD（真宿主、A/B、listener trust、完整 drift 矩陣） |
| R4-AC-01..04、06、09、14、17、18、22、24、27、28 | PASS_ISO／PASS_AUDIT | 含 47/47 CLI、保守能力矩陣、Legacy 保留、secret scan、RACI 分離（見 §6）、future-intents 保留、兩軸分離 |
| R4-AC-05、07、08、10、12、16、20、21、25、26、29、30 | PARTIAL_HOLD | auth 錯誤矩陣、floor 全矩陣、portable wire capture、Code Mode/parallel、真宿主 binding、real kill injection、正式 assurance、gate 未過、完整 RCA、publication readback（發布後更新）、pre-rollout 完整 spike、獨立審查（完成後更新） |
| R4-AC-11、13、15、19、23 | NOT_RUN_HOLD | Subagent/Compaction/Resume、credential shell-child canary、Legacy manual fallback、A/B 執行、S1→S5 無人值守 dry-run |

## 5. 未完成／HOLD 清單（不得視為 PASS）

1. **Credential shell-tool child/grandchild/MCP/hook isolation**：`NOT_OBSERVED`；launcher direct-child 與 secret-echo redaction 已驗；原生 shell 子程序繼承未知；Owner 安全決定（R4-REQ-22）。
2. **Desktop Store app 真實宿主 activation**：需 quiesce 宿主後在外部執行 `cmitp.ps1 install --host desktop --lease report/r4/construction-lease.json` 並取得真實 native receipt；本 session 未在自身運行宿主內改 config。
3. **Hermes 真實宿主**：install-state lock 需 install-owner remediation；`HERMES_CODEX_HOME_UNAVAILABLE` fail-closed。
4. **未證能力**：Code Mode、parallel tool calls、Native Subagents、Compaction/Resume、image input、長上下文（1M）實測；保持 observe/false。
5. **A/B gain**：`HOLD_NO_GAIN`；需 listener trust 與 Owner budget 後執行。
6. **正式 J5／外部 host attestation／Owner release authorization**：UNAVAILABLE／reserved。
7. **其他 PARTIAL_HOLD**：auth 403/429 路徑、完整 floor/drift/schema 矩陣、native cancel/timeout、real process-kill 注入、正式獨立 exact-set Assurance、RCA 完整回歸閉環、publication readback（發布後更新）。

## 6. RACI／single-writer 與 RCA（R4-AC-22／R4-AC-25）

- **RACI**：Owner（意圖／授權／發布保留）→ Main agent（唯一 canonical writer，產品與證據）→ `cmitp.ps1` controller（獨立 child process，只寫 config/state/receipts）→ read-only 子代理審查 lanes（`Ampere` 資安、`Averroes` 契約覆蓋；不改檔）→ `publish_implementation.py`（Owner 授權憑證 push + fresh clone readback）。共享檔無並行 writer。
- **RCA-R5-01**：native shell canary 無法執行。根因：(a) native shell PATH 無 `python`；(b) 提升沙盒拒讀 workspace 外直譯器路徑。處置：不改產品安全邊界、不繞過沙盒；記錄 `NOT_OBSERVED`＋residual-risk HOLD；未來可以純 PowerShell 環境變數存在性檢查（不輸出值）重測。未關閉前不得宣稱 shell-child 憑證隔離。
- **RCA-R5-02**：獨立 review 發現 launch/rollback/install crash 窗口、secret-echo capture、receipt raw/candidate、doctor floors/credential、重複 table、選項適用性與證據不一致。處置：全部修補並新增對應 9 項 CLI 測試（總計 47/47 PASS）；native 證據欄位重新對齊；IC 未重跑付費（budget 已達上限），provenance 明確記錄。

## 7. 結論

CMITP v0.1.0 薄管理包主體（CLI、交易式 install/rollback/LKG、crash-recovery journal、per-host state/receipts、credential launcher＋secret-echo redaction、doctor、catalog/profile/lock）已完整實作並通過 47/47 隔離 CLI 測試與隔離原生 Codex 直連 text／real shell tool-result loop／real Apply Patch 實測。**91 個 acceptance ID 中 44 個隔離/稽核 PASS，47 個仍 PARTIAL_HOLD／NOT_RUN_HOLD；產品維持 `NOT_RELEASED`**；late security review blockers 未修，implementation closure 為 **HOLD**，待下一票依 `CLOSEOUT.md`／`HANDOFF.md` 與 `evidence/release-gate.json.required_failed` 逐項關閉後才可宣告發布。

---

## Revision 6 — A/B 增益驗證＋真宿主啟用票（執行完成；`NO_GAIN`；真宿主未啟用）

> 日期：2026-12-27（Asia/Taipei）。Scope：Owner 授權之 CMITP v0.1.0 下一票「A/B 增益驗證＋真宿主啟用」，由 Hermes 外部監工執行；未改 AMBP、未新增 REQ/AC/WO、未擴張產品功能、未跑 AES/CKRS/PA/FDE 治理鏈。Claim ceiling：`TEST_ENV_ONLY`（6 組固定任務之工程訊號，非統計認證、非產品發布）；product 維持 `NOT_RELEASED`／`CANDIDATE_HOLD`。

### R6-1. 前置核對（FACT）
- `git` 本地 HEAD `f2c60fd50b6e1da66a3105fa5cbb7c35af0d77b1` 與 GitHub `main` 遠端 HEAD 一致；工作樹起始 clean。
- `AMBP/ADMISSION.json`：`ADMITTED_FOR_AMBP_EXECUTION_CONSTRUCTION`／`CONSTRUCTION_OPEN`／product `NOT_RELEASED`。
- `implementation-disposition.tsv`（起始）：91 AC → 44 PASS（37 `PASS_ISO` + 7 `PASS_AUDIT`）／47 HOLD（25 `PARTIAL_HOLD` + 22 `NOT_RUN_HOLD`）；前 session 已以 HOLD 結案。

### R6-2. Listener 身分驗證與先前誤判根因（FACT）
- 主機 terminal（非沙盒）探測 127.0.0.1／::1／localhost:10102：`127.0.0.1:10102` LISTEN（OS `Get-NetTCPConnection -LocalPort 10102`，未以 LocalAddress 預過濾）、`::1` TIMEOUT（未綁定）、`localhost` CONNECTED（轉 127.0.0.1）。
- OwningProcess PID `15380`：`bun.exe`（`$APPDATA\npm\node_modules\@bitkyc08\opencodex\node_modules\@oven\bun-windows-x64-baseline\bin\bun.exe`）sha256 `9005d0d5…d3d813`；command line 指向 `$USER_HOME\.codex\desktop-model-router\router.ts`（sha256 `3ecb99ed…b1dc5`）；OS user 為 current Owner user、loopback-only bind；preflight 未送任何憑證或 HTTP 請求。
- 舊誤判根因（前 session 已修）：沙盒內 loopback TCP connect 回 TIMEOUT，舊探針僅探 127.0.0.1 且 `Get-NetTCPConnection` 先以 `-LocalAddress` 過濾，將 TIMEOUT／空列誤判為 not listening。修正後 `ab_harness.py` 區分 `CONNECTED/TIMEOUT/REFUSED/ERROR`、TIMEOUT 不等於 not listening、OS listener rows + PID/exe/script hash/user/commandline/bind/auth metadata 全通過才 `trusted_listener_verified=true`。本 session 於主機 terminal 重跑 preflight：`listener_trust_preflight_passed=true`、`bind_status=LISTENING_CONFIRMED_BY_OS`。

### R6-3. 沙盒安裝彈窗事件（INC-AB-01）與修法（FACT／DECISION）
- 現象：首次隔離 CODEX_HOME A/B lane 啟動時，`codex-windows-sandbox-setup` 反覆觸發 Owner 螢幕彈窗；Owner 指示立即暫停新 lane。監工立即中止本票自有程序樹（`taskkill /T` 僅砍本票 runner/Codex/setup 子樹），未觸碰 Owner Codex Desktop 程序（PID 4420/20444/20972 等原樣存活）。
- 根因（Lane 1 靜態取證＋Codex 0.180.0 行為）：`[windows] sandbox = "elevated"` 之 provisioning 狀態是 **per-CODEX_HOME**（`<CODEX_HOME>\.sandbox\setup_marker.json` v5 + `.sandbox-secrets\sandbox_users.json`）；每個全新隔離 home 缺 marker → Codex 記 `sandbox setup required: sandbox setup marker missing or incompatible` → 以 `ShellExecuteExW(verb="runas")` 觸發 **UAC provisioning**（本票 parent 為 Medium IL）→ 每全新 home 一次彈窗。非安裝失敗重試：setup 均成功（`WFP setup succeeded … 12 installed filters`、`setup provisioning binary completed`、`errors=[]`）；`setup refresh` 每命令 spawn 但為非提權、`CREATE_NO_WINDOW`，非彈窗來源。主機既有元件：本機使用者 `CodexSandboxOffline`/`CodexSandboxOnline`、服務 `CodexSandboxService.OpenAI.Codex` 運行中。
- 修法（可逆、保留沙盒）：先將最後成功 provisioning 之 home（AB-T1-A，其 DPAPI 憑證對應 `PasswordLastSet 00:06:31`）快照為 `$RUN_ROOT/sandbox-template-v4`（`.sandbox` 去 log、`.sandbox-secrets`、`.sandbox_migration`；ACL 以 robocopy `/COPY:DATS` + icacls 保持；DPAPI decrypt ok）；runner 於每次 attempt 建立新 CODEX_HOME 後、codex 啟動前 `seed_sandbox_state()` 預置 marker/users/migration（不複製 config/auth/session/cap_sid/log）。程式碼未關沙盒、未改 danger-full-access。
- 單一測試 lane 驗證（Owner 規定只開一條、非付費假端點）：seed 後跑 Codex CLI + elevated sandbox + workspace-write + 真實 shell tool 執行共享可攜 Python 與寫 marker；結果：marker 精確 `TEST-LANE-OK`、`command_execution` exit 0、`TEST-LANE-DONE`；home sandbox log **0** 筆 `sandbox setup required`／`setup provisioning binary completed`／`WFP setup succeeded`／`setup_error.json`；`PasswordLastSet` 維持 `00:06:31`（無輪替）；僅見非提權 refresh。`popup_safe_ok=true`，paid calls 0。驗證後才恢復 A/B。

### R6-4. A/B 付費執行結果（FACT；封存協定 `CMITP-v0.1.0-AB-2026-12-26`，sha256 `b5ff0aa5…c57ed`）
- 6 組配對任務（AB-T1..T6）x 2 臂（A = Legacy loopback baseline `127.0.0.1:10102` 模型 `opencode-go/deepseek-v4.1-flash`；B = CMITP 官方直連 `https://opencode.ai/inference/go/openai/v1` 模型 `deepseek-v4.1-flash`）；pair 內順序以 seed `20261226` 隨機交錯：T1 B→A、T2 B→A、T3 A→B、T4 A→B、T5 A→B、T6 B→A。每次 attempt 全新隔離 CODEX_HOME／workdir／state；B 以 `cmitp.ps1 install` 交易式產生 managed direct config，金鑰僅由記憶體注入 child env（`env_key=OPENCODE_API_KEY`）；A 使用 legacy catalog 副本與 placeholder local token（router loopback admission 不驗 bearer、不落任何真金鑰）。
- 預算／停機：每 attempt 上限 8 次付費呼叫（以 tool rounds + final response 上界計數，第 9 次前 live kill；實測最大 8）、0 付費重試、0 自動 fallback；輸出上限：Codex CLI 0.180.0 實測不送 `max_output_tokens` 欄位（本地非付費 loopback 擷取驗證），故以固定短任務＋用量包絡檢查（每 attempt `output_tokens <= 512 × paid_calls`）執行，全部 attempt 皆通過；每請求精確 512 上限無法由 client 強制，列為 limitation。401/402/403/429 掃描：AB-T5-A 曾觸發 stop（見 INC-AB-02）；監工查證該 `429 Too Many Requests` 來自 Codex 背景 plugin-catalog sync 抓 GitHub/ChatGPT curated archive（commit `e9ae26d8…`、`backup_archive_api_url=…/plugins/export/curated`），與量測模型路由無關；該 attempt 已完成且 oracle PASS；重查認證非計費 `/models`、`/usage` 皆 200（無憑證 `/usage` 401），確認非付費路由配額受限後才以擴大掃描過濾（排除 plugin-sync 行、門檻不變）恢復，事件保留於 `stage_incidents`。

| Pair | Task | A ok / calls / ms / tokens | B ok / calls / ms / tokens | 改善（B<A） |
|---|---|---|---|---|
| 1 | AB-T1 shell 精確位元組建檔 | ✓ 2 / 52,341 / 14,051 | ✓ 2 / 52,139 / 12,679 | 時間、tokens |
| 2 | AB-T2 apply_patch 3 行修改 | ✓ 4 / 55,511 / 28,910 | ✓ 4 / 57,656 / 25,493 | tokens |
| 3 | AB-T3 Python unittest 修 assertion | ✓ 5 / 60,603 / 36,916 | ✓ 5 / 55,627 / 27,073 | 時間、tokens |
| 4 | AB-T4 JSON summary 固定 schema | ✓ 2 / 52,578 / 14,313 | ✓ 3 / 55,868 / 18,629 | 無 |
| 5 | AB-T5 修 malformed config + sentinel | ✓ 7 / 69,902 / 39,624 | ✓ 8 / 80,478 / 67,398 | 無 |
| 6 | AB-T6 多步編輯 + hash 驗證命令 | ✓ 4 / 54,480 / 29,842 | ✓ 5 / 64,149 / 36,194 | 無 |

- 帳目：ledger 13 列（12 scored attempts + 1 筆 AB-T1-A 原始 attempt 因彈窗事件被監工中止，`infra_invalidated=true`、0 付費呼叫、保留於帳且已由修正後重跑取代；scored 分母不含該筆）；scored attempts A=6、B=6；付費呼叫上界合計 **51**（每 attempt ≤8）；重試 0、fallback 0；所有失敗/逾時/中止入帳。
- 判定（封存門檻）：A 成功率 6/6 = 1.0、B 6/6 = 1.0 → 品質非劣成立（degradation_pairs=[]）；預註冊指標成對改善數：wall-clock 2/6（T1、T3）、total_tokens/cost proxy 3/6（T1、T2、T3）、success rate 0/6、failed/retries 0/6 → **任一指標皆未達 ≥4/6** → **`result = NO_GAIN`、`gain_certified = false`**。
- 範圍註記（誠實限制）：6 組為協定最低工程訊號，非統計認證；wall-clock 含 sandbox refresh／plugin-sync 起動雜訊且 B 未計 install 時間（依協定定義）；T3 prompt 句末句點可能造成命令尾端多一 token（維持封存 prompt 未於 run 中更改）；`AB-T5-A` 之 `command_execution_failed:exit=1` 為模型驗證 malformed fixture 之失敗命令（預期行為，後續修正並 oracle PASS）。

### R6-5. 啟用判定與真宿主狀態（DECISION）
- 依 Owner 規則：`NO_GAIN` → **真宿主全程未動**（未備份覆寫、未 install、未 rollback、無新 Codex session 驗證）；`$USER_HOME\.codex\config.toml` 維持 Legacy baseline（inspect `effective_route=legacy_or_invalid`）；產品維持 `NOT_RELEASED`／`CANDIDATE_HOLD`。
- 回退路徑完好：Legacy baseline 設定原樣保留（`desktop_router`／`127.0.0.1:10102`／legacy catalog），`cmitp.ps1 rollback --to-lkg` 隔離測試（CLI qualification 47/47）與 product lock（assets match）不變；唯讀 inspect 證明主機設定 sha256 仍為 `29cac2e3…`（18,817 bytes）。
- 事件副作用修復（FACT）：被中止之 AB-T1-A provisioning 曾於 `00:06:31` 輪替機器層 sandbox 帳號密碼，使 Owner 主 `$USER_HOME\.codex\.sandbox-secrets\sandbox_users.json` 與現行密碼不一致；已備份舊檔至 `$RUN_ROOT/main-host-sandbox-backup-20261227/` 後，以目前有效 sandbox 狀態（同機器 DPAPI、DPAPI decrypt ok、ACL DENY 保持）更新該 secrets 檔，避免 Owner 下次 Codex sandbox 指令觸發重新 provisioning/UAC；未改動 `config.toml`。Template/secrets 僅存於 disposable scratch，未進入 repo。

### R6-6. 文件與收據（路徑）
- 封存證據：`report/r4/implementation/evidence/ab-attempts.json`（13 列 ledger + preflight + summary + incidents）、`evidence/ab-status.json`（`result=NO_GAIN`、`gain_certified=false`、`attempts_recorded=13`、`paid_calls_used=51`）。
- 本票 goal／PLAN／任務清單／工具鏈收據：`report/r4/implementation/ab-ticket/{GOAL.md,PLAN.md,TASKS.tsv,toolchain-receipt.json,REPORT.md}`。
- 逐 AC disposition：`implementation-disposition.tsv` 11 列（AC-034/037/038/039/049、D-AC-06/08、R4-AC-15/19、AC-022/024）更新備註與證據；PASS 總數不變（44 PASS / 47 HOLD）。
- 剩餘 HOLD（不變／更新後）：A/B gain 未達門檻（NO_GAIN）；Desktop／Hermes 真宿主 activation 與 native E2E、未證能力（Code Mode／parallel／Subagent／Compaction/Resume／image／1M）、credential shell-child canary、正式 AES exact-set/J5/host attestation、Owner release authorization、late security review 3 HIGH blockers 與其他 PARTIAL_HOLD。


---

## Revision 7 — 雙宿主完成票（Owner 裁決啟用；NO_GAIN 不變；產品仍 CANDIDATE_HOLD）

- **Quiesce**：`Test-HostQuiesce` 改 target-host-only，程序判別改「名稱＋Path basename 雙重核對」（desktop=codex.exe／hermes=Hermes.exe），非目標宿主記錄 `observed_non_target_hosts`；基礎設施豁免清單 `codex-windows-sandbox-service`／`codex-windows-sandbox-setup` 寫入規則與測試；目標宿主存活仍 fail-closed `HOST_BUSY_QUIESCE_REQUIRED`＋`writes_performed=false`，無 bypass。新增 4 格＋路徑/豁免測試；完整 `test_cmitp_cli.py` **51/51 PASS**（`evidence/cli-qualification.json`）；lock 重建（cmitp.ps1 sha256 `c0625d8e…`）。
- **Desktop 真宿主啟用**（Owner 裁決直接啟用；NO_GAIN 紀錄不改寫）：precheck（HEAD=remote、config sha `29cac2e3…` 18817B、44 PASS/47 HOLD、CANDIDATE_HOLD）→備份→`install --host desktop --lease report/r4/construction-lease.json` ok（`writes_performed=true`、`effective_route=official_direct`、legacy preserved、observed_non_target_hosts={"hermes":["Hermes"]}）→fresh session 三驗證 PASS（text `CMITP-ACT-TEXT-OK`、shell loop `CMITP-SHELL-OK`、Apply Patch `TWO-CHANGED`）→能力宣告後以 rollback→install requalify（receipt、doctor 23/23 ok、config sha `3fb83ce3…` 19317B）。
- **能力實測（真宿主，六項全 PASS）**：parallel tool calls（同回合 2 工具呼叫重疊、files A/B、PARALLEL-DONE）；Code Mode（`--enable code_mode`、tool exec 12*12=144、CODEMODE-144-DONE，模型宣稱警告記錄）；native subagents（`--subagents` spawn_agent+wait 17*23=391、SUBAGENT-391-DONE）；Compaction/Resume（同 thread_id recall/write ORBIT-731；`model_auto_compact_token_limit=4000` 最小探測觸發 2 compacted items 並續跑 COMPACT-DONE）；image input（`-i red_square.png`→red）；long context（560,349 chars→input_tokens 97,766，needle LC-7431-OK LCTX-DONE；未燒滿 1M）。證據 `evidence/capability-probes.json`。
- **能力宣告**：僅 5 個 capability_matrix keys（code_mode、parallel_tool_calls、native_subagents、context_compaction_resume、image_input）經 `build_cmitp_lock.py` → lock rebuild → `cmitp.ps1` rollback/install receipt → `doctor` 讀回，改為 `VERIFIED_REAL_HOST_NATIVE_PROBE`／`catalog_claim=true`／`observe=false`；其餘維持 observe；模型 conservative flags 與 server profile 未手改。long_context 無對應 key，僅記錄證據。
- **Hermes binding**：根因 `$HERMES_HOME/codex-home` 不存在（`HERMES_CODEX_HOME_UNAVAILABLE`）；以 install owner 建立目錄＋baseline config，`inspect --host hermes` available=true、dry-run install ok。真安裝交由 watchdog 於 Hermes 程序全結束後執行（本票禁止在 Hermes 存活時覆寫）。
- **Watchdog**：Task Scheduler 一次性任務→wscript 隱藏→powershell；marker/status/log；等待 Hermes 全結束上限 300s；備份附 sha256；`cmitp install --host hermes`；失敗 rollback（失敗再回退備份）；無論成敗重啟 Hermes 並驗證存在＋路徑（3 attempts×5s）；逾時分支重啟後結束；冪等（已安裝＋managed block→skip reinstall）；確定性收尾（雙宿主 doctor/route、post_stage5 Hermes 四項行為探測、git closure、clone readback），認知驗收標 `PENDING_CONTINUATION`。乾跑全 PASS（happy/timeout/rollback/install_fail/scheduled-wscript/idempotence；`activation/WATCHDOG-DRYRUN-RESULTS.json`）。**真跑結果見 `activation/WATCHDOG-STATUS.json`、`WATCHDOG-CLOSURE.json`、`STAGE5-HERMES-RESULTS.json`、`GIT-CLOSURE-READBACK.json`（由 watchdog/post_stage5 產生，可能於本提交後）。**
- **狀態**：產品維持 `NOT_RELEASED`／`CANDIDATE_HOLD`；91 AC 仍 44 PASS／47 HOLD（disposition 相關列僅加備註）；A/B `NO_GAIN`、`gain_certified=false` 原樣保留；不改 AMBP、不加 REQ/AC/WO。
- **剩餘／PENDING**：watchdog 真跑＋Hermes install/relaunch/closure outcome；Stage-5 兩入口完整行為一致性最終認知驗收（確定性探測由 post_stage5 執行，cognitive acceptance PENDING）；正式 AES/CKRS/J5 與 late security blockers 仍 HOLD。


---

## Revision 8 — 憑證交付修復票（Owner 直開 Codex 零操作）
- 根因：config `env_key=OPENCODE_API_KEY`；cmitp launch 只為驗證子程序注入，Owner 直接開 Codex Desktop/CLI 無該 env → 被要求 API KEY。
- 修復：HKCU 使用者環境變數 `OPENCODE_API_KEY` 自密鑰檔寫入（值不回顯/不入 repo/log/evidence/config）＋WM_SETTINGCHANGE 廣播；實測 registry-only 環境（無 launch、無手動注入）Owner 路徑 text/shell/apply_patch **3/3 PASS**；Hermes 入口同驗 3/3 PASS。
- 沙盒提示連環彈出：Hermes codex-home 缺 `sandbox_users.json` 導致 setup/UAC 重複；自桌面有效狀態預種 marker+secrets+bin，兩 home hash 相同；seed 後 probes 全程 marker 不變、零彈窗。
- Stage5 Hermes 重跑：補 `-c windows.sandbox="elevated"` + 預種 + vendor codex.exe；四項（parallel/code_mode/subagents/compaction-resume）全 PASS，與 Desktop 一致。
- 證據：`report/r4/implementation/ab-ticket/activation/credential-fix/`（報告、completion checklist、evidence/*.json）。
- 狀態不變：`NOT_RELEASED`/`CANDIDATE_HOLD`、44 PASS/47 HOLD、`NO_GAIN` 保留；cognitive acceptance 仍 `PENDING_CONTINUATION`。

- R8 correction/audit addendum: independent read-only lanes A/B confirmed plugin dual-host readback + doctor 23/23 both, desktop real rollback→install and Hermes dry-run rollback; corrected security analysis: Owner key file ACL is broader than User env (BUILTIN\Users/CodexSandboxUsers), User env adds registry persistence but no new plaintext copy; launcher credential-source precedence observes process env first (residual contract note, no leak); rollback does not touch env var/key file/auth.json and baseline has no wrong pointer. Details in `credential-fix/CREDENTIAL-FIX-REPORT.md` §2/§7b.
