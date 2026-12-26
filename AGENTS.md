# AGENTS.md — CMITP repository operating instructions

## 1. Purpose and current state

This repository is the **research, AMBP baseline and evidence package** for **CMITP v0.1.0 — Codex Model Integration & Tuning Pack**.

Current Owner-authorized state:

- **AMBP admission:** `ADMITTED_FOR_AMBP_COMPILATION` (R3, `AMBP/ADMISSION.json`).
- **Execution scope:** `HOLD` — do not claim implemented software, native E2E, formal assurance or product release.
- **Only formal route:** Codex → **OpenCode Go official Responses direct** (`https://opencode.ai/inference/go/openai/v1`, `wire_api=responses`, `env_key=OPENCODE_API_KEY`) → `deepseek-v4.1-flash`.
- **Legacy Loopback:** `desktop_router` / OpenCodeX is **baseline A and Owner manual fallback only**. No default use, no auto fallback.
- **Owner source of truth:** current Owner authorization + `AMBP/ADMISSION.json` + `run/research-report.md` + `report/ambp-bundle/` override stale AI text.

## 2. Must-read order before changing anything

1. `AGENTS.md` (this file)
2. `CLOSEOUT.md` and `HANDOFF.md`
3. `AMBP/ADMISSION.json`
4. `README.md`
5. `run/research-report.md` and `direct-revision/research-report.md`
6. For changes in scope/requirements: `report/ambp-sources.json`, `report/traceability.json`, `report/build_ambp_sources.py`
7. For technical evidence: `direct-revision/evidence/official-go-evidence.json`, `official-responses-smoke.json`, `openai-go-auth-probe.json`

## 3. Product and architecture invariants

- **Native-first, thin pack.** Do not add a persistent runtime, API gateway, model router, task orchestrator, secret vault or Codex fork.
- **Official direct is the only formal route.**
  - base URL: `https://opencode.ai/inference/go/openai/v1`
  - wire API: `responses`
  - env key name: `OPENCODE_API_KEY`
  - model ID: `deepseek-v4.1-flash`
  - Codex appends `/responses`.
- Legacy identifiers such as `/zen/go/v1`, `desktop_router`, `127.0.0.1:10102` must never be used by a direct profile. Existing Legacy definitions may remain in the user config as inactive fallback; never delete them without explicit authorization.
- **Credential boundary:** credentials are injected to a child process environment (or equivalent safe reference) by an Owner-controlled launcher. Never write keys to `config.toml`, project/repo files, command-line args, receipts or logs.
- **Capability honesty:** Go model metadata supports context 1,000,000, output 384,000, tools, reasoning low/high/max, and image metadata. It does not prove Code Mode, parallel tool execution, Native Subagent or compaction behavior. Keep unverified catalog values conservative (`observe` / `false` / `null`) until native tests run.
- **Session stability:** `effort_updates=false`, `system_updates=true`; do not change provider/model/effort or inject mid-session system instructions. Preserve session headers and stable prompt prefixes. Do not rewrite reasoning replay.
- **Rollback/secret rule:** CMITP backup/journal/receipt must never contain secret values. Rollback restores **managed fields** using masked diff/journal; it must not copy whole raw config files or overwrite external edits.
- **Existing official Go smoke facts are evidence, not a product release:** high text returned `OK`; low two-tool request emitted `ping` and `echo` `function_call` items in one response; both `model=deepseek-v4.1-flash`, `billing_source=go`.

## 4. Repository structure

| Path | Role | Active? |
|---|---|---|
| `AMBP/` | Admission record and admitted AMBP entry point | Yes |
| `report/` | AMBP sources, four-PACK bundle, traceability | Yes |
| `run/` | Canonical research report, public/local evidence, R1 baseline, R3 import proof | Yes |
| `direct-revision/` | Official direct-route delta report, metadata/auth/Responses smoke evidence | Yes |
| `source/` | Owner-provided original plan and discussion | Yes |
| `scripts/build_admission.py` | Regenerate `AMBP/ADMISSION.json` from current artifacts | Yes |
| `scripts/build_release_manifest.py` | Build/verify repo-level `RELEASE-MANIFEST.json` | Yes |
| `archive/r1/` | Superseded R1 reviews/import/challenge | Read-only history |
| `archive/r2/` | Superseded R2 import snapshot | Read-only history |
| `RELEASE-MANIFEST.json` | Root technical delivery manifest | Active; rebuild after technical changes |
| `VERIFY.md`, `PLAN.md`, `TASKS.md`, `CLOSEOUT.md`, `HANDOFF.md` | Governance/status | Excluded from release manifest |

