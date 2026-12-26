# CMITP v0.1.0 R3 — Session CLOSEOUT

日期：2026-12-26（Asia/Taipei）

## 1. Outcome

本 session 已完成三個層次的收斂：

1. **研究與證據：** 以《CMITP v0.1.0_方案》＋《討論》＋本地實況＋2026-12-15 後公開資料，完成 R1 研究與工程評估；依 Owner 更正，將正式路線從 Legacy Loopback 改為 **OpenCode Go 官方 Responses 直連**；完成 R2 delta 研究與 Owner 授權的最小計費 Responses smoke。
2. **AMBP 准入：** 依 Owner 本次授權，把 R2 研究報告、已通過的官方 direct 證據與測試結果升格為 **R3 `ADMITTED_FOR_AMBP_COMPILATION`**，產出 `AMBP/ADMISSION.json`、R3 bundle（46 REQ / 61 AC / 24 WO）與 46-row traceability。
3. **工程衛生與移交：** 重構 repo README/AGENTS；把 R1/R2 過時或探索性工件歸檔，刪除失敗 scratch；建立 repo-level `RELEASE-MANIFEST.json`；完成本地驗證、GitHub 公開推送與 fresh clone readback；產出此 CLOSEOUT 與 HANDOFF。

## 2. 過審項目推廣檢查

### 已升格為可用（並進入主線 manifest）

| 項目 | 原狀態 | 現狀態 | 主 manifest 覆蓋 |
|---|---|---|---|
| R2 canonical 研究報告（官方 direct 修正） | R2 candidate/research deliverable | **R3 AMBP admitted baseline 的 canonical research evidence** | `run/delivery-manifest.json` + `RELEASE-MANIFEST.json` |
| Direct-route delta report + official evidence index | R2 supplement | admitted AMBP supporting evidence | `direct-revision/delivery-manifest.json` + repo manifest |
| Auth `/models` `/usage` preflight | verified nonbillable probe | admitted evidence | repo manifest |
| `/responses` high text smoke + low two-function-call emission | Owner-authorized smoke | admitted evidence | repo manifest |
| AMBP R3 four-PACK bundle + traceability | R2 DRAFT/HOLD bundle | **Owner-admitted AMBP compilation baseline，execution HOLD** | repo manifest + AMP import proof under `run/` |
| R3 admission record | — | **ADMITTED_FOR_AMBP_COMPILATION / execution HOLD** | `AMBP/ADMISSION.json` in repo manifest |

### 保留候選／HOLD（未被錯誤升格）

- Desktop 與 Hermes 實機 direct activation、process env 繼承與各自 native task receipt：**NOT RUN**。
- 完整 tool-result loop、Apply Patch、Code Mode、Native Subagent、Compaction/Resume：**NOT RUN**（HTTP 兩 function_call emission 不等於完整工具執行）。
- A/B engineering gain（Legacy baseline vs official direct）：**NOT RUN**。
- 正式 Assurance / Release Gate / J5 / host attestation：**NOT RUN**，無 `RELEASED` 聲明。
- CMITP 業務程式實作：**NOT IMPLEMENTED**；R3 是研究/AMBP/evidence 交付，不是可安裝產品。

## 3. 工程衛生（本地歸位／刪除）

### 歸檔（不改歷史內容，不算 active）

- `archive/r1/`：R1 fresh reviews、R1 import snapshot (`e0260ac7…`)、R1 challenge、R1 initial readback、parallel-catalog challenge input。
- `archive/r2/`：R2 import snapshot (`581331f2…`)。
- `direct-revision/verification/reviews/fresh-review-r2.md`：R2 審查歷程，active delta 目錄內歸位。
- `archive/README.md`、`archive/SHA256SUMS.txt`（23 entries）。

### 刪除（確定為失敗／探索 scratch，非 active evidence）

- 4 個 CKRS web-fetch `HOST_NOT_ALLOWED` scratch dirs：`run/evidence/fetch-api_docs…`、`fetch-github…`、`fetch-opencode_ai_docs_console_harnesses…`、`fetch-opencode_ai_docs_console_models…`。
- 2 個非准入的 OIRP 探索輸出：`run/verification/oirp-check-r2/`、`oirp-discover-r2/`（因 source schema 非 OIRP full-graph，OIRP verdict=HOLD；不得用作准入證據）。

### Active 新位置

- 最終准入入口：`AMBP/README.md`、`AMBP/ADMISSION.json`。
- 最終 AMBP bundle：`report/ambp-bundle/`（revision `...r3-admitted`、digest `8baeb7be…cb38d5fe`）。
- R3 import proof：`run/verification/ambp-import-root-r3/`。
- Repo-level technical manifest：`RELEASE-MANIFEST.json`（272 files、24,237,509 bytes、SHA `40da2dd0…ad6e31ad`）。

## 4. 最終工具鏈與本地驗證

- AES `1.1.2` / AMBP `2026.12.26-r20-ckrs-0.9.0-fullstack-promotion`；CKRS `0.9.0`；PA Blueprint Compiler `0.6.1`；PA FDE `0.5.1`。AES doctor 全 ok。
- Main strict report-audit：ok、4 dimensions、23 locators / 22 distinct、coverage 1.0、explicit 18/18 valid。
- Delta strict report-audit：ok、21 locators / 19 distinct、coverage 1.0、explicit 21/21 valid。
- Main manifest：211 files / 23,226,525 bytes / `7058369f…d89f6ac4`，verify ok。
- Delta manifest：38 files / 486,631 bytes / `7f227c2b…9b5d14`，verify ok。
- Release manifest：272 files / 24,237,509 bytes / `40da2dd0…ad6e31ad`，verify ok。
- Delta JIT：COMPLETE（O0–O8 + O1b/O3b）、artifact mismatch=[]。
- AMBP R3 bundle digest `8baeb7be…cb38d5fe`、scope_state HOLD；candidate import 成功。
- Secret scan：GitHub token / OpenCode key exact hits 0；authored artifact token/private-key pattern hits 0。

## 5. GitHub

- Repository：https://github.com/shw097-team/CMITP （public / main）
- 先前 R2 commit：`6ad5ef2`、`700b57c`。
- R3 technical/admission commit：`a71cc880dc5a649b3239f0dbc82946b166e2554a` 已推送；public fresh clone 302 files、clean；remote `manifest-verify`（main/delta）、`RELEASE-MANIFEST` verify、strict `report-audit`（main/delta）皆 exit 0；bundle/revision/admission readback 相符（`AMBP/ADMISSION.json`：`ADMITTED_FOR_AMBP_COMPILATION` / execution `HOLD`）。
- 最後狀態 commit 只更新 excluded governance 文件（PLAN/TASKS/VERIFY/CLOSEOUT/HANDOFF）。

## 6. 公開交付狀態

- **本地與 GitHub 均可取得**：R3 研究報告、R3 AMBP package、R2 direct evidence、實際 smoke 證據、歸檔歷史、README/AGENTS、release manifest、CLOSEOUT/HANDOFF。
- **限制：** execution HOLD 不是瑕疵遺漏，而是誠實工程狀態；任何下一步執行前需 Owner 另行授權，且不得覆寫 R3 歷史收據。
- **憑證：** 本次 GitHub/OpenCode key 只用於授權操作，不寫入 repo、manifest、log 或文件。
