# CMITP v0.1.0 — Codex Model Integration & Tuning Pack（薄管理包）

> **FACT**：本目錄是 CMITP v0.1.0 的產品實作樹（thin management pack），對應 AMBP R4 `report/r4/blueprint/04-implementation-verification.md` 與 `report/r4/acceptance/cli-interface.tsv`。
> **DECISION／邊界**：`product_release_state` 維持 `NOT_RELEASED`；本產品不等於已通過 Desktop/Hermes 真宿主 Native E2E、A/B gain、正式 J5 或產品發布。
> **不新增常駐 runtime／gateway／proxy／model router／secret vault／Codex fork**；不修改 AES 核心。CMITP 只是本地、間歇啟動、單一 writer 的薄控制器。

## 1. 身分與正式路線

- Product：`CMITP — Codex Model Integration & Tuning Pack` `v0.1.0`（ machine prefix `cmitp`）
- 唯一正式 route：Codex → OpenCode Go 官方 Responses 直連 `https://opencode.ai/inference/go/openai/v1`（`wire_api=responses`、`env_key=OPENCODE_API_KEY`）→ `deepseek-v4.1-flash`（canonical alias `deepseek/deepseek-v4.1-flash-1214`，狀態 `DOCUMENTED_ALIAS`）
- Legacy `desktop_router`／`opencode_go`（`/zen/go/v1`）只作既有 baseline A／Owner 手動 fallback；不由 direct profile 選用，無自動 fallback。
- 第二供應 profile：`vercel-token-pass`（`base_url=https://ai-gateway.vercel.sh/codex/v1`、`wire_api=responses`、`env_key=AI_GATEWAY_API_KEY`、model `deepseek/deepseek-v4.1-flash-1214`、profile 檔 `$CODEX_HOME/vercel-token-pass.config.toml`、catalog `config/vercel-models.json`）。預設 root `model_provider` 維持 `opencode-go`；Desktop 分流採分支 B（Desktop 預設仍 Go，Vercel 只供 CLI／Hermes lane 新 session 以 `--profile vercel-token-pass` 選用）。
- 未證能力保持 `UNVERIFIED_PENDING`（`false/null/observe`）；metadata、單次 HTTP emission、catalog boolean 均不得升格為已證能力。

## 2. 產品樹

```text
CMITP/
  README.md                           本檔
  VERSION                             0.1.0
  cmitp.lock.json                     版本鎖：route、version floors、檔案 SHA-256、capability matrix、credential policy、依賴閉包
  config/
    models.json                       自有隔離 Catalog（只含 deepseek-v4.1-flash；保守能力欄位）
    vercel-models.json                第二供應派生 Catalog（deepseek/deepseek-v4.1-flash-1214；VT-04 定版宣告）
    deepseek-go.config.toml           managed block 模板（provider + cmitp-direct profile）
  scripts/
    cmitp.ps1                         CLI／交易式控制器／受控 credential launcher（Windows PowerShell 5.1+）
  tests/qualification/
    test_cmitp_cli.py                 82 項 CLI／交易／衝突／LKG／crash-recovery／launch-hardening／canary／Vercel profile／audit-hardening 測試
    credential_canary.py              只輸出布林與長度的憑證 canary 子程序
    probe_native_direct.py            隔離 CODEX_HOME 原生 Codex 官方直連 qualification harness
    probe_official_preflight.py       非計費官方 /models、/usage preflight
    ab_harness.py                     已封存 A/B protocol 與 Legacy listener trust preflight（fail-closed HOLD）
    probe_vercel_token_pass.py        VT-04 Vercel Q1–Q8 資格測試 harness（隔離 CODEX_HOME）
    release_gate.py                   合取式 release gate 計算（永遠輸出真實 NOT_RELEASED 狀態）
  QUALIFICATION                      report evidence/qualification under workspace `qualification/vercel-2026-12-29/`
  tools/ccusage                      pinned read-only ccusage 20.1.5 sidecar（workspace root; VERSION.json fingerprints）
```

## 3. CLI 契約

