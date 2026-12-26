# CMITP v0.1.0 Research TASKS

Status legend: `TODO`, `DOING`, `DONE`, `BLOCKED`, `SKIPPED`.

| ID | Depends | Lane | Task | Evidence / output | Status |
|---|---|---|---|---|---|
| T01 | - | M0 | Initialize Goal, PLAN/TASKS, hashes, AES doctor and CKRS brief/JIT DAG | `run/toolchain.json`, `run/brief.json`, `run/jit-state.json` | DONE |
| T02 | T01 | M1 | Analyze 方案 (primary) + 討論 (reconstruction) for intent, pain points, selection, requirements, conflicts, locators | `run/lanes/source_analysis.md` | DONE |
| T03 | T01 | M2 | Forensically inspect local Codex/OpenCode Go DeepSeek V4.1 Flash 1214 model integration; redact credentials | `run/lanes/local_integration.md` | DONE |
| T04 | T01 | M3 | Search post-2026-12-15 public CODEX / DeepSeek 1214 sources (GitHub, arXiv, official, tutorials/video/community) | `run/lanes/public_research.md`, `run/lanes/public_research_direct.md`, `run/evidence/public-evidence.json` | DONE |
| T05 | T01 | M4 | Engineering evaluation of reuse-vs-build, external wheels, staged v0.1.0 scope, verification and AMBP structure | `run/lanes/engineering_evaluation.md` | DONE |
| T06 | T02,T03,T04 | M5 | Cross-compare sources/local state/requirements; resolve contradictions; decide claim ceilings | `run/cross-comparison.md` | DONE |
| T07 | T05,T06 | M6 | Write canonical AMBP research report and machine-readable claim/requirements/architecture ledgers | `run/research-report.md`, `report/traceability.json`, `report/*.json` | DONE |
| T08 | T05,T06 | M6 | Produce AMBP/blueprint-style four-pack deliverable and validated bundle | `report/ambp-bundle/` | DONE |
| T09 | T07,T08 | M6 | Build evidence manifests and run CKRS report-audit, ledger-summary, manifest-build/verify | `run/research-report.md`, `run/report-audit.json`, `run/delivery-manifest.json`, `run/verification/` | DONE |
| T10 | T07,T08,T09 | M7 | Create public GitHub repo `shw097-team/CMITP` using user-authorized credential without persisting it; push execution artifacts | `archive/r1/remote-readback-initial.json` + final push | DONE |
| T11 | T09,T10 | M8 | Fresh-context verification, secret scan, remote readback and goal closure | `VERIFY.md`, `archive/r1/reviews/fresh-review.md`, `archive/r1/reviews/fresh-review-2.md` | DONE |

## Revision 2 — Official Responses Direct Correction

| ID | Depends | Lane | Task | Evidence / output | Status |
|---|---|---|---|---|---|
| T12 | T11 | R2 | Bind Owner correction: Legacy Loopback is baseline/fallback only; official Go Responses direct is v0.1 sole formal target | `report/ambp-sources.json`, `run/research-report.md#0` | DONE |
| T13 | T12 | R2 | Targeted public supplemental research only: official Codex/Go/model-list docs + public `/models` metadata | `direct-revision/evidence/official-go-evidence.json` | DONE |
| T14 | T12 | R2 | Local auth/usage GET probe + Owner-authorized minimal billed official `/responses` text-high and two-tool-low smoke; secret never recorded | `openai-go-auth-probe.json`, `official-responses-smoke.json` | DONE |
| T15 | T13,T14 | R2 | Rewrite canonical R2 report + delta report + cross-comparison; direct config/profile/env/rollback contract | `run/research-report.md`, `direct-revision/research-report.md`, `run/cross-comparison.md` | DONE |
| T16 | T15 | R2 | Recompile AMBP R2 46 REQ/61 AC/24 WO; update traceability and HOLD gates | `report/ambp-bundle`, `report/traceability.json` | DONE |
| T17 | T16 | R2 | Audit, delta JIT, manifest, fresh verification, public GitHub push/readback | `run/report-audit.json`, `run/delivery-manifest.json`, `direct-revision/delivery-manifest.json`, `VERIFY.md`, remote commit `6ad5ef2` + final status commit | DONE |

## Revision 3 — AMBP Admission, Hygiene, README/AGENTS Rebuild, Closeout

