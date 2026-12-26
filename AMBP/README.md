# CMITP v0.1.0 — Admitted AMBP Compilation Baseline (R3)

**Status: `ADMITTED_FOR_AMBP_COMPILATION` / `execution_scope_state = HOLD`**

This directory is the human entry point for the Owner-authorized R3 admission of the CMITP v0.1.0 research report and related test evidence into the AMBP compilation baseline.

## What was admitted

- Official OpenCode Go Responses direct route as the **only formal v0.1 target**:
  Codex → `https://opencode.ai/inference/go/openai/v1/responses` → OpenCode Go Gateway → `deepseek-v4.1-flash`.
- Legacy Loopback (`desktop_router` / OpenCodeX) is baseline A / Owner manual fallback only.
- R2 research report, official Go metadata/evidence, non-billable auth/usage probe, and Owner-authorized minimal billed `/responses` smoke results.
- R3 AMBP bundle: 46 requirements, 61 acceptance criteria, 24 work orders, 46-row traceability matrix.

## What is still HOLD

AMBP admission is **not** execution release. The following remain unverified / not executed:

- Desktop and Hermes native direct-route activation and credential environment inheritance.
- Full tool-result loop, Apply Patch, Code Mode, Native Subagent, Compaction and Resume qualification.
- A/B gain comparison against the Legacy baseline.
- Formal assurance / release gate.

## Authoritative artifacts

| Artifact | Path |
|---|---|
| Admission record | [`ADMISSION.json`](ADMISSION.json) |
| Canonical research report | [`../run/research-report.md`](../run/research-report.md) |
| Direct-route delta report | [`../direct-revision/research-report.md`](../direct-revision/research-report.md) |
| AMBP bundle | [`../report/ambp-bundle/bundle.json`](../report/ambp-bundle/bundle.json) |
| Requirement traceability | [`../report/traceability.json`](../report/traceability.json) |
| Official Go evidence index | [`../direct-revision/evidence/official-go-evidence.json`](../direct-revision/evidence/official-go-evidence.json) |
| Responses smoke result | [`../direct-revision/evidence/official-responses-smoke.json`](../direct-revision/evidence/official-responses-smoke.json) |
| Repository release manifest | [`../RELEASE-MANIFEST.json`](../RELEASE-MANIFEST.json) |
| Closeout / handoff | [`../CLOSEOUT.md`](../CLOSEOUT.md) · [`../HANDOFF.md`](../HANDOFF.md) |

The admission record is a project-level Owner authorization artifact. It does not claim external formal J5 or PA OIRP full-graph admission.
