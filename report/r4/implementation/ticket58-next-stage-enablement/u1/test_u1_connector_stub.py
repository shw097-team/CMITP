from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import u1_connector_stub as u1  # noqa: E402


def test_missing_all_config_zero_dispatch():
    out = u1.dispatch({"method": "GET"}, {})
    assert out["dispatched"] is False
    assert out["dispatch_count"] == 0
    assert out["status"] == "NOT_CONFIGURED"
    assert out["u1_hit_claimed"] is False
    assert out["reason"] == "MISSING_U1_ENDPOINT"


def test_http_endpoint_rejected_zero_dispatch():
    env = {"U1_ENDPOINT": "http://kb.example.test/q", "U1_ALLOWLIST": "kb.example.test", "U1_TOKEN_FILE": __file__}
    out = u1.dispatch({"method": "GET"}, env)
    assert out["dispatched"] is False and out["dispatch_count"] == 0
    assert out["reason"] == "ENDPOINT_NOT_HTTPS"


def test_missing_allowlist_zero_dispatch():
    env = {"U1_ENDPOINT": "https://kb.example.test/q", "U1_TOKEN_FILE": __file__}
    out = u1.dispatch({"method": "GET"}, env)
    assert out["dispatched"] is False and out["reason"] == "MISSING_U1_ALLOWLIST"


def test_host_not_allowlisted_zero_dispatch():
    env = {"U1_ENDPOINT": "https://evil.example.test/q", "U1_ALLOWLIST": "kb.example.test", "U1_TOKEN_FILE": __file__}
    out = u1.dispatch({"method": "GET"}, env)
    assert out["dispatched"] is False and out["reason"] == "ENDPOINT_HOST_NOT_ALLOWLISTED"


def test_missing_token_file_zero_dispatch(tmp_path):
    env = {
        "U1_ENDPOINT": "https://kb.example.test/q",
        "U1_ALLOWLIST": "kb.example.test",
        "U1_TOKEN_FILE": str(tmp_path / "nope.tokens"),
    }
    out = u1.dispatch({"method": "GET"}, env)
    assert out["dispatched"] is False and out["reason"] == "CREDENTIAL_FILE_MISSING"


def test_post_method_rejected_zero_dispatch():
    env = {"U1_ENDPOINT": "https://kb.example.test/q", "U1_ALLOWLIST": "kb.example.test", "U1_TOKEN_FILE": __file__}
    calls = []
    out = u1.dispatch({"method": "POST", "url": "https://kb.example.test/q"}, env, transport=lambda m, u: calls.append((m, u)))
    assert out["dispatched"] is False and out["dispatch_count"] == 0 and out["reason"] == "METHOD_NOT_ALLOWED"
    assert calls == []


def test_no_transport_configured_zero_dispatch():
    env = {"U1_ENDPOINT": "https://kb.example.test/q", "U1_ALLOWLIST": "kb.example.test", "U1_TOKEN_FILE": __file__}
    out = u1.dispatch({"method": "GET"}, env)
    assert out["dispatched"] is False and out["reason"] == "NO_TRANSPORT_CONFIGURED"


def test_configured_get_via_injected_transport_never_claims_hit():
    env = {"U1_ENDPOINT": "https://kb.example.test/q", "U1_ALLOWLIST": "kb.example.test", "U1_TOKEN_FILE": __file__}
    calls = []
    out = u1.dispatch({"method": "GET"}, env, transport=lambda m, u: calls.append((m, u)))
    assert calls == [("GET", "https://kb.example.test/q")]
    assert out["dispatched"] is True and out["dispatch_count"] == 1
    assert out["u1_hit_claimed"] is False  # stub never claims a direct hit
    assert out["direct_claim"] is False


def test_operator_fed_never_promoted_to_direct():
    with pytest.raises(u1.OperatorFedPromotionDenied):
        u1.promote_to_direct("operator_fed")
    with pytest.raises(u1.OperatorFedPromotionDenied):
        u1.promote_to_direct("local_stub")
    assert u1.classify_hit("operator_fed") == "NOT_DIRECT"
    assert u1.promote_to_direct("direct_fetch_with_receipt") == "DIRECT"
