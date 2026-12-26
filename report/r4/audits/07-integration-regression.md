# 07 — Integration and upgrade regression audit（R4）

## 1. Predecessor preservation

- R3 canonical report, R2 direct delta evidence, R3 bundle, R3 traceability and R3 manifests are retained under original paths with unchanged bytes; checked against `AMBP/history/r3-ADMISSION.json`.
- `archive/` and `AMBP/history/` remain read-only.
- R4 adds isolated paths under `report/r4/`, `scripts/` and new active pointers only after the review gate.

## 2. R4 integration checks

1. PA Blueprint Compiler `0.6.1` CLI compile preflight plus canonical `build_bundle`/`validate_bundle` produced `report/r4/bundle` (6 declared members, `scope_state=OPEN`).
2. Candidate PA import into `report/r4/verification/ambp-import-root-r4` succeeded (`formal=false`, `scope_state=OPEN`); non-formal candidate import is not product release.
3. `bundle-info` and receipt digest/readback match.
4. `report-audit` for R4 report and original R3/delta reports run with strict coverage; no missing dimensions.
5. R3 `run/` and `direct-revision/` manifests still verify; R4 files are outside those run dirs.
6. Root `RELEASE-MANIFEST.json` rebuilt and verified with byte-exact hashes.
7. Secret/PII scan blocks on any real credential value or forbidden pattern; active R4 evidence uses masked projection.

## 3. Evidence ledger

Exact command outputs and hashes are stored in `VERIFY.md`, `report/r4/verification/`, `report/r4/evidence/self-audit.json` and `report/r4/acceptance/findings-and-resolution.tsv`.

## 4. Result

**INTEGRATION / REGRESSION = PASS for local delivery gate**; public clone readback is a final separate gate and must be included in `VERIFY.md`.
