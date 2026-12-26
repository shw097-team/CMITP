# AGENTS.md — CMITP repository operating instructions

## 1. Purpose and current state

This repository is the **research, AMBP blueprint and evidence package** for **CMITP v0.1.0 — Codex Model Integration & Tuning Pack**.

Owner-authorized R4 state is recorded in `AMBP/ADMISSION.json`:

- **Only formal route:** Codex → **OpenCode Go official Responses direct** (`https://opencode.ai/inference/go/openai/v1`, `wire_api=responses`, `env_key=OPENCODE_API_KEY`) → `deepseek-v4.1-flash`.
- **Legacy Loopback:** `desktop_router` / OpenCodeX is **baseline A / Owner manual fallback only**; never default, direct target or automatic fallback.
- **Product state:** `NOT_RELEASED`; `CONSTRUCTION_OPEN` is an AMBP construction admission, not a product release, not Native E2E, not A/B gain, not formal J5.
- **Version boundary:** This AMBP covers **CMITP v0.1.0 only**; AMBP revision is **R4**. Source long-term intents live only in `report/r4/acceptance/future-intents.tsv` as `NON_NORMATIVE_FUTURE`; do not invent versions such as future product numbers or promote them into v0.1 gates.
- **Owner source of truth:** current Owner authorization + `AMBP/ADMISSION.json` + `report/r4/MASTER-BLUEPRINT.md` + `report/r4/research-report.md` override stale text.

## 2. Must-read order before changing anything

1. `AGENTS.md`
2. `AMBP/ADMISSION.json` and `AMBP/README.md`
3. `report/r4/MASTER-BLUEPRINT.md` and `report/r4/README.md`
4. `report/r4/research-report.md` and `report/r4/acceptance/findings-and-resolution.tsv`
5. `report/r4/construction-lease.json`, `report/r4/OWNER-REQUEST.md`, `report/r4/sources.json`, `report/r4/traceability.json`
6. For technical evidence: `report/r4/evidence/*.json` and R3 evidence under `direct-revision/evidence/`

Do not rewrite R3 historical bytes; R4 is additive. Preserve `archive/**` and `AMBP/history/**` read-only.

## 3. Product and architecture invariants

- **Native-first, thin pack.** Do not add a persistent runtime, API gateway, model router, task orchestrator, secret vault or Codex fork.
- **Official direct is the only formal route.** Direct profile must never resolve to `/zen/go/v1`, `desktop_router`, or `127.0.0.1:10102`; unused Legacy definitions may remain in user config as baseline/fallback.
- **Credential boundary:** credential values only enter the minimal child-process environment through an Owner-controlled launcher; never write keys to config, repo, argv, logs, receipts or backups. Missing env/401/403/429 fail closed.
- **Portable Responses:** official Go rejects `previous_response_id`; preserve full conversation for continuation when required and do not assume server-side prior-response chaining. If native Codex cannot continue without an adapter/proxy, STOP/HOLD and escalate Owner rather than adding a gateway.
- **Capability honesty:** `UNVERIFIED_PENDING` stays `false/null/observe`; `CONFIRMED_UNSUPPORTED` requires HOLD plus Owner new revision/waiver. Metadata or a single HTTP emission is not native qualification.
- **Session/transaction integrity:** do not switch provider/model/effort mid-task or inject mid-session system instructions. Install/rollback must be masked, transactional, lock/quiesce/readback-safe, and never copy raw secret-bearing backups.
- **A/B integrity:** pre-register protocol, include all attempts/failures/retries/cost, isolate arms, verify Legacy baseline listener trust/auth before A/B.
- **Single writer:** one canonical writer per shared artifact; research lanes/reviewer read-only; controller never authors artifact content.

## 4. Repository structure