入口：`powershell.exe -NoProfile -ExecutionPolicy Bypass -File CMITP/scripts/cmitp.ps1 <command> --host <auto|desktop|hermes> [options]`

| Command | Required | Optional | Writes | 主要輸出 | Exit codes |
|---|---|---|---|---|---|
| `inspect` | `--host` | `--json` | **none（唯讀零寫入）** | 遮罩 host binding／config／route／product 摘要；`--json` 時輸出 `CMITPCLIEnvelope` | 0/2/3 |
| `plan` | `--host` | `--scope <path>`、`--json` | **none（唯讀零寫入）** | 遮罩 root key diff、managed block 預覽、影響範圍、preserved-surface digest | 0/2/3/4 |
| `install` | `--host` | `--lease <path>`、`--dry-run`、`--json` | 只改 managed config 欄位、state、receipts、journal；**不建立含 secret 的原始檔備份** | 交易結果、route readback、receipt、`no_op` | 0/2/3/4/5 |
| `doctor` | `--host` | `--json`、`--quota`、`--usage` | **none（唯讀零寫入）** | 版本地板、lock/asset drift、managed block、direct route、Vercel provider/profile、catalog、state/receipt、capability；`--quota` 讀 Go 三窗＋Vercel credits（80% 告警）；`--usage` 呼叫釘版 ccusage 報表 | 0/2/3/10（10=quota 80% warn） |
| `rollback` | `--host` | `--to-lkg`、`--json` | 只移除 managed block 並還原 managed root keys；保留非管理欄位與外部修改 | LKG 還原、preserved-surface readback、receipt | 0/2/3/4/5 |
| `launch` | `--host` + `-- <child-program> [args...]` | `--provider opencode-go|vercel-token-pass`、`--json` | state/receipts/attribution ledger；`--json` 時另存 child stdout/stderr capture | 無 `--json`：child stdout/stderr 直通、exit code 直通；有 `--json`：`CMITPCLIEnvelope`；`--provider vercel-token-pass` 必須配 child `--profile vercel-token-pass`（不匹配 pre-launch fail-closed） | 0/2/3/4/5（或 child exit） |

- JSON envelope schema：`report/r4/acceptance/cli-json-envelope.schema.json`（`schema_version=1`、`kind=CMITPCLIEnvelope`）。
- `inspect`/`plan`/`doctor` 嚴格零寫入：不建立 state 目錄、不寫 receipt；其 stdout envelope 本身即唯讀 readback。
- `install`/`rollback`/`launch` 的 persisted receipt 符合 `report/r4/acceptance/receipt-contract.tsv` 的 `CMITPReceiptV2`（22 欄位，`schema_version=2`、`claims=TEST_ENV_ONLY`）。
- 環境覆寫（供 Owner 測試／隔離）：`CMITP_STATE_ROOT`（預設 `%LOCALAPPDATA%/CMITP`）、`CMITP_PRODUCT_ROOT`（預設產品樹）、`CMITP_KEYSTORE_FILE`（Vercel 單一密鑰檔；Vercel profile 啟用時 doctor/launch 需要）、`CMITP_QUIESCE_ACK=1`（僅供隔離測試 attestation；真實宿主仍需 quiesce）。

## 4. 交易與保留面

