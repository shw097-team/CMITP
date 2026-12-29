from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
TICKET = HERE.parent
sys.path.insert(0, str(HERE))
import routing_policy as rp  # noqa: E402


def _clean(tmp_path: Path) -> Path:
    (tmp_path / "canary" / "evidence").mkdir(parents=True, exist_ok=True)
    (tmp_path / "canary" / "PREREGISTRATION.json").write_text(
        (TICKET / "canary" / "PREREGISTRATION.json").read_text(encoding="utf-8"), encoding="utf-8"
    )
    return tmp_path


def test_research_goes_to_vercel(tmp_path):
    t = _clean(tmp_path)
    d = rp.decide_at_session_start("s-research", "研究 反向缺口 文獻 survey 盤點", t)
    assert d["provider"] == rp.VERCEL
    assert d["lane"] == "research"


def test_review_goes_to_vercel(tmp_path):
    t = _clean(tmp_path)
    d = rp.decide_at_session_start("s-review", "第二席 審查 review verdict 核銷", t)
    assert d["provider"] == rp.VERCEL


def test_document_goes_to_vercel(tmp_path):
    t = _clean(tmp_path)
    d = rp.decide_at_session_start("s-doc", "撰寫 白話 報告 README 文件", t)
    assert d["provider"] == rp.VERCEL


def test_construction_always_go_even_with_research_words(tmp_path):
    t = _clean(tmp_path)
    d = rp.decide_at_session_start("s-const", "施工 實作 patch 修補 程式 研究", t)
    assert d["provider"] == rp.GO
    assert d["lane"] in ("construction", "patch", "repair")


def test_unknown_or_low_confidence_defaults_go(tmp_path):
    t = _clean(tmp_path)
    d = rp.decide_at_session_start("s-unknown", "hello world", t)
    assert d["provider"] == rp.GO
    assert d["reason"] == "LOW_CONFIDENCE_OR_UNKNOWN_DEFAULT_GO"


def test_content_signal_is_shadow_only(tmp_path):
    t = _clean(tmp_path)
    d = rp.decide_at_session_start("s-shadow", "研究 survey review 審查", t)
    assert d["content_signal_shadow"]["shadow_only"] is True
    assert "predicted_lane" in d["content_signal_shadow"]
    # shadow never changes provider choice for construction
    d2 = rp.decide_at_session_start("s-shadow2", "施工 build 研究 survey", t)
    assert d2["provider"] == rp.GO


def test_decision_once_at_session_start_no_mid_switch(tmp_path):
    t = _clean(tmp_path)
    first = rp.decide_at_session_start("s-once", "研究 survey", t)
    again = rp.lookup_session_decision(t, "s-once")
    assert again == first


def test_one_click_revert_all_go(tmp_path):
    t = _clean(tmp_path)
    (t / "canary" / "REVERT-STATE.json").write_text(json.dumps({"mode": "ALL_GO"}), encoding="utf-8")
    d = rp.decide_at_session_start("s-revert", "研究 survey", t)
    assert d["provider"] == rp.GO
    assert d["forced_all_go"] is True
    assert d["reason"] == "FORCE_ALL_GO"


def test_env_override_all_go(tmp_path):
    t = _clean(tmp_path)
    d = rp.decide_at_session_start("s-env", "研究 survey", t, env={"CMITP_ROUTING_FORCE_ALL_GO": "1"})
    assert d["provider"] == rp.GO


def test_journal_appended(tmp_path):
    t = _clean(tmp_path)
    rp.decide_at_session_start("s-j", "研究 survey", t)
    lines = (t / "canary" / "evidence" / "routing-journal.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    d = json.loads(lines[0])
    assert d["session_id"] == "s-j" and d["owner_approval_required"] is True
