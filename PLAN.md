# CMITP v0.1.0 Research PLAN

mission_id: `cmitp-v010-ambp-research-loop`
status: `R4_EXECUTABLE_AMBP_COMPLETE`; `AMBP/ADMISSION.json` = `ADMITTED_FOR_AMBP_EXECUTION_CONSTRUCTION` / execution `scope_state=OPEN`; product `NOT_RELEASED`; R3 retained as read-only history
canonical_writer: Main agent only
source_policy: `CMITP v0.1.0_方案.md` is primary; `CMITP v0.1.0_討論.md` is corroborating design history. User instructions and quoted Owner intent outrank AI-authored proposals inside either document.

## Lanes

| Lane | Objective | Write scope | Gate |
|---|---|---|---|
| M0 | Bind GoalCard, PlanRevision, tasks, source hashes, and CKRS OutcomeContract/JIT DAG | `PLAN.md`, `TASKS.md`, `run/` | AES/CKRS CLIs actually run |
| M1 | Extract Owner intent, requirements, pain points, decisions, unresolved conflicts, and exact locators | `run/lanes/source_analysis.md` | Both source files covered; locators verified |
| M2 | Inspect local Codex/OpenCode Go DeepSeek 1214 setup without exposing credentials | `run/lanes/local_integration.md`, `run/evidence/local-*` | No secret values in output |
| M3 | Research public post-2026-12-15 CODEX / DEEPSEEK V4.1 FLASH 1214 / arXiv / GitHub / official sources | `run/lanes/public_research.md`, `run/evidence/public-*` | Source date, URL, source class, and limitation retained |
| M4 | Independent engineering/AMBP review: external wheels, reuse-vs-build, risks, staged MVP, acceptance | `run/lanes/engineering_evaluation.md` | Contradictions and unavailable evidence explicit |
| M5 | Cross-compare M1-M4 with local state and user request; resolve or disclose conflicts | `run/cross-comparison.md` | Facts / inference / decision / residual risk separated |
| M6 | Author canonical AMBP research report, supporting AMBP packs and evidence ledgers | `report/`, `run/research-report.md` | CKRS audit and AES manifest/verify |
| M7 | Publish public GitHub repo `shw097-team/CMITP`, verify remote tree and clone/fetch | `README.md`, `.gitignore`, `LICENSE`, repo content | Remote visibility public; no secrets |
| M8 | Fresh-context verification and final goal closure | `VERIFY.md`, `run/verification/` | Evidence-only PASS, or honest blocked status |

## Dynamic gates

1. **G0 / O0** — goal, plan, tasks, source inventory and hash ledger exist.
2. **G1 / O1-O2** — authorized local retrieval and parallel external research cover all requested dimensions.
3. **G2 / O3** — primary plan and discussion analyzed; no hidden conflict silently merged.
4. **G3 / O4-O6** — coverage audit; triggered challenge for material/high-risk/decision-flipping claims.
5. **G4 / O7** — one self-sufficient Traditional Chinese AMBP research report plus machine-readable evidence and blueprint bundle.
6. **G5 / O8** — report audit, manifest hash verification, link/secret hygiene, and remote GitHub readback.

## Stop / escalation conditions

- Missing authorization, unavailable GitHub credentials, failed remote write, or unavailable public sources are recorded as `BLOCKED`/`LIMITED`; never fabricated.
- Local runtime evidence is marked `TEST_ENV_ONLY`; no formal qualification or host attestation is claimed.
- Secret material is excluded from all files, command output, commit content, and evidence receipts.

## Revision 2 — Official Responses Direct Correction (Owner-directed)

Goal: supersede R1's Legacy-Loopback-primary baseline with **OpenCode Go official Responses direct** as v0.1's sole formal target; retain Legacy only as baseline A / Owner manual fallback. Reuse R1 research; only fill direct-route evidence gaps.