- 管理欄位：root keys `model`、`model_provider`、`model_catalog_json`、`model_reasoning_effort`；marked managed block 內的 `[model_providers.opencode-go]`、`[model_providers.vercel-token-pass]`、`[profiles.cmitp-direct]`；以及 CMITP 生成檔 `$CODEX_HOME/vercel-token-pass.config.toml`（既有外來檔衝突 fail-closed；rollback 保留該檔但不選用）。
- 非管理欄位全部以原文保留（MCP、plugins、marketplaces、projects、skills、computer_use、desktop、features、hooks、notify、shell_environment_policy、windows、auth.json、其他 provider/model、sessions、approval_policy、sandbox_mode、Legacy provider blocks）。
- `install` 流程：鎖（per-host `state/<host>/cmitp.lock`）→ lease 驗證 → host/version floor 檢查 → asset drift 檢查 → 凍結 baseline（只存 managed root raw lines、digests 與非秘密欄位；不存原始 config 備份）→ candidate TOML → atomic write（同目錄 temp + `File.Replace`）→ readback（hash、route、preserved-surface digest）→ state/receipt 提交。失敗即不套用；readback 失敗自動還原原內容並回 exit 5。
- 衝突 fail-closed：state 鎖被佔用（4）、managed block 或 managed root key 被外部修改（4）、既有 root `profile`（4）、host quiesce 未確認（4）、lease 無效（3）、資產 drift／host 不支援（3）。
- `rollback --to-lkg`：只還原 managed fields；block 被外部修改或 managed root keys 被外部改動即 conflict 不覆寫；非管理外部修改自動保留。
- **Crash／中斷復原**：install 在改寫 config 前先持久化 non-secret baseline `lkg.json` 與 `journal-<run>.json`（`operation=install`，含 input/candidate SHA-256、catalog、lock digest）；rollback 在改寫 config 前先寫 `operation=rollback` journal。下一輪 `install`／`rollback` 會偵測未完成 journal：config 已等於 candidate 即確定性完成 commit／回復 baseline；config 仍等於 input 即標記 `ABORTED_NO_EFFECT`；未知狀態 exit 5 `ORPHAN_TRANSACTION_UNKNOWN_STATE`。`receipt.candidate_sha256` 為 canonical product tree digest（不是單一 lock hash）；`raw_evidence` 指向獨立 journal／capture，不自指 receipt。
- 每個 host 的 state／receipts 完全分離：`state/<host>/{current.json,lkg.json,journal-*.json,cmitp.lock}`、`receipts/<host>/{install,rollback,launch}-receipt.json`、`releases/<host>-0.1.0.json`；`backups/` 永久保持空（不建立 raw secret backup）。

## 5. Credential boundary（launcher）

- `launch` 只在記憶體讀取金鑰：來源為已注入的 process env `OPENCODE_API_KEY`，或 Owner-controlled 檔案路徑 env `CMITP_OPENCODE_KEY_FILE`（第一個非空行 trim；長度 < 16 視為無效）。
- 若 child stdout/stderr 意外回顯金鑰，launcher 在寫 capture 前以實際 secret 精確比對並替換為 `<REDACTED>`，回 exit 5 `SECRET_ECHO_REDACTED`，不落盤原始值；launch child 受 lease 600 秒 timeout 界限。
- 只把金鑰注入 **直接 child process 的最小環境**（系統必要 allowlist + `CODEX_HOME` + `OPENCODE_API_KEY`；清除 `OPENAI_API_KEY`、`OPENCODE_GO_API_KEY`、`ANTHROPIC_API_KEY`、`GITHUB_TOKEN`、`GH_TOKEN` 等 ambient 憑證）。金鑰永不寫入 config、argv、log、receipt、state、journal 或 backup。
- 缺來源／不可讀／太短 → exit 3 `CREDENTIAL_SOURCE_MISSING`（不啟動 child、不寫 launch receipt）；child 非零 → `--json` 回 exit 5 envelope `ok=false`；無 `--json` 直通 child exit code。
- 實測：`test_cmitp_cli.py` 的 sentinel canary 驗證直接 child 得到唯一 `OPENCODE_API_KEY`、無 ambient 憑證，state/receipts/captures 掃描 0 命中。
- Vercel 專用 key／監控 key 收斂於單一 `cmitp-keys.env`（ACL 僅本人），以 `CMITP_KEYSTORE_FILE` 指定；`AI_GATEWAY_API_KEY` 只注入 Vercel provider child，`VERCEL_GATEWAY_MONITOR_KEY` 只供 doctor `--quota` 讀 `/v1/credits`，等值或誤用之負測 fail-closed（`MONITOR_KEY_FORBIDDEN_FOR_INFERENCE`）。
- **OPEN HOLD／residual risk**：原生 Codex shell tool 子程序是否繼承 `OPENCODE_API_KEY` 在本次 session 為 `NOT_OBSERVED`（原生命中 sandbox 阻擋了探針直譯器路徑）；`credential_grandchild_isolation` 保持 `UNVERIFIED_PENDING observe`，需 Owner 安全審查（R4-REQ-22），不得宣稱已隔離。

