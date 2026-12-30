# CMITP v0.1.0 — CURRENT HANDOFF（2026-12-29；票51 後）

> 本區為最新交接入口。以下所有舊 R4/R5/R6/R7/R8 交接段均為 **HISTORICAL / SUPERSEDED**，只作歷史保留。

## 現況一句話

- 產品 `NOT_RELEASED / CANDIDATE_HOLD`；AMBP R4 `ADMITTED_FOR_AMBP_EXECUTION_CONSTRUCTION` / `CONSTRUCTION_OPEN`。
- VT-01～VT-10 已結案（91 AC = 50 PASS / 41 HOLD）；卡34 快捷換 KEY 小視窗已結案（35/35＋82/82＋sealed readback）。
- 票51 已把 VT 殘餘 11 列全量 disposition 到零無主，並同步 `README.md` / `HANDOFF.md` / `CLOSEOUT.md`；點名 6 項已核銷或具名擱置。
- R-04（Desktop 真宿主新 lock）／R-05（Hermes 新 Vercel profile 綁定）仍由 `OWNER-AUTH-20261229-HOST-BINDING-R04-R05` 常設條件授權排隊等安靜窗口；accepted lock sha256 `d2428ea4928f085fca64f075b634e497f2e3d54b45639dc96cbe6ff64f1c1166` 必須保持不變。

## 下一 session 必讀（真相層順序）

1. `AGENTS.md`、`AMBP/ADMISSION.json`、`AMBP/README.md`
2. `report/r4/MASTER-BLUEPRINT.md`、`report/r4/research-report.md`
3. `report/r4/implementation/vercel-token-pass/closeout-report.md`、`owner-ledger.tsv`、`standing-authorization.json`
4. `report/r4/implementation/card34-key-switch/closeout-report.md`、`CARD34-SEALED-READBACK.json`
5. `report/r4/implementation/ticket51-residual-clearance/closeout-report.md`、`RESIDUAL-DISPOSITION.tsv`、`NAMED-ITEM-DISPOSITION.tsv`、`review/second-seat-review.json`
6. `report/r4/implementation/implementation-disposition.tsv`（91 列正本）

## 未關／真門（不得越界）

- 卡23 standing binding：gate 現為 `WAIT`（Hermes/Desktop 均非安靜）；不得在 binding 進行中改 lock/profile 指紋、不得中斷 Owner session、不得手動 tick/apply。
- Hermes sandbox `[windows]` 正式寫入／seeding 產品化、Hermes 真機 rollback：本票以隔離副本先驗，真機段擱置綁觸發（卡23 結案或 Owner 指定安靜窗口）。
- 真 KEY 在場實測、上推發布、Release/J5：Owner 保留；本票不碰真 KEY、不上推。
- VT 已降級的 Q3/Q4、429 真牆、1M 飽和、孫程序安全邊界、A/B `NO_GAIN` 均維持殘餘／HOLD，不升格。

## 變更／驗證入口

- 變更流程依 `AGENTS.md` §5；不可覆寫 R3/history；lock 指紋不得失效。
- 完整命令、證據、review 與封存讀回見票51目錄及各結案正本。

---

## 以下為歷史交接（HISTORICAL / SUPERSEDED；保留不刪）

# CMITP v0.1.0 R4 — New Session HANDOFF (CURRENT)

> 你正在接手 **CMITP v0.1.0 AMBP R4**。先讀 `AGENTS.md`、`AMBP/ADMISSION.json`、`report/r4/MASTER-BLUEPRINT.md`、`report/r4/research-report.md`、`VERIFY.md`、`CLOSEOUT.md` 與本檔。不要重做已完成的 R1/R2/R3 研究；R4 已通過獨立審查並發布。

## 1. 目前狀態（一句話）