| ID | Work | Evidence | Gate |
|---|---|---|---|
| R2-0 | Bind Owner correction + append conflict/supersession in Blueprint; revise PLAN/TASKS | `report/build_ambp_sources.py`, updated turns | Owner explicit turns > AI/R1 baseline |
| R2-1 | Targeted public GET only: official Codex/Go/model-list pages; public Go `/models`; no repeat of completed research | `direct-revision/evidence/raw`, `go-models`, `official-go-evidence.json` | Official exact endpoint / metadata captured |
| R2-2 | Local auth preflight GET `/models`, `/usage`; then Owner-authorized minimal billed `/responses` text-high and two-tool-low smoke | `direct-revision/evidence/openai-go-auth-probe.json`, `official-responses-smoke.json` | auth 200/200 + Responses 200/completed, model/billing=go |
| R2-3 | Rewrite canonical report + delta report + cross-comparison; direct config/profile/Desktop/Hermes/credential-env/rollback contract | `run/research-report.md`, `direct-revision/research-report.md`, `run/cross-comparison.md` | No R1 legacy-primary contradiction remains |
| R2-4 | Recompile AMBP R2: 46 REQ / 61 AC / 24 WO, trace 46 rows, preserve HOLD | `report/ambp-bundle`, `report/traceability.json` | Bundle hashes/digest + trace assert |
| R2-5 | Strict report audits, delta CKRS JIT, manifest/remote readback, public GitHub commit | `run/report-audit.json`, `direct-revision/`, `VERIFY.md`, GitHub | All checks pass; full Desktop/Hermes native E2E & A/B remain NOT_RUN |

## Revision 3 — Owner-Authorized AMBP Admission, Hygiene, README/AGENTS and Closeout

Goal: promote the reviewed R2 report and verified direct-route evidence into an Owner-authorized **AMBP compilation baseline** (without claiming execution release), reorganize active vs archived artifacts, build a repo-level release manifest, rebuild README/AGENTS, and produce CLOSEOUT/HANDOFF.

| ID | Work | Evidence | Gate |
|---|---|---|---|
| R3-1 | Bind Owner R3 authorization; compile R3 admitted bundle and admission record | `AMBP/ADMISSION.json`, `report/ambp-bundle/` | 15 turns / 46 REQ / 61 AC / 24 WO |
| R3-2 | Engineering hygiene: archive superseded R1/R2 artifacts; delete failed scratch/OIRP outputs; retain active R3 import | `archive/README.md`, `archive/SHA256SUMS.txt`, active tree | Active vs archive separated |
| R3-3 | Repo-level release manifest covering AMBP, reports, evidence, manifests, README/AGENTS | `RELEASE-MANIFEST.json`, `scripts/build_release_manifest.py` | verify exit 0 |
| R3-4 | Full README and AGENTS rebuild matching R3 state and future-session rules | `README.md`, `AGENTS.md` | No stale R1/R2 route claims |
| R3-5 | Re-verify with current AES 1.1.2 / CKRS 0.9.0 / PA toolchains; update admission hashes | `VERIFY.md`, `AMBP/ADMISSION.json` | all audits/manifests/imports pass |
| R3-6 | Publish R3 via Owner-authorized GitHub credential; verify fresh public clone/readbacks | public repo commit, `VERIFY.md` | 0 manifests errors |
| R3-7 | Closeout and handoff for a fresh session | `CLOSEOUT.md`, `HANDOFF.md` | Remaining work and commands explicit |

## Revision 4 — Full Executable AMBP, Executable Construction Admission

Owner authorization for R4 (source: current user turn, 2026-12-26):
- integrate the session research and R3 report with the two Owner source documents;
- preserve the original intent, design/upgrade intent, pain points, goals and requirements;
- route = OpenCode Go official Responses direct; Legacy Loopback = baseline A / Owner manual fallback only;
- complete executable AMBP authoring with self-check and repair;
- use the authorized OpenCode Go key for necessary direct-route empirical tests;
- run multi-agent parallel lanes with AES, CKRS and PA-ASES Blueprint Compiler/FDE toolchains under JIT orchestration + loop;
- perform original-intent fidelity, destructive gap, source-reverse, integration/upgrade regression, drift/coverage, named tool/tech/selection/workflow/open-source coverage, feasibility, single-Owner, Native-E2E autonomous-loop, automation suitability, conflicts/blockers/link/governance-overweight audits;
- independent fresh-context review must pass before closure;
- publish process/evidence/artifacts to the target GitHub repo with the Owner-authorized credential;
- promote the repaired AMBP to primary, executable construction admission (not a product `RELEASED` claim).

