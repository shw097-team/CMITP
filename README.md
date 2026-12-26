# CMITP v0.1.0 — DeepSeek 1214 Native Tuning MVP

**研究與 AMBP 編制交付 repository**（研究基準日：2026-12-26）

> **狀態：`RESEARCH_COMPLETE / BLUEPRINT DRAFT-HOLD / IMPLEMENTATION NOT_RUN`**  
> 本 repo 是 CMITP v0.1.0 的研究、工程評估、可編譯 AMBP Blueprint 與可重現證據；不是已實作或已驗收的 CMITP 軟體本體。任何下游不得把 `DRAFT/HOLD` 當成 execution grant、formal acceptance 或已獲得效能增益。

## 快速入口

- **唯一 canonical 研究報告：** [`run/research-report.md`](run/research-report.md)
- **AMBP Blueprint（PA-ASES Blueprint Compiler 1.0 格式）：** [`report/ambp-bundle/`](report/ambp-bundle/)
  - [`bundle.json`](report/ambp-bundle/bundle.json)
  - [`packs/01-intent-outcomes.md`](report/ambp-bundle/packs/01-intent-outcomes.md)
  - [`packs/02-domain-requirements.md`](report/ambp-bundle/packs/02-domain-requirements.md)
  - [`packs/03-architecture-contracts.md`](report/ambp-bundle/packs/03-architecture-contracts.md)
  - [`packs/04-implementation-verification.md`](report/ambp-bundle/packs/04-implementation-verification.md)
  - [`dag.tsv`](report/ambp-bundle/dag.tsv)
- **逐條追溯矩陣：** [`report/traceability.json`](report/traceability.json)
- **Plan / Tasks：** [`PLAN.md`](PLAN.md) · [`TASKS.md`](TASKS.md)
- **交叉裁決：** [`run/cross-comparison.md`](run/cross-comparison.md)
- **公開資料證據：** [`run/evidence/public-evidence.json`](run/evidence/public-evidence.json)
- **本機唯讀證據：** [`run/lanes/local_integration.md`](run/lanes/local_integration.md) · [`run/evidence/local-integration-evidence.json`](run/evidence/local-integration-evidence.json)
- **驗證：** [`VERIFY.md`](VERIFY.md)

## 核心裁決

1. **Native-first、薄配置管理包、MVP-first** 成立：復用 Codex 原生 config/profiles/tools/session、OpenCode Go 既有接入與 DeepSeek v1.7.0 Catalog 供體；不自建 Gateway、模型 Router、Agent Runtime、Secret Vault 或 Codex Fork。
2. **本地現實與方案示例有重大偏差**：本機有效路由是 `desktop_router → 127.0.0.1:10102 → OpenCode Go`，不是方案示例的 `model_provider="opencode-go"` 直連；既有 36-model catalog 已含部分 DeepSeek 調校欄位，其中 `supports_parallel_tool_calls=false`、`tool_mode=null`，因此不可直接複製 DeepSeek donor 的 `true / code_mode_only / v2`。
3. **Standard model alias 可載明，但身份只到 `DOCUMENTED_ALIAS`**：本機只看到 `opencode-go/deepseek-v4.1-flash`，沒有不可變 `1214` 權重 digest；Fast／Ultra Fast／Free 不得混用或自動 fallback。
4. **v0.1 的真正工作是受控 delta + 真工具資格化 + 可逆生命週期**：inspect/plan/install/doctor/rollback、顧問式 catalog/profile 差異、祕密遮罩、Desktop/Hermes 各自 Native E2E、AES/CKRS/PA 回歸與預註冊 A/B。
5. **目前有三個明示 HOLD 缺口**：Owner 正式核定、Hermes 實際 Host Binding、OpenCode Go 有效能力/上游身份。缺口未解前不得生成正式 Release Grant 或修改真實宿主配置。

## AMBP 辨識

```text
mission_id      : cmitp-v0.1.0-ambp-research
revision        : 2026.12.26-cmitp-v010-r1
scope_ref       : CMITP-MVP-BP-001/DRAFT-HOLD
scope_state     : HOLD
requirements    : 43  (REQ-001..035 + D-REQ-01..08)
acceptance      : 57  (AC-001..049 + D-AC-01..08)
work orders     : 22  (WO-001..022)
```

Bundle digest 可在 [`report/ambp-bundle/bundle.json`](report/ambp-bundle/bundle.json) 讀取並以 `sha256(canonical_json)` 重算；`bundle-info` 實跑讀回見 `VERIFY.md`。

## 重現與驗證（需要本地 PA-ASES/CKRS 1.x 工具鏈）

```powershell
# Canonical report coverage audit (4 dimensions, 5 explicit file locators, 5/5 lane sources)
python -B <ckrs-root>\scripts\ckrs.py report-audit `
  --report run\research-report.md --brief-file run\brief.json `
  --source-root run\lanes --strict-coverage --out run\report-audit.json

# Delivery manifest verification
python -B <ckrs-root>\scripts\ckrs.py manifest-verify `
  --manifest run\delivery-manifest.json --run-dir run

# AMBP bundle readback
python -B <pa-ases-blueprint-root>\scripts\pa_ases_cli.py `
  bundle-info --bundle report\ambp-bundle
```

完整 raw 公開網頁/腳本快照存於 `run/evidence/public-raw*/`；`public-evidence.json` 是索引與分級（25 sources）。第三方網頁、腳本與 benchmark 的著作權/條款屬原權利人；本 repo 僅保存研究時讀回之證據，不重新授權第三方內容。本機證據中的使用者 home 與 credential filename 已泛化為 `<USER_HOME>` / `<OPENCODEGO_KEY_FILE>`，未保存任何秘密值。

## 研究邊界

- 本地調查是唯讀：未讀 credential 內容、未算其 hash、未寫入 config/plugin/router、未做計費 inference。
- 公開來源部分無法證明日期（current official pages）、部分為單一 issue/video/vendor benchmark、部分只有 arXiv abstract；報告皆保留 `LIMITED/UNAVAILABLE/UNVERIFIED`。
- 本研究不是正式 J5、host attestation、產品驗收或已實現效能增益的證明。
