#!/usr/bin/env python3
"""Pre-dispatch paid-call cap guard for bounded canary trial (票58 T58-B1 fix)."""
from __future__ import annotations

PER_TASK_CALL_ESTIMATE = 3  # pre-registered conservative estimate per real task (observed 2-3)


def can_dispatch_next(total_calls: int, cap: int, per_task_estimate: int = PER_TASK_CALL_ESTIMATE) -> bool:
    """Return True only if the next task can start without exceeding the cap."""
    return (total_calls + per_task_estimate) <= cap


def check_before_task(total_calls: int, cap: int, per_task_estimate: int = PER_TASK_CALL_ESTIMATE) -> dict:
    allowed = can_dispatch_next(total_calls, cap, per_task_estimate)
    return {
        "allowed": allowed,
        "total_calls": total_calls,
        "cap": cap,
        "per_task_estimate": per_task_estimate,
        "reason": "CAP_ALLOWS_NEXT" if allowed else "CAP_REACHED_STOP_BEFORE_DISPATCH",
    }