R4 phase model (each phase is inside the same build loop; no phase may reduce the final full-scope obligation):

| Phase | Work | Outputs | Gate |
|---|---|---|---|
| P0 | Preserve R3 evidence; bind Owner authorization, goal, plan, tasks, source hashes, and toolchain | `AMBP/history/r3-ADMISSION.json`, `report/r4/OWNER-AUTHORIZATION.json`, R4 plan/tasks | R3 bytes unchanged; toolchain readback `ok` |
| P1 | Reconstruct original intent and coverage; compare R3 against both source documents and current Owner instruction | `report/r4/audits/01-original-intent-fidelity.md`, `report/r4/acceptance/intents.tsv`, `source-map.tsv` | no untraceable intent atom or silent downgrade |
| P2 | Author the full four-PACK AMBP: intent/outcomes, domain requirements, architecture contracts, implementation/verification | `report/r4/blueprint/01..04*.md`, ledgers under `report/r4/acceptance/` | requirements ↔ AC ↔ WP ↔ oracle/receipts complete; no cycle |
| P3 | Run necessary direct-route tests and read-only host/toolchain probes with secret-safe scripts | `report/r4/evidence/direct-route-r4.json`, `host-readonly-inventory.json`, `toolchain-readback.json` | no secret value in stdout/file/argv; failed probes recorded as NOT_RUN/FAILED, never rounded up |
| P4 | Compile R4 bundle from canonical R4 sources with PA Blueprint Compiler 0.6.1; import-proof in isolated root | `report/r4/bundle/`, `report/r4/verification/ambp-import-root-r4/`, `report/r4/traceability.json` | `bundle-info` + import `ok`; `scope_state=OPEN`; 6 validated members |
| P5 | Internal self-audit and repair loop: intent/source/drift/coverage/destructive/feasibility/automation/conflicts/governance + secret scan | `report/r4/audits/*.md`, `report/r4/acceptance/findings-and-resolution.tsv`, `report/r4/evidence/self-audit.json` | every finding dispositioned `FIXED` or `ACCEPTED_LIMIT`; no open blocker |
| P6 | Independent fresh-context review; repair findings; re-audit until reviewer PASS | `report/r4/reviews/independent-review.md`, `report/r4/reviews/review-resolution.tsv` | reviewer verdict PASS; no unresolved blocking finding |
| P7 | Active admission + manifests + regression: CKRS strict report audits/manifests, R4 admission, repo release manifest, remote push and fresh-clone readback | `AMBP/ADMISSION.json` (R4), `RELEASE-MANIFEST.json`, `VERIFY.md`, final public repo commit | all local gates exit 0; remote readback reproducible; product `RELEASED` not claimed |

### R4 lanes and write boundaries

| Lane | Objective | Write scope | Gate |
|---|---|---|---|
| M0 | Bind R4 goal/plan/tasks, source hashes, R3 immutability, toolchain | `PLAN.md`, `TASKS.md`, `report/r4/` | main writer only |
| A (read-only) | Original-intent fidelity / anti-downgrade / requirement gap analysis | none (return findings) | cross-checked by main writer + fresh reviewer |
| B (read-only) | Named tool/technology/selection/workflow/open-source coverage | none (return matrix) | every named item has decision/status/source |
| C (read-only) | Destructive gaps, feasibility, single-Owner, autonomous-loop, governance pressure test | none (return findings) | blockers mapped to fixes |
| M1 | Direct-route empirical tests + host/toolchain read-only evidence | `report/r4/evidence/`, `scripts/r4_direct_probe.py`, `scripts/inspect_host.py` | secrets never emitted; all responses hashed |
| M2 | Author canonical R4 blueprint/ledgers/bundle and self-audits | `report/r4/**`, `report/r4/research-report.md` | CKRS audit, PA bundle/import, trace completeness |
| Reviewer (fresh context) | Independent read-only review of actual bytes | none (return review) | PASS required before closure |
| M3 | Update active admission/manifests, publish, read back | `AMBP/ADMISSION.json`, `RELEASE-MANIFEST.json`, `VERIFY.md`, remote repo | all checks exit 0; independent review PASS |

