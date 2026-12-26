from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "report" / "r4" / "implementation" / "evidence" / "secret-pii-scan.json"
EXCLUDE_PARTS = {".git", "__pycache__", ".pytest_cache", ".qmd-cache", "scratch"}
EXCLUDE_PREFIXES = ("archive/",)

PATTERNS = {
    "openai_style_sk": re.compile(rb"(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{32,}"),
    "github_token": re.compile(rb"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"),
    "opencode_oc": re.compile(rb"\boc_[A-Za-z0-9_-]{24,}\b"),
    "aws_access_key": re.compile(rb"AKIA[0-9A-Z]{16}"),
    "google_api_key_shape": re.compile(rb"AIza[0-9A-Za-z_-]{35}"),
    "private_key_block": re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "bearer_literal": re.compile(rb"(?i)authorization\s*[:=]\s*bearer\s+[A-Za-z0-9._-]{20,}"),
}
PII_PATTERNS = {
    "windows_user_home_literal": re.compile(rb"C:[\\/]+Users[\\/]+user", re.I),
    "credential_store_path_literal": re.compile(rb"Agent_Workspace[\\/]+API KEY", re.I),
    "owner_key_filename_literal": re.compile(rb"OPENCODEGO_KEY\.txt|GITHUB-REPO_SHW[0-9]+", re.I),
    "raw_os_user_field": re.compile(rb'"os_user"\s*:\s*"user"', re.I),
}
ACTIVE_PREFIXES = (
    "CMITP/", "scripts/", "report/r4/implementation/",
)
ACTIVE_FILES = (
    "README.md", "AGENTS.md", "PLAN.md", "TASKS.md", "VERIFY.md", "CLOSEOUT.md",
    "HANDOFF.md", "RELEASE-MANIFEST.json", "AMBP/ADMISSION.json", "AMBP/README.md",
)


def candidate_values(paths: list[Path]) -> list[bytes]:
    vals: set[bytes] = set()
    for p in paths:
        raw = p.read_text(encoding="utf-8-sig", errors="replace").strip()
        if raw:
            vals.add(raw.encode("utf-8"))
            for line in raw.splitlines():
                line = line.strip()
                if len(line) >= 12:
                    vals.add(line.encode("utf-8"))
                for tok in re.findall(r"[A-Za-z0-9_\-]{16,}", line):
                    vals.add(tok.encode("utf-8"))
    return sorted((v for v in vals if len(v) >= 16), key=len, reverse=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--opencode-key-file", type=Path, required=True)
    ap.add_argument("--github-cred-file", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args()
    creds = [args.opencode_key_file, args.github_cred_file]
    secrets = candidate_values(creds)
    exact_hits = []
    pattern_hits = []
    pii_hits = []
    vendor_public = []
    scanned = 0
    scanned_bytes = 0
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if any(part in EXCLUDE_PARTS for part in p.parts) or rel.startswith(EXCLUDE_PREFIXES):
            continue
        try:
            data = p.read_bytes()
        except OSError:
            continue
        scanned += 1
        scanned_bytes += len(data)
        for v in secrets:
            if v in data:
                exact_hits.append({"path": rel, "credential_index": secrets.index(v)})
                break
        for name, rx in PATTERNS.items():
            m = list(rx.finditer(data))
            if not m:
                continue
            if name == "google_api_key_shape" and rel.startswith("run/evidence/public-raw-"):
                vendor_public.append({"path": rel, "pattern": name, "match_count": len(m), "classification": "VENDOR_PUBLIC_WEB_CLIENT_ID_IN_IMMUTABLE_R3_RAW", "values_recorded": False})
                continue
            pattern_hits.append({"path": rel, "pattern": name, "match_count": len(m), "values_recorded": False})
        active = rel in ACTIVE_FILES or any(rel.startswith(pref) for pref in ACTIVE_PREFIXES)
        if active:
            for name, rx in PII_PATTERNS.items():
                if rx.search(data):
                    pii_hits.append({"path": rel, "pattern": name})
    result = {
        "schema_version": 1,
        "kind": "CMITPImplementationSecretPiiScan",
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "claim_scope": "LOCAL_SCAN_ONLY; excludes .git and scratch; credential values read in memory and never emitted",
        "credential_sources_checked": [
            {"role": "owner_opencode_key", "present": args.opencode_key_file.is_file()},
            {"role": "owner_github_credential", "present": args.github_cred_file.is_file()},
        ],
        "candidate_token_count": len(secrets),
        "scanned_files": scanned,
        "scanned_bytes": scanned_bytes,
        "exact_credential_hits": exact_hits,
        "pattern_hits": pattern_hits,
        "active_pii_hits": pii_hits,
        "public_vendor_constant_hits": vendor_public,
        "ok": not exact_hits and not pattern_hits and not pii_hits and all(p.is_file() for p in creds),
        "limitations": [
            "Exact hit detection uses in-memory values from the two Owner-authorized credential files only; it is not a general secret discovery engine.",
            "Immutable R3 public-raw vendor public-client identifier shapes remain classified without emitting values (RISK-22/F-26).",
        ],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "out": str(args.out), "ok": result["ok"], "scanned_files": scanned,
        "exact_credential_hits": exact_hits, "pattern_hits": pattern_hits,
        "active_pii_hits": pii_hits, "public_vendor_constant_hits": vendor_public,
    }, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