Do not move files in/out of `run/` or `direct-revision/` without rebuilding both run-scoped manifests and the root manifest.

## 5. Verification and change workflow

The currently verified toolchain is bound in `AMBP/ADMISSION.json`:

- AES `1.1.2` / AMBP r20
- CKRS `0.9.0`
- PA Blueprint Compiler `0.6.1`
- PA FDE Stack `0.5.1`

For any technical/doc content change:

1. Keep single canonical writer.
2. Preserve R1/R2/R3 supersession; do not silently rewrite old receipts. Add a new revision if admission or decision changes.
3. Update the canonical report/evidence + AMBP sources/bundle if admission-relevant.
4. Re-run strict report audits for `run/` and `direct-revision/`.
5. Rebuild affected run/delta manifests with the installed CKRS `0.9.0`.
6. Run `python -B scripts/build_admission.py` when admission/evidence hashes change.
7. Run `python -B scripts/build_release_manifest.py build` then `verify`.
8. Check `.gitattributes` `* -text` remains; manifests require byte-exact LF/CRLF as committed.
9. Run secret scan; commit only semantic changes; publish with Owner-authorized credential; read back from a fresh public clone.

### Required verification commands

```powershell
python -B <ckrs-0.9.0>\scripts\ckrs.py report-audit --report run\research-report.md --brief-file run\brief.json --source-root run\lanes --strict-coverage --out run\report-audit.json
python -B <ckrs-0.9.0>\scripts\ckrs.py report-audit --report direct-revision\research-report.md --brief-file direct-revision\brief.json --source-root run\lanes --strict-coverage --out direct-revision\report-audit.json
python -B <ckrs-0.9.0>\scripts\ckrs.py manifest-verify --manifest run\delivery-manifest.json --run-dir run
python -B <ckrs-0.9.0>\scripts\ckrs.py manifest-verify --manifest direct-revision\delivery-manifest.json --run-dir direct-revision
python -B <pa-ases-blueprint-compiler-0.6.1>\scripts\pa_ases_cli.py bundle-info --bundle report\ambp-bundle
python -B scripts\build_release_manifest.py verify
```

### Stop / fail-closed conditions

- Any manifest hash/bytes/unlisted/missing mismatch.
- Any secret/token/key value appears in a tracked file or output.
- Any unrun host/tool/A-B check is written as PASS.
- Direct profile resolves to `/zen/go/v1`, `desktop_router`, or loopback.
- AMBP `scope_state=HOLD` is presented as execution grant.
- Legacy fallback becomes default or automatic.
- `archive/` or historical receipts are modified.
- Real host config would be changed without separate execution authorization.

## 6. Next work in a fresh session

1. Read `HANDOFF.md`; do not redo R1/R2/R3 research or smoke test unnecessarily.
2. Ask/obtain separate Owner execution authorization before modifying actual Codex config or invoking billed inference.
3. Close execution-HOLD items in order: direct auth env launcher → direct Desktop/Hermes activation readback → tool loop/Code Mode/Subagent/Compaction → A/B gain → assurance/release gate.
4. Promote only after evidence exists; create a new AMBP revision/commit, never overwrite `ADMISSION.json` silently.

## 7. Communication and evidence style

- Use Traditional Chinese for Owner-facing summaries; retain exact technical identifiers and source locations.
- Separate FACT, OFFICIAL DOCUMENT, COMMUNITY REPORT, INFERENCE, UNAVAILABLE, DECISION.
- Report failures and unverified scope explicitly; do not round up “smoke” to “E2E”.
