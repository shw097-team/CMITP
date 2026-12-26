from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


MODELS_URL = "https://opencode.ai/inference/go/v1/models"
USAGE_URL = "https://opencode.ai/inference/go/v1/usage"
MODEL = "deepseek-v4.1-flash"
ALLOWED_HEADERS = {"content-type", "date", "server", "x-request-id", "x-opencode-session", "x-opencode-usage", "x-opencode-allowance"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def get(url: str, key: str | None) -> dict:
    headers = {"Accept": "application/json", "User-Agent": "CMITP-official-preflight/0.1"}
    if key:
        headers["Authorization"] = "Bearer " + key
    req = urllib.request.Request(url, headers=headers, method="GET")
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read(2_000_000)
            status = resp.status
            rh = {k.lower(): v for k, v in resp.headers.items()}
            err = None
    except urllib.error.HTTPError as exc:
        raw = exc.read(500_000)
        status = exc.code
        rh = {k.lower(): v for k, v in exc.headers.items()}
        err = None
    except Exception as exc:  # noqa: BLE001
        return {"url": url, "http_status": None, "error_type": type(exc).__name__, "elapsed_ms": int((time.monotonic() - t0) * 1000)}
    parsed = None
    try:
        parsed = json.loads(raw.decode("utf-8", errors="replace"))
    except Exception:
        parsed = None
    return {
        "url": url,
        "http_status": status,
        "elapsed_ms": int((time.monotonic() - t0) * 1000),
        "bytes": len(raw),
        "response_sha256": hashlib.sha256(raw).hexdigest(),
        "response_headers": {k: rh[k] for k in sorted(rh) if k in ALLOWED_HEADERS},
        "json": parsed,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key-file", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    key = args.key_file.read_text(encoding="utf-8-sig").strip()

    public_models = get(MODELS_URL, None)
    data = public_models.get("json") if isinstance(public_models.get("json"), dict) else {}
    model_ids = [m.get("id") for m in (data.get("data") or []) if isinstance(m, dict)]
    deepseek = next((m for m in (data.get("data") or []) if isinstance(m, dict) and m.get("id") == MODEL), None)
    auth_models = get(MODELS_URL, key)
    auth_data = auth_models.get("json") if isinstance(auth_models.get("json"), dict) else {}

    usage_no_key = get(USAGE_URL, None)
    usage = get(USAGE_URL, key)
    uid = usage.get("json") if isinstance(usage.get("json"), dict) else {}
    windows = uid.get("usage") if isinstance(uid.get("usage"), dict) else {}
    window_summary = {k: (v.get("status") if isinstance(v, dict) else None) for k, v in windows.items()}

    safe_deepseek = None
    if isinstance(deepseek, dict):
        safe_deepseek = {
            "id": deepseek.get("id"),
            "object": deepseek.get("object"),
            "owned_by": deepseek.get("owned_by"),
            "context_length": deepseek.get("context_length"),
            "context_window": deepseek.get("context_window"),
            "max_output_tokens": deepseek.get("max_output_tokens"),
            "supported_reasoning_levels": deepseek.get("supported_reasoning_levels"),
            "capabilities": deepseek.get("capabilities"),
        }
    evidence = {
        "schema_version": 1,
        "kind": "CMITPOfficialDirectPreflightEvidence",
        "captured_at": utc_now(),
        "claim_scope": "NON_BILLED OFFICIAL CONTROL/METADATA PREFLIGHT ONLY; no /responses call in this probe; paid native qualification evidence is separate",
        "endpoint": {"base_url": "https://opencode.ai/inference/go/openai/v1", "models_url": MODELS_URL, "usage_url": USAGE_URL, "model_requested": MODEL},
        "credential_source": {"owner_controlled_file_read_in_memory": True, "value_recorded": False, "sent_only_as_bearer_header": True},
        "tests": {
            "models_public": {
                "http_status": public_models.get("http_status"),
                "elapsed_ms": public_models.get("elapsed_ms"),
                "response_sha256": public_models.get("response_sha256"),
                "model_count": len(model_ids),
                "deepseek_v41_flash_present": deepseek is not None,
                "deepseek_summary": safe_deepseek,
                "model_ids_sample": sorted(x for x in model_ids if isinstance(x, str))[:60],
            },
            "models_auth": {
                "http_status": auth_models.get("http_status"),
                "elapsed_ms": auth_models.get("elapsed_ms"),
                "response_sha256": auth_models.get("response_sha256"),
                "model_count": len(auth_data.get("data") or []) if isinstance(auth_data.get("data"), list) else None,
                "deepseek_v41_flash_present": any(isinstance(m, dict) and m.get("id") == MODEL for m in (auth_data.get("data") or [])),
            },
            "usage_without_credential_negative": {
                "http_status": usage_no_key.get("http_status"),
                "elapsed_ms": usage_no_key.get("elapsed_ms"),
                "expected_fail_closed_status": [401, 403],
                "fail_closed_ok": usage_no_key.get("http_status") in (401, 403),
            },
            "usage_auth": {
                "http_status": usage.get("http_status"),
                "elapsed_ms": usage.get("elapsed_ms"),
                "response_sha256": usage.get("response_sha256"),
                "window_statuses": window_summary,
                "any_rate_limited": any(str(v).lower() in {"rate_limited", "rate-limited", "limited"} for v in window_summary.values()),
                "response_body_recorded": False,
            },
        },
        "limitations": [
            "Non-billed preflight cannot substitute for a paid /responses inference qualification or native host E2E.",
            "Usage percentages and quota windows are intentionally not recorded here; only status enums are summarized.",
            "This probe observed only no-credential /usage 401; 403/429 and paid /responses error paths were not exercised here. The product launcher fails closed on missing credential source and on non-zero child exit, without performing its own auth/rate-limit retries.",
        ],
    }
    ok = (
        public_models.get("http_status") == 200
        and evidence["tests"]["models_public"]["deepseek_v41_flash_present"]
        and auth_models.get("http_status") == 200
        and evidence["tests"]["usage_without_credential_negative"]["fail_closed_ok"]
        and usage.get("http_status") == 200
        and not evidence["tests"]["usage_auth"]["any_rate_limited"]
    )
    evidence["ok"] = bool(ok)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(args.out), "ok": bool(ok), "models_status": public_models.get("http_status"), "usage_status": usage.get("http_status"), "usage_no_key": usage_no_key.get("http_status"), "model_count": len(model_ids), "deepseek_present": deepseek is not None}, ensure_ascii=False, indent=2))
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
