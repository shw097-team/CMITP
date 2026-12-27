# CMITP v0.1.0 — R4 Executable AMBP Verification (CURRENT)

> 日期：2026-12-26（Asia/Taipei）  
> 本節只陳述已實跑／readback 證據。R4 是 Owner-authorized executable-construction AMBP；product state 為 `NOT_RELEASED`。

## R4 admission and bundle

| 項目 | 結果 |
|---|---|
| Admission record | `AMBP/ADMISSION.json`，SHA-256 `5420a3adf74f40e99c6bf9842bd871529e7d7fdfd8149c35d64237950b3136ab` |
| Status | `ADMITTED_FOR_AMBP_EXECUTION_CONSTRUCTION`；execution/construction `scope_state=OPEN`；product `NOT_RELEASED` |
| Independent review | `report/r4/reviews/independent-review.md`；fresh-context reviewer `VERDICT: PASS` |
| R4 revision | `2026.12.26-cmitp-v010-r4-full-executable` |
| R4 bundle | `report/r4/bundle/bundle.json`；digest `05993897168c0b9396a1d7efeccee3a3be46ec3a8f2b00d6e8a809984aceb747`；6 files；bundle `scope_state=OPEN` |
| Candidate import | `report/r4/verification/ambp-import-root-r4/current.json`；同一 digest、`formal=false`、`scope_state=OPEN` |
| Counts | **72 REQ / 91 AC / 42 WO / 59 tools / 22 risks / 33 contracts / 34 oracles / 72 trace rows** |
| Pre-open AC PASS | R4-AC-01、02、03、04、28、30；其餘 implementation/release AC 保持 `PLANNED_NOT_RUN` |
| R4 report audit | strict report audit ok；16 locators / 16 distinct；source coverage 1.0；無 missing dimensions |
| Ledger validator | ok=true；DAG 42 nodes acyclic；AC/WO/oracle trace 全閉合；active roots 污染字詞 0 |
| Secret/PII scan | Owner exact hits 0；active/authored secret hits 0；active R4 PII hits 0；3 個 R3 immutable YouTube vendor public-client 常數以 `RISK-22`／`F-26` 揭露，不輸出值 |
| Root release manifest | `RELEASE-MANIFEST.json`；**354 files / 25,076,158 bytes / SHA-256 `c438551aa80c6f66d80322f5f6d53efcd9e727356605d40f589ac0fb5c2ebda6`**；verify ok（pre-hygiene readback 為 355 files；hygiene 移除冗餘 probe 後重建 354 files） |
| R3 retained manifests | run `7058369f…6ac4`（211 files）exit 0；delta `7f227c2b…b5d14`（38 files）exit 0 |

## R4 promotion audit & engineering hygiene (final)

- **Promotion audit — all passed items active**: R4 master blueprint、four PACKs、acceptance/trace/tool/risk/oracle/future-intents ledgers、compiled bundle、candidate import proof、audits、independent review、direct/native evidence、validators/self-audit、admission 與 scripts 均位於 active tree `report/r4/`／`scripts/`／`AMBP/`，列入 final `RELEASE-MANIFEST.json`，並已在 main 公開。
- **No passed item left in candidate/discard**: `report/r4` 無 candidate/discard 子樹；`AMBP/ADMISSION.json` 指向 R4 bundle；所有 R4 active files 在 final manifest 中（354/354，無 missing/unlisted/hash/bytes mismatch）。
- **Correctly held items**: Desktop/Hermes native E2E、成功 native tool-result loop、Code Mode/parallel/Subagent/Compaction/Resume、A/B gain、formal J5、product `RELEASED` 保持 `NOT_RUN/HOLD`，未被誤升格；R3 bundle/report/admission 為 read-only history，不在 active admission 路徑。
- **Hygiene action**: 刪除未被 admission/source-map/self-audit 綁定且已被 `native-cli-tool-probe-write.json` 取代的重複探索檔 `report/r4/evidence/native-cli-tool-probe.json`；清理 `scripts/__pycache__`；`.gitignore` 補上 `.pytest_cache/`、`*.tmp`、`*.bak`、`*~`；R3 `run/` 僅刷新 stat 快取，bytes 未改。
- **Working tree hygiene**: 無 untracked/scratch 檔案；`git status` clean；final manifest 係依移除冗餘檔後之 active tree 重建並 verify。
- **Verification index**: `ledger-validation.json`、`bundle-build-receipt.json`、`ambp-import-root-r4/current.json`、`r3-main-report-audit.json`、`r3-delta-report-audit.json`、`r3-run-manifest-verify.json`、`r3-direct-manifest-verify.json` 為本 session 的 active receipts；`acceptance/outcomes.tsv`、`domain-terms.tsv` 等皆屬 four-PACK acceptance ledgers。

