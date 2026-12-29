#!/usr/bin/env python3
"""Apply 票58 second-seat blocker fixes (additive evidence annotations only)."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

TICKET = Path(__file__).resolve().parent.parent
EVID = TICKET / "canary" / "evidence"


def main() -> int:
    now = datetime.now(timezone.utc).isoformat()
    trial = json.loads((EVID / "trial-accounting.json").read_text(encoding="utf-8"))
    trial["cap_breached"] = True
    trial["cap_limit"] = trial["caps"]["max_paid_calls_total"]
    trial["paid_calls_total_observed"] = trial["counts"]["paid_calls_total"]
    trial["overshoot_calls"] = trial["counts"]["paid_calls_total"] - trial["caps"]["max_paid_calls_total"]
    trial["disposition"] = "REVERT_TRIGGERED_STOP_AND_REPORT_NO_RERUN"
    trial["disposition_ref"] = "cap-breach-disposition.json"
    trial["post_run_annotation_utc"] = now
    (EVID / "trial-accounting.json").write_text(
        json.dumps(trial, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    disp = {
        "schema_version": 1,
        "kind": "TICKET58_CAP_BREACH_DISPOSITION",
        "generated_at_utc": now,
        "blocker": "T58-B1",
        "fact": {
            "preregistered_cap_paid_calls": 8,
            "observed_paid_calls": 11,
            "vercel_calls": 6,
            "go_calls": 5,
            "overshoot": 3,
            "within_caps": False,
        },
        "root_cause": "run_canary.py 只在整件任務完成後檢查 total_calls > cap；G1 完成時已累計 8 次，仍續派 G2 造成 +3 次超額。",
        "immediate_disposition": {
            "revert_triggered": True,
            "revert_state": "ALL_GO",
            "no_rerun": True,
            "no_new_purchase": True,
            "no_new_credentials": True,
            "report_to_owner": "撞預登記上限 8（實際 11，超額 3）→ 依預登記『撞預登記上限停下呈報』停止並回全 Go，不重跑、不自行改預登記上限。",
        },
        "remediation_applied": {
            "file": "canary/cap_guard.py",
            "behavior": "dispatch 前先以 check_before_task(total_calls, cap, per_task_estimate=3) 檢查；不足即 CAP_REACHED_STOP_BEFORE_DISPATCH 停工。",
            "wired_into": "canary/run_canary.py (loop head: guard check before task; post-task stop when total_calls >= cap)",
            "test": "canary/test_cap_guard.py (3 tests) — see evidence/pytest-all.txt",
            "non_destructive_workdir": "run_canary.py 改用每次唯一新 run-<UTC> 目錄，不再對 ticket scratch 做 rmtree。",
        },
        "preregistration_unchanged": True,
        "claim_ceiling": "TEST_ENV_ONLY",
    }
    (EVID / "cap-breach-disposition.json").write_text(
        json.dumps(disp, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"trial_annotated": True, "disposition": True}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
