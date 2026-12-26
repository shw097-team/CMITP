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
| Root release manifest | `RELEASE-MANIFEST.json`；355 files / 25,080,808 bytes / SHA-256 `bdf727c15accc4d0d1a37f9ef5039bc1170d4eb0c231c0394fb265e6eb360856` |
| R3 retained manifests | run `7058369f…6ac4`（211 files）exit 0；delta `7f227c2b…b5d14`（38 files）exit 0 |

## R4 native/direct evidence ceiling

- `official-responses-smoke.json` / `direct-route-r4.json`：text low/high/max 200 回 `OK`；low 同回合回 `ping`／`echo` 兩個 `function_call`；`previous_response_id` 400；完整 conversation tool-result HTTP 200 completed。
- 隔離 Native Codex CLI `native-cli-probe.json`：單回合 direct route exit 0，輸出 `OK`；`native-cli-tool-probe-write.json`：多輪 tool-call/error 回合完成但本機命令被 sandbox policy 阻擋；`native-cli-probe-sandbox-network-failure.json` 保留預設沙箱網路失敗原樣。
- **NOT_RUN / HOLD**：CMITP 軟體實作、Desktop/Hermes native E2E、成功 native tool-result loop、Code Mode、parallel、Native Subagent、Compaction/Resume、A/B gain、formal J5、product `RELEASED`。

## R4 GitHub publication and fresh public clone readback

- Repository：https://github.com/shw097-team/CMITP （public / main）
- R4 technical admission commit：`5ba14087d432c8d5b9f59c4bf90aaa0506e6cd43`（short `5ba1408`）已推送 `main`。
- Fresh public clone：`git clone --depth 1` 成功；clone HEAD 同一 commit；clone working tree clean。
- Remote checks all exit 0：`build_release_manifest.py verify`（355/355）；R4 `bundle-info`（digest `05993897…aceb747`）；R4 strict `report-audit`（ok, locators=16, coverage=1.0）；R4 ledger validation（ok, banned terms={}）；R3 run/delta `manifest-verify`。
- Remote admission readback：`ADMITTED_FOR_AMBP_EXECUTION_CONSTRUCTION` / execution `OPEN` / construction `OPEN` / product `NOT_RELEASED`；review_passed=true；admission SHA-256 `5420a3ad…3136ab`；root manifest SHA-256 `bdf727c1…360856`。
- 後續 status-only commit 只更新 `VERIFY.md`／`CLOSEOUT.md`／`HANDOFF.md`／`TASKS.md`；不改變技術 manifest；最新 commit 以 `git log -1` 為準。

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