## R4 native/direct evidence ceiling

- `official-responses-smoke.json` / `direct-route-r4.json`：text low/high/max 200 回 `OK`；low 同回合回 `ping`／`echo` 兩個 `function_call`；`previous_response_id` 400；完整 conversation tool-result HTTP 200 completed。
- 隔離 Native Codex CLI `native-cli-probe.json`：單回合 direct route exit 0，輸出 `OK`；`native-cli-tool-probe-write.json`：多輪 tool-call/error 回合完成但本機命令被 sandbox policy 阻擋；`native-cli-probe-sandbox-network-failure.json` 保留預設沙箱網路失敗原樣。
- **NOT_RUN / HOLD**：CMITP 軟體實作、Desktop/Hermes native E2E、成功 native tool-result loop、Code Mode、parallel、Native Subagent、Compaction/Resume、A/B gain、formal J5、product `RELEASED`。

## R4 GitHub publication and fresh public clone readback

- Repository：https://github.com/shw097-team/CMITP （public / main）
- R4 technical admission commit：`5ba14087d432c8d5b9f59c4bf90aaa0506e6cd43`（short `5ba1408`）已推送 `main`。
- Fresh public clone：`git clone --depth 1` 成功；clone HEAD 同一 commit；clone working tree clean。
- Pre-hygiene remote readback at commit `a924e2c`：`build_release_manifest.py verify`（355/355）；R4 `bundle-info`（digest `05993897…aceb747`）；R4 strict `report-audit`（ok, locators=16, coverage=1.0）；R4 ledger validation（ok, banned terms={}）；R3 run/delta `manifest-verify`。
- Remote admission readback：`ADMITTED_FOR_AMBP_EXECUTION_CONSTRUCTION` / execution `OPEN` / construction `OPEN` / product `NOT_RELEASED`；review_passed=true；admission SHA-256 `5420a3ad…3136ab`。
- Final hygiene/closeout commit：移除冗餘 probe、重建 354-file manifest `c438551a…2ebda6` 並更新 CURRENT status docs；final fresh public clone readback 應以 `git log -1` 所示 HEAD 與該 manifest hash 為準（見最終結案回報）。

---

# CMITP v0.1.0 — R3 AMBP Admission & Hygiene Verification (HISTORICAL)

> 日期：2026-12-26（Asia/Taipei）  
> 本檔只陳述已實跑/readback 證據。R3 是 **Owner-authorized AMBP compilation admission**；execution scope 仍 `HOLD`。

## 1. Admission outcome

| 項目 | 結果 |
|---|---|
| Admission record | `AMBP/ADMISSION.json`，SHA-256 `2a594da544eb87178dd37d7e3cb5752af602f9ca5b3e4b28609aa901244c59b6` |
| Status | `ADMITTED_FOR_AMBP_COMPILATION`（Owner explicit）；`execution_scope_state=HOLD` |
| AMBP revision | `2026.12.26-cmitp-v010-r3-admitted`；scope `CMITP-MVP-BP-001/R3-ADMITTED-AMBP-EXECUTION-HOLD` |
| Bundle | `report/ambp-bundle/`；digest `8baeb7beaf59fe8b2a1c0419e81a1c9576968bc2d02ea404896caa06cb38d5fe`；6 files（4 PACK + dag.tsv + discovery.json）hash 全符 |
| Candidate import | `run/verification/ambp-import-root-r3/imports/8baeb7beaf59fe8b/`；revision `...r3-admitted`、scope_state `HOLD`、formal=false |
| Counts | 15 turns / **46 REQ** / **61 AC** / **24 WO** / 15 contracts / 46 trace rows |
| Transition rule | 准入不等於 execution release；Desktop/Hermes native activation、完整工具 loop/CodeMode/Subagent/Compaction、A/B gain、正式 Assurance 未驗前不得解除 execution HOLD |
| Formal PA OIRP claim | **None** — `ADMISSION.json` records `formal_pa_oirp_admission_claimed=false`; this is project-level Owner admission for AMBP compilation based on the completed research and evidence |

