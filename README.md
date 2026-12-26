# CMITP v0.1.0 — DeepSeek 1214 Native Tuning MVP

**R2 官方 OpenCode Go Responses 直連修正版**（研究基準日：2026-12-26）

> **狀態：`RESEARCH_AND_AMBP_CORRECTED / OFFICIAL RESPONSES TEXT+2-TOOL SMOKE VERIFIED / FULL NATIVE E2E & A-B NOT_RUN / BLUEPRINT DRAFT-HOLD`**  
> R2 已依 Owner 更正，把 **OpenCode Go 官方 Responses 直連** 列為唯一正式目標；Legacy 本機 Loopback 僅保留為既有 baseline A／Owner 手動 fallback。本 repo 是研究、工程評估、可編譯 AMBP Blueprint 與可重現證據，不是已實作或已驗收的 CMITP 軟體本體。

## 快速入口

- **唯一 canonical 研究報告（R2）：** [`run/research-report.md`](run/research-report.md)
- **R2 Delta 官方直連補充研究：** [`direct-revision/research-report.md`](direct-revision/research-report.md)
- **官方 direct 證據索引：** [`direct-revision/evidence/official-go-evidence.json`](direct-revision/evidence/official-go-evidence.json)
- **本地非計費 auth probe：** [`direct-revision/evidence/openai-go-auth-probe.json`](direct-revision/evidence/openai-go-auth-probe.json)
- **官方 Responses 直連 smoke：** [`direct-revision/evidence/official-responses-smoke.json`](direct-revision/evidence/official-responses-smoke.json)
- **AMBP Blueprint R2：** [`report/ambp-bundle/`](report/ambp-bundle/)
  - [`bundle.json`](report/ambp-bundle/bundle.json)
  - [`packs/01-intent-outcomes.md`](report/ambp-bundle/packs/01-intent-outcomes.md)
  - [`packs/02-domain-requirements.md`](report/ambp-bundle/packs/02-domain-requirements.md)
  - [`packs/03-architecture-contracts.md`](report/ambp-bundle/packs/03-architecture-contracts.md)
  - [`packs/04-implementation-verification.md`](report/ambp-bundle/packs/04-implementation-verification.md)
  - [`dag.tsv`](report/ambp-bundle/dag.tsv)
- **逐條追溯矩陣：** [`report/traceability.json`](report/traceability.json)
- **Plan / Tasks：** [`PLAN.md`](PLAN.md) · [`TASKS.md`](TASKS.md)
- **交叉裁決 R2：** [`run/cross-comparison.md`](run/cross-comparison.md)
- **驗證總表：** [`VERIFY.md`](VERIFY.md)

## R2 核心裁決

1. **正式路線唯一：** Codex → `https://opencode.ai/inference/go/openai/v1/responses` → OpenCode Go 官方 Gateway（Responses→native API translation）→ `deepseek-v4.1-flash`。
2. **Provider contract：** `[model_providers.opencode-go]`，name `OpenCode Go`、base_url `https://opencode.ai/inference/go/openai/v1`、env_key `OPENCODE_API_KEY`、wire_api `responses`；managed provider block 寫入 user `$CODEX_HOME/config.toml`。
3. **Legacy Loopback 角色：** 現行 `desktop_router`/OpenCodeX 已是可用 baseline A；只保留為 Owner 手動 fallback，禁止作為 direct profile 預設、正式目標或自動 fallback。
4. **官方 Go metadata 已補證：** public `/inference/go/v1/models` 200/42 models；`deepseek-v4.1-flash` = DeepSeek V4.1 Flash 1214、canonical `deepseek/deepseek-v4.1-flash-1214`、context 1,000,000、output 384,000、text+image input、tools+reasoning low/high/max、system_updates=true、effort_updates=false、recommended_api=chat-completions、base_url `/inference/go/openai/v1`。
5. **本地非計費 auth probe：** 以既有 key 在記憶體內做 `GET /inference/go/v1/models` 與 `/usage`，均 HTTP 200；DeepSeek 存在、usage 三窗口 status ok；secret 未記錄。
6. **Owner 授權官方 `/responses` smoke 已通過：** high 文字回 `OK`、`model=deepseek-v4.1-flash`、`billing_source=go`（50 tokens）；low 雙工具同 response 回 `ping`+`echo` 兩個 `function_call`（424 tokens）；response hash、usage 與 headers allowlist 已存。
7. **尚未跑的完整 E2E：** Desktop/Hermes native direct activation、完整 tool-result loop、Apply Patch/Code Mode/Subagent/Compaction/Resume、A/B gain 與正式 Assurance；在這些通過前 Blueprint 仍 `HOLD`，不得稱 direct 接入已完整驗收或「最佳」。

## AMBP R2 辨識

```text
mission_id      : cmitp-v0.1.0-ambp-research
revision        : 2026.12.26-cmitp-v010-r2-direct
base_ref        : R1 bundle digest e0260ac7…43bc15
scope_ref       : CMITP-MVP-BP-001/R2-DIRECT-ROUTE-DRAFT-HOLD
scope_state     : HOLD
requirements    : 46  (REQ-001..035 + D-REQ-01..11)
acceptance      : 61  (AC-001..049 + D-AC-01..12)
work orders     : 24  (WO-001..024)
bundle_digest   : 581331f2…3dd961d
```

Bundle digest 與 files hash 可在 [`report/ambp-bundle/bundle.json`](report/ambp-bundle/bundle.json) 讀取並重算；最終實跑讀回見 [`VERIFY.md`](VERIFY.md)。

## 重現與驗證

```powershell
# Canonical report strict coverage audit
python -B <ckrs-root>\scripts\ckrs.py report-audit `
  --report run\research-report.md --brief-file run\brief.json `
  --source-root run\lanes --strict-coverage --out run\report-audit.json

# R2 delta report audit
python -B <ckrs-root>\scripts\ckrs.py report-audit `
  --report direct-revision\research-report.md --brief-file direct-revision\brief.json `
  --source-root run\lanes --strict-coverage --out direct-revision\report-audit.json

# Delivery manifest verification
python -B <ckrs-root>\scripts\ckrs.py manifest-verify `
  --manifest run\delivery-manifest.json --run-dir run
python -B <ckrs-root>\scripts\ckrs.py manifest-verify `
  --manifest direct-revision\delivery-manifest.json --run-dir direct-revision

# AMBP R2 bundle readback
python -B <pa-ases-blueprint-root>\scripts\pa_ases_cli.py `
  bundle-info --bundle report\ambp-bundle
```

`run/evidence/public-raw*/` 與 `direct-revision/evidence/raw/`、`go-models/` 保存公開網頁/API raw；第三方內容權利屬原權利人。本機證據中的使用者 home 與 credential filename 已泛化，未保存任何 secret。`.gitattributes` 使用 `* -text` 與 LF-normalized manifest，確保跨平台 clone 的 SHA-256 可重現。

## 研究邊界

- 本地調查是唯讀；R2 auth probe 只用既有 key 做非計費 GET；Owner 明確授權後才發送兩次最小計費官方 `/responses` smoke；未輸出 secret，未修改 config/plugin/router。
- 已完成官方 `/responses` 文字與雙 function-call emission smoke；仍沒有 CMITP 業務程式、Desktop/Hermes native E2E、完整工具 loop、A/B gain、正式 Assurance／Release Grant。
- R1 把 Legacy Loopback 當主基線的內容已 superseded；R1 的資料盤點與公開研究證據保留，不重複執行。
