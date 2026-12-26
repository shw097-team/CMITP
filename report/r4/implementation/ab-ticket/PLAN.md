# CMITP v0.1.0 A/B Ticket — PLAN

> 依賴：`GOAL.md`（本目錄）、封存 protocol `report/r4/implementation/evidence/ab-protocol.json`、`report/r4/construction-lease.json`。
> 本 PLAN 描述**執行與控制流程**；狀態以 `TASKS.tsv` 為單一權威，判定以 main agent 為準。

## 1. 角色與寫入範圍（disjoint write scopes）

| Role | 責任 | 可寫範圍 | 不可做 |
|---|---|---|---|
| **Main agent**（supervisor，唯一 canonical writer） | 預算／judgment／pause-resume、執行 `ab_paid_runner.py`（init/pair/finalize/status）、activation／rollback、所有 canonical evidence、docs、commit/push | `report/r4/implementation/evidence/**`、`report/r4/implementation/implementation-disposition.tsv`、`implementation-report.md`、`CMITP/**`（僅 install 經 cmitp.ps1 之 state）、`VERIFY.md`／`CLOSEOUT.md`／`HANDOFF.md`／`TASKS.md`／`README.md`／`RELEASE-MANIFEST.json`、真實宿主（僅 GAIN 分支並先備份） | 不得繞過 gate 宣告 GAIN／RELEASED |
| **Lane 1 — sandbox diagnostics** | 找出 fresh isolated `CODEX_HOME` 觸發 `codex-windows-sandbox-setup` popup 的根因；提出並以**單一測試 lane** 驗證修正 | `scratch/lane1-sandbox/**`；草案 `report/r4/implementation/ab-ticket/lanes/lane1-sandbox.md` | 不改 runner／product 正式檔；不執行付費 lane 以外之 pair；不繞過 sandbox |
| **Lane 2 — runner audit（read-only）** | 審計 `ab_paid_runner.py`／ledger／isolation／budget／stop／denominator／gate 數學，列缺陷（file:line） | `report/r4/implementation/ab-ticket/lanes/lane2-runner-audit.md` | 不改 runner；不跑 Codex lane；不執行 finalize |
| **Lane 3 — ticket docs & receipt** | `GOAL.md`／`PLAN.md`／`TASKS.tsv`／`toolchain-receipt.json`／`writeback-templates.md`；非付費 toolchain 驗證 | `report/r4/implementation/ab-ticket/**`、Hermes scratch（非 evidence） | 不改 canonical evidence／product／host；不跑 Codex lane；不執行 governance |

Canonical evidence 檔（`ab-status.json`、`ab-attempts.json`、`release-gate.json`、`host-binding-readonly.json`、`capability-matrix.json`、`secret-pii-scan.json`、`RELEASE-MANIFEST.json`）**僅 main agent** 寫；Lane 交付草案與審計，由 main 合併。
`$SCRATCH/ab-run/`（目前 `$USER_HOME\AppData\Local\hermes\profiles\<profile>\cache\scratch\ab-run`）存 `plan.json`、`attempts.jsonl`、`attempts/<TASK>-<ARM>/`、`stop.json`；不進 repo。

## 2. 依賴圖

```
T-00 Owner 授權＋pause gate
  └─► T-01 listener trust preflight ──► T-02 protocol seal／run init
                                           │
                                           ├─► T-03 sandbox popup 修正＋單一測試 lane（Lane 1）
                                           └─► T-04 runner audit（Lane 2，可並行）
T-03 PASS ──► T-05 pair1 arm A 重跑（先完成原 pair）
T-03 PASS ──► T-06..T-10 pairs 2..6（依 plan 順序序列執行；每對完成才下一對）
T-05..T-10 ──► T-11 finalize／gate
T-11 ──► GAIN? ──┬─ 是 ─► T-12 rollback 就緒檢查 ─► T-13 activation（備份+install） ─► T-14 fresh session 三驗證 ─► 全部 PASS ─► T-17
  │               │                                   └─ 任一失敗 ─► T-15 立即 rollback ─► T-17
  └─ 否 ─► T-16 no-activation（宿主不觸碰） ─► T-17
T-17 writeback ─► T-18 secret scan + manifest ─► T-19 commit/push + public clone readback ─► T-20 final report
```

## 3. Steps（含 acceptance evidence）

