# Independent fresh-context review — CMITP v0.1.0 AMBP R4

- Reviewed at: 2026-12-26 (Asia/Taipei)
- Reviewer: fresh-context read-only subagent (`Godel`, independent of the authoring context)
- Review mode: read-only / no repair / no pre-existing author conclusions accepted
- Scope: `report/r4/**`, `AMBP/ADMISSION.json`, `AMBP/README.md`, `README.md`, `AGENTS.md`, R3 immutable receipts and manifests
- Claim ceiling: local pre-open independent review, not a product release, formal J5 or external host attestation

## Subject digests reviewed

| Subject | SHA-256 |
|---|---|
| `report/r4/research-report.md` | `b8108d1593cf41cab49124c7082c90d5f8a3e5fc31772c66e7388d236a990813` |
| `report/r4/sources.json` | `347209b397627e82e0252bbeb4395910f59d1d706d15a669d7f17ab7a0b4f3ac` |
| `report/r4/traceability.json` | `183c7afc7ac947f287d4ff57fa3b56fdc5bcca7bc55c9a1016a8d475af677905` |
| `report/r4/bundle/bundle.json` | `fc57d49295bd09017cedef4613d05d203b06e381dbddb80953138751aacdaabd` |
| bundle digest | `05993897168c0b9396a1d7efeccee3a3be46ec3a8f2b00d6e8a809984aceb747` |
| `report/r4/report-audit.json` | `fbeebacfb3331c16f69acbc7c49189f9bb585e47d65b52de3f67ee3b2d91bbca` |
| `report/r4/verification/ledger-validation.json` | `6f897ac61a049b14e40792e2707489b13ef007b4577ecd48edc0dca9771e24a0` |
| `report/r4/evidence/secret-scan.json` | `b527f9ab3c360240dbb34b470cc77e0c60c7a969def60281f66e80e43c45fb7f` |

The generated `self-audit.json`, `AMBP/ADMISSION.json` and `RELEASE-MANIFEST.json` are intentionally regenerated after this PASS record to activate the final admission state and bind this review file; the technical subject bytes above are unchanged.

## Verification results

1. **State and version boundary:** R4 README/Master/PACK01 do not claim active construction state before activation; active state is read from `AMBP/ADMISSION.json`; product remains `NOT_RELEASED`. Product version is CMITP v0.1.0 and AMBP revision is R4; source long-term intents are non-normative and do not add invented versions or v0.1 gates.
2. **Counts and closure:** 72 requirements, 91 AC, 42 work orders, 59 named tools, 22 risks, 33 contracts, 34 oracles and 72 trace rows; all IDs unique; every AC/WO/oracle is referenced; each trace row has AC, WO, oracle and receipt schema.
3. **DAG:** 42 nodes, no cycle or missing dependency; capability spike, portable-Responses gate, native tool oracle and minimal LOOP precede install/activation.
4. **Tools:** decision and closure class use the closed enums; `in_v01_dependency_closure=yes` only for `V01_PRODUCT_SCOPE`; named tools from the Owner documents are covered and locators resolve to existing files.
5. **Route/architecture:** official OpenCode Go Responses direct is the sole formal route; Legacy loopback is baseline A / Owner manual fallback only; no persistent runtime, gateway, router, secret vault or Codex fork is added.
6. **Authority and lease:** `OWNER-REQUEST.md`, `OWNER-AUTHORIZATION.json`, `construction-lease.json` and admission hashes agree; credential boundary, paths, budgets/retry/checkpoint/stop rules are defined; no secret/credential-file content is emitted.
7. **Bundle/import and receipts:** bundle's six member hashes, `content_digest`, `bundle_digest`, PA `bundle-info`, candidate import current/readback match; build receipt and report audit/validator/secret scan hashes match the actual files; root manifest 354 files matches with no missing/unlisted/hash/bytes mismatch.
8. **R3 immutability:** `run/` 211-file and `direct-revision/` 38-file manifests remain byte/hash valid; R3 admission history and archive are untouched; active R4 change is additive.
9. **Secret/PII:** Owner exact-credential hits are zero; active/authored pattern and PII hits are zero; credential scanner contains no literal credential path. Three immutable R3 public-raw YouTube HTML snapshots contain vendor public web-client API-key-shaped constants; they are detected and disclosed as `VENDOR_PUBLIC_WEB_CLIENT_ID_IN_IMMUTABLE_R3_RAW` in `RISK-22` / `F-26`, are not Owner credentials, values are not emitted, and this limited vendor-public-constant disclosure is accepted for pre-open AMBP admission (product release must still explicitly accept the disclosed limit at the release gate).
10. **Claim ceiling:** no claim of product `RELEASED`, Desktop/Hermes native E2E, successful native tool-result loop, Code Mode, Native Subagent, Compaction/Resume, A/B gain or formal J5; unexecuted implementation/release gates remain NOT_RUN/HOLD.
11. **Prior review closure:** the two final-round blockers (premature construction-state wording in README/Master/PACK01 and risk-count drift in research report) are repaired; earlier blocker repairs for hash staleness, secret-scan coverage/classification, credential path hygiene, DAG order, Owner request/lease, oracle trace, receipt v2, controller/quiesce and A/B isolation were re-verified on actual bytes.

## Reviewer decision

No open pre-open blocker remains. The fresh-context independent review approves the subject for activation of the R4 active admission, recording of this review, regeneration of self-audit/admission/manifest hash chain and publication within the Owner authorization.

VERDICT: PASS
