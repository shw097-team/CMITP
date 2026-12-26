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
