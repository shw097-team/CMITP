from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
R4 = ROOT / "report" / "r4"
REVIEW = R4 / "reviews" / "independent-review.md"


def meta(rel: str) -> dict:
    p = ROOT / rel
    b = p.read_bytes()
    return {"path": rel, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


def load(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def review_passed() -> bool:
    if not REVIEW.is_file():
        return False
    text = REVIEW.read_text(encoding="utf-8")
    return bool(re.search(r"^VERDICT:\s*PASS\s*$", text, re.M)) and not re.search(
        r"^VERDICT:\s*FAIL\s*$", text, re.M
    )


def main() -> int:
    bundle = load("report/r4/bundle/bundle.json")
    trace = load("report/r4/traceability.json")
    ledger = load("report/r4/verification/ledger-validation.json")
    report_audit = load("report/r4/report-audit.json")
    secret_scan = load("report/r4/evidence/secret-scan.json")
    imported = load("report/r4/verification/ambp-import-root-r4/current.json")
    r3_history = load("AMBP/history/r3-ADMISSION.json")
    sources = load("report/r4/sources.json")
    toolchain = load("report/r4/evidence/toolchain-readback.json")
    self_audit = load("report/r4/evidence/self-audit.json")
    passed = review_passed()
    non_review_checks = {
        "ledger_validation": bool(ledger.get("ok")),
        "report_audit": bool(report_audit.get("ok")),
        "secret_scan": bool(secret_scan.get("ok")),
        "bundle_import_match": imported.get("bundle_digest") == bundle.get("bundle_digest"),
        "bundle_scope_open": bundle.get("scope_state") == "OPEN",
        "findings_closed": not (self_audit.get("checks", {}).get("findings", {}).get("open_blocking") or []),
    }
    if not all(non_review_checks.values()):
        raise SystemExit(f"admission preconditions failed: {non_review_checks}")
    if passed and not self_audit.get("ok"):
        raise SystemExit("independent review PASS requires self_audit.ok == true")

    status = (
        "ADMITTED_FOR_AMBP_EXECUTION_CONSTRUCTION"
        if passed
        else "PREOPEN_READY_PENDING_INDEPENDENT_REVIEW"
    )
    execution_scope = "OPEN" if passed else "PENDING_INDEPENDENT_REVIEW"
    admission = {
        "schema_version": 1,
        "kind": "CMITP_AMBP_ADMISSION",
        "admission_id": "CMITP-v0.1.0-AMBP-R4",
        "status": status,
        "execution_scope_state": execution_scope,
        "construction_scope_state": "OPEN" if passed else "PENDING_INDEPENDENT_REVIEW",
        "product_release_state": "NOT_RELEASED",
        "admitted_at": "2026-12-26",
        "authority": {
            "class": "OWNER_EXPLICIT",
            "actor": "Owner",
            "statement": (
                "Owner 以 AES 全棧套件與完整工具鏈，授權整合 R3 研究與原始意圖，"
                "完成 CMITP v0.1.0 AMBP R4 全量編制、自檢修補、必要直連實測、"
                "獨立審查與授權 GitHub 發布，並預授權把修補升級版直接升格為主用＋可執行施工。"
            ),
            "source": "user:2026-12-26-r4-ambp-authorization",
            "owner_request_ref": "report/r4/OWNER-REQUEST.md",
            "owner_request_sha256": meta("report/r4/OWNER-REQUEST.md")["sha256"],
            "construction_lease_ref": "report/r4/construction-lease.json",
            "construction_lease_sha256": meta("report/r4/construction-lease.json")["sha256"],
        },
        "admission_scope": {
            "usable_for": [
                "primary executable-construction AMBP for CMITP v0.1.0",
                "downstream engineering implementation under construction-lease.json",
                "official OpenCode Go Responses direct-route qualification and evidence preparation",
            ],
            "not_a_release_of": [
                "implemented CMITP product software",
                "Desktop/Hermes native E2E qualification",
                "successful native tool-result loop / Code Mode / Native Subagent / Compaction / Resume qualification",
                "A/B engineering gain certification",
                "formal J5, external host attestation or product RELEASED state",
            ],
            "formal_pa_oirp_admission_claimed": False,
            "rationale": (
                "Project-level AMBP construction admission only. Product release requires the "
                "post-build implementation, native qualification, A/B, independent assurance "
                "and Owner release gates defined in the R4 AMBP."
            ),
        },
        "review_gate": {
            "independent_review_ref": "report/r4/reviews/independent-review.md",
            "independent_review_present": REVIEW.is_file(),
            "independent_review_passed": passed,
            "self_audit": meta("report/r4/evidence/self-audit.json"),
            "ledger_validation_ok": bool(ledger.get("ok")),
            "report_audit_ok": bool(report_audit.get("ok")),
            "secret_scan_ok": bool(secret_scan.get("ok")),
            "bundle_candidate_import_matches": (
                imported.get("bundle_digest") == bundle.get("bundle_digest")
            ),
            "preconditions": non_review_checks,
            "construction_open_basis": [
                "self-contained R4 AMBP blueprint, four PACKs and acceptance ledgers",
                "all source/reverse/tool/drift/destructive/feasibility/governance audits complete",
                "PA Blueprint Compiler compile preflight + canonical bundle validation + candidate import",
                "CKRS strict report audit and deterministic manifests",
                "secret/PII scan clean; independent review required for final activation",
            ],
        },
        "toolchain_binding": {
            "AES": "1.1.2",
            "AMBP_revision": "2026.12.26-r20-ckrs-0.9.0-fullstack-promotion",
            "CKRS": "0.9.0",
            "PA_Blueprint_Compiler": "0.6.1",
            "PA_FDE_Stack": "0.5.1",
            "plugin_manifest_hashes": toolchain.get("plugins", {}),
        },
        "artifacts": {
            "r4_research_report": meta("report/r4/research-report.md"),
            "r4_report_audit": meta("report/r4/report-audit.json"),
            "r4_sources": meta("report/r4/sources.json"),
            "r4_traceability": {
                **meta("report/r4/traceability.json"),
                "requirements": trace["counts"]["requirements"],
                "acceptance": trace["counts"]["acceptance"],
                "work_orders": trace["counts"]["work_orders"],
                "rows": trace["counts"]["rows"],
            },
            "r4_ambp_bundle": {
                "path": "report/r4/bundle/bundle.json",
                **meta("report/r4/bundle/bundle.json"),
                "revision": bundle["revision"],
                "bundle_digest": bundle["bundle_digest"],
                "content_digest": bundle["content_digest"],
                "scope_state": bundle["scope_state"],
                "file_count": len(bundle["files"]),
            },
            "r4_bundle_build_receipt": meta("report/r4/verification/bundle-build-receipt.json"),
            "r4_candidate_import": meta(
                "report/r4/verification/ambp-import-root-r4/current.json"
            ),
            "r4_self_audit": meta("report/r4/evidence/self-audit.json"),
            "r4_findings": meta("report/r4/acceptance/findings-and-resolution.tsv"),
            "r4_construction_lease": meta("report/r4/construction-lease.json"),
            "r4_owner_request": meta("report/r4/OWNER-REQUEST.md"),
            "r4_direct_route_evidence": meta("report/r4/evidence/direct-route-r4.json"),
            "r4_native_cli_probe": meta("report/r4/evidence/native-cli-probe.json"),
            "r4_native_cli_policy_blocked_probe": meta(
                "report/r4/evidence/native-cli-tool-probe-write.json"
            ),
            "r4_secret_scan": meta("report/r4/evidence/secret-scan.json"),
            "r3_history_admission": meta("AMBP/history/r3-ADMISSION.json"),
        },
        "counts": {
            "requirements": trace["counts"]["requirements"],
            "acceptance": trace["counts"]["acceptance"],
            "work_orders": trace["counts"]["work_orders"],
            "tools": ledger.get("checks", {}).get("counts", {}).get("tools"),
            "risks": sources["r4_counts"]["total"]["risk_rows"],
            "contracts": sources["r4_counts"]["total"]["contracts"],
            "oracles": ledger.get("checks", {}).get("counts", {}).get("oracles"),
        },
        "prior_revision_preserved": {
            "r3_admission_ref": "AMBP/history/r3-ADMISSION.json",
            "r3_admission_status": r3_history.get("status"),
            "r3_execution_scope_state": r3_history.get("execution_scope_state"),
            "r3_bundle_digest": r3_history["artifacts"]["ambp_bundle"]["bundle_digest"],
            "r3_bytes_preserved": True,
        },
        "post_build_release_gate_items": [
            "CMITP implementation and isolated CODEX_HOME lifecycle oracle",
            "successful native tool-result loop; Apply Patch; Code Mode; parallel; Subagent; Compaction/Resume",
            "Desktop and Hermes independent native task receipts",
            "credential launcher child/grandchild/MCP/hook canary on both hosts",
            "A/B engineering gain with sealed pre-registered protocol",
            "independent AES/FDE assurance and Owner release authorization",
        ],
        "reversible_rollback": (
            "R4 is additive. Before push, revert R4 commit restores prior R3 active pointers; "
            "R3 admission copy is preserved at AMBP/history/r3-ADMISSION.json and R3 bundle/report bytes remain unchanged."
        ),
    }
    out = ROOT / "AMBP/ADMISSION.json"
    out.write_text(json.dumps(admission, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "out": "AMBP/ADMISSION.json",
                "status": status,
                "execution_scope_state": execution_scope,
                "sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
                "bundle_digest": bundle["bundle_digest"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
