# CMITP v0.1.0 — CURRENT CLOSEOUT（2026-12-29；票51 後）

> 本區為最新結案入口。以下舊 R4～R8 結案段均為 **HISTORICAL / SUPERSEDED**，保留作審計歷史，不再作現況真相。

## 最新結案狀態

- **產品**：CMITP `v0.1.0`，`NOT_RELEASED / CANDIDATE_HOLD`，私人自用／私人夠用運行版；`TEST_ENV_ONLY`，非 Native E2E、非 A/B gain、非正式 J5。
- **最新技術結案**：
  - VT-01～VT-10：`report/r4/implementation/vercel-token-pass/closeout-report.md`（82/82 CLI tests、fresh clone readback、91 AC = 50 PASS/41 HOLD、11 列殘餘）。
  - 卡34：`report/r4/implementation/card34-key-switch/closeout-report.md`（35/35 假 KEY 測試、82/82 回歸、第二席 FINAL PASS、`CARD34-SEALED-READBACK.json`）。
  - 票51：`report/r4/implementation/ticket51-residual-clearance/closeout-report.md`（VT 殘餘 11 列全量 disposition、點名項核銷、根目錄文件同步、第二席 review、封存讀回）。
- **現行授權**：`OWNER-ACCEPT-20261229-VTP`＋`OWNER-AUTH-20261229-HOST-BINDING-R04-R05`；accepted lock sha256 `d2428ea4928f085fca64f075b634e497f2e3d54b45639dc96cbe6ff64f1c1166`。
- **待 Owner／安靜窗口**：卡23 R-04/R-05 binding（gate=WAIT）、真 KEY 實測、上推發布、後續 release gate。
- **證據掃描**：見 `report/r4/implementation/ticket51-residual-clearance/evidence/secret-pii-scan.json`、`TICKET51-SEALED-READBACK.json` 與 `RELEASE-MANIFEST.json`。

---

## 以下為歷史結案（HISTORICAL / SUPERSEDED；保留不刪）

# CMITP v0.1.0 R4 — Session CLOSEOUT (CURRENT)

日期：2026-12-26（Asia/Taipei）

## R4 outcome

本次 session 完成 CMITP v0.1.0 的 R4 完整可執行 AMBP 編制、修補、實測、獨立審查與發布：

1. **Scope 修正**：本次只有 CMITP v0.1.0／AMBP R4；移除污染命名與誤植版本，來源長期延展只保存在 non-normative `future-intents.tsv`，不建立未來版本或 v0.1 gate。
2. **AMBP package**：72 REQ、91 AC、42 WO、59 named tools、22 risks、33 contracts、34 oracles、72 trace rows；四 PACK、MASTER、acceptance ledgers、bundle、audits、verification 全落盤。
3. **獨立審查**：經 3 輪 fresh-context read-only 審查；前兩輪 blocker 已逐項修補，第三輪無 blocker 並回 `VERDICT: PASS`；記錄於 `report/r4/reviews/independent-review.md`。
4. **實測與證據**：HTTP direct probe（text low/high/max、two function_call、previous_response_id 400、full-conversation tool-result 200）；隔離 Native Codex CLI 單回合 direct 成功；policy-blocked tool loop 與沙箱網路失敗原樣保留，不升格 Native E2E。
5. **工具鏈**：AES 1.1.2 / AMBP r20、CKRS 0.9.0、PA Blueprint Compiler 0.6.1、PA FDE Stack 0.5.1；PA compile preflight、bundle validate/bundle-info、candidate import、CKRS audit/manifests、root manifest 全通過。
6. **安全/隱私**：Owner exact credential 0 命中；active/authored secret 0；PII 0；credential path literal 已移除；3 個 R3 immutable YouTube vendor public-client 常數以 RISK-22/F-26 明示揭露，不輸出值。
7. **公開交付**：R4 技術 commit `5ba14087d432c8d5b9f59c4bf90aaa0506e6cd43`、status commit `a924e2c8d6746f94bf22b8f1efd8a8f70fd76adb` 已推 `main`；fresh public clone readback 全數通過。其後本次 hygiene/closeout commit 移除冗餘探索檔並重建 354-file manifest。

## R4 admission state

