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
| T10 | T07,T08,T09 | M7 | Create public GitHub repo `shw097-team/CMITP` using user-authorized credential without persisting it; push execution artifacts | `run/verification/remote-readback-initial.json` + final push | DONE |
| T11 | T09,T10 | M8 | Fresh-context verification, secret scan, remote readback and goal closure | `VERIFY.md`, `run/verification/fresh-review.md`, `run/verification/fresh-review-2.md` | DONE |
