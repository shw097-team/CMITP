# 02 — Source-reverse and provenance audit（R4）

> Subject: CMITP v0.1.0 AMBP R4  
> Method: requirement → AC → WO → oracle → receipt-schema reverse lookup plus source/history hash verification.

## 1. Reverse trace results

- Trace matrix: 72 rows，欄位為 `requirement, acceptance, work_orders, oracle_ids, receipt_schema, tests, receipts`。
- 91/91 AC 均被 requirement 引用；42/42 WO 均被引用；34 個 oracle registry rows 均具名。
- 每個 trace row 都有 `oracle_ids` 與 `receipt_schema`；R4 pre-open rows 使用 `CMITPPreOpenAuditV1`，產品實作 rows 使用 `CMITPReceiptV2`。
- `scripts/validate_r4_ledgers.py` 檢查 trace 缺陷、DAG、工具 closure、source-map 與 R3 history；輸出在 `report/r4/verification/ledger-validation.json`。

## 2. Source-attributed anchors

| Layer | Evidence | Status |
|---|---|---|
| Owner request | `report/r4/OWNER-REQUEST.md` + `OWNER-AUTHORIZATION.json.owner_request_sha256` | 綁定，去識別化 |
| Owner plan/discussion | `source/CMITP v0.1.0_方案.md`、`source/CMITP v0.1.0_討論.md` | 全量來源已列 source-map |
| R3 research | `run/research-report.md`、`direct-revision/research-report.md` | 保留不覆寫 |
| R3 admission | `AMBP/history/r3-ADMISSION.json`、R3 bundle/report/evidence | 逐項 byte/hash 檢查 |
| Direct-route evidence | `report/r4/evidence/direct-route-r4.json` | 記錄 HTTP results、response hashes、無密鑰 |
| Native Codex CLI isolated probe | `native-cli-probe.json`、`native-cli-tool-probe-write.json` | 單回合成功；工具回合遭 sandbox policy 阻擋，限制明示 |
| Host/toolchain inventory | `host-readonly-inventory.json`、`toolchain-readback.json` | 遮罩後公開投影 |

## 3. Anti-fabrication controls

- `R3` 歷史 admission 內列出的 9 個 artifact bytes/SHA-256 以實際檔案重算一致。
- 所有 R4 source-map rows 以實際 bytes/SHA-256 重算；任何漂移即 fail。
- R3 originals 未被加入、移出或覆寫；R4 report/bundle 位於 `report/r4/`。
- 來源長期延展意圖不得被反向寫成 CMITP v0.1.0 已實作，也不得虛構 AMBP/產品版本號。

## 4. Result

**SOURCE-REVERSE = PASS for pre-open AMBP authoring**；formal host/J5 attestation 仍未提供且未宣稱。