## 2. Verified evidence carried into admission

- Official Codex harness / Go guide / Model list API + public Go `/models` metadata (D01–D05).
- Local nonbillable auth probe: `GET /inference/go/v1/models` 200 / 42 models / `deepseek-v4.1-flash` present; `/usage` 200; secret not recorded.
- Owner-authorized billed `/responses` smoke:
  - high text: HTTP 200 completed, model `deepseek-v4.1-flash`, output `OK`, 50 tokens, `billing_source=go`;
  - low two-tool: HTTP 200 completed, same response returned `ping {}` + `echo {"value":"a"}` two `function_call` items, 424 tokens, `billing_source=go`.
- Still NOT RUN / HOLD: Desktop/Hermes native direct activation, env inheritance on real hosts, full tool-result loop, Code Mode, Native Subagent, Compaction/Resume, A/B gain, formal release gate.

## 3. Current toolchain (v112 cache) and plumb results

| Check | Result |
|---|---|
| AES version/doctor | `1.1.2` / AMBP `2026.12.26-r20-ckrs-0.9.0-fullstack-promotion`; doctor `ok=true`; CKRS live binding `VERIFIED_READBACK` tree `7ed12f86…e2236aa` |
| CKRS | `0.9.0` (formal release / `TEST_ENV_ONLY` claim ceiling) |
| PA Blueprint Compiler / FDE | `0.6.1` / `0.5.1` |
| Main strict report-audit | `ok=true`, missing dimensions=[], locator_count=23, distinct=22, coverage=1.0, explicit 18/18 valid, invalid=[]; SHA `2ba27afd…c275634` |
| Delta strict report-audit | `ok=true`, missing dimensions=[], locator_count=21, distinct=19, coverage=1.0, explicit 21/21 valid, invalid=[]; SHA `ef8ddd3e…ac8dba5` |
| Delta JIT | `COMPLETE`; O0–O8 + O1b/O3b all DONE; artifact mismatch=[]; SHA `df7a3fdf…c32cee3` |
| Main run manifest | `run/delivery-manifest.json`: ok=true, **211 files**, 23,226,525 bytes, SHA `7058369f…d89f6ac4` |
| Delta manifest | `direct-revision/delivery-manifest.json`: ok=true, **38 files**, 486,631 bytes, SHA `7f227c2b…9b5d14` |
| Repo release manifest | `RELEASE-MANIFEST.json`: ok=true, **272 files**, 24,237,509 bytes, SHA `40da2dd0…ad6e31ad` |
| Admission hashes | canonical report `36d8f121…c13a5cc`; delta report `245c16a4…488bd0`; bundle digest `8baeb7be…cb38d5fe` |

`RELEASE-MANIFEST.json` scope covers `AMBP/`, `report/`, `direct-revision/`, `run/`, `source/`, `scripts/`, `README.md`, `AGENTS.md`; it excludes `.git`, `archive/`, status/governance docs (`PLAN.md`, `TASKS.md`, `VERIFY.md`, `CLOSEOUT.md`, `HANDOFF.md`) and itself. This avoids circular hashes and lets final remote-readback status updates stay outside the technical manifest.

## 4. Engineering hygiene actions

