from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
R4 = ROOT / "report" / "r4"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def meta(rel: str) -> dict:
    p = ROOT / rel
    b = p.read_bytes()
    return {"path": rel, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--review-verdict",
        choices=("PENDING", "PASS", "FAIL"),
        default="PENDING",
    )
    args = ap.parse_args()

    ledger_path = R4 / "verification" / "ledger-validation.json"
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    build_receipt = json.loads(
        (R4 / "verification" / "bundle-build-receipt.json").read_text(encoding="utf-8")
    )
    import_current = json.loads(
        (R4 / "verification" / "ambp-import-root-r4" / "current.json").read_text(
            encoding="utf-8"
        )
    )
    findings_path = R4 / "acceptance" / "findings-and-resolution.tsv"
    with findings_path.open("r", encoding="utf-8", newline="") as fh:
        findings = list(csv.DictReader(fh, delimiter="\t"))
    status_counts: dict[str, int] = {}
    for row in findings:
        status_counts[row["status"]] = status_counts.get(row["status"], 0) + 1
    open_blocking = [
        r["id"]
        for r in findings
        if r["severity"] in {"blocker", "high"}
        and r["status"] not in {"FIXED", "FIXED_BY_GATE", "ACCEPTED_LIMIT"}
    ]

    review_path = R4 / "reviews" / "independent-review.md"
    review_exists = review_path.is_file()
    if args.review_verdict == "PASS" and not review_exists:
        raise SystemExit("--review-verdict PASS requires reviews/independent-review.md")

    report_audit_path = R4 / "report-audit.json"
    report_audit = None
    if report_audit_path.is_file():
        ra = json.loads(report_audit_path.read_text(encoding="utf-8"))
        report_audit = {
            "path": report_audit_path.relative_to(ROOT).as_posix(),
            "sha256": sha256_file(report_audit_path),
            "ok": ra.get("ok"),
            "missing_dimensions": ra.get("missing_dimensions"),
            "locator_count": ra.get("locator_count"),
            "distinct_locator_count": ra.get("distinct_locator_count"),
            "source_coverage_ratio": (ra.get("source_inventory") or {}).get(
                "source_coverage_ratio"
            ),
        }

    secret_scan_path = R4 / "evidence" / "secret-scan.json"
    secret_scan = None
    if secret_scan_path.is_file():
        ss = json.loads(secret_scan_path.read_text(encoding="utf-8"))
        secret_scan = {
            "path": secret_scan_path.relative_to(ROOT).as_posix(),
            "sha256": sha256_file(secret_scan_path),
            "ok": ss.get("ok"),
            "exact_credential_hits": ss.get("exact_credential_hits"),
            "pattern_hits": ss.get("pattern_hits"),
        }

    audits = sorted((R4 / "audits").glob("*.md"))
    checks = {
        "ledger_validation": {
            "ok": ledger.get("ok") is True,
            "evidence": ledger_path.relative_to(ROOT).as_posix(),
            "sha256": sha256_file(ledger_path),
            "counts": ledger.get("checks", {}),
            "errors": ledger.get("errors", []),
        },
        "bundle_compile_and_validate": {
            "ok": build_receipt.get("compile_preflight", {}).get("ok") is True
            and build_receipt.get("bundle", {}).get("scope_state") == "OPEN",
            "evidence": "report/r4/verification/bundle-build-receipt.json",
            "bundle_digest": build_receipt.get("bundle", {}).get("bundle_digest"),
            "file_count": build_receipt.get("bundle", {}).get("file_count"),
            "preflight_exit": build_receipt.get("compile_preflight", {}).get("exit_code"),
        },
        "bundle_candidate_import": {
            "ok": import_current.get("bundle_digest")
            == build_receipt.get("bundle", {}).get("bundle_digest")
            and import_current.get("scope_state") == "OPEN"
            and import_current.get("formal") is False,
            "evidence": "report/r4/verification/ambp-import-root-r4/current.json",
            "bundle_digest": import_current.get("bundle_digest"),
            "formal": import_current.get("formal"),
            "scope_state": import_current.get("scope_state"),
        },
        "report_audit": report_audit,
        "secret_pii_scan": secret_scan,
        "independent_review": {
            "configured_verdict": args.review_verdict,
            "review_file_present": review_exists,
            "path": "report/r4/reviews/independent-review.md",
            "sha256": sha256_file(review_path) if review_exists else None,
        },
        "findings": {
            "total": len(findings),
            "status_counts": status_counts,
            "open_blocking": open_blocking,
        },
    }

    required_ok = [
        checks["ledger_validation"]["ok"],
        checks["bundle_compile_and_validate"]["ok"],
        checks["bundle_candidate_import"]["ok"],
        bool(report_audit and report_audit.get("ok") is True),
        bool(secret_scan and secret_scan.get("ok") is True),
        args.review_verdict == "PASS",
        not open_blocking,
    ]
    complete = all(required_ok)
    self_audit = {
        "schema_version": 1,
        "kind": "CMITPR4PreOpenSelfAudit",
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "revision": "2026.12.26-cmitp-v010-r4-full-executable",
        "claim_scope": "LOCAL_PREOPEN_STRUCTURAL_AUDIT; TEST_ENV_ONLY; no product RELEASED claim",
        "status": (
            "PASS_WITH_INDEPENDENT_REVIEW"
            if complete and args.review_verdict == "PASS"
            else ("PASS_FOR_INDEPENDENT_REVIEW" if complete else "PENDING_REQUIRED_CHECKS_OR_REVIEW")
        ),
        "ok": complete,
        "subject": {
            "sources": meta("report/r4/sources.json"),
            "traceability": meta("report/r4/traceability.json"),
            "bundle": meta("report/r4/bundle/bundle.json"),
            "bundle_build_receipt": meta("report/r4/verification/bundle-build-receipt.json"),
            "audits": [
                {
                    "path": p.relative_to(ROOT).as_posix(),
                    "bytes": p.stat().st_size,
                    "sha256": sha256_file(p),
                }
                for p in audits
            ],
        },
        "checks": checks,
        "limitations": [
            "This is a local structured pre-open audit, not product release, formal J5, or external host attestation.",
            "Implementation/qualification limits in findings-and-resolution.tsv remain downstream HOLDs and are not claimed PASS.",
        ],
    }
    out = R4 / "evidence" / "self-audit.json"
    out.write_text(json.dumps(self_audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "out": out.relative_to(ROOT).as_posix(),
                "ok": complete,
                "status": self_audit["status"],
                "open_blocking": open_blocking,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if complete else 2


if __name__ == "__main__":
    raise SystemExit(main())
