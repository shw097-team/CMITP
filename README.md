# CMITP v0.1.0 — Codex Model Integration & Tuning Pack

**R3 — Owner-authorized AMBP compilation admission baseline**

> **Status:** `ADMITTED_FOR_AMBP_COMPILATION` · `execution_scope_state=HOLD` · `NO_FORMAL_RELEASE`  
> **Formal route:** Codex → OpenCode Go official Responses direct → DeepSeek V4.1 Flash 1214  
> **Legacy Loopback:** existing `desktop_router` / OpenCodeX is **baseline A / Owner manual fallback only**. It is not the v0.1 target or default route.

CMITP is the thin configuration, integration and tuning pack for making native Codex work correctly with **OpenCode Go official Responses direct** and **DeepSeek V4.1 Flash 1214**. It is **not** a new agent runtime, request proxy, model router, secret vault or Codex fork.

## Current verdict

| Area | State | Evidence |
|---|---|---|
| Official Go Responses direct contract | **VERIFIED** | official Codex harness/Go/API docs + public `/inference/go/v1/models` |
| Local key access to Go model list/usage | **VERIFIED** | nonbillable `/models` 200 / 42 models / DeepSeek present; `/usage` 200 status ok |
| Official `/responses` high text smoke | **VERIFIED** | HTTP 200 completed, `model=deepseek-v4.1-flash`, output `OK`, 50 tokens, `billing_source=go` |
| Official `/responses` low two-tool smoke | **VERIFIED** | HTTP 200 completed, same response emitted `ping {}` + `echo {"value":"a"}` two `function_call` items, 424 tokens, `billing_source=go` |
| Desktop/Hermes native direct activation | **NOT RUN — HOLD** | root/profile/env readback + host receipts not executed |
| Full tool-result loop / Code Mode / Subagent / Compaction | **NOT RUN — HOLD** | HTTP tool emission is not full tool execution/loop qualification |
| A/B engineering gain | **NOT RUN — HOLD** | Legacy baseline vs direct route comparison not executed |
| Formal assurance / release | **NOT RUN — HOLD** | no J5, host attestation, Release Grant or `RELEASED` claim |

**Admission ≠ execution release.** Owner admitted the research/evidence baseline for AMBP compilation; the execution scope remains `HOLD`.

## Start here

- **[AMBP admission baseline](AMBP/README.md)** and machine-readable [`AMBP/ADMISSION.json`](AMBP/ADMISSION.json)
- **[Canonical research report](run/research-report.md)**
- **[Official direct-route delta report](direct-revision/research-report.md)**
- **[AMBP R3 bundle](report/ambp-bundle/bundle.json)** — `revision=2026.12.26-cmitp-v010-r3-admitted`, digest `8baeb7be…cb38d5fe`
- **[46-row traceability matrix](report/traceability.json)** — 46 REQ / 61 AC / 24 WO
- **[AGENTS.md](AGENTS.md)** — binding instructions for future AI agents
- **[HANDOFF.md](HANDOFF.md)** — exact next-session starting point
- **[CLOSEOUT.md](CLOSEOUT.md)** — session completion record
- **[VERIFY.md](VERIFY.md)** — verification commands/results
- **[Repository release manifest](RELEASE-MANIFEST.json)** — active technical delivery manifest

## Verified direct-route evidence

1. **Official config**
   - `[model_providers.opencode-go]`
   - `base_url = "https://opencode.ai/inference/go/openai/v1"`
   - `env_key = "OPENCODE_API_KEY"`
   - `wire_api = "responses"`
   - Codex appends `/responses`.
2. **Official Go metadata**
   - `deepseek-v4.1-flash` = DeepSeek V4.1 Flash 1214
   - canonical `deepseek/deepseek-v4.1-flash-1214`
   - context 1,000,000 / output 384,000
   - tools supported; reasoning low/high/max; `system_updates=true`, `effort_updates=false`
   - recommended native API `chat-completions`; Responses is the official Go Gateway translation contract.
3. **Owner-authorized smoke**: see [`official-responses-smoke.json`](direct-revision/evidence/official-responses-smoke.json). No Authorization/key value was recorded.
4. **Legacy role**: local current root still points to Legacy `desktop_router`; this is baseline A, not a direct-route proof. Direct profile must never select Legacy or loop back to `127.0.0.1:10102`.

## Repository map

```text
AMBP/                  Admitted AMBP entry + ADMISSION.json
report/                AMBP sources, R3 four-pack bundle, traceability
run/                   Active research report, local/GO/GitHub evidence, R1 baseline, R3 import proof
direct-revision/       Active official Responses direct-route supplement + smoke/auth evidence
scripts/               build_admission.py, build_release_manifest.py
source/                Owner-supplied primary plan + design history
archive/               Read-only R1/R2 historical artifacts (not active, excluded from release manifest)
README.md / AGENTS.md  Current repo entry and agent instructions
PLAN.md / TASKS.md     Execution and revision state
VERIFY.md              Verification receipts
CLOSEOUT.md / HANDOFF.md  R3 closeout and fresh-session handoff
RELEASE-MANIFEST.json  Active technical delivery manifest (repo level)
```

Raw public pages and API snapshots remain under `run/evidence/public-raw*/` and `direct-revision/evidence/raw/` + `go-models/`; third-party content remains under its original owner's terms.

## Reproduce verification (current AES/CKRS joint toolchain)

Toolchain used for R3: AES `1.1.2` / AMBP r20, CKRS `0.9.0`, PA Blueprint Compiler `0.6.1`, PA FDE `0.5.1`.

```powershell
# 1. Canonical report strict audit
python -B <ckrs-0.9.0>\scripts\ckrs.py report-audit `
  --report run\research-report.md --brief-file run\brief.json `
  --source-root run\lanes --strict-coverage --out run\report-audit.json

# 2. Direct-route delta audit
python -B <ckrs-0.9.0>\scripts\ckrs.py report-audit `
  --report direct-revision\research-report.md --brief-file direct-revision\brief.json `
  --source-root run\lanes --strict-coverage --out direct-revision\report-audit.json

# 3. Run / delta manifests
python -B <ckrs-0.9.0>\scripts\ckrs.py manifest-verify `
  --manifest run\delivery-manifest.json --run-dir run
python -B <ckrs-0.9.0>\scripts\ckrs.py manifest-verify `
  --manifest direct-revision\delivery-manifest.json --run-dir direct-revision

# 4. AMBP R3 bundle and repo-level release manifest
python -B <pa-ases-blueprint-compiler-0.6.1>\scripts\pa_ases_cli.py `
  bundle-info --bundle report\ambp-bundle
python -B scripts\build_release_manifest.py verify
```

### Health rules

- Never store API keys, Authorization headers or private keys in repo/config/logs/argv/receipts.
- Never promote an unrun test to PASS; keep `NOT_RUN`, `HOLD`, `LIMITED` distinct.
- Do not change real `~/.codex/config.toml` without separate execution authorization.
- Do not edit `archive/`; create new revisions.
- After any technical change, rebuild affected manifests in this order: run/delta manifests → `scripts/build_admission.py` if admission facts changed → `scripts/build_release_manifest.py build`.
