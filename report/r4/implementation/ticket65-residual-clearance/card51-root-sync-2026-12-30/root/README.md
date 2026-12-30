> **CURRENT STATUS（2026-12-29，票51 後同步；本區為現況權威入口）**
>
> - **產品／准入**：CMITP `v0.1.0`；AMBP `R4` active admission 仍為 `ADMITTED_FOR_AMBP_EXECUTION_CONSTRUCTION` / `CONSTRUCTION_OPEN`；產品 `NOT_RELEASED / CANDIDATE_HOLD`，不是發布、不是 Native E2E、不是 A/B gain、不是正式 J5。
> - **唯一正式 route**：Codex → OpenCode Go official Responses direct（`https://opencode.ai/inference/go/openai/v1`、`wire_api=responses`、`env_key=OPENCODE_API_KEY`）；Legacy loopback 僅 baseline A／Owner 手動 fallback，禁止自動 fallback。
> - **第二供應 profile**：`vercel-token-pass`（`https://ai-gateway.vercel.sh/codex/v1`、`AI_GATEWAY_API_KEY`）；預設 root `model_provider` 仍 `opencode-go`；Desktop 採分支 B（Go-only 預設，Vercel 只供 CLI/Hermes lane 新 session 選用）。
> - **最新結案正本**：VT-01～VT-10 `report/r4/implementation/vercel-token-pass/closeout-report.md`（2026-12-29；82/82 CLI tests；91 AC = 50 PASS / 41 HOLD；11 列殘餘）；Owner 接受入帳 `owner-ledger.tsv:2`（`OWNER-ACCEPT-20261229-VTP`）；R-04/R-05 常設條件授權 `owner-ledger.tsv:3`（accepted lock sha256 `d2428ea4928f085fca64f075b634e497f2e3d54b45639dc96cbe6ff64f1c1166`，gate 目前 WAIT）。
> - **卡34**：快捷換 KEY 小視窗已結案，`report/r4/implementation/card34-key-switch/closeout-report.md`；35/35 假 KEY 測試＋82/82 既有 CLI 回歸；封存讀回 `CARD34-SEALED-READBACK.json`；真 KEY 實測與上推明列未做。
> - **票51**：殘餘 11 列逐列 disposition、九維原始對照、點名項核銷、根目錄文件同步；交付入口 `report/r4/implementation/ticket51-residual-clearance/closeout-report.md`、`RESIDUAL-DISPOSITION.tsv`、`NAMED-ITEM-DISPOSITION.tsv`、`review/second-seat-review.json`、`TICKET51-SEALED-READBACK.json`（讀回以檔為準）。
> - **工具鏈**：AES `1.1.2` / AMBP r20、CKRS `0.9.0`、PA Blueprint Compiler `0.6.1`、PA FDE Stack `0.5.1`。
>
> **以下原 R4/早期實作內容已 SUPERSEDED，保留作歷史原文，不再作現況真相。**（舊口徑如「44 PASS / 47 HOLD」「Desktop/Hermes 未啟用」等皆屬歷史。）

# CMITP v0.1.0 — Codex Model Integration & Tuning Pack

**R4 — 完整可執行 AMBP（Owner-authorized construction package）**

> 本檔描述 CMITP **v0.1.0**；AMBP 是 **R4**，其下游薄管理包已於 R4 implementation loop 實作落地。  
> Active admission 的唯一權威是 [`AMBP/ADMISSION.json`](AMBP/ADMISSION.json)。  
> Product release state 維持 **`NOT_RELEASED`**；AMBP 啟用狀態只以 `AMBP/ADMISSION.json` 為準，施工藍圖不是產品發布。

CMITP 是針對 **OpenCode Go 官方 Responses 直連** 與 **DeepSeek V4.1 Flash 1214** 的原生 Codex 薄契約管理包。它不是新的 agent runtime、request proxy、model router、secret vault 或 Codex fork，也不改 AES 核心。

## 唯一正式路線

- `[model_providers.opencode-go]`
- `base_url = "https://opencode.ai/inference/go/openai/v1"`
- `wire_api = "responses"`
- `env_key = "OPENCODE_API_KEY"`
- `model = "deepseek-v4.1-flash"`（canonical `deepseek/deepseek-v4.1-flash-1214`）
- Legacy `desktop_router` / OpenCodeX / loopback 只作 **baseline A／Owner 手動 fallback**；不由 direct profile 選用，禁止自動 fallback。

## 目前交付