- Moved superseded R1 review/import/challenge/readback artifacts to `archive/r1/`; R2 import snapshot to `archive/r2/`; R2 fresh review to `direct-revision/verification/reviews/`.
- Deleted six failed scratch artifacts: 4 CKRS web-fetch `HOST_NOT_ALLOWED` folders + 2 exploratory OIRP outputs that were not admitted evidence.
- Added `archive/README.md` + `archive/SHA256SUMS.txt` (23 entries); archive is read-only history and excluded from active manifests.
- Active R3 import proof is `run/verification/ambp-import-root-r3/`; active direct evidence is under `direct-revision/evidence/`; active AMBP entry is `AMBP/`.

## 5. Secret scan

- Exact GitHub token and OpenCode Go key values: 0 hits in workspace (excluding `.git` scan); authored-artifact token/private-key regex: 0 hits.
- `openai-go-auth-probe.json` and `official-responses-smoke.json` contain no Authorization header/key value.
- Credential files were read only into process memory; no secret was copied to repo, logs, manifest or docs.

## 6. GitHub publication

- Repository: https://github.com/shw097-team/CMITP — public, main.
- Prior R2 content/status commits: `6ad5ef2` → `700b57c`.
- R3 technical/admission commit：`a71cc880dc5a649b3239f0dbc82946b166e2554a`（`Admit R3 AMBP baseline, rebuild docs, and organize active evidence`）已推送。
- 推送後 fresh public clone 再驗：local/remote/clone commit 一致；clone 302 files、working tree clean；visibility=public/private=false。
- Remote `manifest-verify`: main exit=0、delta exit=0；remote `scripts/build_release_manifest.py verify` exit=0。
- Remote strict `report-audit`: main exit=0、delta exit=0。
- Remote AMBP readback：`ADMITTED_FOR_AMBP_COMPILATION` / execution `HOLD`；bundle `...r3-admitted` / `8baeb7be…cb38d5fe` / 6 files。
- 後續狀態更新 commit 只修改 excluded governance 文件（PLAN/TASKS/VERIFY/CLOSEOUT/HANDOFF），不改 technical release manifest。

## 7. Non-claims

- No CMITP application/runtime implementation.
- No Desktop/Hermes native E2E, no full tool-result loop, no Code Mode/Subagent/Compaction validation, no A/B gain, no formal J5/host attestation or RELEASED claim.
- No remote weight digest; `deepseek-v4.1-flash` remains documented alias to 1214 with official Go metadata evidence.


---

## Revision 5 — R5 Implementation Verification (CMITP v0.1.0 product construction)

> 本節為 additive；R4 原始驗證段落保留。產品狀態維持 `NOT_RELEASED` / `CANDIDATE_HOLD`；91 個 AC disposition：44 PASS（37 PASS_ISO + 7 PASS_AUDIT）／47 HOLD（25 PARTIAL_HOLD + 22 NOT_RUN_HOLD）。

### Toolchain observed
- Windows PowerShell `5.1.26100.10248`（`powershell.exe -NoProfile -ExecutionPolicy Bypass`）、PowerShell 7.7.0 可用、Python `3.11.9`、Codex CLI `codex-cli 0.180.0`（npm）＋ Store binary `0.180.0-alpha.5.1`。
- AES `1.1.2`（aes-joint）／CKRS `0.9.0`／PA Blueprint Compiler `0.6.1`／PA FDE Stack `0.5.1`。

