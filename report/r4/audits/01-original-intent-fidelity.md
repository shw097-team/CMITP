# 01 — Original-intent fidelity audit（R4）

> Subject: CMITP v0.1.0 新編制 AMBP R4  
> Claim ceiling: local structured pre-open audit (`TEST_ENV_ONLY`); independent review is recorded separately.  
> Evidence: `report/r4/OWNER-REQUEST.md`, `sources.json`, `acceptance/intents.tsv`, `acceptance/source-map.tsv`, `acceptance/requirements.tsv`, `acceptance/future-intents.tsv`.

## 1. Scope and method

1. 以 `report/r4/OWNER-REQUEST.md` 的本次 Owner 任務原文（憑證路徑已符號化）為主，對照 `source/CMITP v0.1.0_方案.md` 與 `source/CMITP v0.1.0_討論.md`。
2. 區分 `OWNER_QUESTION`、`OWNER_CONTEXT`、`OWNER_EXPLICIT`、`AI_PROPOSAL`、`CONFLICT`、`DECISION`；AI 提案不得升格為 Owner 原文。
3. 檢查每個 R4 intent atom 是否投影到 outcome、requirement、acceptance、work order、oracle；R3 46 條需求保留，R4 追加 26 條需求。
4. 檢查被污染的無關名稱及版本誤植是否全部移除；確認本次版本只為 CMITP `v0.1.0` 與 AMBP `R4`。

## 2. Findings and repairs

| Finding | 問題 | 修補 | 狀態 |
|---|---|---|---|
| A-01 / R4-F01 | 草稿曾自稱已 `OPEN`，但 active `AMBP/ADMISSION.json` 仍是 R3 `HOLD`，且 bundle/audits 尚未生成 | 先完成實際 bundle/import、audits、self-audit 與 fresh-context review，再交易式更新 active admission；在此之前不把草稿當實體准入 | FIXED IN FLOW |
| A-02 / R4B-10 | 來源長期 roadmap 的版本號被誤升格為本次 AMBP 要求 | 移除所有無關版本號及版本化 lifecycle gate；改成 `future-intents.tsv`，每項標 `NON_NORMATIVE_FUTURE`，只保留來源定位，不新增版本或本次驗收要求 | FIXED |
| R4-F03 | Owner 授權引用為 maker 生成摘要，且付費探針引用不一致 | 保留去識別化 `OWNER-REQUEST.md` 原文、SHA-256 與同一 `user:2026-12-26-r4-ambp-authorization` 參照；`OWNER-AUTHORIZATION.json` 綁定請求與 lease 雜湊 | FIXED |
| R4-F04 | 「完整全量」與把未來版本列為 gate 混淆 | 本 AMBP 全量義務明確限於 CMITP v0.1.0 全部 columns/requirements；來源長期延展只作非規範 future-intents，不虛構版本、不擴大 v0.1 驗收 | FIXED |
| A-03 / R4-AC-29 | 未證能力與已證不支援被混為同一 `observe/false` | 拆為 `UNVERIFIED_PENDING`（保守 false/null/observe）與 `CONFIRMED_UNSUPPORTED`（HOLD + Owner 新 revision/waiver） | FIXED |
| R4-F18（Owner correction） | 草稿混入與本專案無關的英文名稱 | 全樹掃描 active R4 與腳本為 0 命中；OWNER-REQUEST 僅註記「無關名稱已移除」，不重複污染字串 | FIXED |

## 3. Intent coverage summary

- 12 個 intent atoms、8 個 outcomes、72 個 requirements（46 R3 + 26 R4）、91 個 AC（61 R3 + 30 R4）、42 個 WO（24 R3 + 18 R4）。
- 4 個來源長期延展項目只在 `acceptance/future-intents.tsv` 以 `NON_NORMATIVE_FUTURE` 保留；不產生新版本、不進 v0.1 驗收 gate。
- `source-map.tsv` 綁定兩份 Owner 文件、R3 歷史收據、Owner 請求、construction lease 與 R4 證據；R3 bundle/report 原檔保持不變。

## 4. Result

**PRE-OPEN INTENT AUDIT = PASS**（以 `scripts/validate_r4_ledgers.py`、`scripts/build_r4_bundle.py` 與最終 independent review 為準；本檔不是 formal J5 或產品發布宣告）。