- **產品版本：** CMITP `v0.1.0`
- **AMBP revision：** `R4`（`2026.12.26-cmitp-v010-r4-full-executable`）
- **Admission：** `ADMITTED_FOR_AMBP_EXECUTION_CONSTRUCTION`；execution/construction `OPEN`；product `NOT_RELEASED`
- **唯一正式 route：** OpenCode Go 官方 Responses direct `https://opencode.ai/inference/go/openai/v1` → `deepseek-v4.1-flash`
- **Legacy：** baseline A／Owner 手動 fallback only；禁止自動 fallback
- **Bundle digest：** `05993897168c0b9396a1d7efeccee3a3be46ec3a8f2b00d6e8a809984aceb747`（6 members，scope_state OPEN）
- **R4 technical commit：** `5ba14087d432c8d5b9f59c4bf90aaa0506e6cd43`（已推 main；fresh public clone readback PASS）
- **Root manifest：** 354 files / 25,076,158 bytes / `c438551aa80c6f66d80322f5f6d53efcd9e727356605d40f589ac0fb5c2ebda6`（final hygiene tree）
- **Session promotion audit：** 所有通過之 R4 artifacts 均為 active/main/manifest；無被誤置 candidate/discard 的已過審項目；未執行產品 qualification 保持 HOLD；冗餘 probe 已刪除，工作樹 clean。
- **Publication commits：** `5ba1408`（R4 technical admission/evidence）、`a924e2c`（status closeout）；其後 final hygiene/closeout commit 移除冗餘檔並更新 status docs；最終 HEAD 以 `git log -1` 為準。

## 2. 權威入口

1. `AGENTS.md`
2. `AMBP/ADMISSION.json`、`AMBP/README.md`
3. `report/r4/MASTER-BLUEPRINT.md`、`report/r4/research-report.md`
4. `report/r4/sources.json`、`report/r4/traceability.json`
5. `report/r4/construction-lease.json`、`report/r4/OWNER-REQUEST.md`、`report/r4/OWNER-AUTHORIZATION.json`
6. `report/r4/acceptance/`（requirements/AC/WO/oracles/tools/risks/future-intents/findings）
7. `report/r4/reviews/independent-review.md`、`report/r4/evidence/self-audit.json`
8. `report/r4/bundle/`、`report/r4/verification/`、`RELEASE-MANIFEST.json`
9. R3 history: `AMBP/history/r3-ADMISSION.json`、`run/research-report.md`、`direct-revision/`、`archive/`（唯讀）

## 3. 已完成（不要重做）

- R3 研究與官方 direct HTTP smoke、R4 direct HTTP probe（含 `previous_response_id` 400 與完整 conversation tool-result 200）
- 隔離 Native Codex CLI 單回合 direct route 實測（exit 0、回 OK）；policy-blocked tool loop 與 sandbox network failure 原樣保留
- R4 AMBP four-PACK、MASTER、acceptance/trace/tool/risk/oracle ledgers
- PA Blueprint Compiler 0.6.1 compile preflight、bundle 驗證、bundle-info、candidate import
- 8 份 audits、findings-and-resolution、self-audit、3 輪 fresh-context independent review（最終 PASS）
- CKRS strict report audits（R4/R3 main/R3 delta）、R3 manifests、R4 ledger validator、secret/PII scan、root manifest verify
- GitHub push `main` 與 fresh public clone readback；CURRENT status docs 已更新
- Final promotion audit 與工程衛生：冗餘探索檔已移除、`.gitignore` 補強、manifest 354-file 重建並 verify、工作樹 clean

## 4. 尚未執行（下游產品施工／Release HOLD）

順序依 R4 DAG（spike/oracle/minimal LOOP 在 install 前）：

1. **先驗 portable Responses Native Codex feasibility**（R4-WO-04）：若原生 config/flag 無法完成 full-conversation continuation，而需自建 adapter/proxy，立即 STOP/HOLD 回 Owner；不得新增 gateway。
2. **Host binding / credential launcher / independent thin controller**：隔離 CODEX_HOME、lock、quiesce、readback；Hermes install-state lock 需 install-owner remediation。
3. **Capability spike + native tool-loop oracle + minimal LOOP**，然後才 install/rollout；未證能力保持 `UNVERIFIED_PENDING`，confirmed unsupported 需 HOLD/Owner 新 revision。
4. **實際 CMITP 軟體實作**：`CMITP/` thin management pack、`cmitp.ps1`、config/profile/catalog、CLI interface/receipt v2、transaction/rollback/LKG、Desktop/Hermes native E2E。
5. **A/B gain**：封存 protocol、Legacy listener trust、per-arm 隔離、全嘗試與成本、品質非劣。
6. **獨立 AES/FDE Assurance 與 Owner release**：全部必要 AC PASS 前 product 永久不是 `RELEASED`；formal J5/host attestation 若不可得需明示限制。

