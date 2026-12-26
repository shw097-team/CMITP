# CMITP v0.1.0 — R4 完整可執行 AMBP 入口

> 本目錄的 [ADMISSION.json](ADMISSION.json) 是 active admission 的唯一權威；狀態必須以其內容為準。
> 本次編制只對應 **CMITP v0.1.0** 與 **AMBP R4**；R3 的研究、bundle 與 admission 已保存在唯讀歷史路徑。
> 即使 AMBP 為 `CONSTRUCTION_OPEN`，產品仍是 `NOT_RELEASED`；正式路線只有 OpenCode Go 官方 Responses 直連，Legacy Loopback 只作 baseline A／Owner 手動 fallback。

## 目前權威入口

| Artifact | Path |
|---|---|
| Active admission | [`ADMISSION.json`](ADMISSION.json) |
| R4 master blueprint | [`../report/r4/MASTER-BLUEPRINT.md`](../report/r4/MASTER-BLUEPRINT.md) |
| R4 research report | [`../report/r4/research-report.md`](../report/r4/research-report.md) |
| R4 four-PACK source | [`../report/r4/blueprint/`](../report/r4/blueprint/) |
| R4 compiled bundle | [`../report/r4/bundle/bundle.json`](../report/r4/bundle/bundle.json) |
| R4 traceability | [`../report/r4/traceability.json`](../report/r4/traceability.json) |
| R4 acceptance ledgers | [`../report/r4/acceptance/`](../report/r4/acceptance/) |
| R4 audits | [`../report/r4/audits/`](../report/r4/audits/) |
| R4 evidence | [`../report/r4/evidence/`](../report/r4/evidence/) |
| R4 verification | [`../report/r4/verification/`](../report/r4/verification/) |
| R4 independent review | [`../report/r4/reviews/independent-review.md`](../report/r4/reviews/independent-review.md) |
| R3 retained admission | [`history/r3-ADMISSION.json`](history/r3-ADMISSION.json) |

## Scope and non-claims

- **本次交付**：CMITP v0.1.0 的全量、可追溯、可施工 AMBP R4 套件與本地證據。
- **不是**：已實作 CMITP 軟體、已通過 Desktop/Hermes Native E2E、完整 tool-result loop／Code Mode／Subagent／Compaction／Resume、A/B gain、正式 J5 或產品 `RELEASED`。
- **施工准入**：見 `ADMISSION.json.review_gate`、`report/r4/acceptance/findings-and-resolution.tsv` 與 `report/r4/evidence/self-audit.json`；未經獨立審查 PASS，不得把 active admission 當成 final activation。
- **版本邊界**：來源中的長期延展只保存在 `report/r4/acceptance/future-intents.tsv`，標記 `NON_NORMATIVE_FUTURE`；不建立新產品版本或虛構 AMBP 版本。
