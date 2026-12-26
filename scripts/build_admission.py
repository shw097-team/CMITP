from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def meta(rel: str) -> dict:
    p = ROOT / rel
    b = p.read_bytes()
    return {"path": rel, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


def main() -> int:
    bundle = json.loads((ROOT / "report/ambp-bundle/bundle.json").read_text(encoding="utf-8"))
    trace = json.loads((ROOT / "report/traceability.json").read_text(encoding="utf-8"))
    smoke = json.loads((ROOT / "direct-revision/evidence/official-responses-smoke.json").read_text(encoding="utf-8"))
    admission = {
        "schema_version": 1,
        "kind": "CMITP_AMBP_ADMISSION",
        "admission_id": "CMITP-v0.1.0-AMBP-R3",
        "status": "ADMITTED_FOR_AMBP_COMPILATION",
        "execution_scope_state": "HOLD",
        "admitted_at": "2026-12-26",
        "authority": {
            "class": "OWNER_EXPLICIT",
            "actor": "Owner",
            "statement": "授權把新版研究報告升格為准入 AMBP 編制並發布，連帶上推相關測試證據，並重構 README/AGENTS、工程衛生與 CLOSEOUT/HANDOFF。",
            "source": "user:2026-12-26-r3-admission-hygiene-closeout-authorization",
        },
        "admission_scope": {
            "usable_for": [
                "AMBP compilation / authoring baseline",
                "downstream engineering planning and implementation work-order preparation",
                "reference implementation inputs for official OpenCode Go Responses direct route",
            ],
            "not_a_release_of": [
                "implemented CMITP software",
                "executed Desktop/Hermes native E2E qualification",
                "full tool-result loop / Code Mode / Native Subagent / Compaction qualification",
                "A/B engineering gain certification",
                "formal J5 or external host attestation",
            ],
            "formal_pa_oirp_admission_claimed": False,
            "rationale": "Project-level Owner admission promotes the reviewed research/evidence baseline into AMBP authoring. Execution remains HOLD because host E2E, full tool loop, A/B gain and formal assurance are unverified.",
        },
        "toolchain_binding": {
            "AES": "1.1.2",
            "AMBP_revision": "2026.12.26-r20-ckrs-0.9.0-fullstack-promotion",
            "CKRS": "0.9.0",
            "PA_Blueprint_Compiler": "0.6.1",
            "PA_FDE_Stack": "0.5.1",
        },
        "artifacts": {
            "canonical_report": meta("run/research-report.md"),
            "delta_report": meta("direct-revision/research-report.md"),
            "ambp_bundle": {
                "path": "report/ambp-bundle/bundle.json",
                **meta("report/ambp-bundle/bundle.json"),
                "revision": bundle["revision"],
                "bundle_digest": bundle["bundle_digest"],
                "scope_state": bundle["scope_state"],
                "file_count": len(bundle["files"]),
            },
            "traceability": {
                "path": "report/traceability.json",
                **meta("report/traceability.json"),
                "requirements": trace["counts"]["requirements"],
                "acceptance": trace["counts"]["acceptance"],
                "work_orders": trace["counts"]["work_orders"],
            },
            "official_go_evidence": meta("direct-revision/evidence/official-go-evidence.json"),
            "auth_usage_probe": meta("direct-revision/evidence/openai-go-auth-probe.json"),
            "official_responses_smoke": {
                "path": "direct-revision/evidence/official-responses-smoke.json",
                **meta("direct-revision/evidence/official-responses-smoke.json"),
                "tests": [
                    {
                        "name": t["name"],
                        "http_status": t["result"].get("http_status"),
                        "response_status": t["result"].get("status"),
                        "model": t["result"].get("model"),
                        "usage": t["result"].get("usage"),
                    }
                    for t in smoke["tests"]
                ],
            },
            "run_manifest": meta("run/delivery-manifest.json"),
            "direct_revision_manifest": meta("direct-revision/delivery-manifest.json"),
        },
        "promoted_items": [
            "R2 canonical report (research corrected to official OpenCode Go Responses direct route)",
            "official Go endpoint/model metadata/API documents evidence index",
            "non-billable auth/models/usage GET preflight",
            "Owner-authorized minimal billed /responses smoke: high text OK; low two function_call items; billing_source=go",
            "R3 AMBP bundle and 46-row traceability matrix",
        ],
        "execution_hold_items": [
            "Owner execution release / execution grant for real host mutation",
            "Desktop and Hermes native direct-route activation and independent receipts",
            "credential environment inheritance on Desktop Store app and Hermes real binary",
            "full tool-result loop, Apply Patch, Code Mode, Native Subagent, Compaction and Resume qualification",
            "A/B gain comparison against Legacy baseline",
            "formal assurance / release gate",
        ],
        "reversible_rollback": "R3 is additive documentation/evidence; code rollback is `git revert` of the R3 commits. No real Codex config or plugin state was changed by R3.",
    }
    out = ROOT / "AMBP/ADMISSION.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(admission, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out} sha256={hashlib.sha256(out.read_bytes()).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
