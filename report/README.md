# Report index

Canonical report（唯一、自足）：[`../run/research-report.md`](../run/research-report.md)

AMBP artifacts (R3 — Owner-admitted for AMBP compilation; execution `scope_state=HOLD`):

- Source manifest for PA-ASES Blueprint Compiler: `ambp-sources.json` (`revision=2026.12.26-cmitp-v010-r3-admitted`, 46 REQ / 61 AC / 24 WO)
- Generated bundle (read-only candidate, `scope_state=HOLD`): `ambp-bundle/`
- Per-requirement trace: `traceability.json` (46 REQ → AC → WO → tests/receipts)
- Mechanical source builder: `build_ambp_sources.py`

The CKRS canonical report intentionally lives once at `run/research-report.md`; this directory holds the AMBP machine-buildable inputs/outputs and does not duplicate the canonical report.