## 5. 驗證／變更順序

1. 先讀 `AGENTS.md` §5。
2. 更新 `report/r4` canonical sources/ledgers → `python -B report/r4/build_r4.py`
3. `python -B scripts/build_r4_bundle.py` → PA `bundle-info` → PA `import --candidate`
4. `python -B scripts/validate_r4_ledgers.py` → `python -B scripts/scan_r4_secrets.py --opencode-key-file <path> --github-cred-file <path>`（不把值寫入任何文件）
5. CKRS report-audit（R4 與 R3 main/delta）→ self-audit → `scripts/build_admission.py` → `scripts/build_release_manifest.py build/verify`
6. 更新 active technical content 後需新的 fresh-context independent review PASS；不得覆寫 R3/archive 歷史。
7. 若改動 admission/findings，需同步維持 owner/lease/self-audit/bundle/manifest hash 鏈；任何 stale hash 都是 blocker。

## 6. 安全與邊界

- 憑證只由 Owner-controlled child-process env 注入；不寫 config/repo/argv/log/backup/receipt；`OPENCODE_API_KEY` 缺失或 401/403/429 fail-closed。
- Direct profile 不得解析至 `/zen/go/v1`、`desktop_router`、`127.0.0.1:10102`；Legacy blocks 可保留但不選用。
- R4 `CONSTRUCTION_OPEN` 不是 `RELEASED`；HTTP/native CLI smoke 不是 Desktop/Hermes E2E。
- 3 個 R3 immutable public-raw YouTube HTML 的 vendor public-client 常數由 `RISK-22/F-26` 揭露，不輸出值；R3 bytes 不改寫。
- 任何未證能力不得用 metadata/boolean 升格；任何核心 `CONFIRMED_UNSUPPORTED` 必須 HOLD + Owner 新 revision/waiver。

---

# CMITP v0.1.0 R3 — New Session HANDOFF (HISTORICAL)

> 你正在接手 **CMITP v0.1.0 R3**。  
> 請先讀 `AGENTS.md`，再讀 `AMBP/ADMISSION.json`、`VERIFY.md`、`CLOSEOUT.md` 與本檔。不要重跑已完成的 R1/R2/R3 研究或已通過的 smoke，除非發現版本/證據漂移。

## 1. 目前基線（一句話）

- **AMBP 准入：** `ADMITTED_FOR_AMBP_COMPILATION`（`AMBP/ADMISSION.json`）。
- **Execution scope：** `HOLD`（尚未 Desktop/Hermes native E2E、完整工具 loop、A/B gain、Assurance）。
- **唯一正式路線：** Codex → OpenCode Go 官方 Responses direct (`https://opencode.ai/inference/go/openai/v1/responses`) → OpenCode Go Gateway → `deepseek-v4.1-flash`。
- **Legacy Loopback：** baseline A / Owner 手動 fallback only；禁止自動 fallback、禁止 direct profile 選 Legacy。
- **當前 active branch：** `main`；R3 technical/admission commit `a71cc88` 已通過 public clone 驗證；最新 status commit/remote readback 見 `VERIFY.md` 與 `git log -1`。

## 2. 權威入口

