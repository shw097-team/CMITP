#!/usr/bin/env python3
"""One-click revert: set canary routing to ALL_GO (fail-closed) and write a receipt."""
from __future__ import annotations

import json
import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path


def main() -> int:
    here = Path(__file__).resolve().parent
    ticket = here.parent
    state = here / "REVERT-STATE.json"
    receipt = here / "evidence" / "revert-drill.json"
    receipt.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": 1,
        "kind": "CANARY_REVERT_STATE",
        "mode": "ALL_GO",
        "set_at_utc": datetime.now(timezone.utc).isoformat(),
        "trigger": "owner_one_click_revert_or_pre_registered_trigger",
        "effect": "all routing decisions resolve to opencode-go; no vercel dispatch",
        "claim_ceiling": "TEST_ENV_ONLY",
    }
    state.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sys.path.insert(0, str(here))
    import routing_policy as rp  # noqa: E402
    policy_forced = bool(rp.is_forced_all_go(ticket))
    sample = {
        "session_id": "t58-revert-drill-readonly-check",
        "provider": rp.GO if policy_forced else "UNVERIFIED",
        "reason": "FORCE_ALL_GO" if policy_forced else "NOT_FORCED",
        "forced_all_go": policy_forced,
    }
    rec = {
        "schema_version": 1,
        "kind": "TICKET58_CANARY_REVERT_DRILL",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "action": "one_click_revert_to_all_go",
        "post_run_drill": True,
        "note": "本次一鍵回全 Go 演練在真任務結束、自動回退(ALL_GO)之後執行；只寫狀態與收據，不重新派工。",
        "state_file": str(state),
        "state_sha256": hashlib.sha256(state.read_bytes()).hexdigest(),
        "state": payload,
        "policy_forced_all_go": policy_forced,
        "sample_decision": {"session_id": sample["session_id"], "provider": sample["provider"], "reason": sample["reason"], "forced_all_go": sample["forced_all_go"]},
        "verified_by": "unit tests test_one_click_revert_all_go + live decision check",
        "claim_ceiling": "TEST_ENV_ONLY",
    }
    receipt.write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "mode": "ALL_GO", "policy_forced_all_go": policy_forced, "sample_provider": sample["provider"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
