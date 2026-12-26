# CMITP v0.1.0 Research PLAN

mission_id: `cmitp-v010-ambp-research-loop`
status: `R2_RESEARCH_AND_PUBLICATION_COMPLETE`; Blueprint remains `DRAFT/HOLD`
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
