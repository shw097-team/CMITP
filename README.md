# CMITP v0.1.0 — Codex Model Integration & Tuning Pack

**R4 — 完整可執行 AMBP（Owner-authorized construction package）**

> 本檔描述 CMITP **v0.1.0**；本次新編制的 AMBP 是 **R4**。  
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

- **FACT / OBSERVED**：官方 Responses direct HTTP metadata、text low/high/max、雙 function-call emission、完整 conversation tool-result HTTP one-step；隔離 Native Codex CLI 單回合直連成功；工具回合遭 sandbox policy 阻擋並保留失敗證據。
- **NOT RUN / IMPLEMENTATION HOLD**：CMITP 軟體實作、Desktop/Hermes 真宿主 Native E2E、成功 native tool-result loop、Code Mode、parallel、Native Subagent、Compaction/Resume、A/B gain、正式 J5/host attestation。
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
- 下游實作必須依 `report/r4/construction-lease.json` 與 `R4-WO-*` DAG；實際 host mutation、publication、secret/safety/scope/release 邊界依 admission 與 lease 執行。
