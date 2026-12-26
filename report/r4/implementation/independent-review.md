# CMITP v0.1.0 R4 Implementation — Independent Review Record

> Fresh-context read-only subagent review lanes; no subagent edited any file. Main agent integrated findings and is the single canonical writer.
> Scope: CMITP v0.1.0 implementation under R4 AMBP (`report/r4/implementation/**`, `CMITP/**`, `scripts/*implementation*`, `scripts/build_cmitp_lock.py`, `scripts/publish_implementation.py`).
> Stop-scale: only blocking (HIGH/blocker) findings repaired; advisory findings recorded, not implemented; product remains `NOT_RELEASED` / `CANDIDATE_HOLD`; 44 PASS / 47 HOLD AC disposition unchanged.

## Review rounds

1. **Round 1 (pre-repair) — FAIL**
   - Lane Q `Averroes` (contract/QA, agent `01a2b2d6-0db7-78d0-a07a-69874b72214c`): blockers on missing release-gate/review artifacts, inconsistent native evidence fields, missing per-AC disposition; highs on crash recovery, launch hardening, receipt candidate/raw evidence, floor/credential diagnostics, A/B protocol specificity, gate completeness.
   - Lane S `Ampere` (security/credential boundary, agent `01a2b2d6-09ba-7e00-9a3c-88b87f0e23cd`): blockers on launch config-missing protection and rollback state-commit ordering; highs on install readback/restore verification, external profile/auth handling, launch capture secret redaction, evidence consistency, missing crash tests, workspace path leakage, duplicate reserved TOML tables.
   - Repairs: transaction journals with pre-apply baseline LKG and crash recovery for install/rollback; rollback verifies readback before state commit; launch hard checks (config present, root profile, managed block/root state hash, catalog/lock drift, catalog digest); secret-echo redaction and 600s timeout; candidate tree digest and non-self raw evidence; doctor floor/credential/encoding checks; duplicate table/option applicability; ab protocol tasks + fail-closed preflight; exhaustive 91-ID disposition ledger; evidence fields aligned; report de-overclaimed.

2. **Round 2 — FAIL (two HIGH)**
   - Lane Q2 `Kierkegaard` (agent `01a2b2ed-0251-7971-9943-89a6cc47ecb2`): (HIGH-1) three CliCase result sets (doctor-cred, dup-table, options) were not extended into the evidence results; (HIGH-2) native evidence captured_at/provenance vs checked-in harness mismatch and raw captures not retained in repo.
   - Repairs: fixed test result aggregation (now `case_count=47, passed=47, failed=0`), fixed CRLF duplicate-table regex discovered by the newly included test, reran CLI qualification once; aligned native evidence (`captured_at` after all runs, `first_compiled_at`, `execution_runs` receipt metadata/hashes, `canonical_harness_note`, `raw_evidence_limitation`); no new paid calls.

3. **Owner correction — Legacy listener preflight probe**
   - Root cause: old probe ran single-endpoint TCP connect inside a sandboxed shell where loopback returns TIMEOUT, and filtered `Get-NetTCPConnection` by `-LocalAddress`, misclassifying TIMEOUT/empty rows as "listener not listening".
   - Actual: `127.0.0.1:10102` LISTENING, PID `15380` `bun.exe` running `desktop-model-router/router.ts`; executable sha256 `9005d0d5…`, router.ts sha256 `3ecb99ed…`; user matches Owner; loopback-only bind; `127.0.0.1`/`localhost` CONNECTED, `::1` TIMEOUT (not bound); auth-boundary metadata verified without sending credentials.
   - Fix: multi-endpoint probes with CONNECTED/TIMEOUT/REFUSED/ERROR classification, unfiltered OS listener query, PID/exe/script hash/user/commandline/bind/auth metadata gate; TIMEOUT never treated as not listening. Escalated preflight PASS; sandbox result recorded as INCONCLUSIVE. Gate unchanged; A/B remains `HOLD_NO_GAIN`, 0 attempts, no gain claimed; old result retained in `ab-status.json.superseded_preflight_attempts`.

4. **Final fresh-context review — PASS**
   - Reviewer `Erdos` (agent `01a2b2f9-f5a8-7cf2-a2fa-7c40f97cf56c`) reviewed final bytes. First pass returned FAIL only for two stale-artifact HIGHs: `native-direct-qualification.json` provenance still said 44/44; `release-gate.json` was an older snapshot before final evidence.
   - Repairs: native provenance updated to 47/47, stale status text in docs updated; release gate regenerated after all final evidence and this review file were written (binding current SHA-256 hashes).
   - Re-check result: **no blocker/high remaining**; two advisories only (sealed ab-protocol history text remains as historical record, superseded by ab-status; advisory 47 HOLD items remain intentionally HOLD).

## Blocking findings disposition

