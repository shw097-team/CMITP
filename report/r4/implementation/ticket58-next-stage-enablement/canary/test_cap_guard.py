from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cap_guard  # noqa: E402


def test_allows_when_budget_sufficient():
    assert cap_guard.can_dispatch_next(0, 8, 3) is True
    assert cap_guard.can_dispatch_next(5, 8, 3) is True


def test_stops_before_dispatch_when_cap_would_be_exceeded():
    # 8 + 3 > 8 -> must stop BEFORE dispatch
    assert cap_guard.can_dispatch_next(8, 8, 3) is False
    chk = cap_guard.check_before_task(6, 8, 3)
    assert chk["allowed"] is False
    assert chk["reason"] == "CAP_REACHED_STOP_BEFORE_DISPATCH"


def test_exact_boundary():
    assert cap_guard.can_dispatch_next(5, 8, 3) is True   # 5+3 == 8
    assert cap_guard.can_dispatch_next(6, 8, 3) is False  # 6+3 == 9 > 8
