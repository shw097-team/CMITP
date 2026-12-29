#!/usr/bin/env python3
"""Ticket58 secret/PII scan on ticket directory only. Never prints secret values."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

TICKET = Path(__file__).resolve().parent.parent
KEYSTORE = Path(r"C:\Projects\Agent_Workspace\API KEY\cmitp-keys.env")
OUT = TICKET / "evidence" / "secret-pii-scan.json"

PATTERNS = {
    "sk_token": re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}"),
    "oc_key": re.compile(r"\boc_[A-Za-z0-9]{20,}"),
    "gh_token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"),
    "slack_token": re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}"),
    "google_key": re.compile(r"\bAIza[0-9A-Za-z_\-]{30,}"),
    "bearer_value": re.compile(r"Authorization\s*:\s*Bearer\s+[A-Za-z0-9_\-.=]{12,}"),
    "vercel_key": re.compile(r"\bvck_[A-Za-z0-9]{16,}"),
    "private_key_block": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
}

def read_store(path: Path) -> dict[str, str]:
    vals: dict[str, str] = {}
    if not path.is_file():
        return vals
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        t = line.strip()
        if not t or t.startswith("#") or "=" not in t:
            continue
        k, v = t.split("=", 1)
        vals[k.strip()] = v.strip().strip('"').strip("'")
    return vals


def main() -> int:
    keystore_readable = True
    try:
        store = read_store(KEYSTORE)
    except Exception:
        store = {}
        keystore_readable = False
    secret_values = [v for k, v in store.items() if len(v) >= 16]
    hits = []
    files_scanned = 0
    for p in sorted(TICKET.rglob("*")):
        if not p.is_file():
            continue
        if p.suffix in (".zip", ".pyc"):
            continue
        if "seal" in p.parts and "restore-drill" in p.parts:
            continue
        files_scanned += 1
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for name, pat in PATTERNS.items():
            for m in pat.finditer(text):
                hits.append({"file": str(p.relative_to(TICKET)), "pattern": name, "match_len": len(m.group(0))})
        for sv in secret_values:
            if sv and sv in text:
                hits.append({"file": str(p.relative_to(TICKET)), "pattern": "exact_keystore_value", "match_len": len(sv)})
    obj = {
        "schema_version": 1,
        "kind": "TICKET58_SECRET_PII_SCAN",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "files_scanned": files_scanned,
        "patterns": list(PATTERNS) + ["exact_keystore_value"],
        "hit_count": len(hits),
        "hits": hits,
        "keystore_exact_value_check_performed": keystore_readable,
        "value_recorded": False,
        "claim_ceiling": "TEST_ENV_ONLY",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"files_scanned": files_scanned, "hit_count": len(hits)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
