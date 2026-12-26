# CMITP v0.1.0 — R4 完整可執行 AMBP Master Blueprint

> **Revision:** `2026.12.26-cmitp-v010-r4-full-executable`  
> **Base:** R3 bundle `8baeb7beaf59fe8b2a1c0419e81a1c9576968bc2d02ea404896caa06cb38d5fe`  
> **AMBP target after independent review:** `ADMITTED_FOR_AMBP_EXECUTION_CONSTRUCTION` / construction target `OPEN`; active state is read only from `AMBP/ADMISSION.json`; product `RELEASED` = **false / NOT_RELEASED**  
> **Route:** Codex → OpenCode Go official Responses direct `https://opencode.ai/inference/go/openai/v1` → `deepseek-v4.1-flash`; Legacy Loopback = baseline A / Owner manual fallback only, no automatic fallback.  
> **Single canonical writer:** main agent; research lanes read-only; independent review read-only.

## 1. Decision and two-axis gate

This R4 AMBP is the primary executable-construction package for CMITP v0.1.0. It preserves R3 history and all 46 R3 requirements, then adds R4 governance, interface, portable Responses, credential, capability and autonomy requirements. Source long-term intents are preserved only in a non-normative future-intents register; they do not invent product/AMBP versions or add v0.1 acceptance gates. **Construction OPEN** means this v0.1 AMBP, DAG, contracts, evidence boundaries, toolchain and authorization are complete enough to begin implementation. It does **not** mean the product is implemented, qualified, accepted or released. **Product RELEASE_READY** requires every necessary implementation/qualification/release acceptance case and independent AES/FDE local assurance; absent that, the product remains `CANDIDATE/HOLD/NOT_RELEASED`.

## 2. 完整可執行 AMBP 套件標準（本修訂操作化）

本修訂以「完整可執行 AMBP」為完整度門檻：套件必須自足、可追溯、可測試並可直接進入下游施工；這不是產品發布聲明。套件必須包含：

1. a self-contained master blueprint and four PACKs;
2. source map and intent ledger separating Owner explicit/context/question, AI proposal, conflict and supersession;
3. requirements, acceptance cases, work orders, dependency DAG, and requirement→AC→WO→oracle→receipt trace;
4. named tool/technology/selection/workflow/open-source ledger with negative dependency closure;
5. risk/blocker ledger, capability promotion matrix, non-normative future-intent register, autonomy loop and receipt contract;
6. actual local evidence, source-reverse check, destructive gap tests, regression, self-repair and fresh-context independent review;
7. byte-verifiable bundle/manifests and public-clone readback.

## 3. Counts

| Dimension | Count |
|---|---:|
| Intent atoms | 12 |
| Outcomes | 8 |
| Requirements | 72 |
| Acceptance cases | 91 |
| Work orders | 42 |
| Contracts | 33 |
| Tool/workflow/OSS ledger rows | 59 |
| Risk/blocker rows | 22 |
| R3 inherited REQ/AC/WO | 46 / 61 / 24 |
| R4 added REQ/AC/WO | 26 / 30 / 18 |

## 4. Architecture in one view

```text
OWNER
  └─ CMITP thin management pack (local, intermittent; no daemon)
       ├─ inspect / plan / install / doctor / rollback / launch
       ├─ config/models.json + config/deepseek-go.config.toml
       ├─ cmitp.lock.json + state/receipts
       └─ credential launcher (env only; no secret persisted)

Desktop Codex / Hermes Codex
  └─ official direct: https://opencode.ai/inference/go/openai/v1/responses
       └─ OpenCode Go official Gateway
            └─ deepseek-v4.1-flash (DeepSeek V4.1 Flash 1214, DOCUMENTED_ALIAS)

Legacy desktop_router / OpenCodeX / 127.0.0.1:10102
  └─ baseline A / Owner manual fallback only; never selected by direct profile; no auto fallback
```

## 5. Implementation interface (fixed for downstream construction)

```text
CMITP/
  README.md
  cmitp.lock.json
  config/models.json
  config/deepseek-go.config.toml
  scripts/cmitp.ps1
  tests/qualification/
```

Local state root: `%LOCALAPPDATA%/CMITP/{releases,state,backups,receipts}`; effective Codex home is discovered per host, never assumed. Commands: `inspect`, `plan`, `install`, `doctor`, `rollback`, `launch`; all emit machine-readable JSON when `-Json` is supplied and return deterministic exit codes: `0` success/no-op, `2` usage/input error, `3` fail-closed gate/unsupported, `4` conflict/mutation not applied, `5` rollback/recovery required. Receipts follow `acceptance/receipt-contract.tsv`.

## 6. Stage and autonomous loop

| Stage | Name | Exit focus | Owner intervention |
|---|---|---|---|
| S0 | Authority + source/inventory baseline | no source/authority mismatch; no secret in evidence | owner_authorized_scope_only |
| S1 | Interface + catalog/auth/contracts + pre-rollout feasibility | bundle/import/structural checks; no loopback selected; unsupported platform fail-closed; spike/portable probe passes or HOLD/Owner escalation | routine_automatic |
| S2 | Isolated management + lifecycle | all transaction oracles exit 0; no secret-bearing backup; external edit preserved | routine_automatic |
| S3 | Capability qualification + native tools/session | each claimed capability has real oracle; UNVERIFIED_PENDING stays observe; CONFIRMED_UNSUPPORTED HOLD/Owner revision | routine_automatic; paid calls within lease |
| S4 | Dual-host native activation | two independent native task receipts; no loopback in effective direct route | routine_automatic; real host mutation only in authorized lease |
| S5 | A/B gain | pre-registered threshold met or CANDIDATE/NO_GAIN; no post hoc change | routine_automatic; paid calls within lease |
| S6 | Independent assurance + release gate | all necessary v0.1 ACs PASS or explicitly UNAVAILABLE/HOLD; no OPEN HOLD; Owner release authorization; otherwise NOT_RELEASED | release_owner_reserved |
| S7 | Future-intent handoff (non-normative) | every future item carries NON_NORMATIVE_FUTURE and source ref; no v0.1 expansion or silent drop | future_owner_authorization |

The loop is S0→S7 within one governed construction; phases sequence work and never remove remaining final-scope obligations. Routine steps require no Owner prompt; release, secrets, safety exceptions, scope changes and budget exceptions are reserved. See `04-implementation-verification.md` and `acceptance/autonomy-loop.tsv`.

## 7. Key hard boundaries

- Only official direct is formal. Direct resolved route must never be `/zen/go/v1`, `desktop_router`, or `127.0.0.1:10102`.
- Secrets never appear in config, repo, argv, logs, backups or receipts; child/grandchild/MCP/hook canary is required.
- v0.1 uses `env_key=OPENCODE_API_KEY`; auth command/bearer-token conflict and multi-key quota workaround are forbidden.
- Portable Responses `previous_response_id` is observed unsupported; full conversation replay (including tool calls/results) is required.
- Unproven capabilities stay `false/null/observe`; metadata or single HTTP emission is not native qualification.
- Every external tool/technology decision is named in the ledger; rejected/deferred options are not dependency closure.
- Product `RELEASED` requires all necessary ACs, independent AES Assurance and Owner release authorization.

## 8. Claim ceiling of this document

This is a construction-admissible blueprint and evidence package. It does not claim implemented product software, Desktop/Hermes native E2E, Apply Patch/Code Mode/Subagent/Compaction qualification, A/B gain, formal J5, host attestation or product `RELEASED`. All such items are `NOT_RUN/HOLD` until their oracles execute.
