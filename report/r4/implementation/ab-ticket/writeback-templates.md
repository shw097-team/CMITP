# CMITP v0.1.0 A/B Ticket — Evidence & Doc Writeback Templates

> 用途：執行結束（GAIN／NO_GAIN／HOLD／ROLLBACK 任一）後，main agent 依本清單做最終寫回。
> **唯一 writer：main agent**。Lane 只交草案（`ab-ticket/lanes/**`）；Lane 不寫 canonical evidence／product／host。
> 本清單是 checklist，不是新規範；所有欄位名以實際檔案 schema 為準。每一列「Preserve」欄的值**不得遺失或覆寫**。

## 0. 觸發矩陣（最少要做的寫回）

| 檔案／區塊 | GAIN + activation PASS | NO_GAIN / HOLD | ROLLBACK（activation 失敗） |
|---|---|---|---|
| `ab-attempts.json` | 必須（new） | 必須（new） | 必須（若已 finalize） |
| `ab-status.json` | 必須（GAIN_CERTIFIED） | 必須（NO_GAIN） | 必須（NO_GAIN 或回退） |
| `host-binding-readonly.json` | 重讀並更新（official_direct） | **不動** | 重讀確認回到 legacy |
| `implementation-disposition.tsv` | 相關列更新 | 僅備註更新 | 僅備註更新 |
| `implementation-report.md` | §3.5／§5／§7 更新 | §3.5／§5／§7 更新 | §3.5 記 rollback |
| `release-gate.json` | 重算 | 重算 | 重算 |
| `VERIFY.md`／`CLOSEOUT.md`／`HANDOFF.md`／`TASKS.md` | 更新 R5 段落 | 更新 R5 段落 | 更新 R5 段落 |
| `ab-ticket/TASKS.tsv` | 全數終態 | 全數終態 | 全數終態 |

## 1. Evidence 檔（`report/r4/implementation/evidence/`）

- [ ] **`ab-attempts.json`**（目前不存在；`finalize` 建立，kind `CMITPABAttemptsLedger`）
  - 來源：`$SCRATCH/ab-run/attempts.jsonl` 全列（mask 後）；`runner_sha256`=`2b42d250…f663`、`protocol_sha256`、`plan`、`listener_trust_preflight`、`summary`、`limitations`。
  - **Preserve／Must include**：pair 1 `AB-T1-A` 的 `infra_invalidated=true` 原列（含 `stop_flag=infra_sandbox_setup_popup`）**必須保留**；重跑列 append 在同一 ledger；`attempts` 不得刪列、不得改列、不得改 `order`。
  - Verify：`len(attempts)` == `ab-status.attempts_recorded`；`sum(paid_calls_upper_bound)` == `paid_calls_used`；重跑 pair 1 後 AB-T1 有 3 列（B、A-orig、A-rerun）。

- [ ] **`ab-status.json`**（現值：result `HOLD_NO_GAIN`、attempts 0、paid 0、gain false）
  - 更新：`result` ∈ {`GAIN_CERTIFIED`,`NO_GAIN`}（**字面值** `GAIN_CERTIFIED` 才滿足 gate check `ab_gain_measured`）、`gain_certified`、`attempts_recorded`、`paid_calls_used`、`pairs_completed`、`summary`、`reason`、`claims`（`PAIRED_AB_EXECUTED`）、`attempts_ledger_ref`、`legacy_listener_trust_preflight`、`captured_at`。
  - **Preserve**：`protocol_sha256`=`b5ff0aa5…c57ed`（與 `ab-protocol.json` 相同）；`superseded_preflight_attempts` 舊元素（探針修正前誤判 HOLD 之記錄）**附加不刪**；`superseded` 追加時保留 `previous_result`/`previous_reason`（finalize 會自動 append 一筆 `HOLD_NO_GAIN` 被取代記錄）。
  - Verify：`protocol_sha256` == protocol 值；`attempts_recorded` == ledger 列數；`result` 與 `gain_certified` 一致；無金鑰字串。