### R4 stop / fail-closed conditions

- Any secret value is emitted, persisted, or passed through argv/log/receipt → stop, redact, rotate only with Owner action.
- Any R3 historical byte in `archive/` or R3 admission/receipt is overwritten → stop; restore from git and use additive R4 files.
- Any claimed PASS lacks an actual command/raw artifact with matching hash/time/exit → mark `NOT_RUN`/`FAILED`; no rounding up.
- Direct profile/root/effective request resolves to `/zen/go/v1`, `desktop_router`, or loopback `127.0.0.1:10102` → stop/fail.
- An R4 acceptance case cannot be mapped to a command/oracle/receipt or depends on an unavailable host → mark `HOLD`/`UNAVAILABLE`, not silently remove.
- Product `RELEASED`, formal J5, or full native E2E is claimed without executed evidence → fail.
- Governance overhead would prevent unattended construction → collapse duplicate manual gates to automated machine-checkable gates, keeping safety/fail-closed gates intact.


## Revision 5 — R4 Implementation LOOP (CMITP v0.1.0 full product construction)

goal_objective: 以 R4 AMBP 為主約完成 CMITP v0.1.0 薄管理包全量實作、隔離 qualification、assurance、獨立審查與授權 GitHub 發布；所有外部 HOLD 保持明示，產品維持 `NOT_RELEASED`。
mode: JIT orchestration + HARNESS + LOOP + dynamic DAG (main canonical writer; read-only reviewer lanes)
toolchain: AES 1.1.2 / AMBP r20 · CKRS 0.9.0 · PA Blueprint Compiler 0.6.1 · PA FDE 0.5.1

| Phase | Work | Evidence / output | Gate |
|---|---|---|---|
| R5-P0 | Bind R4 AMBP, HANDOFF, lease, source-of-truth; preserve R3/archive bytes | goal + PLAN/TASKS R5; `report/r4/construction-lease.json` | R3/archive/source unchanged |
| R5-P1 | Implement CMITP product tree: lock, catalog, config template, cmitp.ps1 CLI/controller/launcher | `CMITP/**`, `CMITP/cmitp.lock.json`, `scripts/build_cmitp_lock.py` | lock asset hashes + PS 5.1 parse |
| R5-P2 | Isolated CLI/lifecycle/conflict/LKG/credential-canary qualification | `report/r4/implementation/evidence/cli-qualification.json` | 47/47 PASS |
| R5-P3 | Official non-billed direct preflight + isolated native Codex qualification via product install/launch | `official-direct-preflight.json`, `native-direct-qualification.json` | preflight PASS; text/tool-loop/apply_patch PASS; paid calls within per-stage lease; canary NOT_OBSERVED disclosed |
| R5-P4 | Real-host read-only binding inventory; A/B sealed protocol + listener-trust preflight (corrected probe; PASS; A/B still 0 attempts under stop-scale); capability matrix; assurance readback | `host-binding-readonly.json`, `ab-protocol.json`, `ab-status.json`, `capability-matrix.json`, `assurance-readback.json` | real host not mutated; A/B HOLD_NO_GAIN; local assurance PASS |
| R5-P5 | Secret/PII scan, independent fresh-context review, repair loop | `secret-pii-scan.json`, `report/r4/implementation/independent-review.md` | scan 0 hits; reviewer PASS |
| R5-P6 | Conjunctive release gate; manifest rebuild/verify; semantic commit; Owner-authorized push; fresh clone readback | `release-gate.json`, `RELEASE-MANIFEST.json`, `VERIFY.md`, publication readback | `NOT_RELEASED` + all required HOLDs listed; remote readback matches; final tree clean |

### R5 stop / fail-closed boundaries
- 不得為達 RELEASED 而降低 gate 或偽造真宿主／A/B／canary 證據；所有未證能力維持 observe/false。
- 真實宿主 config 不在運行中推理行程內修改；需 quiesce + 獨立 controller。
- 每次付費呼叫遵守 `construction-lease.json` 每階段上限 8；無 auth/rate-limit retry、無自動 fallback。