1. [`AGENTS.md`](AGENTS.md) — 操作規則、停止條件、變更流程。
2. [`AMBP/ADMISSION.json`](AMBP/ADMISSION.json) — 准入、hash、toolchain、promoted vs HOLD。
3. [`run/research-report.md`](run/research-report.md) — canonical 研究/AMBP 主報告。
4. [`direct-revision/research-report.md`](direct-revision/research-report.md) — direct-route delta。
5. [`report/ambp-bundle/bundle.json`](report/ambp-bundle/bundle.json) — R3 four-PACK bundle。
6. [`report/traceability.json`](report/traceability.json) — 46 REQ → 61 AC → 24 WO → tests/receipts。
7. [`RELEASE-MANIFEST.json`](RELEASE-MANIFEST.json) — repo-level active technical manifest。
8. [`VERIFY.md`](VERIFY.md) — 最終命令/結果與 commit。

## 3. 已具備的事實（可直接使用）

- 官方 Go endpoint contract：base `/inference/go/openai/v1`、`wire_api=responses`、`env_key=OPENCODE_API_KEY`；Codex 追加 `/responses`。
- 官方 Go metadata：`deepseek-v4.1-flash`（canonical `deepseek/deepseek-v4.1-flash-1214`）；context 1,000,000、output 384,000、tools supported、reasoning low/high/max、`system_updates=true`、`effort_updates=false`、recommended native API `chat-completions`（Responses 由官方 Go Gateway 轉譯）。
- 本地 key（路徑已記於 Owner 環境，勿輸出內容）成功完成非計費 `GET /models`、`GET /usage`。
- Owner 授權計費 smoke：high text 回 `OK`；low two-tool 同 response 回 `ping` + `echo` 兩個 `function_call`；`billing_source=go`。完整結果在 `direct-revision/evidence/official-responses-smoke.json`。
- 現行本地有效 Codex 設定仍是 Legacy baseline `desktop_router`，**尚未改動**；這是刻意保持 baseline A/fallback。
- 現行環境是 AES `1.1.2` / r20、CKRS `0.9.0`、PA Blueprint `0.6.1`、PA FDE `0.5.1`；不要假設舊 v111 plugin cache 還在。

## 4. 尚未完成（下一 session 的實作主線）

按依賴順序：

1. **Owner execution authorization**：下一步會修改真實 Codex config/宿主，需 Owner 明確允許；R3 admission 不是 execution grant。
2. **Host preflight（只讀）**：確認 Desktop 與 Hermes 實際 binary/version/user/CODEX_HOME/profile/override；確認 `OPENCODE_API_KEY` 在目標啟動環境的路徑/注入方式（不能輸出 key）。
3. **Managed direct config（隔離先行）**：
   - user `$CODEX_HOME/config.toml` 新增 `[model_providers.opencode-go]`（message: name OpenCode Go; base_url https://opencode.ai/inference/go/openai/v1; env_key OPENCODE_API_KEY; wire_api responses）。
   - 保留既有 `desktop_router` / underscore `opencode_go` Legacy blocks 不動。
   - 生成 `cmitp-deepseek-go.config.toml` 與 direct catalog（context 1M；parallel/code_mode/subagent 未證前保持保守）。
   - Desktop 以交易式 root switch 或實測原生等價；Hermes 用 direct profile；先 isolated CODEX_HOME 驗證其他模型保留與 rollback。
4. **Desktop/Hermes native receipt**：各自執行真實 direct task（不經 loopback）；保存 effective config/model/provider/route/digest、env 布林存在、receipt；兩宿主不互代。
5. **Full tool qualification**：Apply Patch/freeform、完整 tool-result loop、Code Mode、同回合同時多工具完整回傳、Native Subagent parent→child、Context/Compaction/Resume/error/cancel；未證前不開 catalog 能力。
6. **A/B gain**：A = Legacy baseline；B = official direct + candidate config；預註冊、分層、交錯、全嘗試分母；未達門檻只 candidate/no-gain。
7. **Assurance / release gate**：新 revision 的 `AMBP/ADMISSION.json`、bundle、trace、manifest、fresh review；未過不得 `RELEASED`。

## 5. 檔案操作與重建順序（避免 manifest 過期）