- [ ] **`release-gate.json`**（現值：gate_result `CANDIDATE_HOLD`、product_release_state `NOT_RELEASED`、14 checks、failed=[ab_gain_measured, desktop_real_host_native_activation, hermes_real_host_native_activation, implementation_independent_review, owner_release_authorization]）
  - 動作：改完 disposition／其它 evidence 後**只以** `python -B CMITP/tests/qualification/release_gate.py` 重算（`--out` 可用）；勿手改。
  - **Preserve**：`claim_scope`（`LOCAL_STRUCTURAL_AND_ISOLATED_EVIDENCE_ONLY; TEST_ENV_ONLY; no formal J5 or host attestation`）；`product_release_state=NOT_RELEASED`（除非 Owner 明文 release）；`owner_release_authorization` 仍 false；`hermes_real_host_native_activation` 仍 false（Hermes host 不在本 ticket）；`required_failed` 清單由重算產生，不得手動刪。
  - 注意：`acceptance_disposition.disposition_sha256` 會因 disposition 更新而變；`checks` 14 項 id 不得改名。
  - 只有 `desktop_real_host_native_activation` 可因成功 activation 而轉 ok（需 `host-binding-readonly.json` 內 desktop `effective_route=="official_direct"`）；`ab_gain_measured` 需 `result=="GAIN_CERTIFIED"` 且 `gain_certified is True`。

- [ ] **`host-binding-readonly.json`**（現值：desktop config sha `29cac2e3…0d56`、18,817 bytes、`effective_route=legacy_or_invalid`、`route_ok=false`、hermes `available=false`）
  - GAIN：`env -u CODEX_HOME` 重跑 `cmitp.ps1 inspect --host desktop --json` 寫新 readback；**Preserve**：舊檔／舊 sha 以附加欄（如 `prior`／`baseline`）保留，`hermes` 區塊維持 `available=false` 不可捏造。
  - NO_GAIN／HOLD：**不改檔**；只需確認 desktop config sha 仍為 `29cac2e3…0d56`（寫入最終報告，不一定要重寫此檔）。
  - ROLLBACK：重讀並記回 legacy；舊值保留。

- [ ] **`capability-matrix.json`**（現值：counts total 20 / verified 11 / unverified_pending 9 / catalog_claim_true 5）
  - 僅在對應 capability 有本 ticket 新 oracle 時改狀態；**Preserve**：`unverified_pending >= 1`（release-gate check 要求）、`catalog_claim_true` 不因本 ticket 改動、未證能力保持 observe/false。

- [ ] **`secret-pii-scan.json`**（現值 ok=true、exact/pattern/pii 皆空，15:45Z）
  - 最後重跑 `python -B scripts/scan_implementation_secrets.py --opencode-key-file <owner-key-file> --github-cred-file <owner-cred>`；**Preserve**：`claim_scope`、`limitations`、R3 公開 vendor 常數分類註記（不記值）；新檔覆寫後確認 `ok=true`、`exact_credential_hits=[]`、`pattern_hits=[]`、`active_pii_hits=[]`。

- [ ] **（選）`toolchain` 證據**：本票 `ab-ticket/toolchain-receipt.json` 已記非付費 toolchain；不需寫進 `evidence/`。

## 2. Disposition 與報告