### Final verification commands / results（technical commit before push）
- `python -B scripts\build_cmitp_lock.py` → lock written（files SHA-256 與 CMITP 樹一致；`files.scripts/cmitp.ps1` dccb499d… at native-provenance time then final rebuilt after CRLF dup-regex fix）。
- `python -B CMITP\tests\qualification\test_cmitp_cli.py --out report\r4\implementation\evidence\cli-qualification.json` → **ok=true, case_count=47, passed=47, failed=0**（含 crash-recovery 4 案、launch hardening 3 案、secret-echo redaction、doctor credential 2 案、duplicate table conflict、option applicability）。
- `python -B CMITP\tests\qualification\probe_official_preflight.py --key-file <owner-key-file> --out report\r4\implementation\evidence\official-direct-preflight.json` → ok=true：公開/auth `/models` 200（42 models, deepseek-v4.1-flash present）、auth `/usage` 200、no-auth `/usage` 401；非計費、未送 `/responses`。
- Native paid qualification（隔離 CODEX_HOME，已於 S1/S3 執行；本次 stop-scale 未重跑付費）：`native-direct-qualification.json` — text PASS、real shell tool-result loop 核心 PASS（proof.txt 精確；同命令附帶 canary 子步驟失敗另列）、real Apply Patch edit PASS、canary `NOT_OBSERVED`；paid calls S1 8/8、S3 5/8（總 13）；證據欄位已對齊，provenance/limitation 明示。
- `python -B CMITP\tests\qualification\ab_harness.py preflight`（escalated，修正後探測）→ `listener_trust_preflight_passed=true`：PID `15380` `bun.exe` desktop-model-router/router.ts、bind `127.0.0.1:10102` LISTENING、executable sha256 `9005d0d5…`、router.ts sha256 `3ecb99ed…`、user matches Owner、loopback-only、probes 127.0.0.1 CONNECTED / ::1 TIMEOUT / localhost CONNECTED、auth-boundary metadata ok、credential_sent=false。沙盒內結果如實為 `INCONCLUSIVE_IN_PROBE_ENVIRONMENT`。`ab-status.json` 保留 `superseded_preflight_attempts`（舊誤判根因）；**result 仍 `HOLD_NO_GAIN`、0 attempts、0 paid calls、gain_certified=false**（Owner stop-scale 不啟動 A/B）。
- `python -B scripts\implementation_assurance.py` → ok=true：AES version/doctor、PA bundle-info digest `05993897…`、CKRS manifest-verify run/211 files PASS、direct-revision/38 files PASS、strict report-audit recheck PASS、R4 ledger recheck PASS、git diff 確認 `run/ direct-revision/ AMBP/history/ archive/ source/` 無變更。
- `python -B CMITP\tests\qualification\release_gate.py` → **gate_result=`CANDIDATE_HOLD`, product_release_state=`NOT_RELEASED`, evidence_failed=[ab_gain_measured, desktop_real_host_native_activation, hermes_real_host_native_activation, implementation_independent_review, owner_release_authorization], required_failed_count=52 (47 AC HOLD + 5 evidence gates; late security review FAIL → review gate false)**（47 AC HOLD + 4 evidence gates；disposition sha256 bound）。
- `python -B scripts\scan_implementation_secrets.py --opencode-key-file <owner-key-file> --github-cred-file <owner-github-credential>` → **ok=true；exact/pattern/PII hits = 0**（R3 公開 vendor 常數依 F-26/RISK-22 分級不輸出值）。
- `python -B scripts\build_release_manifest.py build` + `verify` → ok=true，386 files、25,523,375 bytes、manifest sha256 `d47bac07…`（技術提交前；最終重建見提交記錄）。
- Independent review：`report/r4/implementation/independent-review.md` → 先 PASS（`Erdos`），其後遲到 second-round security review `Ampere` **FAIL**（3 HIGH open：quoted TOML guard bypass、timeout child-tree kill、publish clone manifest verification）；依 stop-scale 規則記入 `CLOSEOUT.md` 以 **HOLD** 結案、不開第二輪修補。Advisory/blocking 清單見 CLOSEOUT.md 與 HANDOFF.md。

### Publication readback

- Technical commit A: `91d8164712a616946293c5b71b3d8e13ee2a63b7`
- Remote readback / fresh public clone（publisher script）: `PASS — remote HEAD = local HEAD 91d8164712a616946293c5b71b3d8e13ee2a63b7; fresh public clone head matches, clean tree; lock rebuild reproduces no diff; manifest verify ok (386 files, status-doc updates excluded from manifest); clone CLI qualification 47/47 PASS. A status-only closeout commit follows that updates VERIFY/CLOSEOUT/HANDOFF only (excluded from RELEASE-MANIFEST; technical evidence/manifest unchanged).`

---

## Revision 6 — CMITP v0.1.0 A/B gain verification ticket (2026-12-27; result NO_GAIN, no activation)