1. 更新報告/證據/AMBP sources；若 scope/decision 變更，建立 **R4**，不要覆寫 R3 收據。
2. 用 CKRS `0.9.0` 重跑 `report-audit`（主與 delta）→ 更新 `run/`、`direct-revision/` manifests。
3. 如 admission 依賴變更，執行 `python -B scripts/build_admission.py`。
4. `python -B scripts/build_release_manifest.py build` → `verify`。
5. Secret scan → commit/push（Owner credential）→ public clone 驗證。
6. `archive/` 只讀；`PLAN.md/TASKS.md/VERIFY.md/CLOSEOUT.md/HANDOFF.md` 不在 release manifest，可作 status-only commit。

### 常見陷阱

- **`OPENCODE_API_KEY` 不在一般 process/user/machine env**：必須實作/驗證受控 launcher 的 child-process env 注入或原生安全路徑；Desktop Store app 是否繼承 env 需實測。
- **不要直接把 donor catalog 的 parallel/code_mode/multi_agent 全設 true**：Go metadata 只證 tools/reasoning；真工具 oracle 後才開。
- **不要把 `/models` 或 `/usage` 200 當推論成功**：只有 `/responses` smoke 證明了 direct HTTP 文字與工具 emission；不等於完整 agent E2E。
- **不要覆寫 Legacy blocks 或 auth**：保留 Legacy 定義供 rollback，但 direct effective selection 不得指向 `/zen/go/v1`、`desktop_router` 或 127.0.0.1:10102。
- **Manifest 位元組保真**：`.gitattributes` `* -text` 與 LF-normalized manifest 必須保留；Windows CRLF 轉換會讓 hash 驗證失敗。
- **Archive 不可改**：`archive/README.md` + `archive/SHA256SUMS.txt` 是歷史快照；只讀。

## 6. 本 session 完成標記（交給新 session）

- R3 admission record / bundle / trace：完成。
- R3 repo-level README/AGENTS 重構：完成。
- R3 engineering hygiene：完成（archive/r1,r2 + active r3 import + scratch removed）。
- R3 GitHub push / remote clone verification：見 `VERIFY.md` 與最終回覆記錄。
- 下一 session 第一件事：`git status`、`git log -2 --oneline`、讀 `AMBP/ADMISSION.json`，然後向 Owner 確認 execution 授權與首個 host（Desktop 或 Hermes）驗收順序。


---

# R5 Handoff — Next Ticket (STOP-SCALE)

> 本 session 已完成 CMITP v0.1.0 薄管理包主體實作、隔離 qualification、獨立審查 PASS、assurance、manifest、授權 GitHub 發布與 fresh clone readback。以下為移交下一票內容；本 session 不再擴張。

## 目前狀態（唯一權威）
- AMBP R4 admission：`AMBP/ADMISSION.json` = `ADMITTED_FOR_AMBP_EXECUTION_CONSTRUCTION` / `CONSTRUCTION_OPEN`（未變）。
- 產品：`NOT_RELEASED` / `CANDIDATE_HOLD`；`report/r4/implementation/evidence/release-gate.json`（91 AC：44 PASS / 47 HOLD；`required_failed_count=51`）。
- 實作：`CMITP/`（v0.1.0）；證據：`report/r4/implementation/**`；獨立審查：`report/r4/implementation/independent-review.md`（VERDICT PASS）。
- Final commit / remote HEAD / readback：technical commit `91d8164712a616946293c5b71b3d8e13ee2a63b7` pushed to `main`; fresh public clone readback PASS（manifest 386 files sha256 `2cc0a59c…`, clone CLI 47/47 PASS）；其後 status-only closeout commit 更新 VERIFY/CLOSEOUT/HANDOFF（不影響 manifest）。

