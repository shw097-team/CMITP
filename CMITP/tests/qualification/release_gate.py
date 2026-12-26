from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
PRODUCT = ROOT / "CMITP"
EVID = ROOT / "report" / "r4" / "implementation" / "evidence"
DISPOSITION = ROOT / "report" / "r4" / "implementation" / "implementation-disposition.tsv"
ACCEPTANCE = ROOT / "report" / "r4" / "acceptance" / "acceptance-cases.tsv"
PASSING = {"PASS", "PASS_ISO", "PASS_AUDIT"}


def load(name: str):
    p = EVID / name
    if not p.is_file():
        return None, None
    return json.loads(p.read_text(encoding="utf-8")), hashlib.sha256(p.read_bytes()).hexdigest()


def read_tsv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=EVID / "release-gate.json")
    args = ap.parse_args()
    checks: list[dict] = []

    def add(cid: str, ok: bool, detail: str):
        checks.append({"id": cid, "ok": bool(ok), "detail": detail})

    # 0) exhaustive AC disposition ledger must cover every acceptance-case id exactly once.
    ac_rows = read_tsv(ACCEPTANCE)
    ac_ids = [r["id"] for r in ac_rows]
    disp_rows = read_tsv(DISPOSITION) if DISPOSITION.is_file() else []
    disp_ids = [r["id"] for r in disp_rows]
    disp_map = {r["id"]: r for r in disp_rows}
    coverage_ok = (len(disp_ids) == len(set(disp_ids)) and set(disp_ids) == set(ac_ids) and len(ac_ids) == 91)
    add("acceptance_disposition_exhaustive", coverage_ok, f"disposition={len(disp_ids)} acceptance={len(ac_ids)} missing={sorted(set(ac_ids)-set(disp_ids))[:10]} extra={sorted(set(disp_ids)-set(ac_ids))[:10]}")
    status_counts = dict(Counter(r["status"] for r in disp_rows))
    ac_failed = [f"{r['id']}:{r['status']}" for r in disp_rows if r["status"] not in PASSING]
    ac_passed = [r["id"] for r in disp_rows if r["status"] in PASSING]

    # 1) product assets / lock integrity
    lock = json.loads((PRODUCT / "cmitp.lock.json").read_text(encoding="utf-8"))
    asset_ok = True
    asset_detail = []
    for rel, expected in lock.get("files", {}).items():
        actual = hashlib.sha256((PRODUCT / rel).read_bytes()).hexdigest() if (PRODUCT / rel).is_file() else None
        if actual != expected:
            asset_ok = False
            asset_detail.append(f"{rel}: expected={expected} actual={actual}")
    add("product_lock_assets_match", asset_ok, ";".join(asset_detail) or "all locked product files match")

    cli, cli_sha = load("cli-qualification.json")
    cli_ok = bool(cli and cli.get("ok") is True and cli.get("failed") == 0 and cli.get("passed") == cli.get("case_count") and (cli.get("case_count") or 0) >= 47)
    add("cli_lifecycle_qualification", cli_ok, f"sha256={cli_sha} ok={None if not cli else cli.get('ok')} passed={None if not cli else cli.get('passed')}/{None if not cli else cli.get('case_count')}")

    native, native_sha = load("native-direct-qualification.json")
    core = {}
    consistency = False
    if native:
        for c in native.get("cases", []):
            if c.get("name") in {"native_text_direct_ok", "native_tool_result_loop_real_shell", "native_apply_patch_freeform_real_edit"}:
                core[c["name"]] = c.get("ok") is True
        paid_top = native.get("paid_calls_estimate")
        paid_acct = (native.get("paid_calls_accounting") or {}).get("total_estimated_paid_calls")
        loop_flag = (native.get("portable_responses_observation") or {}).get("native_multi_round_tool_loop_completed_on_same_official_gateway")
        consistency = (paid_top == paid_acct == 13) and (loop_flag is True)
    native_ok = bool(native and native.get("ok") is True and len(core) == 3 and all(core.values()) and consistency)
    add("native_isolated_direct_core_and_internal_consistency", native_ok, f"sha256={native_sha} core={core} internal_consistency={consistency}")

    preflight, pre_sha = load("official-direct-preflight.json")
    add("official_direct_nonbilled_preflight", bool(preflight and preflight.get("ok") is True), f"sha256={pre_sha}")
    assurance, asr_sha = load("assurance-readback.json")
    add("local_aes_pa_ckrs_assurance_readback", bool(assurance and assurance.get("ok") is True), f"sha256={asr_sha} claim=LOCAL_STRUCTURAL_ONLY")
    scan, scan_sha = load("secret-pii-scan.json")
    add("secret_pii_scan_zero_hits", bool(scan and scan.get("ok") is True and not scan.get("exact_credential_hits") and not scan.get("pattern_hits") and not scan.get("active_pii_hits")), f"sha256={scan_sha}")
    caps, caps_sha = load("capability-matrix.json")
    add("capability_matrix_present_unverified_stays_observe", bool(caps and caps.get("counts", {}).get("unverified_pending", 0) >= 1), f"sha256={caps_sha} counts={None if not caps else caps.get('counts')}")

    proto, proto_sha = load("ab-protocol.json")
    ab, ab_sha = load("ab-status.json")
    proto_match = bool(proto and ab and proto.get("protocol_sha256") == ab.get("protocol_sha256") and proto.get("status") == "SEALED_BEFORE_RUN")
    add("ab_protocol_sealed_matches_status", proto_match, f"protocol_sha256={None if not proto else proto.get('protocol_sha256')} status_sha={None if not ab else ab.get('protocol_sha256')}")
    add("ab_gain_measured", bool(ab and ab.get("gain_certified") is True and ab.get("result") == "GAIN_CERTIFIED"), f"result={None if not ab else ab.get('result')}; attempts={None if not ab else ab.get('attempts_recorded')}; A/B HOLD, gain NOT_RUN")

    host, host_sha = load("host-binding-readonly.json")
    desktop_route = None
    hermes_avail = None
    if host:
        hosts = ((host.get("envelope") or {}).get("data") or {}).get("hosts") or {}
        desktop_route = ((hosts.get("desktop") or {}).get("config") or {}).get("effective_route")
        hermes_avail = (hosts.get("hermes") or {}).get("available")
    add("desktop_real_host_native_activation", desktop_route == "official_direct", f"real host effective_route={desktop_route}; isolated qualification only; real host config NOT mutated; sha256={host_sha}")
    add("hermes_real_host_native_activation", bool(hermes_avail is True and False), f"hermes available={hermes_avail}; real-host native receipt NOT_RUN; sha256={host_sha}")

    review_path = ROOT / "report" / "r4" / "implementation" / "independent-review.md"
    review_pass = review_path.is_file() and "VERDICT: PASS" in review_path.read_text(encoding="utf-8", errors="replace")
    add("implementation_independent_review", review_pass, f"path={review_path.relative_to(ROOT).as_posix()} pass={review_pass}")
    add("owner_release_authorization", False, "Owner product RELEASED declaration is reserved and has not been granted; AMBP R4 construction admission is not a product release")

    evidence_failed = [c["id"] for c in checks if not c["ok"]]
    all_passed = coverage_ok and not evidence_failed and not ac_failed
    result = "RELEASE_GATE_PASSED_PENDING_OWNER" if all_passed else "CANDIDATE_HOLD"
    evidence = {
        "schema_version": 1,
        "kind": "CMITPConjunctiveReleaseGate",
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "claim_scope": "LOCAL_STRUCTURAL_AND_ISOLATED_EVIDENCE_ONLY; TEST_ENV_ONLY; no formal J5 or host attestation",
        "product": "CMITP",
        "product_version": "0.1.0",
        "product_release_state": "NOT_RELEASED",
        "gate_result": result,
        "release_gate_satisfied": all_passed,
        "acceptance_disposition": {
            "total": len(disp_rows),
            "status_counts": status_counts,
            "passed_ids_count": len(ac_passed),
            "required_failed_ids": ac_failed,
            "disposition_sha256": hashlib.sha256(DISPOSITION.read_bytes()).hexdigest() if DISPOSITION.is_file() else None,
        },
        "checks": checks,
        "evidence_failed": evidence_failed,
        "required_failed": evidence_failed + ac_failed,
        "conjunctive_rule": "RELEASED requires EVERY acceptance disposition row in {PASS, PASS_ISO, PASS_AUDIT}, every evidence check true, zero OPEN HOLD, formal AES Assurance PASS bound to subject digest and explicit Owner release authorization; otherwise CANDIDATE/HOLD and product stays NOT_RELEASED.",
        "note": "AMBP R4 construction OPEN and the implemented CMITP thin pack are not a product release. Remaining HOLDs are itemized per AC in report/r4/implementation/implementation-disposition.tsv and require Owner actions outside this session.",
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "out": str(args.out), "gate_result": result, "product_release_state": "NOT_RELEASED",
        "status_counts": status_counts, "evidence_failed": evidence_failed,
        "required_failed_count": len(evidence["required_failed"]),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