| Artifact | Path |
|---|---|
| **CMITP v0.1.0 產品實作（thin management pack）** | [`CMITP/`](CMITP/) · [`CMITP/README.md`](CMITP/README.md) · [`CMITP/cmitp.lock.json`](CMITP/cmitp.lock.json) · [`CMITP/scripts/cmitp.ps1`](CMITP/scripts/cmitp.ps1) |
| **下游實作施工報告與證據** | [`report/r4/implementation/implementation-report.md`](report/r4/implementation/implementation-report.md) · [`report/r4/implementation/evidence/`](report/r4/implementation/evidence/) · [`report/r4/implementation/independent-review.md`](report/r4/implementation/independent-review.md) |
| Active admission | [`AMBP/ADMISSION.json`](AMBP/ADMISSION.json) |
| AMBP entry | [`AMBP/README.md`](AMBP/README.md) |
| R4 master blueprint | [`report/r4/MASTER-BLUEPRINT.md`](report/r4/MASTER-BLUEPRINT.md) |
| R4 four PACKs | [`report/r4/blueprint/`](report/r4/blueprint/) |
| R4 research report | [`report/r4/research-report.md`](report/r4/research-report.md) |
| R4 compiled bundle | [`report/r4/bundle/bundle.json`](report/r4/bundle/bundle.json) |
| R4 traceability | [`report/r4/traceability.json`](report/r4/traceability.json) |
| R4 acceptance ledgers | [`report/r4/acceptance/`](report/r4/acceptance/) |
| R4 audits | [`report/r4/audits/`](report/r4/audits/) |
| R4 evidence | [`report/r4/evidence/`](report/r4/evidence/) |
| R4 verification | [`report/r4/verification/`](report/r4/verification/) |
| R4 independent review | [`report/r4/reviews/independent-review.md`](report/r4/reviews/independent-review.md) |
| R3 retained baseline | [`AMBP/history/r3-ADMISSION.json`](AMBP/history/r3-ADMISSION.json) · [`run/research-report.md`](run/research-report.md) |
| Repository release manifest | [`RELEASE-MANIFEST.json`](RELEASE-MANIFEST.json) |

## Claim ceiling

- **FACT / OBSERVED**：官方 Responses direct HTTP metadata、text low/high/max、雙 function-call emission、完整 conversation tool-result HTTP one-step；**CMITP v0.1.0 thin management pack 已實作**（`inspect|plan|install|doctor|rollback|launch`、交易式 install/rollback/LKG、per-host state/receipts、credential launcher、capability matrix）；47/47 隔離 CLI／交易／衝突／crash-recovery／launch-hardening／canary 測試 PASS；隔離原生 Codex CLI 經 CMITP install+launch 完成 official direct text、**真實 shell tool-result loop（核心範圍：proof command exit 0；同命令附帶 canary 子步驟失敗另列 NOT_OBSERVED）**與 **真實 Apply Patch file edit**（`patched.txt` 精確）；非計費官方 `/models`、`/usage`、無憑證 401 preflight PASS。91 個 acceptance ID 中 44 個為隔離/稽核 PASS，47 個仍 PARTIAL_HOLD／NOT_RUN_HOLD（見 `report/r4/implementation/implementation-disposition.tsv`）。
- **NOT RUN / OPEN HOLD**：Desktop Store app 與 Hermes 真宿主 Native E2E（本 session 不改運行中宿主；Hermes install-state lock）、credential shell-tool child/grandchild 繼承實測（`NOT_OBSERVED` residual risk）、Code Mode、parallel、Native Subagent、Compaction/Resume、image input、A/B gain（`HOLD_NO_GAIN`；listener trust preflight 已修正並 PASS（PID 15380；A/B 仍未執行））、正式 J5/host attestation、Owner release authorization。
- **IMPLEMENTATION CLOSURE HOLD**：晚期獨立資安審查 `Ampere` 回報 3 項 HIGH open（quoted TOML guard bypass、timeout child-tree kill、publish clone manifest verification），依 stop-scale 記入 `CLOSEOUT.md` 以 HOLD 結案、未再修補；見 `report/r4/implementation/independent-review.md`。
- **NEVER CLAIM**：HTTP smoke 等於 Native E2E；`CONSTRUCTION_OPEN` 等於 `RELEASED`；catalog boolean 等於能力已證；Legacy Loopback 是正式直連。
- **R3 history**：`run/`、`direct-revision/`、`report/ambp-bundle/`、`AMBP/history/` 與 archive 的歷史收據不可覆寫；R4 為 additive 新修訂。

## 工具鏈

- AES `1.1.2` / AMBP r20
- CKRS `0.9.0`
- PA Blueprint Compiler `0.6.1`
- PA FDE Stack `0.5.1`

重現驗證入口見 [`AGENTS.md`](AGENTS.md) §5 與 [`VERIFY.md`](VERIFY.md)。

## 重要邊界

- 所有密鑰只由 Owner-controlled launcher 注入 child process env；不得進 config、repo、argv、log、backup 或 receipt。
- AMBP R4 只驗收 CMITP v0.1.0 全量；來源長期延展只在 `report/r4/acceptance/future-intents.tsv` 以 `NON_NORMATIVE_FUTURE` 保存，不新增版本或 v0.1 gate。
- 下游實作記錄見 [`report/r4/implementation/implementation-report.md`](report/r4/implementation/implementation-report.md) 與 [`evidence/release-gate.json`](report/r4/implementation/evidence/release-gate.json)；實際 host mutation、publication、secret/safety/scope/release 邊界依 admission、lease 與 release gate 執行，`product_release_state` 維持 `NOT_RELEASED`。
