# CMITP v0.1.0 — R4 完整可執行 AMBP (activation state per AMBP/ADMISSION.json)

- Master blueprint: `MASTER-BLUEPRINT.md`
- Four PACKs: `blueprint/01-intent-outcomes.md` … `04-implementation-verification.md`
- Canonical machine sources: `sources.json`; traceability: `traceability.json`
- Acceptance ledgers: `acceptance/*.tsv`
- Oracles / CLI interface: `acceptance/oracles.tsv`, `acceptance/cli-interface.tsv`, `acceptance/cli-json-envelope.schema.json`
- Non-normative source future intents: `acceptance/future-intents.tsv` (not AMBP/product versions or v0.1 gates)
- Evidence: `evidence/*.json`; verification: `verification/`
- Audits: `audits/*.md`; independent review: `reviews/`
- Compiled PA bundle: `bundle/` (six validated members; bundle `scope_state=OPEN` is an AMBP artifact, not active product release)

Status: Owner-authorized R4 AMBP package; active admission/activation state is authoritative only in `AMBP/ADMISSION.json` and requires fresh independent review PASS. Product `NOT_RELEASED`. R3 history is preserved; this revision is additive.
