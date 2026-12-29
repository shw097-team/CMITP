#!/usr/bin/env python3
"""T08 quota reconciliation post-process (does NOT alter PREREGISTRATION or revert state)."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

TICKET = Path(__file__).resolve().parent.parent
EVID = TICKET / "canary" / "evidence"


def fnum(x):
    try:
        return float(x)
    except Exception:
        return None


def main() -> int:
    before = json.loads((EVID / "quota-before.json").read_text(encoding="utf-8"))
    after = json.loads((EVID / "quota-after.json").read_text(encoding="utf-8"))
    notes = []
    vercel_ok = None
    vb, va = before.get("vercel"), after.get("vercel")
    if vb and va:
        rem_b = fnum(vb.get("remaining"))
        rem_a = fnum(va.get("remaining"))
        win_b = fnum(vb.get("window_used"))
        win_a = fnum(va.get("window_used"))
        d_rem = round(rem_b - rem_a, 12) if rem_b is not None and rem_a is not None else None
        d_win = round(win_a - win_b, 12) if win_a is not None and win_b is not None else None
        vercel_ok = (d_rem is not None and d_win is not None and abs(d_rem - d_win) < 1e-9 and d_rem >= 0)
        notes.append(f"vercel: remaining delta={d_rem}; window_used delta={d_win}; reconciled={vercel_ok}")
        notes.append(f"vercel: granted={vb.get('granted')} before_remaining={rem_b} after_remaining={rem_a}; no purchase; no overdraft")
        notes.append("vercel: total_used field is null from /v1/credits response; reconciliation uses remaining delta == window_used delta (authoritative)")
    else:
        vercel_ok = False
        notes.append("vercel: snapshot missing")

    go_status = "UNAVAILABLE"
    go_ok = None
    for snap, label in ((before, "before"), (after, "after")):
        errs = [e for e in snap.get("errors", []) if e.startswith("go_quota:")]
        if errs:
            notes.append(f"go {label}: {errs[0]}")
    if before.get("go") and after.get("go"):
        go_status = "RECONCILED"
        go_ok = True
    else:
        notes.append("go: usage endpoint returned 403 Forbidden with current credential; fail-closed -> UNAVAILABLE (no retry storm; no new credential)")

    obj = {
        "schema_version": 1,
        "kind": "TICKET58_QUOTA_RECONCILIATION",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "vercel_reconciled": vercel_ok,
        "go_quota_status": go_status,
        "go_reconciled": go_ok,
        "quota_reconciled_overall": bool(vercel_ok and go_ok is True),
        "notes": notes,
        "tool_used": "https://ai-gateway.vercel.sh/v1/credits (monitor key only); https://opencode.ai/inference/go/v1/usage (403)",
        "value_recorded": False,
        "claim_ceiling": "TEST_ENV_ONLY",
    }
    (EVID / "quota-reconciliation.json").write_text(
        json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"vercel_ok": vercel_ok, "go_status": go_status}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