## 6. Capability matrix（節錄；完整見 `cmitp.lock.json`）

| Capability | Status | Catalog claim |
|---|---|---|
| `install_rollback_lkg_cli` | `VERIFIED_ISOLATED_TEMP_HOME`（82/82 CLI cases） | false |
| `version_floor_drift_fail_closed` | `VERIFIED_ISOLATED_TEST` | false |
| `official_responses_direct` | `VERIFIED_HTTP_AND_ISOLATED_NATIVE_CLI` | true |
| `native_text_direct` | `VERIFIED_ISOLATED_NATIVE_CLI` | true |
| `native_tool_result_loop` | `VERIFIED_ISOLATED_NATIVE_CLI_REAL_SHELL_COMMAND`（real `proof.txt` 內容精確、command exit 0） | true |
| `apply_patch_freeform` | `VERIFIED_ISOLATED_NATIVE_CLI_REAL_FILE_EDIT`（real `file_change` completed、`patched.txt` 內容精確） | true |
| `credential_launcher_direct_child` | `VERIFIED_ISOLATED_CANARY` | false |
| `credential_grandchild_isolation` | `UNVERIFIED_PENDING`／`observe`（NOT_OBSERVED，residual-risk HOLD） | false |
| `code_mode`、`parallel_tool_calls`、`native_subagents`、`context_compaction_resume`、`image_input` | `UNVERIFIED_PENDING`／`observe` | false |
| `desktop_store_native_e2e`、`hermes_native_e2e` | `UNVERIFIED_PENDING`（真宿主 NOT_RUN／UNAVAILABLE） | false |
| `ab_engineering_gain` | `UNVERIFIED_PENDING`（`HOLD_NO_GAIN`；listener trust preflight 已修正並 PASS（PID 15380；A/B 未執行）） | false |

Catalog 保守欄位：`supports_parallel_tool_calls=false`、`supports_image_detail_original=false`、`input_modalities=["text"]`、`supports_search_tool=false`；`context_window=1000000`、`max_context_window=1000000`、`auto_compact_token_limit=900000`（來自官方 metadata；非完整長上下文 oracle）。Catalog drift 由 `doctor` fail-closed 並要求重新資格化，LKG rollback 仍可用。

## 7. 驗證方式（Owner 可重播）

```powershell
# 1) lock 重建（修改產品檔後）
python -B scripts\build_cmitp_lock.py

# 2) 82 項 CLI／交易／衝突／LKG／crash-recovery／launch-hardening／canary 測試（隔離 temp；不需網路）
python -B CMITP\tests\qualification\test_cmitp_cli.py --out report\r4\implementation\evidence\cli-qualification.json

# 3) 非計費官方 preflight（/models、/usage；Owner 提供金鑰檔路徑參數，不落盤）
python -B CMITP\tests\qualification\probe_official_preflight.py --key-file <owner-key-file> --out report\r4\implementation\evidence\official-direct-preflight.json

# 4) 隔離原生 Codex 直連 qualification（會產生 Owner 授權的付費呼叫；遵守 lease 上限）
python -B CMITP\tests\qualification\probe_native_direct.py --out report\r4\implementation\evidence\native-direct-qualification.json --key-file <owner-key-file>

# 5) A/B protocol／listener trust preflight（HOLD；不呼叫模型、不送 auth）
python -B CMITP\tests\qualification\ab_harness.py preflight

# 6) 合取式 release gate（輸出真實 NOT_RELEASED 狀態）
python -B CMITP\tests\qualification\release_gate.py

# 7) 雙池額度／ccusage 用量（唯讀；需 Owner 環境 CMITP_KEYSTORE_FILE 與 Go key 來源）
powershell.exe -NoProfile -ExecutionPolicy Bypass -File CMITP\scripts\cmitp.ps1 doctor --host <host> --quota --usage --json

# 8) Vercel Token Pass Q1–Q8 資格測試（隔離 CODEX_HOME；會產生 Token Pass 用量）
python -B CMITP\tests\qualification\probe_vercel_token_pass.py --keystore-file <owner-keystore-file> --out-dir qualification\vercel-2026-12-29
```