| Step | 動作 | 依賴 | 執行者 | Acceptance evidence |
|---|---|---|---|---|
| T-00 | Owner 授權執行／預算；Owner pause 後停止所有 Codex lane | — | Owner + main | Owner 指示；pause 期間無 Codex lane |
| T-01 | Listener trust preflight（多端點、OS rows、PID／exe／script hash／user／commandline／bind／auth boundary） | T-00 | main | `ab-status.json` `listener_trust_preflight_passed=true`；PID 15380 bun.exe router.ts；`127.0.0.1:10102` LISTEN；`::1` TIMEOUT；hash 相符（Lane 3 2026-12-27 00:11 重跑 preflight 輸出至 scratch，PASS） |
| T-02 | Protocol seal（既有）＋`ab_paid_runner.py init --run-root … --key-file …` | T-01 | main | `ab-protocol.json` protocol_sha256 `b5ff0aa5…`；`plan.json` seed 20261226、6 pairs、order 如 GOAL §2 |
| T-03 | Sandbox popup 根因診斷＋修正方案＋**單一測試 lane** | T-02 | Lane 1 | 單一測試 lane 0 個 `codex-windows-sandbox-setup` popup、無 elevated setup 重觸、ledger 有對應測試列、修正步驟書面化（`lanes/lane1-sandbox.md`） |
| T-04 | Runner audit：ledger 完整性、isolation、budget enforcement、stop rules、denominator、gate 數學 | T-02 | Lane 2 | `lanes/lane2-runner-audit.md` 每項 PASS／FAIL（含 file:line）；無未解 blocking 缺陷才 resume |
| T-05 | Pair 1（AB-T1，order B→A）：B 已完成；A 須於 T-03 PASS 後重跑 | T-03 | main | ledger 同時含 `AB-T1-B`（ok）＋原 `AB-T1-A`（`infra_invalidated` 保留）＋新 `AB-T1-A`；B oracle ok、A oracle 有判定 |
| T-06 | Pair 2（AB-T2，B→A） | T-03, T-04, T-05 | main | 兩臂各 1 列在 ledger；oracle 判定；paid calls ≤8；無 retry |
| T-07 | Pair 3（AB-T3，A→B） | T-06 | main | 同上 |
| T-08 | Pair 4（AB-T4，A→B） | T-07 | main | 同上 |
| T-09 | Pair 5（AB-T5，A→B） | T-08 | main | 同上 |
| T-10 | Pair 6（AB-T6，B→A） | T-09 | main | 同上；6 pairs 完成 |
| T-11 | `ab_paid_runner.py finalize`；寫 `ab-status.json`／`ab-attempts.json`；gate 判定 | T-05..T-10 | main | `result` ∈ {`GAIN_CERTIFIED`,`NO_GAIN`}；`attempts_recorded` == ledger 列數；`paid_calls_used` == 加總；`pairs_completed`；`gain_certified`；gate 計算可從 ledger 重播；若 stop 則 `result=NO_GAIN` |
| T-12 | **Rollback 就緒檢查**（activation 前置）：列備份位置／還原命令／驗證方法 | T-11（GAIN） | main | 真實宿主 config 現況 sha256 `29cac2e3…`（18,817 bytes）、備份 hash、rollback 後預期 `effective_route=legacy_or_invalid` 與 doctor 差異已書面化；否則不進 T-13 |
| T-13 | **GAIN 分支**：quiesce 確認 → 備份真實宿主 config → `cmitp.ps1 install --host desktop` | T-12 | main | 無 force-kill；Codex 程序已自然結束；備份 hash 記錄；install receipt `ok=true`；`inspect` 顯示 `effective_route=official_direct`、managed block present、Legacy 手動 fallback 保留 |
| T-14 | **GAIN 分支**：fresh Codex session 驗證 text + real shell tool loop + real Apply Patch real edit | T-13 | main | 三項全 PASS 的 session 證據（遮罩後）＋ receipt；任一 fail → T-15 |
| T-15 | **條件式 rollback**：任一 T-13／T-14 失敗即執行 `cmitp.ps1 rollback --host desktop` | T-13/T-14 fail | main | config sha 回到備份值；`effective_route` 回 Legacy；rollback receipt；`NOT_RELEASED` |
| T-16 | **NO_GAIN／HOLD 分支**：真實宿主不觸碰，產品維持 `CANDIDATE_HOLD`／`RELEASED=false` | T-11 非 GAIN | main | `ab-status.json` result／gain_certified=false；真實宿主 config sha 仍為 `29cac2e3…`；release-gate `CANDIDATE_HOLD` |
| T-17 | Evidence／docs writeback（清單見 `writeback-templates.md`） | 分支結束 | main | 所有受影響檔更新且保留既有不變量；`release_gate.py` 重跑；disposition 91 IDs 不變 |
| T-18 | Secret/PII scan＋manifest rebuild | T-17 | main | `secret-pii-scan.json` ok=true 0 hits；`RELEASE-MANIFEST.json` 重建並含新檔 |
| T-19 | Commit／push＋fresh public clone readback | T-18 | main | 遠端 HEAD；fresh clone 檔案 hash 相符；public readback 記錄 |
| T-20 | Final report（結果、gate 數學、activation／no-activation、殘餘 HOLD） | T-19 | main | 最終報告＋TASKS.tsv 全數終態 |

## 4. 分支（branch）決策

### 4.1 目前：PAUSE（Owner）
- 不可執行任何 Codex lane（含 arm A 重跑與 pairs 2–6）。
- 可執行：非付費診斷（Lane 1）、runner audit（Lane 2）、文件／receipt（Lane 3）。
- 解除條件：Lane 1 修正以**單一測試 lane** 驗證通過 ＋ main 重新確認預算與授權。

