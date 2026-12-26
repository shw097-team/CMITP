# 06 — Conflicts, blockers, links and two-axis gate audit（R4）

## 1. Resolved conflicts

| Conflict | Resolution |
|---|---|
| Legacy primary vs official Go Responses direct | Official direct is sole formal route; Legacy is baseline A/manual Owner fallback; no auto fallback |
| R3 execution HOLD vs R4 construction authorization | R4 Authority + blocker closure yields `CONSTRUCTION_OPEN`; product remains `NOT_RELEASED`；R4 amendment is additive |
| Full-scope phrasing vs source future roadmap | Current scope is CMITP v0.1.0 full requirements; future source intents are non-normative register, no invented version/gate |
| Observe/false vs confirmed unsupported | `UNVERIFIED_PENDING` vs `CONFIRMED_UNSUPPORTED`; latter requires HOLD + Owner new revision/waiver |
| Single shared CODEX_HOME / self-mutation | Separate thin controller with lock/quiesce/restart/readback; A/B per-arm isolation |
| Legacy baseline A auth to loopback | listener trust/auth boundary gate before baseline/A-B; no untrusted loopback |
| A/B baseline/auto fallback ambiguity | explicit sealed A/B protocol, no automatic fallback, quality non-inferiority |

## 2. Open limits that block product release (not AMBP construction)

1. Desktop Store and Hermes real host native task receipts — NOT_RUN.
2. Hermes install-state lock remediation — UNAVAILABLE/HOLD.
3. Successful native tool-result loop / Code Mode / Subagent / Compaction / Resume — NOT_RUN; isolated native CLI single-turn OK and policy-blocked tool loop only.
4. A/B engineering gain — NOT_RUN.
5. External formal J5/host attestation — unavailable/unclaimed.

These items are mandatory downstream release gates and remain `HOLD/NOT_RUN`; they do not invalidate an executable-construction AMBP when every design gate and pre-open audit is fulfilled.

## 3. Two-axis gate

- `CONSTRUCTION_OPEN`: AMBP self-contained, source/trace/tool/lease/oracle/DAG pre-open audits pass, bundle compiled/imported, independent review passes.
- `PRODUCT_RELEASE_READY`: requires all implementation/qualification/release ACs, independent AES/FDE local assurance and Owner release grant. Current product state: `NOT_RELEASED / CANDIDATE`.

## 4. Result

**CONFLICT/BLOCKER AUDIT = PASS while new independent review findings are closed**; no open pre-open blocker may remain at final review.
