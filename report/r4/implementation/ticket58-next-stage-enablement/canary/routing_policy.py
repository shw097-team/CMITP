#!/usr/bin/env python3
"""CMITP active-routing low-risk canary policy (票58 T05).

Rules (frozen in PREREGISTRATION.json):
- research/review/document -> vercel-token-pass (Vercel)
- construction/patch/repair -> opencode-go (Go) ALWAYS
- content-signal layer stays SHADOW (logged, never routes)
- decide once at session start; never switch mid-session
- low confidence (< threshold) -> default Go
- every item still requires Owner approval (unchanged)
- every decision appended to journal
- one-click revert -> ALL_GO (flag file or env)
"""
from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

VERCEL = "vercel-token-pass"
GO = "opencode-go"

LANE_PATTERNS: dict[str, tuple[str, ...]] = {
    "review": (r"\breview\b", r"審查", r"第二席", r"second[-_ ]seat", r"verdict", r"核銷", r"audit", r"稽核"),
    "research": (r"\bresearch\b", r"研究", r"調研", r"survey", r"investigat", r"literature", r"盤點"),
    "document": (r"\bdocument", r"文件", r"報告", r"readme", r"changelog", r"撰寫", r"白話"),
    "repair": (r"\brepair\b", r"修補", r"hotfix", r"補丁"),
    "patch": (r"\bpatch\b", r"apply_patch", r"修訂"),
    "construction": (r"\bconstruct", r"施工", r"實作", r"implement", r"\bbuild\b", r"施工房", r"程式"),
}

LANE_PROVIDER = {
    "research": VERCEL,
    "review": VERCEL,
    "document": VERCEL,
    "construction": GO,
    "patch": GO,
    "repair": GO,
}

DEFAULT_PROVIDER = GO


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _score(text: str, patterns: tuple[str, ...]) -> int:
    score = 0
    for pat in patterns:
        if re.search(pat, text, flags=re.IGNORECASE):
            score += 1
    return score


def content_signal_shadow(task_text: str) -> dict[str, Any]:
    """Shadow-only content signal: predicts a lane, never used to route."""
    text = task_text or ""
    scores = {lane: _score(text, pats) for lane, pats in LANE_PATTERNS.items()}
    best = max(scores, key=lambda k: scores[k]) if scores else "unknown"
    best_score = scores.get(best, 0)
    total = sum(scores.values())
    confidence = round(best_score / total, 4) if total else 0.0
    return {"shadow_only": True, "predicted_lane": best if best_score else "unknown", "confidence": confidence, "scores": scores}


def classify_lane(task_text: str, requested_lane: str | None = None) -> dict[str, Any]:
    text = task_text or ""
    if requested_lane and requested_lane in LANE_PROVIDER:
        lane = requested_lane
        confidence = 1.0
        reason = "REQUESTED_LANE"
    else:
        scores = {lane: _score(text, pats) for lane, pats in LANE_PATTERNS.items()}
        total = sum(scores.values())
        if total == 0:
            return {"lane": "unknown", "confidence": 0.0, "reason": "NO_SIGNAL_DEFAULT_GO"}
        # hard precedence: construction/repair/patch signals force Go even if research terms exist
        for hard in ("repair", "patch", "construction"):
            if scores.get(hard, 0) > 0:
                return {"lane": hard, "confidence": round(scores[hard] / total, 4), "reason": "CONSTRUCTION_PRECEDENCE"}
        lane = max(scores, key=lambda k: scores[k])
        confidence = round(scores[lane] / total, 4)
        reason = "CONTENT_CLASSIFIED"
    return {"lane": lane, "confidence": confidence, "reason": reason}


def is_forced_all_go(ticket_dir: Path, env: Mapping[str, str] | None = None) -> bool:
    env = env or os.environ
    if str(env.get("CMITP_ROUTING_FORCE_ALL_GO", "")).strip() in ("1", "true", "TRUE", "yes"):
        return True
    state = ticket_dir / "canary" / "REVERT-STATE.json"
    if state.is_file():
        try:
            data = json.loads(state.read_text(encoding="utf-8"))
            return data.get("mode") == "ALL_GO"
        except Exception:
            return True  # fail-closed
    return False


def decide_at_session_start(
    session_id: str,
    task_text: str,
    ticket_dir: Path,
    requested_lane: str | None = None,
    prereg: Mapping[str, Any] | None = None,
    env: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Decide lane/provider ONCE at session start and append to journal."""
    if prereg is None:
        prereg = json.loads((ticket_dir / "canary" / "PREREGISTRATION.json").read_text(encoding="utf-8"))
    threshold = float(prereg.get("rules", {}).get("confidence_threshold", 0.75))
    shadow = content_signal_shadow(task_text)
    cls = classify_lane(task_text, requested_lane)
    forced = is_forced_all_go(ticket_dir, env)

    lane = cls["lane"]
    confidence = cls["confidence"]
    reason = cls["reason"]
    if forced:
        provider = GO
        decision_reason = "FORCE_ALL_GO"
    elif lane in ("construction", "patch", "repair"):
        provider = GO
        decision_reason = "CONSTRUCTION_OR_REPAIR_ALWAYS_GO"
    elif lane in ("research", "review", "document") and confidence >= threshold:
        provider = LANE_PROVIDER[lane]
        decision_reason = "CANARY_LANE_TO_VERCEL"
    else:
        provider = DEFAULT_PROVIDER
        decision_reason = "LOW_CONFIDENCE_OR_UNKNOWN_DEFAULT_GO"

    decision = {
        "schema_version": 1,
        "kind": "ROUTING_DECISION",
        "session_id": session_id,
        "decided_at_utc": utc_now(),
        "decision_time": "SESSION_START_ONCE",
        "lane": lane,
        "confidence": confidence,
        "provider": provider,
        "reason": decision_reason,
        "classify_reason": reason,
        "content_signal_shadow": shadow,
        "forced_all_go": forced,
        "owner_approval_required": True,
        "owner_approved": False,
        "no_mid_session_switch": True,
        "config_changed": False,
        "claim_ceiling": "TEST_ENV_ONLY",
    }
    journal = ticket_dir / "canary" / "evidence" / "routing-journal.jsonl"
    journal.parent.mkdir(parents=True, exist_ok=True)
    with journal.open("a", encoding="utf-8") as f:
        f.write(json.dumps(decision, ensure_ascii=False, sort_keys=True) + "\n")
    return decision


def lookup_session_decision(ticket_dir: Path, session_id: str) -> dict[str, Any] | None:
    """Return the first (session-start) decision for a session; never re-decide."""
    journal = ticket_dir / "canary" / "evidence" / "routing-journal.jsonl"
    if not journal.is_file():
        return None
    for line in journal.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get("session_id") == session_id:
            return d
    return None