| ID | Severity | Disposition | Evidence |
|---|---|---|---|
| R1-LAUNCH-CONFIG | blocker | FIXED | `cmitp.ps1` launch hardening; CLI tests `launch_missing_config_fails_closed`, `launch_root_profile_override_fails_closed`, `launch_root_catalog_override_fails_closed` |
| R1-ROLLBACK-ORDER | blocker | FIXED | rollback verifies readback before state commit; rollback journal recovery; `recovery_orphan_rollback_commit_finalized` |
| R1-EVIDENCE-GATE | blocker | FIXED | `release-gate.json`, `implementation-disposition.tsv`, this file |
| R1-NATIVE-CONSISTENCY | blocker | FIXED | aligned `paid_calls_estimate=13`, `portable_responses_observation`, scope fields |
| R1-CRASH-WINDOW | high | FIXED | pre-apply LKG + journal; `recovery_orphan_install_commit_install`, `recovery_orphan_install_commit_rollback`, `recovery_orphan_before_apply_aborted` |
| R1-RECEIPT-CONTRACT | high | FIXED | canonical product tree digest; non-self `raw_evidence`; CLI receipt validators |
| R1-SECRET-ECHO | high | FIXED | secret-echo redaction + exit 5; CLI test `launch_secret_echo_redacted_fail_closed` |
| R1-FLOOR-DOC | high | FIXED | codex/powershell/windows floors, encoding/newline/auth/credential diagnostics; tests |
| R2-TEST-AGGREGATION | high | FIXED | `out.extend(c.results)`; 47/47 cases included |
| R2-NATIVE-PROVENANCE | high | FIXED (disclosed limitation) | aligned timestamps/runs; raw captures not committed due local PII paths; documented |
| LISTENER-PREFLIGHT | Owner correction | FIXED (probe only) | multi-endpoint probe; `ab-status.json` superseded + PASS; A/B still HOLD |
| FINAL-STALE-ARTIFACTS | high | FIXED | provenance 47/47; release gate regenerated with final hashes |

## Advisory findings (registered, not repaired under stop-scale)

- `ab-protocol.json` sealed text retains original "preflight failed closed" statement; the immutable sealed protocol is historical; `ab-status.json.superseded_preflight_attempts` and the corrected PASS record supersede it operationally.
- `release_gate.py` verifies embedded canonical `protocol_sha256` for A/B protocol/status rather than separate file SHA-256 fields (canonicalization is checked).
- `acceptance-cases.tsv` R4 canonical status column remains historical/R4-open; `implementation-disposition.tsv` is the implementation-loop authority; AMBP/bundle not rewritten per stop-scale.
- `A/B` paid paired execution, real-host activation, Hermes remediation, capability qualification (Code Mode/parallel/subagents/compaction/1M), and credential shell-child canary remain intentionally HOLD for the next ticket.
- Minor wording/power-rationale notes and optional extra reasoning-effort matrix remain HOLD/advisory.

## Final verdict

Blocking findings: none remaining.
Advisory findings: recorded above; not required for closure under Owner stop-scale scope.

VERDICT PASS (superseded by late security review FAIL below)


## Late security review (arrived after the first PASS) — BLOCKING OPEN, CLOSURE HOLD

- Reviewer `Ampere` (agent `01a2b2d6-09ba-7e00-9a3c-88b87f0e23cd`) returned **FAIL** on final bytes with three HIGH and several MEDIUM findings. Under the Owner stop-scale rule (at most one repair round; if blocking remains, record the list in CLOSEOUT and close as HOLD, do not open a second round), these are **recorded and NOT repaired** in this session:
  - HIGH: quoted TOML keys such as `"profile" = "..."` (and quoted table names `[model_providers."opencode-go"]`) bypass the unquoted-regex root-profile / duplicate-table guards in `cmitp.ps1`, potentially hiding a non-direct effective profile.
  - HIGH: 600s launch timeout only calls `$p.Kill()` on the wrapper; `.cmd` child tree (cmd/node/grandchildren) can survive holding stdout/stderr pipes and the injected credential; `Task.Result` waits without a deadline.
  - HIGH: `scripts/publish_implementation.py` invokes the original workspace's `scripts/build_release_manifest.py`, which resolves `ROOT` by `__file__` and therefore verifies the original workspace rather than the fresh clone; also `working_tree_clean_before` is not included in final `ok`.
  - MEDIUM (carried to next ticket): re-install after rollback reuses old baseline (could override post-rollback external managed-root edits); masked-string path comparison may equate distinct paths; corrupt state/journal JSON is silently ignored instead of fail-closed; rollback reads state before acquiring lock; A/B listener trust flags exceed proven auth-enforcement evidence (admin token file presence only, no credential exchange probe; A/B still 0 attempts); repo-wide absolute workspace paths remain in some historical/status docs and the scanner PII pattern is narrow; `no_raw_secret_backup` doctor check is unconditional true (no backup write path exists); report has a control-byte rendering glitch.

Final independent review verdict for this session: **FAIL / OPEN BLOCKING** (closure HOLD per stop-scale).