- [ ] **`report/r4/implementation/implementation-disposition.tsv`**
  - 現值：91 rows；`PASS_ISO 37`、`PASS_AUDIT 7`、`PARTIAL_HOLD 25`、`NOT_RUN_HOLD 22`；sha `121c7f9a…`（在 release-gate 內）。
  - **Preserve**：**91 個 id 集合必須與 `report/r4/acceptance/acceptance-cases.tsv` 完全相同**（gate check `acceptance_disposition_exhaustive`）；既有 44 個 PASS（PASS_ISO／PASS_AUDIT）不得改；不得新增／刪除 id、不得改欄位順序（`id\tstatus\trelease_pass\tevidence\tnote`）。
  - 本 ticket 相關、且有證據時才可改的列：
    - A/B 執行／結果：`D-AC-06`、`R4-AC-19`、`AC-037`、`AC-038`、`AC-039`（`AC-034` 僅於 oracle 範圍被充分覆蓋時）。
    - Legacy manual fallback：`D-AC-08`、`R4-AC-15`、`AC-049`（本 ticket 只在 activation 後保留手動 fallback；無 activation 則不改）。
    - 真實宿主：`AC-022`（僅 GAIN + T-13/T-14 全 PASS 才可能升）；`D-AC-11` 需 Desktop **與** Hermes 皆 direct（Hermes 現為 unavailable → 維持 HOLD）；`AC-024`、`R4-AC-11` 維持 HOLD。
    - Release gate：`AC-048` 維持 HOLD（尚有多項 required 未過＋Owner release 未授權）。
  - **明確不得因本 ticket 而升**：`AC-015`（Code Mode）、`AC-016`（parallel）、`AC-019`（resume）、`AC-020`（compaction）、`AC-021`（native subagent）、`AC-044`（long context/compaction）、`D-AC-01`、`D-AC-11`、`R4-AC-13`（shell-child canary）、`R4-AC-23`（S1–S5 dry-run）——它們只是以 `ab-status.json` 當通用證據，本 ticket 未測其能力。
  - GAIN：只依上列證據升對應列（`release_pass=yes` 僅當 gate 支持）；其餘維持 HOLD。
  - NO_GAIN/HOLD：不升任何列；`D-AC-06`／`R4-AC-19` note 更新為「paired A/B executed, result NO_GAIN, attempts=N；原 infra-invalidated 列保留」。ROLLBACK：`AC-022` 維持 HOLD，note 記錄 rollback receipt。
  - 每個改列 `evidence` 欄需含 `ab-status.json`、`ab-attempts.json`、`ab-protocol.json`（已有者保留）。

- [ ] **`report/r4/implementation/implementation-report.md`**
  - 更新段：`### 3.5 A/B`（改為實測結果／attempts／gate 數字／stop 原因）、`## 5. 未完成／HOLD 清單` 第 5 項、`## 7. 結論`（`44 PASS`、`CANDIDATE_HOLD` 等敘述需與新 gate 一致）。
  - **Preserve**：`§3.1` 47/47、`§3.2` preflight PASS、`§3.3` native（13 paid calls）等既有數字（未重測不改）；`§1` FACT／DECISION 分離；協議 sha `b5ff0aa5…`；`§6` RACI 與 RCA 段落；Claim ceiling（6-pair 工程訊號，非統計認證）。

- [ ] **`report/r4/implementation/README.md`**（evidence index 表）
  - 新增 `ab-attempts.json` 列；更新 `ab-status.json` 描述（目前寫 `HOLD_NO_GAIN`、0 attempts）；加入 `ab-ticket/` 入口列。

- [ ] **根 `README.md`**
  - 只改 claim ceiling 內「A/B gain（`HOLD_NO_GAIN`…）」與表格列；**Preserve**：其它 claim 句、`NOT_RELEASED`、R3 歷史句、工具鏈版本；GAIN 時勿寫成 `RELEASED`（發布另需 Owner authorization）。

- [ ] **`report/r4/implementation/ab-ticket/TASKS.tsv`**
  - 將所有 task 改終態（`done`／`blocked`＋原因）；`updated_at` 更新；`note` 記錄最後結果、gate 數字、rollback／no-activation 事實。
  - **Preserve**：8 欄schema、21 列 task id 不變（新增子任務只能 append）。

## 3. 頂層狀態／歷史文件（僅動 CURRENT R5 段落）

- [ ] **`VERIFY.md`**：R5 Implementation Verification 段加「A/B gain verification + activation」小節（指令、結果、HEAD、publication readback）。**Preserve**：R4／R3（HISTORICAL）段落、既有 hash／commit 記錄。
- [ ] **`CLOSEOUT.md`**：R5 Closeout 段更新結果（GAIN→activation 或 NO_GAIN/HOLD）；**Preserve**：`R3 HISTORICAL`、`R4 outcome`、late security review 3 HIGH open 段（本 ticket 不改它）。
- [ ] **`HANDOFF.md`**：`## 目前狀態` 與 `## 下一票待辦`；**Preserve**：late security review blockers 段、R3／R4 歷史段。
- [ ] **`TASKS.md`**：Revision 5 表格新增 A/B ticket rows 或更新現有狀態；**Preserve**：R4／R5 既有列。
- [ ] **`AGENTS.md`**：除非 Owner 要求，否則不改。

## 4. Manifest／Commit／Public readback