## 下一票待辦（47 HOLD；沿 `implementation-disposition.tsv` 逐項）
1. **A/B 付費執行**：listener trust preflight 已 PASS（PID 15380 bun.exe、127.0.0.1:10102、hash/user/commandline/auth metadata 已記於 `ab-status.json`；舊誤判記錄在 `superseded_preflight_attempts`）。仍需 Owner 明確 execution authorization + 隔離 per-arm CODEX_HOME/session/cache 驗證 + paid budget 後執行；不得以 preflight PASS 自動啟動 A/B。
2. **Desktop 真宿主 activation**：需在宿主 quiesce 後由獨立 controller 執行 `cmitp.ps1 install --host desktop --lease report/r4/construction-lease.json`，再取得真實 native task receipt；不可在宿主自身推理行程內改 config。
3. **Hermes**：install-state lock 需 install-owner 修復；`HERMES_CODEX_HOME_UNAVAILABLE` fail-closed；之後需獨立 native receipt 與 host binding。
4. **未證能力 oracle**：Code Mode、parallel tool calls、Native Subagents、Compaction/Resume、image input、長上下文（1M）。
5. **Credential shell-child/grandchild/MCP/hook canary**：launcher direct-child + secret-echo redaction 已驗；native shell child 繼承仍 `NOT_OBSERVED`（residual-risk HOLD，Owner 安全決定或等價安全引用）。
6. **正式 Assurance / Release**：formal AES exact-set / J5 / host attestation、Owner release authorization；其餘 PARTIAL_HOLD（403/429 矩陣、完整 floor/schema 矩陣、native cancel/timeout、real process-kill 注入、wire-level portable Responses、returned-model-bound identity receipt）。
7. **Advisory（不阻塞、本次未修）**：`ab-protocol.json` 封存歷史文字仍寫舊 preflight failed（由 `ab-status.json` supersede）；`release_gate.py` 對 ab protocol/status 驗內嵌 canonical hash；`acceptance-cases.tsv` R4 status 欄為歷史（實作 disposition 為 implementation-loop 權威）；A/B harness 付費 paired runner 尚未實作（preflight/封存已具備）。

## 重要檔案
- `CMITP/README.md`、`CMITP/scripts/cmitp.ps1`、`CMITP/cmitp.lock.json`
- `report/r4/implementation/implementation-report.md`
- `report/r4/implementation/implementation-disposition.tsv`
- `report/r4/implementation/independent-review.md`
- `report/r4/implementation/evidence/`（cli-qualification 47/47、official-direct-preflight、native-direct-qualification、host-binding-readonly、ab-protocol/status、capability-matrix、assurance-readback、secret-pii-scan、release-gate）
- `scripts/build_cmitp_lock.py`、`scripts/implementation_assurance.py`、`scripts/scan_implementation_secrets.py`、`scripts/publish_implementation.py`

## 使用邊界
- Product `RELEASED` 只能由 Owner 在所有必要 AC PASS、正式 Assurance PASS、無 OPEN HOLD 後宣示；`CONSTRUCTION_OPEN` 不等於 `RELEASED`。
- 憑證只能由 Owner-controlled launcher 在記憶體注入 direct child env；不可落 config/argv/log/receipt/backup/repo。


## Late security review blockers (next ticket priority; current closure HOLD)

1. HIGH: quote-aware TOML parsing for root `profile` key and reserved table names (`"profile"`, `[model_providers."opencode-go"]`, `[profiles."cmitp-direct"]`) in `Build-ConfigCandidate` / `Get-InstalledSnapshot` guard paths.
2. HIGH: terminate entire launch child process tree on 600s timeout (taskkill /T or Job Object) and bound stdout/stderr drain; ensure credential-bearing grandchildren cannot survive.
3. HIGH: fix `publish_implementation.py` to run `clone_dir/scripts/build_release_manifest.py` with cwd=clone_dir and include `working_tree_clean_before` in `ok`.
4. MEDIUM: refresh baseline on re-install after rollback; use exact path comparison for host/config state binding; fail closed on corrupt state/journal JSON; read state after lock in rollback; tighten A/B trust flag wording (metadata-only auth boundary; no credential exchange probe, still HOLD_NO_GAIN); broaden public PII scanner / clean historical absolute paths if policy allows; make doctor backup check inspect `backups/`; fix report control-byte rendering.

---

## R6 Handoff — after A/B gain ticket (NO_GAIN, no activation)

