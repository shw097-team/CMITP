# 三清單盤點核銷（T02/T03/T04）

| 清單 | 分母 | 來源原件（唯讀） | 本票產物 | 狀態 |
|---|---|---|---|---|
| 批4逐項 | 7 門（`C21-OTG-01..07`）；GENIE `BATCH-4=0` 列照原帳 | `CARD21-B-LEDGER-2026-12-29/queues/OWNER-TRUE-GATE-QUEUE.tsv`（sha256 `dc7b2e63…`） | `BATCH4-GATE-REQUESTS.tsv/.md` | `PETITION_READY_NOT_PRESSED`；本票不執行真門 |
| 反向缺口18 | 18 列 `RGP-01..18`，孤兒 0，dedup 0 重複 | `GENIE-MAKER-EXPANSION-2026-12-29/ledger/REVERSE-GAP-REGISTER.tsv` | `REVERSE-GAP-18-FREEZE.tsv/.json`、`REVERSE-GAP-DEPENDENCY-GRAPH.tsv`、`delta/AMBP-DELTA-v0.2.md` | `FROZEN_DENOMINATOR_AWAITING_OWNER_ACCEPTANCE` |
| U1 endpoint/憑證需求 | 4 列（`C21-MK-001/005/007/057`）＋RES-01/04/06/21 | `QUEUE-ROW-ADJUDICATION.tsv`、`STRICT-RESIDUAL-REGISTER.tsv` | `U1-ENDPOINT-AND-CREDENTIAL-NEEDS.md`、`u1/u1_connector_stub.py`＋負測 | `NOT_CONFIGURED_FAIL_CLOSED`；列出 Owner 需給 5 項 |

> 逐條回原件錨點；對照不上者一律降 `UNVERIFIED`；衍生層（CKRS your_files）本體 UNAVAILABLE，全部不引用為證據。