- `AMBP/ADMISSION.json`：`ADMITTED_FOR_AMBP_EXECUTION_CONSTRUCTION`；execution/construction `OPEN`；product `NOT_RELEASED`。
- R4 bundle digest：`05993897168c0b9396a1d7efeccee3a3be46ec3a8f2b00d6e8a809984aceb747`；candidate import `formal=false`、`scope_state=OPEN`。
- Root manifest（final hygiene tree）：354 files / 25,076,158 bytes / `c438551aa80c6f66d80322f5f6d53efcd9e727356605d40f589ac0fb5c2ebda6`。

## R4 session promotion audit

| 類別 | 結果 |
|---|---|
| 通過並已升格 active/main/manifest | R4 master、four PACKs、bundle、candidate import proof、admission、acceptance/trace/tool/risk/oracle ledgers、audits、independent review、evidence、validators、scripts |
| 本地指定資料夾 | 全部位於 `C:\Projects\Agent_Workspace\CMITP_Workspace\`（`AMBP/`、`report/r4/`、`scripts/`、根文件） |
| 正確保留為歷史／read-only | R3 bundle/report、R2 direct delta/evidence、`AMBP/history/r3-ADMISSION.json`、`archive/` |
| 正確未升格（implementation/release HOLD） | CMITP 軟體實作、Desktop/Hermes Native E2E、成功 native tool-result loop/Code Mode/parallel/Subagent/Compaction/Resume、A/B gain、formal J5、product `RELEASED` |
| 錯誤放入 candidate/discard 的已過審項目 | **無**；R4 active tree 無 candidate/discard 子樹，final manifest 354/354 全數收錄 |

## R4 engineering hygiene

- 刪除冗餘探索證據 `report/r4/evidence/native-cli-tool-probe.json`（未被 admission/source-map/self-audit 引用，且已由 `native-cli-tool-probe-write.json` 覆蓋；原 secret scan receipt 為歷史掃描紀錄，不重寫已封存 evidence）。
- 清理 `scripts/__pycache__`；`.gitignore` 增加 `.pytest_cache/`、`*.tmp`、`*.bak`、`*~`。
- `run/` 僅刷新 Git stat 快取，bytes 與 R3 manifest 不變；無 untracked/scratch 殘留；工作樹 clean。
- 重建並驗證 final root manifest（354 files），`verify` 無 missing/unlisted/hash/bytes mismatch。

## R4 non-claims / remaining HOLD

CMITP 軟體尚未實作；Desktop/Hermes native E2E、成功 native tool-result loop／Apply Patch／Code Mode／parallel／Native Subagent／Compaction／Resume、credential canary、A/B gain、formal J5、product `RELEASED` 皆保持 `NOT_RUN/HOLD`。下一步為依 R4 AMBP 與 `construction-lease.json` 在授權 envelope 內開始下游產品施工；不得把 R4 construction admission 當作產品發布。

---

# CMITP v0.1.0 R3 — Session CLOSEOUT (HISTORICAL)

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


---

## R5 Closeout — CMITP v0.1.0 Thin Management Pack Implementation (STOP-SCALE)

- **Scope executed**: R4 AMBP downstream product implementation — `CMITP/` thin management pack (`inspect|plan|install|doctor|rollback|launch`, JSON envelope, CMITPReceiptV2, candidate tree digest, per-host state/receipts, crash-recovery journal, transaction/LKG, credential launcher + secret-echo redaction, conservative catalog, lock/version floor/credential doctor), 47/47 isolated CLI qualification, non-billed official preflight, isolated native Codex text/real shell tool-result loop/real Apply Patch qualification, listener trust preflight probe correction, A/B protocol sealed + `HOLD_NO_GAIN`, assurance readback, exhaustive 91-ID disposition ledger, independent review PASS, secret/PII rescan 0 hits, manifest rebuild/verify, Owner-authorized GitHub push + fresh public clone readback.
- **Admission vs release**: AMBP R4 remains `ADMITTED_FOR_AMBP_EXECUTION_CONSTRUCTION` / `CONSTRUCTION_OPEN`; **product remains `NOT_RELEASED` / `CANDIDATE_HOLD`**.
- **Disposition (unchanged per stop-scale)**: 91 AC IDs → **44 PASS** (37 PASS_ISO + 7 PASS_AUDIT) / **47 HOLD** (25 PARTIAL_HOLD + 22 NOT_RUN_HOLD). Single authority: `report/r4/implementation/implementation-disposition.tsv`; gate: `report/r4/implementation/evidence/release-gate.json` (`required_failed_count=51`).
- **Open HOLDs carried to next ticket**: A/B paid paired execution (listener trust preflight now PASS but 0 attempts; gain not certified), Desktop real-host activation (requires quiesce outside this process), Hermes real-host remediation (install-state lock), capability qualification (Code Mode, parallel, native subagents, Compaction/Resume, image, 1M context), credential shell-child/grandchild/MCP/hook canary (`NOT_OBSERVED` residual risk), formal independent AES exact-set assurance/J5, Owner release authorization, remaining PARTIAL_HOLD ACs (403/429 full auth matrix, full floor/drift matrix, native cancel/timeout, real kill injection, returned-model-bound identity receipt, wire-level portable Responses capture, publication readback is recorded in VERIFY).
- **Stop-scale compliance**: no new REQ/AC/WO, no AMBP edits, no bundle recompile, no paid A/B, no host activation, no second repair round beyond blocking fixes, no product release promotion. Blocking findings all fixed; advisory findings recorded in `independent-review.md` and `HANDOFF.md` (not fixed).
- **Final commits / readback**: see `VERIFY.md` Revision 5 publication readback section and final response.

- **Publication record**: technical commit `91d8164712a616946293c5b71b3d8e13ee2a63b7` pushed to `main`; fresh public clone readback PASS (remote=head, clean, lock reproduces, manifest verify 386 files sha256 `2cc0a59c…`, clone CLI qualification 47/47 PASS). A status-only closeout commit follows for VERIFY/CLOSEOUT/HANDOFF updates only.


## LATE INDEPENDENT SECURITY REVIEW — CLOSURE HELD (STOP-SCALE)

> Late second-round security review (`Ampere`, agent `01a2b2d6-09ba-7e00-9a3c-88b87f0e23cd`) returned **FAIL** after the first PASS was recorded. Per Owner stop-scale rule, no second repair round is opened; closure is **HOLD** with the following blocking list carried to the next ticket.

### Blocking (HIGH) — NOT repaired in this session
1. Quoted TOML keys/tables (`"profile" =`, `[model_providers."opencode-go"]`) are not matched by the unquoted regex guards in `CMITP/scripts/cmitp.ps1` (`Get-RootProfileValue` / duplicate-table check); install/launch could miss a non-direct effective profile and still inject credentials.
2. 600s launch timeout only kills the direct wrapper (`$p.Kill()`); `.cmd` child tree (cmd/node/grandchildren) may survive holding pipes and the injected `OPENCODE_API_KEY`; stdout/stderr task waits have no deadline after timeout.
3. `scripts/publish_implementation.py` fresh-clone manifest verification runs the original workspace's `build_release_manifest.py` (which resolves ROOT via `__file__`), so it verifies the original workspace, not the clone; `working_tree_clean_before` is not included in final `ok`.

### MEDIUM — recorded, not repaired
- Re-install after rollback reuses old baseline LKG (could override post-rollback external managed-root edits).
- Masked-string path comparisons may equate different absolute paths.
- Corrupt/unreadable state/journal JSON is silently ignored rather than fail-closed.
- Rollback reads state before acquiring the state lock.
- A/B listener trust PASS flag relies on admin-token file presence and metadata; no credential-exchange/auth-enforcement probe (A/B remains 0 attempts / HOLD_NO_GAIN, no gain claimed).
- Repo-wide absolute workspace paths remain in some historical/status docs; scanner PII patterns are narrow.
- `no_raw_secret_backup` doctor check is unconditional true (no backup write path exists).
- Rendering glitch (control bytes) in report Windows command line text.

### Final session status
- Product: `NOT_RELEASED` / `CANDIDATE_HOLD`; 91 AC disposition = 44 PASS / **47 HOLD** (unchanged).
- Independent review: **FAIL / open blocking**; implementation closure: **HOLD** (published technical artifacts remain available for next ticket).
- R5-12 review closure: **HOLD** (blocking list above); R5-13/R5-14 technical publication/readback executed; final status commit records this HOLD.

- **Final HOLD-record commit**: 將 late security FAIL/HOLD 記錄同步至 `independent-review.md`、`release-gate.json`（`required_failed_count=52`，含 `implementation_independent_review`）、`secret-pii-scan.json` 與重建 manifest（sha256 `6a6c75af…`）；推送後 fresh clone readback 見最終回覆。

---

## R6 ticket closure — A/B gain verification + real-host activation (2026-12-27; NO_GAIN, no activation)

- Outcome: sealed A/B protocol `CMITP-v0.1.0-AB-2026-12-26` executed (6 pairs x 2 arms, isolated CODEX_HOME, per-attempt budget ≤8 paid calls/512 output cap envelope/0 paid retry/0 fallback); 13 ledger rows (12 scored + 1 infra-invalidated original retained); oracle success A 6/6 = B 6/6; improved pairs wall-clock 2/6, tokens 3/6, success 0/6, failures 0/6 → gate **`NO_GAIN`** (`gain_certified=false`), paid calls upper bound 51.
- Sandbox popup root cause/fix: per-CODEX_HOME `.sandbox/setup_marker.json` missing → elevated provisioning UAC per fresh home; fixed by seeding snapshot of last provisioned home into every fresh isolated home (sandbox kept enabled); one non-paid seeded test lane PASS (0 provisioning markers, shell tool OK); no further popups.
- Real host: untouched (NO_GAIN branch); config.toml sha256 `29cac2e3…` unchanged; Legacy baseline/rollback path intact; main `$USER_HOME/.codex/.sandbox-secrets/sandbox_users.json` refreshed to current valid machine credentials after incident (config untouched, old file backed up).
- Disposition: 11 rows notes/evidence updated; 91 AC → 44 PASS (37 PASS_ISO + 7 PASS_AUDIT) / 47 HOLD (34 PARTIAL_HOLD + 13 NOT_RUN_HOLD); product remains `NOT_RELEASED` / `CANDIDATE_HOLD`; late security review blockers remain open for next ticket.
- Evidence: `report/r4/implementation/evidence/ab-status.json`, `evidence/ab-attempts.json`, `implementation-report.md` Revision 6, `report/r4/implementation/ab-ticket/` (GOAL/PLAN/TASKS/REPORT/toolchain receipt), `VERIFY.md` Revision 6.


---

## R7 — Dual-host completion ticket (2026-12-27; Owner-authorized activation, NO_GAIN preserved)
- Quiesce fix (target host only; name+path double check; explicit sandbox service exemptions) + 51/51 CLI qualification PASS; lock rebuilt.
- Desktop real host activated per Owner ruling (official direct primary; legacy kept manual fallback only; 3 fresh-session verifications PASS; requalified after declaration update with doctor 23/23 ok).
- Six real-host capability probes PASS; capability_matrix declarations opened via generator→lock→install receipt→doctor for 5 keys; conservative catalog flags unchanged.
- Hermes binding root cause (`HERMES_CODEX_HOME_UNAVAILABLE`) remediated by creating `$HERMES_HOME/codex-home`+baseline; real Hermes install/relaunch routed through scheduled-task/wscript watchdog outside Hermes process tree; all dry-runs PASS; deterministic closure + post_stage5 outputs authoritative after real self-exit trigger.
- Product remains `NOT_RELEASED` / `CANDIDATE_HOLD`; 91 AC = 44 PASS / 47 HOLD; A/B NO_GAIN unchanged (no gain certified).


## R8 — Credential delivery fix ticket (2026-12-27)
- Owner direct Codex Desktop/CLI now resolves env_key OPENCODE_API_KEY from HKCU User environment (zero manual action); key value never in config/repo/log/evidence.
- Owner-path verification 3/3 PASS (no cmitp launch, no injection); Hermes entry 3/3 PASS; sandbox install prompt loop fixed by seeding valid installed sandbox state into Hermes codex-home (marker+secrets identical, zero prompt, probes marker unchanged); Stage5 Hermes rerun four behaviors PASS (desktop parity).
- Rollback/removal dryrun PASS; AES/CKRS plugin dual-host readback PASS; 10-item completion checklist recorded with cognitive acceptance PENDING; NO_GAIN/CANDIDATE_HOLD unchanged.


---

## R8 session closure（2026-12-27T02:48:11Z）
- 機械驗收完成：雙宿主啟用、憑證交付、Stage5 確定性探測、沙盒預種、證據回寫與 readback 均完成（commit 8d4d6d0）。
- PENDING_CONTINUATION（移交下一票，不得視為完成）：認知驗收、Hermes 真機 rollback、AES/CKRS 雙入口實呼叫、Hermes [windows] sandbox 正式寫入、密鑰檔 ACL 收緊。
- 產品維持 NOT_RELEASED/CANDIDATE_HOLD、44 PASS/47 HOLD；NO_GAIN 紀錄不變。