| ID | Depends | Lane | Task | Evidence / output | Status |
|---|---|---|---|---|---|
| T18 | T17 | R3 | Bind Owner R3 authorization; compile R3 admitted AMBP bundle and admission record | `AMBP/ADMISSION.json`, `report/ambp-bundle/`, `report/ambp-sources.json` | DONE |
| T19 | T18 | R3 | Engineering hygiene: archive R1/R2 historical artifacts, delete failed scratch/exploratory outputs, keep active R3 import | `archive/README.md`, `archive/SHA256SUMS.txt`, active tree | DONE |
| T20 | T19 | R3 | Build repo-level `RELEASE-MANIFEST.json` and verify all active technical artifacts | `scripts/build_release_manifest.py`, `RELEASE-MANIFEST.json` | DONE |
| T21 | T18 | R3 | Full rebuild README and AGENTS for R3 admitted state | `README.md`, `AGENTS.md` | DONE |
| T22 | T20,T21 | R3 | Rebuild/verify with AES 1.1.2 / CKRS 0.9.0 / PA toolchains; refresh admission/evidence hashes | `VERIFY.md`, `AMBP/ADMISSION.json`, manifests/audits | DONE |
| T23 | T22 | R3 | Publish R3 through Owner-authorized GitHub credential; public clone readback | remote commit `a71cc88` + `VERIFY.md` | DONE |
| T24 | T23 | R3 | Produce complete CLOSEOUT and HANDOFF for new session | `CLOSEOUT.md`, `HANDOFF.md` | DONE |

## Revision 4 — Full Executable AMBP, Executable Construction Admission (COMPLETE)

Legend for R4: `DOING`, `DONE`, `BLOCKED`, `NOT_RUN`. No row is `DONE` without its actual artifact/command receipt.

| ID | Depends | Lane | Task | Evidence / output | Status |
|---|---|---|---|---|---|
| R4-01 | T24 | M0 | Bind current Owner authorization, preserve R3 bytes, create R4 path tree and Goal/Plan/Tasks | `report/r4/OWNER-REQUEST.md`, `OWNER-AUTHORIZATION.json`, `construction-lease.json`, `AMBP/history/r3-ADMISSION.json` | DONE |
| R4-02 | R4-01 | A | Reconstruct original intent atoms from 方案+討論+current instruction; detect gaps and anti-downgrade obligations | `report/r4/audits/01-original-intent-fidelity.md`, `acceptance/intents.tsv`, `acceptance/source-map.tsv` | DONE |
| R4-03 | R4-01 | B | Named coverage ledger for every tool/technology/selection/workflow/open-source project in scope | `report/r4/acceptance/tools-technologies.tsv`, `report/r4/audits/04-drift-coverage.md` | DONE |
| R4-04 | R4-01 | C | Destructive gap, feasibility, single-Owner, autonomous-loop and governance pressure test | `report/r4/audits/03-destructive-gap-tests.md`, `05-feasibility-automation.md`, `06-conflicts-blockers.md` | DONE |
| R4-05 | R4-02,R4-03,R4-04 | M2 | Author full R4 four-PACK blueprint + all acceptance/trace/risk/oracle ledgers | `report/r4/blueprint/*.md`, `report/r4/acceptance/*.tsv`, `report/r4/sources.json`, `traceability.json` | DONE |
| R4-06 | R4-01 | M1 | Run authorized direct-route tests and read-only host/toolchain inventories; secrets never recorded | `report/r4/evidence/direct-route-r4.json`, `native-cli-probe*.json`, `host-readonly-inventory.json`, `toolchain-readback.json` | DONE |
| R4-07 | R4-05 | M2 | Compile R4 bundle + isolated PA import proof + traceability; verify counts/digests/scope_state OPEN | `report/r4/bundle/`, `report/r4/verification/ambp-import-root-r4/`, `report/r4/traceability.json` | DONE |
| R4-08 | R4-05,R4-06,R4-07 | M2 | Internal audit/repair loop: intent/source-reverse/regression/drift/coverage/destructive/feasibility/automation/conflicts/governance | `report/r4/audits/*`, `acceptance/findings-and-resolution.tsv`, `evidence/self-audit.json` | DONE |
| R4-09 | R4-08 | Reviewer | Independent fresh-context read-only review; repair blocking findings; re-review until PASS | `report/r4/reviews/independent-review.md`, `acceptance/findings-and-resolution.tsv` | DONE |
| R4-10 | R4-09 | M3 | Build active R4 admission record, report audits/manifests, repo manifest; run secret scan and full regression | `AMBP/ADMISSION.json`, `report/r4/research-report.md`, `report/r4/report-audit.json`, `RELEASE-MANIFEST.json` | DONE |
| R4-11 | R4-10 | M3 | Publish through Owner-authorized GitHub credential; fresh public clone readback; update closeout/handoff/verify | `VERIFY.md`, `CLOSEOUT.md`, `HANDOFF.md`, remote commit `5ba1408` + fresh clone readback | DONE |
| R4-12 | R4-11 | M3 | Session promotion audit: verify every passed item is active/main/manifest and no passed item sits in candidate/discard | `VERIFY.md` promotion audit; `CLOSEOUT.md`; `RELEASE-MANIFEST.json` | DONE |
| R4-13 | R4-12 | M3 | Engineering hygiene: remove redundant exploratory probe, clean caches, strengthen `.gitignore`, rebuild 354-file manifest | root manifest `c438551a…2ebda6`; workspace clean | DONE |
| R4-14 | R4-13 | M3 | Complete R4 session closeout/handoff update, final commit/push and fresh public clone readback | `CLOSEOUT.md`, `HANDOFF.md`, `VERIFY.md`, final remote HEAD | DONE |


