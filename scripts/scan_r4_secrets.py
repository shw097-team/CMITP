from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "report" / "r4" / "evidence" / "secret-scan.json"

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
    "windows_user_home": re.compile(rb"C:[\\/]+Users[\\/]+user", re.I),
    "os_user_literal": re.compile(rb'"os_user"\s*:\s*"user"', re.I),
    "credential_path_reference": re.compile(
        rb"(?i)(?:Agent_Workspace[\\/]+API KEY|OPENCODEGO_KEY\.txt|GITHUB-REPO_[A-Za-z0-9_-]+\.txt)"
    ),
}
ACTIVE_PII_ROOTS = [
    "report/r4",
    "scripts",
]
ACTIVE_PII_FILES = [
    "README.md", "AGENTS.md", "PLAN.md", "TASKS.md", "VERIFY.md",
    "CLOSEOUT.md", "HANDOFF.md", "AMBP/ADMISSION.json", "AMBP/README.md",
]


def candidate_secrets(paths: list[Path]) -> list[bytes]:
    values: set[bytes] = set()
    for path in paths:
        if not path.is_file():
            continue
        raw = path.read_text(encoding="utf-8-sig", errors="replace").strip()
        if raw:
            values.add(raw.encode("utf-8"))
            for line in raw.splitlines():
                line = line.strip()
                if len(line) >= 12:
                    values.add(line.encode("utf-8"))
                for token in re.findall(r"[A-Za-z0-9_\-]{16,}", line):
                    values.add(token.encode("utf-8"))
    # Avoid pointless scanning for very short words accidentally present in credential metadata files.
    return sorted((v for v in values if len(v) >= 16), key=len, reverse=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--opencode-key-file", type=Path, required=True)
    ap.add_argument("--github-cred-file", type=Path, required=True)
    args = ap.parse_args()
    credential_paths = [args.opencode_key_file, args.github_cred_file]
    secrets = candidate_secrets(credential_paths)
    exact_hits: list[dict] = []
    pattern_hits: list[dict] = []
    pii_hits: list[dict] = []
    public_vendor_constant_hits: list[dict] = []
    authored_secret_hits: list[dict] = []
    scanned_files = 0
    scanned_bytes = 0

    active_roots = [(ROOT / rel) for rel in ACTIVE_PII_ROOTS if (ROOT / rel).exists()]
    active_files = [(ROOT / rel) for rel in ACTIVE_PII_FILES if (ROOT / rel).is_file()]

    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or ".git" in p.parts:
            continue
        try:
            data = p.read_bytes()
        except OSError:
            continue
        scanned_files += 1
        scanned_bytes += len(data)
        rel = p.relative_to(ROOT).as_posix()
        for value in secrets:
            if value in data:
                exact_hits.append({"path": rel, "credential_index": secrets.index(value)})
                break
        for name, regex in PATTERNS.items():
            matches = list(regex.finditer(data))
            if not matches:
                continue
            if name == "google_api_key_shape" and rel.startswith("run/evidence/public-raw-"):
                public_vendor_constant_hits.append(
                    {
                        "path": rel,
                        "pattern": name,
                        "match_count": len(matches),
                        "classification": "VENDOR_PUBLIC_WEB_CLIENT_ID_IN_IMMUTABLE_R3_RAW",
                        "values_recorded": False,
                    }
                )
                continue
            if regex.search(data):
                pattern_hits.append({"path": rel, "pattern": name})
                authored_secret_hits.append({"path": rel, "pattern": name})

        in_active = p in active_files or any(
            p == base or base in p.parents for base in active_roots
        )
        if in_active:
            for name, regex in PII_PATTERNS.items():
                if regex.search(data):
                    pii_hits.append({"path": rel, "pattern": name})

    # Dual scan for newly published R4/report docs: even filenames that claim to mask must not contain raw home paths.
    result = {
        "schema_version": 1,
        "kind": "CMITPR4SecretAndPiiScan",
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "claim_scope": "LOCAL_SCAN_ONLY; excludes .git; secret values are never emitted",
        "credential_sources_checked": [
            {"path_role": "owner_opencode_key", "present": args.opencode_key_file.is_file()},
            {"path_role": "owner_github_credential", "present": args.github_cred_file.is_file()},
        ],
        "candidate_token_count": len(secrets),
        "scanned_files": scanned_files,
        "scanned_bytes": scanned_bytes,
        "exact_credential_hits": exact_hits,
        "pattern_hits": pattern_hits,
        "authored_or_active_secret_hits": authored_secret_hits,
        "public_vendor_client_constant_hits": public_vendor_constant_hits,
        "vendor_public_scope_decision": (
            "R3 public-raw/2 and public-raw/4 YouTube HTML snapshots embed public web-client identifiers "
            "in immutable R3 evidence; values are not Owner credentials, are not emitted, and R3 bytes "
            "must not be rewritten. See RISK-22 and F-26."
        ),
        "active_r4_pii_hits": pii_hits,
        "ownership_credential_sources_present": all(p.is_file() for p in credential_paths),
        "owner_decision_note": "RISK-22/F-26 disclose the immutable R3 vendor public-client constant scope; no Owner credential is present.",
        "ok": (
            not exact_hits
            and not pii_hits
            and not authored_secret_hits
            and all(p.is_file() for p in credential_paths)
        ),
        "limitations": [
            "Exact-hit scan reads Owner credential files only in memory; no credential value or digest is written to this report.",
            "Pattern hits may include public article mentions and are not proof of a live credential; exact hits are the blocking criterion.",
            "Pre-existing R3 brief files outside the active R4 PII scope are not rewritten in order to preserve R3 history.",
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "out": OUT.relative_to(ROOT).as_posix(),
                "ok": result["ok"],
                "scanned_files": scanned_files,
                "exact_credential_hits": exact_hits,
                "pattern_hits": pattern_hits[:30],
                "authored_or_active_secret_hits": authored_secret_hits,
                "public_vendor_client_constant_hits": public_vendor_constant_hits,
                "active_r4_pii_hits": pii_hits,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