- State: product `NOT_RELEASED` / `CANDIDATE_HOLD`; 91 AC = 44 PASS / 47 HOLD (updated notes/evidence for 11 A/B/activation/listener rows; see `implementation-disposition.tsv`).
- A/B: executed under sealed protocol; result `NO_GAIN` (A 6/6 = B 6/6 success; improved pairs: wall-clock 2/6, tokens 3/6; no metric ≥4/6). Ledger + incidents: `evidence/ab-attempts.json`; status: `evidence/ab-status.json`; runner: `CMITP/tests/qualification/ab_paid_runner.py`; sandbox seeding hook included (template kept in scratch only, disposable).
- Real host: not activated (NO_GAIN); `$USER_HOME/.codex/config.toml` unchanged; rollback path intact; sandbox secrets repaired to current valid state after incident.
- Next ticket priorities: Desktop/Hermes real-host activation (requires quiesce) and native receipt; capability oracles; credential shell-child canary; late security review blockers (3 HIGH in CLOSEOUT R5 section); formal AES exact-set/J5; Owner release authorization; remaining PARTIAL_HOLD rows. A/B gain remains NOT certified (do not re-run without new Owner-authorized protocol/budget).


---

## R7 Handoff — Dual-host completion ticket
- Done: quiesce target-host-only + name/path checks + exempt list (51/51 PASS); Desktop activation (official direct, 3 checks PASS, requalified, doctor green); six capability probes PASS + 5 capability_matrix declarations opened via normal path; Hermes binding root cause fixed (`$HERMES_HOME/codex-home`).
- Watchdog: scheduled-task/wscript outside Hermes tree; dry-run happy/timeout/rollback/install_fail/scheduled/idempotence PASS; real run triggered by self-exit; authoritative closure/status files under `report/r4/implementation/ab-ticket/activation/WATCHDOG-*.json`, `STAGE5-HERMES-RESULTS.json`, `GIT-CLOSURE-READBACK.json` (if real run and post_stage5 completed).
- PENDING/stop: if `WATCHDOG-STATUS.json` stage is rolled_back/failed/timeout, report only (no completion claim). Stage-5 cognitive acceptance is PENDING_CONTINUATION; dual-host real-task consistency and full AES/CKRS/J5 remain open. Product stays CANDIDATE_HOLD/NOT_RELEASED; NO_GAIN record untouched.
- Rollback: desktop `cmitp.ps1 rollback --host desktop --to-lkg` (rehearsed actual); hermes `--host hermes` independent state path; legacy blocks preserved; no auto fallback.


## R8 Handoff — Credential delivery fix
- Done: HKCU OPENCODE_API_KEY set + broadcast; Owner direct Codex verified 3/3 without launcher; Hermes CODEX_HOME direct verified 3/3; sandbox state seeded (Hermes codex-home = desktop valid marker+secrets; template+seeder under $LOCALAPPDATA/CMITP/watchdog); Stage5 Hermes parallel/code_mode/subagents/compaction-resume PASS.
- Evidence under report/r4/implementation/ab-ticket/activation/credential-fix/; completion checklist 10 items PASS mechanically; cognitive acceptance PENDING_CONTINUATION; product CANDIDATE_HOLD/NOT_RELEASED; NO_GAIN unchanged.
- Remaining: Hermes baseline lacks [windows] sandbox=elevated (probes use -c override); formal AES/CKRS/J5 + late security blockers + 47 HOLD rows unchanged.


## R8 Session Closure（2026-12-27T02:48:11Z）
- 狀態：機械驗收完成；認知驗收 PENDING_CONTINUATION；移交下一票。
- 未完成（不得標記完成）：Hermes 真機 rollback、AES/CKRS 雙入口實呼叫、Hermes [windows] sandbox 寫入產品 template、密鑰檔 ACL 收緊。
- 產品：NOT_RELEASED/CANDIDATE_HOLD；NO_GAIN 不變；詳見 `report/r4/implementation/ab-ticket/activation/credential-fix/SESSION-CLOSEOUT.md`。