| Path | Role | Active? |
|---|---|---|
| `AMBP/` | Active admission and human entry point | Yes |
| `report/r4/` | R4 master blueprint, four PACKs, acceptance ledgers, bundle, evidence, audits, review | Yes |
| `report/ambp-bundle/`, `report/ambp-sources.json`, `report/traceability.json` | R3 retained sources/bundle/trace | History |
| `run/` | R1/R2 research, canonical R3 report, local/public evidence, R3 import proof | Yes, read-only for R4 changes |
| `direct-revision/` | Official direct-route R2 delta report and evidence | Yes, read-only for R4 changes |
| `source/` | Owner-provided original plan and discussion | Read-only |
| `scripts/` | Builders, validators, probes, admission/manifests | Yes |
| `archive/` | Superseded history | Read-only |
| `AMBP/history/` | Preserved R3 admission | Read-only |
| `RELEASE-MANIFEST.json` | Root technical repository manifest | Rebuild after active changes |
| `PLAN.md`, `TASKS.md`, `VERIFY.md`, `CLOSEOUT.md`, `HANDOFF.md` | Governance/status (excluded from release manifest) | Yes |

Do not add/move files in `run/` or `direct-revision/` without preserving R3 manifest bytes and rebuilding affected manifests per governed workflow. Prefer new R4 artifacts under `report/r4/`.

## 5. Verification and change workflow

Toolchain pinned by R4:

- AES `1.1.2` / AMBP r20
- CKRS `0.9.0`
- PA Blueprint Compiler `0.6.1`
- PA FDE Stack `0.5.1`

For technical/doc content change:

1. Keep a single canonical writer; do not edit R3/archive history. Use a new revision if scope/admission changes.
2. Update canonical `report/r4/` sources/ledgers, then run:
   `python -B report/r4/build_r4.py`
3. Rebuild/validate R4 bundle and candidate import:
   `python -B scripts/build_r4_bundle.py`
   `python -B <PA-Blueprint-0.6.1>/scripts/pa_ases_cli.py bundle-info --bundle report/r4/bundle`
   `python -B <PA-Blueprint-0.6.1>/scripts/pa_ases_cli.py import --candidate --bundle report/r4/bundle --root report/r4/verification/ambp-import-root-r4`
4. Run structural, secret, report and manifest checks:
   `python -B scripts/validate_r4_ledgers.py`
   `python -B scripts/scan_r4_secrets.py`
   CKRS `report-audit --report report/r4/research-report.md --brief-file run/brief.json --source-root run/lanes --strict-coverage --out report/r4/report-audit.json`
   CKRS `manifest-verify` on R3 `run/` and `direct-revision/` manifests; R3 bytes must remain valid.
5. Run independent fresh-context read-only review on actual bytes; PASS required before final admission/publication closure.
6. `python -B scripts/finalize_r4_self_audit.py --review-verdict PASS`
7. `python -B scripts/build_admission.py`
8. `python -B scripts/build_release_manifest.py build` then `verify`.
9. Secret/PII scan zero hits; Git semantic commit; publish with Owner-authorized credential; fresh public clone readback.

### Stop / fail-closed conditions

- Any secret/token/key or Authorization value appears in a tracked file, command output, log, backup or receipt.
- Any manifest hash/bytes/unlisted/missing mismatch or R3 history/archive byte change.
- Any unrun implementation/qualification check is written as PASS.
- Direct profile resolves to `/zen/go/v1`, `desktop_router`, or loopback; Legacy becomes default/automatic fallback.
- AMBP `CONSTRUCTION_OPEN` is presented as `RELEASED`, J5, or full Native E2E; unverified capability is promoted by metadata/boolean.
- A core capability is confirmed unsupported without HOLD + Owner new revision/waiver.
- Any source version contamination or invented AMBP/product version enters active R4.

## 6. Communication and evidence style

Use Traditional Chinese for Owner-facing summaries and retain exact technical identifiers/paths. Separate **FACT / OFFICIAL DOCUMENT / COMMUNITY REPORT / INFERENCE / UNAVAILABLE / DECISION**. Report unverified scope explicitly; do not round HTTP smoke up to Native E2E.
