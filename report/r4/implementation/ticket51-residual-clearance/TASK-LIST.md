# 【票51】TASK-LIST（動態）

| Wave | Task | 狀態 | 輸出 |
|---|---|---|---|
| W0 | T51-00 建 Goal/Plan/TASKS/TASK-LIST＋工具鏈收據 | DONE | `GOAL.md`, `PLAN.md`, `TASKS.tsv`, `TASK-LIST.md`, `evidence/toolchain-receipt.json` |
| W0 | T51-01 九維簡表＋原始對照核銷 | DONE | `NINE-DIM.md`, `SOURCE-RECONCILIATION.tsv` |
| W1 | T51-02 原件與 91/11/卡34/R-10 對帳 | DONE | `evidence/source-audit.json`, `evidence/card34-seal-readback.json` |
| W1 | T51-03 AES/CKRS 雙入口實呼叫 | DONE | `evidence/aes-ckrs-dual-entry-call.json` |
| W1 | T51-04 Hermes rollback 隔離副本實測 | DONE | `evidence/hermes-rollback-isolated.json` |
| W1 | T51-05 Stage5 認知驗收收據核銷 | DONE | `evidence/stage5-cognitive-acceptance.json` |
| W1 | T51-06 卡23 standing gate 唯讀核銷 | DONE | `evidence/standing-gate-readonly.json` |
| W2 | T51-07 11 列＋點名＋卡34 disposition | DONE | `RESIDUAL-DISPOSITION.tsv`, `NAMED-ITEM-DISPOSITION.tsv`, `CARD34-RECONCILIATION.tsv` |
| W2 | T51-08 根目錄文件 stale 同步 | DONE | `README.md`, `HANDOFF.md`, `CLOSEOUT.md`, `evidence/root-docs-sync.json` |
| W2 | T51-09 小修補／RCA | DONE | `LOOP-LOG.md`, `evidence/repair-log.json` |
| W3 | T51-10 Secret/PII scan＋manifest | DONE | `evidence/secret-pii-scan.json`, `RELEASE-MANIFEST.json` |
| W3 | T51-11 第二席 fresh-context 審查（R-10） | DONE | `review/second-seat-review.json`, `.md` |
| W4 | T51-12 封存＋readback＋結案報告 | DONE | `TICKET51-SEALED-READBACK.json`, `closeout-report.md` |

## 動態調整規則

- 每完成一 wave 回讀 `TASKS.tsv` 與本檔；失敗則新增 RCA 子節點，不刪未完成義務。
- 第二席 finding 為 blocking 時回到 T51-09 修補，再重跑 T51-10→T51-11。
- 不在本票範圍內的真門（真 KEY、真宿主非安靜寫入、上推發布、release）只登記殘餘，不強闖。
