#!/usr/bin/env python3
"""U1 connector fail-closed stub (票58 T04).

Contract:
- Configuration missing (endpoint / allowlist / credential source) -> NOT_CONFIGURED.
- NOT_CONFIGURED -> zero dispatch; never claims a U1 hit; never promotes operator-fed to DIRECT.
- Only GET against an allowlisted https host may ever be dispatched; stub never performs a
  real network call by itself (transport must be injected by an Owner-approved caller).
- u1_hit_claimed stays False in this ticket (no real direct fetch receipt exists).

No credential values are read, logged or returned by this module. Only presence of a
credential *file path* is checked (existence), never its content.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Mapping
from urllib.parse import urlparse

STATUS_NOT_CONFIGURED = "NOT_CONFIGURED"


@dataclass(frozen=True)
class U1Config:
    configured: bool
    reason: str
    endpoint: str | None = None
    allow_hosts: tuple[str, ...] = ()
    credential_file_present: bool = False


def load_config(env: Mapping[str, str]) -> U1Config:
    endpoint = (env.get("U1_ENDPOINT") or "").strip()
    allow_raw = (env.get("U1_ALLOWLIST") or "").strip()
    cred_file = (env.get("U1_TOKEN_FILE") or env.get("U1_CREDENTIAL_FILE") or "").strip()

    if not endpoint:
        return U1Config(False, "MISSING_U1_ENDPOINT")
    parsed = urlparse(endpoint)
    if parsed.scheme != "https" or not parsed.hostname:
        return U1Config(False, "ENDPOINT_NOT_HTTPS")
    if not allow_raw:
        return U1Config(False, "MISSING_U1_ALLOWLIST")
    allow_hosts = tuple(h.strip().lower() for h in allow_raw.split(",") if h.strip())
    if parsed.hostname.lower() not in allow_hosts:
        return U1Config(False, "ENDPOINT_HOST_NOT_ALLOWLISTED", endpoint, allow_hosts)
    if not cred_file or not Path(cred_file).is_file():
        return U1Config(
            False,
            "MISSING_CREDENTIAL_SOURCE" if not cred_file else "CREDENTIAL_FILE_MISSING",
            endpoint,
            allow_hosts,
            credential_file_present=bool(cred_file) and Path(cred_file).is_file(),
        )
    return U1Config(True, "CONFIGURED", endpoint, allow_hosts, True)


def _not_dispatched(reason: str, status: str = STATUS_NOT_CONFIGURED) -> dict[str, Any]:
    return {
        "dispatched": False,
        "dispatch_count": 0,
        "status": status,
        "reason": reason,
        "u1_hit_claimed": False,
        "direct_claim": False,
        "calls": 0,
    }


class OperatorFedPromotionDenied(ValueError):
    """operator-fed / local stub 永遠不得升為 DIRECT。"""


def dispatch(
    request: Mapping[str, Any] | None,
    env: Mapping[str, str],
    transport: Callable[[str, str], Any] | None = None,
) -> dict[str, Any]:
    """Dispatch a U1 request only when fully configured; otherwise zero dispatch.

    Even when configured, this stub returns u1_hit_claimed=False: a direct hit may only be
    claimed after a real fetch receipt exists (not produced in ticket 58).
    """
    cfg = load_config(env)
    if not cfg.configured:
        return _not_dispatched(cfg.reason)

    req = dict(request or {})
    method = str(req.get("method", "GET")).upper()
    if method != "GET":
        return _not_dispatched("METHOD_NOT_ALLOWED", status="REJECTED")

    url = str(req.get("url") or cfg.endpoint)
    parsed = urlparse(url)
    if parsed.scheme != "https" or (parsed.hostname or "").lower() not in cfg.allow_hosts:
        return _not_dispatched("HOST_NOT_ALLOWED", status="REJECTED")

    if transport is None:
        return _not_dispatched("NO_TRANSPORT_CONFIGURED")

    transport(method, url)
    out = _not_dispatched("STUB_DISPATCH_VIA_INJECTED_TRANSPORT", status="DISPATCHED_STUB")
    out.update({"dispatched": True, "dispatch_count": 1, "calls": 1})
    # 永不在 stub 內宣稱 direct hit；真 receipt 由 Owner 授權後另簽。
    out["u1_hit_claimed"] = False
    out["direct_claim"] = False
    return out


def classify_hit(source: str) -> str:
    """Only a real direct fetch with receipt can be DIRECT; operator-fed/local stay non-direct."""
    src = (source or "").strip().lower()
    if src == "direct_fetch_with_receipt":
        return "DIRECT"
    if src in ("operator_fed", "local_stub", "fixture"):
        return "NOT_DIRECT"
    return "UNKNOWN"


def promote_to_direct(source: str) -> str:
    cls = classify_hit(source)
    if cls != "DIRECT":
        raise OperatorFedPromotionDenied(f"source={source!r} cannot be promoted to DIRECT")
    return "DIRECT"
