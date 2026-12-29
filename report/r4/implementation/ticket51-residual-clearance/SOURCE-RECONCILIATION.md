# 【票51】原始對照核銷摘要

完整逐列資料見 `SOURCE-RECONCILIATION.tsv`（20 列）。

## 已核原件

- VT 結案正本、owner acceptance、standing authorization：`report/r4/implementation/vercel-token-pass/closeout-report.md`、`owner-ledger.tsv`、`standing-authorization.json`。
- 91 條 disposition：`report/r4/implementation/implementation-disposition.tsv`，逐 id 對 `vt09-ac-relabel-91.json` 一致：`PASS_ISO=43`、`PASS_AUDIT=7`、`PARTIAL_HOLD=35`、`NOT_RUN_HOLD=6`（50 PASS／41 HOLD）；本票不升格 release 狀態。
- 11 列殘餘：`report/r4/implementation/evidence/vercel-token-pass/vt09-residual-table.tsv` 表頭＋11 列完整。
- R-10 原始定義：`vt09-residual-table.tsv:11`（並見 `closeout-report.md:83`）＝「Independent fresh-context re-review of final committed bytes pending」；與 AES 治理 R-10（host attestation）無關，不混用。
- 卡34：`card34-key-switch/closeout-report.md`、`CARD34-SEALED-READBACK.json`、`card34-key-switch/evidence/sealed-evidence.json`、`scratch/card34-seal/`。
- 原始意圖／設計／選型：`source/CMITP v0.1.0_方案.md`、`source/CMITP v0.1.0_討論.md`；R4 藍圖及 lock。

## 衍生層處置

| 衍生來源 | 狀態 | 依據 |
|---|---|---|
| 1 號看板卡51 | 卡面未存成檔案；以本票 user 指令為任務範圍，操作性主張全部回原件 | 不作為獨立證據 |
| 1 號看板卡36 | `UNAVAILABLE_NOT_FOUND` | workspace 檔名／內容與 Codex thread title 搜尋未找到 |
| 1 號看板卡34 | `VERIFIED_VIA_ORIGINAL` | 以卡34 closeout＋sealed readback 核銷，不引用卡面二手摘要 |
| 1 號看板卡23 | 卡面 `UNAVAILABLE`；binding 本體由 standing authorization／policy／gate 原件核銷 | 不以卡面自證 |
| Muse CKRS 報告 | `UNAVAILABLE_NOT_FOUND` | workspace 搜尋未找到；不以舊 MUSE/web-muse 檔冒充 |

## 衝突／supersede 登記

1. 原始方案把「API Key 更換」列後續版本；卡34 是後續 Owner 明確授權的 additive 延伸，未改 v0.1.0 藍圖版本。
2. R8 初版 `STAGE5-HERMES-RESULTS.json` 為 read-only sandbox 下的 `DEGRADED_OR_FAIL`；credential-fix `stage5-hermes-rerun.json` 已 4/4 PASS 並與 Desktop 一致，保留初版為歷史並登記 supersede。
3. R8「密鑰檔 ACL 收緊」已由 VT-02 `acl-evidence.json` 結清（19 項 owner-only、inheritance protected）。
4. 卡34 K34-R7 的 AES doctor `TASK_QUERY_UNOBSERVABLE` 已由本票 fresh 唯讀 AES doctor 的 `reviewer_gate.status=READY` supersede。