- Preconditions readback: local HEAD `f2c60fd50b6e1da66a3105fa5cbb7c35af0d77b1` = remote `main`; `AMBP/ADMISSION.json` `ADMITTED_FOR_AMBP_EXECUTION_CONSTRUCTION`/`OPEN`/`NOT_RELEASED`; disposition initial 44 PASS / 47 HOLD; previous session closed HOLD.
- Listener identity (host terminal): `127.0.0.1:10102` LISTEN PID 15380 `bun.exe` (`router.ts`), exe sha256 `9005d0d5…d3d813`, router sha256 `3ecb99ed…b1dc5`, owner user matches, loopback-only; probes 127.0.0.1 CONNECTED / localhost CONNECTED / ::1 TIMEOUT (not bound); `ab_harness.py preflight` `listener_trust_preflight_passed=true` (`bind_status=LISTENING_CONFIRMED_BY_OS`), no credential/HTTP sent.
- Sandbox popup incident + fix: fresh isolated CODEX_HOME lacked `.sandbox/setup_marker.json` (per-home state) → Codex 0.180 elevated sandbox full provisioning via runas (UAC) once per fresh home; not failure retry (setup success, `WFP setup succeeded`, `errors=[]`); `setup refresh` is non-elevated/no-window. Fix: snapshot last provisioned home (AB-T1-A) to `$RUN_ROOT/sandbox-template-v4` (ACL preserved, DPAPI decrypt ok) and seed every fresh attempt home before codex launch; sandbox kept enabled (no danger-full-access). Single non-paid seeded test lane: shell tool executed python + marker (`TEST-LANE-OK`, exit 0, `TEST-LANE-DONE`), 0 provisioning markers in sandbox log, only non-elevated refresh seen, `PasswordLastSet` unchanged (00:06:31), paid calls 0.
- A/B execution (sealed `CMITP-v0.1.0-AB-2026-12-26`, sha256 `b5ff0aa5710e14a4e8c8015629760afe59a966050c4db26d5258d13fbcac57ed`): 6 paired tasks x 2 arms, per-pair randomized order (seed 20261226: T1 B,A; T2 B,A; T3 A,B; T4 A,B; T5 A,B; T6 B,A), isolated CODEX_HOME/workdir/state per attempt; 13 ledger rows = 12 scored attempts + 1 infra-invalidated original (AB-T1-A aborted popup event, retained, rerun); scored A=6/B=6, oracle success A=6/6 B=6/6; paid calls upper bound total 51 (per attempt ≤8, max B-T5=8), paid retries 0, auto fallback 0; output envelope checks all true (client cannot send `max_output_tokens`; verified non-paid wire capture).
- Per-pair (A: calls/ms/tokens vs B): T1 2/52341/14051 vs 2/52139/12679; T2 4/55511/28910 vs 4/57656/25493; T3 5/60603/36916 vs 5/55627/27073; T4 2/52578/14313 vs 3/55868/18629; T5 7/69902/39624 vs 8/80478/67398; T6 4/54480/29842 vs 5/64149/36194.
- Gate: quality non-inferior true (B≥A, degradation_pairs=[]); improved pairs wall-clock 2/6 (T1,T3), total_tokens 3/6 (T1,T2,T3), success_rate 0/6, failed/retries 0/6 → no metric ≥4/6 → **`NO_GAIN`** (`gain_certified=false`).
- Incidents recorded in `evidence/ab-attempts.json.stage_incidents`: INC-AB-01 sandbox popup storm (pause, own-tree abort, template seed fix, single test lane); INC-AB-02 AB-T5-A plugin-catalog sync HTTP 429 from GitHub/ChatGPT curated archive (not model route; attempt succeeded; authenticated non-billed `/models` & `/usage` both 200 after) — scanner narrowed to exclude plugin-sync noise, no thresholds changed.
- Activation: not executed (NO_GAIN); real host `$USER_HOME/.codex/config.toml` sha256 unchanged `29cac2e3…`; product `NOT_RELEASED`/`CANDIDATE_HOLD`. Side-effect repair: main `$USER_HOME/.codex/.sandbox-secrets/sandbox_users.json` refreshed from valid template (backup `$RUN_ROOT/main-host-sandbox-backup-20261227/`), DPAPI decrypt ok, config untouched.
- Evidence writeback: `evidence/ab-status.json` (result NO_GAIN, attempts_recorded 13, paid_calls_used 51), `evidence/ab-attempts.json`, `implementation-disposition.tsv` (11 rows notes/evidence updated; 44 PASS / 47 HOLD unchanged), `implementation-report.md` Revision 6, `report/r4/implementation/ab-ticket/` GOAL.md/PLAN.md/TASKS.tsv/toolchain-receipt.json/REPORT.md.
- Publication: technical commit `58c4f35adf074eae0057f6554314ac90680c0d3b` pushed to `main`; publisher readback ok (local=remote=head, fresh clone clean, lock reproduces, clone CLI qualification 47/47 PASS; publisher manifest-verify used original-workspace script path — known late-review blocker #3 — so independent clone-script verification was run below).
- Independent fresh public clone readback: clone HEAD `58c4f35adf074eae0057f6554314ac90680c0d3b` = remote; clean; `python -B scripts/build_release_manifest.py verify` run from clone with clone's own script -> ok=true, 394/394 files, sha256 `34647b94f9748698f45b6cd311a44ebcd7066e73f68b29b48ebfa19881145153`; `ab-status.json` result NO_GAIN / gain_certified false / attempts 13 / paid_calls_used 51 / A 6 B 6 / pairs 6; `ab-attempts.json` 13 rows + 2 stage incidents; disposition 44 PASS / 47 HOLD; runner + ab-ticket files present. A status/readback closeout commit follows (VERIFY + TASKS.tsv final statuses; TASKS.tsv manifest-scoped so manifest rebuilt).


## Revision 7 — 雙宿主 completion ticket（2026-12-27；Owner activation ruling）
- Quiesce: target-host-only + name/path double-check + explicit exempt list; tests expanded (51/51 PASS, 0 fail; `evidence/cli-qualification.json`); lock rebuilt.
- Desktop: real-host installed on official direct route (backup+sha; install receipt; legacy preserved; observed_non_target_hosts hermes); 3 fresh-session checks PASS; requalified via rollback→install after declaration lock rebuild; doctor desktop 23/23 ok.
- Capabilities: 6/6 probes PASS (`evidence/capability-probes.json`); 5 capability_matrix declarations opened via generator/lock/install/doctor; conservative model catalog flags untouched; long-context minimal 97,766 input tokens, not 1M saturation.
- Hermes: binding root cause fixed (`$HERMES_HOME/codex-home` created + baseline; inspect available=true); real install via watchdog after Hermes quiesce; watchdog dry-runs all PASS (`activation/WATCHDOG-DRYRUN-RESULTS.json`); real run + post_stage5 closure artifacts authoritative (`activation/WATCHDOG-*.json`, `STAGE5-HERMES-RESULTS.json`, `GIT-CLOSURE-READBACK.json`).
- Invariants: NO_GAIN record unchanged; product `NOT_RELEASED` / `CANDIDATE_HOLD`; 44 PASS / 47 HOLD unchanged; no AMBP/REQ/AC/WO change; credentials only via env_key.


## Revision 8 — Credential delivery fix（Owner direct Codex zero-touch）
- Root cause: env_key OPENCODE_API_KEY only injected by cmitp launch; Owner direct open had no env.
- Fix: HKCU User env OPENCODE_API_KEY set from Owner key file (no value echoed/recorded) + WM_SETTINGCHANGE broadcast; removal+restore dryrun PASS; rollback baseline doesn't reference this var (no wrong pointer).
- Owner-path fresh registry-only env (no launcher/manual injection): text/shell/apply_patch 3/3 PASS; Hermes entry 3/3 PASS; sandbox state seeded to Hermes codex-home (marker+secrets hash identical to desktop; zero prompt after seed); Stage5 Hermes four probes PASS with windows.sandbox=elevated override (desktop parity).
- Evidence: `credential-fix/`; product remains CANDIDATE_HOLD/NOT_RELEASED; NO_GAIN unchanged; cognitive acceptance PENDING_CONTINUATION.
