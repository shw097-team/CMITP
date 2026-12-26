from __future__ import annotations

import argparse
import base64
import collections
import csv
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
R4 = ROOT / "report" / "r4"
ACC = R4 / "acceptance"

DECISION_ENUM = {
    "ADOPT_FORMAL", "ADOPT_READONLY", "ADOPT_QUALIFY", "OBSERVE_ONLY",
    "BUILD_REQUIRED", "REUSE_NATIVE", "PRESERVE_EXISTING",
    "LEGACY_MANUAL_ONLY", "DONOR_REFERENCE", "DEFER_FUTURE",
    "REJECT_AS_DEPENDENCY", "EVIDENCE_ONLY",
}
CLOSURE_BY_DECISION = {
    "ADOPT_FORMAL": "V01_PRODUCT_SCOPE",
    "ADOPT_READONLY": "V01_PRODUCT_SCOPE",
    "ADOPT_QUALIFY": "V01_PRODUCT_SCOPE",
    "BUILD_REQUIRED": "V01_PRODUCT_SCOPE",
    "OBSERVE_ONLY": "OBSERVE_ONLY",
    "REUSE_NATIVE": "V01_TOOLCHAIN_OR_NATIVE",
    "PRESERVE_EXISTING": "PRESERVED_UNMANAGED",
    "LEGACY_MANUAL_ONLY": "LEGACY_MANUAL_ONLY",
    "DONOR_REFERENCE": "DONOR_REFERENCE_ONLY",
    "DEFER_FUTURE": "FUTURE_NOT_V01",
    "REJECT_AS_DEPENDENCY": "REJECTED_NO_DEPENDENCY",
    "EVIDENCE_ONLY": "EVIDENCE_ONLY",
}
REQUIRED_NAMED = [
    "ripgrep", "ast-grep", "semgrep", "knip", "ruff", "pytest",
    "opentelemetry", "langfuse", "repodiet", "transparent compaction",
    "git worktree", "windows credential manager", "dpapi",
    "powershell secretmanagement", "vs code", ".env",
    "desktop_router", "opencode-go", "deepseek-v4.1-flash",
]
BANNED_TERMS = tuple(
    base64.b64decode(x).decode("utf-8")
    for x in ("YXBnZ2U=", "Y25wZ3A=", "djAuNA==")
)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def parse_locator_exists(chunk: str, base: Path) -> bool:
    text = chunk.strip()
    if not text:
        return True
    if "*" in text or text.startswith(("user:", "REQ-", "D-REQ-", "AC-", "R4-AC-")):
        return False
    # Remove a trailing :line or :line-line suffix while preserving spaces in filenames.
    text = re.sub(r"[:：]\d+(?:\s*[-–]\s*\d+)?$", "", text).strip()
    if not text or text.startswith(("http://", "https://")):
        return False
    candidate = (base / text).resolve()
    try:
        candidate.relative_to(base.resolve())
    except ValueError:
        return False
    return candidate.is_file()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=R4 / "verification" / "ledger-validation.json")
    args = ap.parse_args()

    errors: list[str] = []
    checks: dict[str, object] = {}

    sources = json.loads((R4 / "sources.json").read_text(encoding="utf-8"))
    trace = json.loads((R4 / "traceability.json").read_text(encoding="utf-8"))
    reqs = read_tsv(ACC / "requirements.tsv")
    acs = read_tsv(ACC / "acceptance-cases.tsv")
    wos = read_tsv(ACC / "work-orders.tsv")
    trace_tsv = read_tsv(ACC / "traceability-matrix.tsv")
    tools = read_tsv(ACC / "tools-technologies.tsv")
    oracles = read_tsv(ACC / "oracles.tsv")

    def unique_ids(rows: list[dict[str, str]], key: str, name: str) -> list[str]:
        ids = [r[key] for r in rows]
        if len(ids) != len(set(ids)):
            errors.append(f"DUP_{name}")
        return ids

    req_ids = unique_ids(reqs, "id", "REQ")
    ac_ids = unique_ids(acs, "id", "AC")
    wo_ids = unique_ids(wos, "id", "WO")
    tool_ids = unique_ids(tools, "id", "TOOL")
    oracle_ids = unique_ids(oracles, "oracle_id", "ORACLE")
    checks["counts"] = {
        "requirements": len(req_ids),
        "acceptance": len(ac_ids),
        "work_orders": len(wo_ids),
        "tools": len(tool_ids),
        "oracles": len(oracle_ids),
        "trace_rows": len(trace_tsv),
    }

    if len(req_ids) != len(sources["requirements"]):
        errors.append("SOURCE_REQUIREMENT_COUNT_MISMATCH")
    if len(ac_ids) != len(sources["acceptance_cases"]):
        errors.append("SOURCE_AC_COUNT_MISMATCH")
    if len(wo_ids) != len(sources["dag"]):
        errors.append("SOURCE_WO_COUNT_MISMATCH")
    if len(trace.get("rows", [])) != len(req_ids):
        errors.append("TRACE_ROW_COUNT_MISMATCH")

    # DAG: dependencies exist and topological order is complete/dependency-safe.
    deps: dict[str, list[str]] = {}
    for row in wos:
        deps[row["id"]] = [x.strip() for x in row["depends_on"].split(",") if x.strip()]
    bad_dep = [(k, d) for k, ds in deps.items() for d in ds if d not in deps]
    if bad_dep:
        errors.append(f"DAG_UNKNOWN_DEPENDENCY:{bad_dep[:5]}")
    indeg = {k: len(v) for k, v in deps.items()}
    rev: dict[str, list[str]] = collections.defaultdict(list)
    for k, ds in deps.items():
        for d in ds:
            rev[d].append(k)
    queue = collections.deque(sorted(k for k, v in indeg.items() if v == 0))
    topo: list[str] = []
    while queue:
        n = queue.popleft()
        topo.append(n)
        for nxt in sorted(rev[n]):
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                queue.append(nxt)
    if len(topo) != len(deps):
        errors.append("DAG_CYCLE")
    listed_topo = trace.get("topological_order", [])
    if set(listed_topo) != set(deps) or len(listed_topo) != len(deps):
        errors.append("TOPOLOGICAL_ORDER_INCOMPLETE")
    else:
        pos = {n: i for i, n in enumerate(listed_topo)}
        for k, ds in deps.items():
            for d in ds:
                if pos[d] > pos[k]:
                    errors.append(f"TOPOLOGICAL_ORDER_VIOLATION:{k}<-{d}")
    checks["dag"] = {"nodes": len(deps), "acyclic": len(topo) == len(deps)}

    # Requirement -> AC -> WO -> oracle -> receipt trace closure.
    ac_set, wo_set, oracle_set = set(ac_ids), set(wo_ids), set(oracle_ids)
    used_ac, used_wo = set(), set()
    trace_by_req = {r["req"]: r for r in trace.get("rows", [])}
    tsv_by_req = {r["requirement"]: r for r in trace_tsv}
    for rid in req_ids:
        row = trace_by_req.get(rid)
        trow = tsv_by_req.get(rid)
        if row is None or trow is None:
            errors.append(f"TRACE_MISSING:{rid}")
            continue
        for ac in row.get("acceptance", []):
            used_ac.add(ac)
            if ac not in ac_set:
                errors.append(f"TRACE_UNKNOWN_AC:{rid}:{ac}")
        for wo in row.get("work_orders", []):
            used_wo.add(wo)
            if wo not in wo_set:
                errors.append(f"TRACE_UNKNOWN_WO:{rid}:{wo}")
        oids = row.get("oracle_ids") or []
        if not oids:
            errors.append(f"TRACE_NO_ORACLE:{rid}")
        for oid in oids:
            if oid not in oracle_set:
                errors.append(f"TRACE_UNKNOWN_ORACLE:{rid}:{oid}")
        if not row.get("receipt_schema"):
            errors.append(f"TRACE_NO_RECEIPT_SCHEMA:{rid}")
        if trow.get("oracle_ids") != ",".join(oids):
            errors.append(f"TSV_JSON_ORACLE_MISMATCH:{rid}")
        if trow.get("receipt_schema") != row.get("receipt_schema"):
            errors.append(f"TSV_JSON_RECEIPT_SCHEMA_MISMATCH:{rid}")
    if used_ac != ac_set:
        errors.append(f"UNREFERENCED_AC:{sorted(ac_set - used_ac)[:10]}")
    if used_wo != wo_set:
        errors.append(f"UNREFERENCED_WO:{sorted(wo_set - used_wo)[:10]}")
    checks["trace"] = {
        "requirements": len(req_ids),
        "acs_referenced": len(used_ac),
        "wos_referenced": len(used_wo),
        "oracles_registered": len(oracle_set),
    }

    # Tool ledger: closed enums, closure consistency, evidence exists, required names present.
    tool_text = " ".join(r["name"] for r in tools).casefold()
    missing_named = [x for x in REQUIRED_NAMED if x.casefold() not in tool_text]
    if missing_named:
        errors.append(f"TOOL_NAMED_MISSING:{missing_named}")
    for row in tools:
        tid = row["id"]
        dec = row["decision"]
        closure = row["closure_class"]
        in_closure = row["in_v01_dependency_closure"]
        if dec not in DECISION_ENUM:
            errors.append(f"TOOL_DECISION_UNKNOWN:{tid}:{dec}")
        if closure != CLOSURE_BY_DECISION.get(dec):
            errors.append(f"TOOL_CLOSURE_INCONSISTENT:{tid}:{dec}:{closure}")
        if in_closure not in {"yes", "no"}:
            errors.append(f"TOOL_CLOSURE_FLAG_INVALID:{tid}:{in_closure}")
        if (in_closure == "yes") != (closure == "V01_PRODUCT_SCOPE"):
            errors.append(f"TOOL_CLOSURE_FLAG_MISMATCH:{tid}")
        locs = [x.strip() for x in row["evidence_locator"].split(";") if x.strip()]
        if not locs or not any(parse_locator_exists(x, ROOT) for x in locs):
            errors.append(f"TOOL_EVIDENCE_UNRESOLVED:{tid}:{row['evidence_locator']}")
    checks["tools"] = {"rows": len(tools), "required_named_missing": missing_named}

    # Source-map + owner/lease integrity.
    source_map = read_tsv(ACC / "source-map.tsv")
    source_paths = set()
    for row in source_map:
        p = ROOT / row["path"]
        source_paths.add(row["path"])
        if not p.is_file():
            errors.append(f"SOURCE_MISSING:{row['path']}")
            continue
        actual = p.read_bytes()
        if len(actual) != int(row["bytes"]) or hashlib.sha256(actual).hexdigest() != row["sha256"]:
            errors.append(f"SOURCE_HASH_MISMATCH:{row['path']}")
    for required_source in (
        "report/r4/OWNER-REQUEST.md",
        "report/r4/construction-lease.json",
        "report/r4/evidence/direct-route-r4.json",
        "report/r4/evidence/host-readonly-inventory.json",
        "report/r4/evidence/toolchain-readback.json",
    ):
        if required_source not in source_paths:
            errors.append(f"SOURCE_MAP_MISSING:{required_source}")
    owner_auth = json.loads((R4 / "OWNER-AUTHORIZATION.json").read_text(encoding="utf-8"))
    if owner_auth.get("owner_request_sha256") != sha256_file(R4 / "OWNER-REQUEST.md"):
        errors.append("OWNER_REQUEST_HASH_MISMATCH")
    if owner_auth.get("construction_lease_sha256") != sha256_file(R4 / "construction-lease.json"):
        errors.append("CONSTRUCTION_LEASE_HASH_MISMATCH")
    lease = json.loads((R4 / "construction-lease.json").read_text(encoding="utf-8"))
    for key in ("lease_id", "route", "bounds", "checkpoint", "routine_automation", "owner_reserved"):
        if key not in lease:
            errors.append(f"LEASE_FIELD_MISSING:{key}")
    checks["sources"] = len(source_map)

    # R3 historical artifacts must remain byte-exact according to the R3 admission receipt.
    history_path = ROOT / "AMBP" / "history" / "r3-ADMISSION.json"
    history = json.loads(history_path.read_text(encoding="utf-8"))
    checked_r3 = 0

    def check_hist(obj: object) -> None:
        nonlocal checked_r3
        if isinstance(obj, dict):
            if obj.get("path") and obj.get("sha256") and obj.get("bytes") is not None:
                p = ROOT / obj["path"]
                if not p.is_file():
                    errors.append(f"R3_HISTORY_MISSING:{obj['path']}")
                else:
                    b = p.read_bytes()
                    if len(b) != obj["bytes"] or hashlib.sha256(b).hexdigest() != obj["sha256"]:
                        errors.append(f"R3_HISTORY_CHANGED:{obj['path']}")
                checked_r3 += 1
            for v in obj.values():
                check_hist(v)
        elif isinstance(obj, list):
            for v in obj:
                check_hist(v)

    check_hist(history.get("artifacts", {}))
    checks["r3_history_artifacts_checked"] = checked_r3

    # Banned/contaminated terms in active R4 authoring artifacts.
    hits: dict[str, int] = {}
    for p in sorted(R4.rglob("*")):
        if not p.is_file() or p == args.out:
            continue
        if p.parts[-1] == "__pycache__":
            continue
        try:
            text = p.read_text(encoding="utf-8").lower()
        except UnicodeDecodeError:
            continue
        for term in BANNED_TERMS:
            if term in text:
                hits[term] = hits.get(term, 0) + 1
    if hits:
        errors.append(f"BANNED_TERM_HITS:{hits}")
    checks["banned_terms"] = hits

    result = {
        "schema_version": 1,
        "kind": "CMITPR4LedgerValidation",
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "claim_scope": "LOCAL_STRUCTURAL_AUDIT_ONLY; TEST_ENV_ONLY; not product release or formal J5",
        "ok": not errors,
        "checks": checks,
        "errors": sorted(set(errors)),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