## 8. Claim ceiling

- **已落地並實測**：CMITP thin management pack 全命令、交易式 install/rollback/LKG、per-host state/receipts、conflict/quiesce/drift/version-floor fail-closed、credential launcher direct-child canary、隔離 CODEX_HOME 原生 Codex official direct text＋real shell tool-result loop＋real Apply Patch file edit、非計費官方 preflight。
- **未跑／HOLD**：真實 Desktop Codex.app 宿主配置啟用與 native receipt（本 session 不改正在運行的宿主 config）、Hermes 真宿主綁定（install-state lock）、credential shell-child/grandchild 繼承實測（NOT_OBSERVED）、Code Mode／parallel／Subagent／Compaction/Resume／image、A/B gain（HOLD_NO_GAIN）、正式 J5/host attestation。
- **永不宣稱**：`NOT_RELEASED` 被描述為已發布；HTTP smoke／隔離 CLI／catalog boolean 被升格為 Desktop/Hermes Native E2E；Legacy Loopback 被選作 direct；任何 secret 值被輸出或落盤。


## 9. Vercel Token Pass profile（VT-01～VT-10，2026-12-29）

- 第二供應 provider／profile 已納入產品：`vercel-token-pass`、`vercel-token-pass.config.toml`、`config/vercel-models.json`；預設仍未切換（`opencode-go`）。
- VT-04 資格測試（隔離 `CODEX_HOME`；Q1–Q8 門檻凍結）：Q1 PASS（真 shell 迴圈、`model_provider=vercel-token-pass`）、Q2 PASS（5 個同回合平行工具呼叫）、Q3 FAIL→降級（Codex 0.180 對此 provider 不暴露 freeform `apply_patch` custom tool；shell 編輯可用；catalog `apply_patch_tool_type=null`）、Q4 FAIL→降級（`tool_mode=code_mode_only` 無 `exec` tool；不宣告 code_mode_only）、Q5 PASS（low/high/max reasoning tokens 21/22/58 分層可辨）、Q6 PASS（59 requests、max context 904,664 tokens、後半 cached/input 93.15%、miss 2/59、900k 附近自動壓縮後續跑）、Q7 PASS（4 個 `spawn_agent` 平行子代理、0 429）、Q8 上下文 PASS（286,251→537,421 input tokens 針尖回憶正確；429 窗撞牆未自然觸發→撞牆改人工確認降級）。完整報告：`qualification/vercel-2026-12-29/qualification-report.json`；摘要備份：`report/r4/implementation/evidence/vercel-token-pass/qualification-report.json`。
- 分流規則：`CMITP/ROUTING.md`。Desktop 分流判定分支 B：Desktop 預設留 Go 不動；Vercel 只由 CLI／Hermes lane 新 session 用 `--profile vercel-token-pass` 選用；進行中 session 永不中途換供應。
- 額度監控：`doctor --quota` 讀 Go `rolling/weekly/monthly` 與 Vercel `/v1/credits`（僅監控標準 key；80% 告警，exit 10；查詢失敗 exit 3 fail-closed）。ccusage 釘版 v20.1.5 置於 workspace `tools/ccusage/`（`VERSION.json` 指紋；`DO_NOT_TRACK=1 --offline --json`）。
- 已知落差：方案 C4 假設專用 key 讀 `/v1/credits` 回 403，實測回 200（讀取非推理；隔離仍以 code/監控 key 分離與 credits balance=0 雙保險）；Q8 429 未實測；Desktop 真宿主寫入依 quiesce 規則延後（branch B 殘餘）。