### 4.2 GAIN → activation
- 條件（全部）：6 pairs 完成、無 stop、`success_rate_B ≥ success_rate_A`、無 degradation pair、任一 metric `improved_pairs ≥ 4`、preflight 仍 PASS。
- 必經 T-12 → T-13 → T-14；三項 session 驗證缺一不可。
- 任何一步失敗 → T-15 rollback；不重試 install、不自動 fallback。

### 4.3 NO_GAIN／HOLD → no activation
- 真實宿主**零寫入**（`inspect` 只讀；驗證 config sha 不變）。
- 只做 writeback；`release-gate.json` 仍 `CANDIDATE_HOLD`；`product_release_state` 仍 `NOT_RELEASED`。
- 如因 401／402／403／429 停止：記錄 error 類別（不得記金鑰值），不重跑；等 Owner 決議。

### 4.4 ROLLBACK
- 觸發：T-14 任一驗證失敗、install 後 inspect 非 `official_direct`、install receipt fail、或 Owner 要求。
- 步驟：停止新 session → `cmitp.ps1 rollback --host desktop` → 驗證 config sha／route／doctor → 記錄 receipt → 通知 main 停止後續 publish 並回報 Owner。
- 不刪除 install 期間任何 receipt／backup 只讀證據。

## 5. 執行期間的預算／停止機制（main only）

1. 每個 attempt 開始前確認：run-root、key file 路徑（僅傳 path，不讀值入輸出）、pair 號。
2. `ab_paid_runner.py pair --run-root <dir> --key-file <owner-key-file> --pair N`：runner 內部以 8 paid calls／512 tokens envelope／0 retry／0 fallback／210 s timeout 執行，寫 `stop.json` 即停止後續 pair。
3. 每 pair 後 `status --run-root <dir>` 讀回：attempts、oracle、calls、ms、stop。
4. 任何 401/402/403/429／quota uncertainty：立即停，不重試。
5. 每 pair 後由 main 檢查 ledger 是否新增非預期列、secret 掃描、popup／互動式視窗殘留。
6. 全 6 pairs 完成才 finalize；finalize 不接受手動指定結果。

## 6. Denominator／exclusion 規則

- 所有 ledger 列（含失敗、timeout、infra abort）永久保留、計入 denominator。
- 唯一可重跑：經獨立驗證屬臂外之基礎設施故障（本次 pair1 arm A `infra_invalidated`，原因 `sandbox setup popup storm from fresh isolated CODEX_HOME missing .sandbox provisioned state`）；原列保留，重跑列 append。
- 不得事後刪列、改列、改 protocol、改 oracle、改 gate 閾值。

## 7. 風險與預先處置

| 風險 | 徵兆 | 處置 |
|---|---|---|
| Sandbox setup popup storm | 每 attempt 彈 `codex-windows-sandbox-setup` | 隔離 `CODEX_HOME` 預先 provision `.sandbox` 狀態；單一測試 lane 驗證；不繞 sandbox |
| Session 環境 `CODEX_HOME` 汙染 | `inspect` 指向 scratch `abtest` 而非 `$USER_HOME\.codex` | 執行真實宿主 instruction 前 `env -u CODEX_HOME`；以 config sha `29cac2e3…` 確認 |
| 金鑰外洩 | 任何輸出含 key | 只用 env_key／child env；secret scan；`secret_leak_detected` 立即 stop |
| 429／quota | HTTP 429 | 立即停、不重試；記錄類別不含憑證 |
| Ledger 與 status 不一致 | `attempts_recorded` ≠ 列數 | finalize 由 ledger 推導；writeback 前以 python 重算 |
| Stale HOLD 文件 | `ab-status.json` 仍 attempts=0 | T-17 才最終更新；在那之前對外說明以 TASKS.tsv 為狀態權威 |
| 誤宣告增益 | 未跑滿 6 pairs 即稱 gain | gate 要求 `pairs_completed == 6`；且無 stop |

## 8. 發布前驗證關卡（main，於 T-17／T-18）

- `python -B CMITP/tests/qualification/release_gate.py`（重算 `release-gate.json`）
- `python -B scripts/validate_r4_ledgers.py`（若 applicable；不得改 R4 歷史）
- `python -B scripts/scan_implementation_secrets.py --opencode-key-file … --github-cred-file …`
- `python -B scripts/build_release_manifest.py` 然後 manifest verify
- 核對 `implementation-disposition.tsv` 91 IDs == `acceptance-cases.tsv`
- `git diff` 確認 AMBP／`archive/`／`run/`／`direct-revision/`／`source/` 無改動

## 9. 產物對照

| Artifact | Path |
|---|---|
| Seal | `report/r4/implementation/evidence/ab-protocol.json` |
| Run plan | `$SCRATCH/ab-run/plan.json` |
| Attempt ledger | `$SCRATCH/ab-run/attempts.jsonl` → 終態 `report/r4/implementation/evidence/ab-attempts.json` |
| Status | `report/r4/implementation/evidence/ab-status.json` |
| Gate | `report/r4/implementation/evidence/release-gate.json` |
| Ticket state | `report/r4/implementation/ab-ticket/TASKS.tsv` |
| Ticket docs | `report/r4/implementation/ab-ticket/{GOAL,PLAN,writeback-templates}.md`、`toolchain-receipt.json` |
