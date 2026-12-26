# Governance efficiency audit（R4）

> Plain-language conclusion: the AMBP uses one machine-checkable gate per obligation; routine implementation steps do not require repeated Owner confirmation inside the lease; release, secrets, safety, scope and budget exceptions remain Owner-reserved.

## Checklist

| Obligation | Gate artifact | Automated evidence | Owner procedure? | Result |
|---|---|---|---|---|
| Trace coverage | `validate_r4_ledgers.py` | JSON exit 0 | No | PASS |
| DAG acyclicity/order | `validate_r4_ledgers.py` | JSON exit 0 | No | PASS |
| Tool named coverage/closure | `validate_r4_ledgers.py` | JSON exit 0 | No | PASS |
| Owner authorization/lease | `OWNER-REQUEST.md`, `construction-lease.json`, `OWNER-AUTHORIZATION.json` | hash bound | Authorizes envelope, not repeated | PASS |
| Bundle compile/import | `build_r4_bundle.py`; `bundle-info`; PA import candidate | receipts | No | PASS |
| R3/archive immutability | history artifact hash check + git diff | 9 history artifacts | No | PASS |
| Report citations/coverage | CKRS `report-audit --strict-coverage` | `report-audit.json` | No | PASS |
| Manifest integrity | CKRS `manifest-verify`; `build_release_manifest.py verify` | command exit 0 | No | PASS |
| Secret/PII boundary | exact-value scan + regex scan + masked projector | 0 hits | No | PASS |
| Independent review | fresh-context reviewer read-only review | `reviews/independent-review.md` | Only PASS/repair gate | pending review |
| Product release | R4-AC-20/21/30 build-time Owner release decision | future post-build receipt | Yes | NOT_RELEASED (by design) |

## Duplicate manual gates

None found for pre-open AMBP obligations. `gate` columns in `sources.json/r4_policy`, `acceptance/stages.tsv`, `acceptance/autonomy-loop.tsv` map to one artifact/command each; the only repeated concept is local structural assurance vs external formal attestation, which are distinct claim ceilings and kept separate.

## Digest cache / affected re-verification

Receipt contract v2 binds subject/candidate/run/oracle/environment; unchanged subject digests may reuse prior receipts; any changed input invalidates its receipt and dependent nodes only. `R4-AC-27` includes this rule. Actual stage-cache implementation is downstream product qualification, not claimed here.

## Result

**GOVERNANCE EFFICIENCY = PASS** for the construction-AMBP package; no extra routine manual gate required.