- [ ] **`RELEASE-MANIFEST.json`**（現值 386 files；`build_release_manifest.py` 產生）
  - 所有寫回完成後 `python -B scripts/build_release_manifest.py`；**Preserve**：`product_release_state=NOT_RELEASED`、`admission_status`（AMBP 不動）、納入路徑規則（`AMBP`/`CMITP`/`report`/`direct-revision`/`run`/`source`/`scripts`／根檔案；排除 `archive/`、`scratch/`）。
  - 確認 `ab-ticket/**` 與 `ab_paid_runner.py` 已入 manifest（`report/` 與 `CMITP/` 在 include roots 內）。
- [ ] **`CMITP/cmitp.lock.json`**：本 ticket **不改產品檔**→ 不需重建；若動到 `CMITP/**`（不該發生）才依 `scripts/build_cmitp_lock.py` 重建並重跑 CLI qualification。**Preserve**：lock 內所有既有 hash。
- [ ] **git**：`git add` 明確列出（含 `ab_paid_runner.py`、`ab-ticket/**`、evidence、docs），語意 commit → Owner-authorized push → fresh public clone readback（remote HEAD、關鍵檔 hash 比對）寫入 `VERIFY.md`。
- [ ] **`ab-ticket/REPORT.md`**（T-20）：結果、gate 數學（pairs、success A/B、metric improved counts、stop）、activation／no-activation、rollback（如適用）、殘餘 HOLD、claim ceiling。

## 5. 必須保留的既有值（摘要表）

| 值 | 現值 | 為何不可失 |
|---|---|---|
| protocol sha256 | `b5ff0aa5710e14a4e8c8015629760afe59a966050c4db26d5258d13fbcac57ed` | 封存協議不可 post-hoc 修改；gate 比對 `ab-status.protocol_sha256` |
| protocol status | `SEALED_BEFORE_RUN` | gate check `ab_protocol_sealed_matches_status` |
| 真實宿主 desktop config | sha `29cac2e3…0d56`、18,817 bytes、`effective_route=legacy_or_invalid` | 出廠基線；rollback 驗證與「NO_GAIN 宿主未動」證明 |
| Hermes host | `available=false` | 不得捏造可用／receipt |
| disposition | 91 IDs；PASS_ISO 37／PASS_AUDIT 7／PARTIAL_HOLD 25／NOT_RUN_HOLD 22；sha `121c7f9a…` | gate 窮盡性；PASS 不得回退 |
| release-gate | `CANDIDATE_HOLD`／`NOT_RELEASED`；14 checks；`owner_release_authorization=false` | 發布保留給 Owner |
| `ab-status` 舊誤判 | `superseded_preflight_attempts[0]`（沙盒 TIMEOUT 誤判記錄） | 追蹤性；只能附加 |
| pair1 arm A infra 列 | `infra_invalidated=true`、`stop_flag=infra_sandbox_setup_popup`、0 paid calls | exclusion 規則：原列保留、不得刪 |
| 既有證據數字 | CLI 47/47；native 13 paid calls；preflight ok；secret scan 0 hits | 未重測不可改 |
| manifest | 386 files；`product_release_state=NOT_RELEASED` | 重建後需覆蓋新檔且不降狀態 |
| 歷史段落 | VERIFY／CLOSEOUT／HANDOFF 的 R3/R4 historical；CLOSEOUT late security review 3 HIGH；`AMBP/history` | 不可覆寫 |
| 產品／AMBP 檔 | `CMITP/**`、`AMBP/**` 不應變動 | 本 ticket 無新 REQ/AC/WO、無產品功能擴張 |

## 6. 收尾前檢查（main）

- [ ] `python -B CMITP/tests/qualification/release_gate.py` 重算成功；開啟檔案看 `gate_result`／`required_failed`／`acceptance_disposition`。
- [ ] python 一行驗：`disposition` id 集合 == `acceptance-cases.tsv` id 集合（91）；`ab-status.attempts_recorded == len(ab-attempts.attempts)`；`paid_calls_used == sum(...)`。
- [ ] `secret-pii-scan.json` 0 hits；`RELEASE-MANIFEST.json` 重建；`git diff` 確認 `AMBP/`、`archive/`、`run/`、`direct-revision/`、`source/` 無改動。
- [ ] 無任何輸出含 credential 值（grep 證據目錄關鍵字樣式）。
- [ ] `TASKS.tsv` 全列有終態＋`updated_at`。