## Revision 5 — R5 Implementation LOOP TASKS（full product construction）

| ID | Depends | Work | Evidence | Status |
|---|---|---|---|---|
| R5-01 | R4-14 | Bind goal/PLAN/TASKS, R4 AMBP/HANDOFF/lease/source-of-truth; preserve R3/archive/source | `PLAN.md`, `TASKS.md`, `report/r4/construction-lease.json` | DONE |
| R5-02 | R5-01 | Implement CMITP thin pack: lock, conservative catalog, config template, cmitp.ps1 (inspect/plan/install/doctor/rollback/launch, JSON envelope, receipt v2, per-host state, transaction/LKG) | `CMITP/**`, `scripts/build_cmitp_lock.py` | DONE |
| R5-03 | R5-02 | CLI qualification: lifecycle, conflicts, lock, drift, version floor, hermes isolation, credential canary, usage errors | `report/r4/implementation/evidence/cli-qualification.json` | DONE (47/47) |
| R5-04 | R5-02 | Official non-billed preflight `/models`, `/usage`, no-auth 401 | `official-direct-preflight.json` | DONE |
| R5-05 | R5-02,R5-04 | Isolated native Codex direct via CMITP install+launch: text, real shell tool-result loop, real Apply Patch; paid-call accounting | `native-direct-qualification.json` | DONE with HOLDs (canary NOT_OBSERVED) |
| R5-06 | R5-01 | Real host read-only binding inventory via `inspect --host auto` (no mutation, masked) | `host-binding-readonly.json` | DONE (hermes unavailable fail-closed) |
| R5-07 | R5-05 | Seal A/B protocol; listener-trust preflight; record HOLD_NO_GAIN | `ab-protocol.json`, `ab-status.json` | DONE (SEALED / HOLD_NO_GAIN) |
| R5-08 | R5-03,R5-05,R5-07 | Capability promotion matrix + drift policy | `capability-matrix.json`, `CMITP/cmitp.lock.json` | DONE |
| R5-09 | R5-02 | AES/PA/CKRS/R4 structural assurance readback; R3/archive immutability check | `assurance-readback.json`, `r4-ledger-validation-recheck.json`, `r4-report-audit-recheck.json` | DONE |
| R5-10 | R5-03,R5-04,R5-05,R5-08 | Secret/PII scan (exact/pattern/PII) | `secret-pii-scan.json` | DONE (0 hits; R3 vendor constants disclosed) |
| R5-11 | R5-02..R5-10 | Implementation report, CMITP README, root README, evidence index | `CMITP/README.md`, `report/r4/implementation/**`, `README.md` | DONE |
| R5-12 | R5-11 | Independent fresh-context read-only review (multi-agent lanes) + blocking repair loop | `report/r4/implementation/independent-review.md`, `CLOSEOUT.md` | HOLD (late security review 3 HIGH open; recorded in CLOSEOUT) |
| R5-13 | R5-12 | Conjunctive release gate, manifest rebuild/verify, secret rescan, semantic commit | `release-gate.json`, `RELEASE-MANIFEST.json`, `VERIFY.md` | DONE |
| R5-14 | R5-13 | Owner-authorized GitHub push + fresh public clone readback + closeout/handoff | `VERIFY.md`, `CLOSEOUT.md`, `HANDOFF.md`, publication readback in `VERIFY.md` | DONE |

Status note: `TODO`/`DOING` above reflect execution at report time; final statuses are recorded in `VERIFY.md`/`CLOSEOUT.md` after independent review and publication.
