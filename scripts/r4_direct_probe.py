from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ENDPOINT = "https://opencode.ai/inference/go/openai/v1/responses"
MODELS = "https://opencode.ai/inference/go/v1/models"
USAGE = "https://opencode.ai/inference/go/v1/usage"
MODEL = "deepseek-v4.1-flash"
ALLOWED_HEADERS = {
    "content-type",
    "date",
    "server",
    "x-request-id",
    "x-opencode-session",
    "x-opencode-usage",
    "x-opencode-allowance",
    "openai-processing-ms",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sanitize(text: str) -> str:
    text = re.sub(r"(?i)bearer\s+[A-Za-z0-9._-]+", "Bearer <REDACTED>", text)
    text = re.sub(r"\boc_[A-Za-z0-9_-]+\b", "<REDACTED>", text)
    text = re.sub(r"\b(?:gh[pousr]_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+)\b", "<REDACTED>", text)
    return text


def request_json(
    url: str,
    key: str | None,
    *,
    payload: dict[str, Any] | None = None,
    session_id: str | None = None,
) -> dict[str, Any]:
    data = None
    method = "GET"
    headers = {
        "Accept": "application/json",
        "User-Agent": "CMITP-r4-direct-probe/0.1",
    }
    if key is not None:
        headers["Authorization"] = "Bearer " + key
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        method = "POST"
        headers["Content-Type"] = "application/json"
    if session_id:
        headers["x-opencode-session"] = session_id
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read(4_000_000)
            status = resp.status
            resp_headers = {k.lower(): v for k, v in resp.headers.items()}
    except urllib.error.HTTPError as exc:
        raw = exc.read(1_000_000)
        status = exc.code
        resp_headers = {k.lower(): v for k, v in exc.headers.items()}
    except Exception as exc:  # noqa: BLE001
        return {
            "url": url,
            "http_status": None,
            "error_type": type(exc).__name__,
            "elapsed_ms": int((time.monotonic() - t0) * 1000),
        }
    elapsed_ms = int((time.monotonic() - t0) * 1000)
    text = raw.decode("utf-8", errors="replace")
    try:
        parsed = json.loads(text)
    except Exception:
        parsed = None
    return {
        "url": url,
        "http_status": status,
        "elapsed_ms": elapsed_ms,
        "bytes": len(raw),
        "response_sha256": hashlib.sha256(raw).hexdigest(),
        "response_headers": {
            k: resp_headers[k] for k in sorted(resp_headers) if k in ALLOWED_HEADERS
        },
        "json": parsed,
        "text_preview": None if parsed is not None else sanitize(text[:500]),
    }


def summarize_response(rec: dict[str, Any]) -> dict[str, Any]:
    data = rec.get("json")
    if not isinstance(data, dict):
        data = {}
    output = data.get("output") if isinstance(data.get("output"), list) else []
    summary: dict[str, Any] = {
        "http_status": rec.get("http_status"),
        "elapsed_ms": rec.get("elapsed_ms"),
        "bytes": rec.get("bytes"),
        "response_sha256": rec.get("response_sha256"),
        "response_headers": rec.get("response_headers") or {},
        "id": data.get("id"),
        "object": data.get("object"),
        "status": data.get("status"),
        "model": data.get("model"),
        "model_field_present": "model" in data,
        "incomplete_details": data.get("incomplete_details"),
        "usage": data.get("usage"),
        "error": sanitize(json.dumps(data["error"], ensure_ascii=False)) if data.get("error") else None,
        "output_summary": [],
    }
    for item in output:
        if not isinstance(item, dict):
            continue
        entry: dict[str, Any] = {
            "type": item.get("type"),
            "id": item.get("id"),
            "status": item.get("status"),
        }
        if item.get("type") == "message":
            texts = [
                c.get("text", "")
                for c in (item.get("content") or [])
                if isinstance(c, dict) and c.get("type") in {"output_text", "text"}
            ]
            entry["text"] = "".join(t for t in texts if isinstance(t, str))
        elif item.get("type") == "function_call":
            entry.update(
                {
                    "name": item.get("name"),
                    "arguments": item.get("arguments"),
                    "call_id": item.get("call_id"),
                }
            )
        elif item.get("type") == "reasoning":
            entry["summary_count"] = len(item.get("summary") or [])
        summary["output_summary"].append(entry)
    if rec.get("text_preview") is not None:
        summary["error_preview"] = rec.get("text_preview")
    if rec.get("error_type"):
        summary["error_type"] = rec.get("error_type")
    return summary


def usage_summary(key: str) -> dict[str, Any]:
    rec = request_json(USAGE, key)
    doc = rec.get("json") if isinstance(rec.get("json"), dict) else {}
    usage = doc.get("usage") if isinstance(doc.get("usage"), dict) else {}
    return {
        "http_status": rec.get("http_status"),
        "response_sha256": rec.get("response_sha256"),
        "windows": {
            k: (v.get("status") if isinstance(v, dict) else None)
            for k, v in usage.items()
        },
        "_percent": {
            k: v.get("percent")
            for k, v in usage.items()
            if isinstance(v, dict) and "percent" in v
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key-file", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    key_path = Path(args.key_file)
    key = key_path.read_text(encoding="utf-8-sig").strip()
    session_id = "cmitp-r4-" + str(uuid.uuid4())
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    tests: list[dict[str, Any]] = []
    usage_before = usage_summary(key)

    public_models = request_json(MODELS, None)
    public_data = public_models.get("json") if isinstance(public_models.get("json"), dict) else {}
    tests.append(
        {
            "name": "models_public",
            "request": {"method": "GET", "url": MODELS, "auth": "none"},
            "result": {
                "http_status": public_models.get("http_status"),
                "elapsed_ms": public_models.get("elapsed_ms"),
                "response_sha256": public_models.get("response_sha256"),
                "model_count": len(public_data.get("data") or [])
                if isinstance(public_data.get("data"), list)
                else None,
                "deepseek_present": any(
                    isinstance(m, dict) and m.get("id") == MODEL
                    for m in (public_data.get("data") or [])
                )
                if isinstance(public_data.get("data"), list)
                else None,
            },
        }
    )

    auth_models = request_json(MODELS, key)
    auth_data = auth_models.get("json") if isinstance(auth_models.get("json"), dict) else {}
    tests.append(
        {
            "name": "models_auth",
            "request": {"method": "GET", "url": MODELS, "auth": "header_from_owner_file"},
            "result": {
                "http_status": auth_models.get("http_status"),
                "elapsed_ms": auth_models.get("elapsed_ms"),
                "response_sha256": auth_models.get("response_sha256"),
                "model_count": len(auth_data.get("data") or [])
                if isinstance(auth_data.get("data"), list)
                else None,
                "deepseek_present": any(
                    isinstance(m, dict) and m.get("id") == MODEL
                    for m in (auth_data.get("data") or [])
                )
                if isinstance(auth_data.get("data"), list)
                else None,
            },
        }
    )

    negative_usage = request_json(USAGE, None)
    tests.append(
        {
            "name": "usage_without_credential_negative",
            "request": {"method": "GET", "url": USAGE, "auth": "none"},
            "result": {
                "http_status": negative_usage.get("http_status"),
                "response_sha256": negative_usage.get("response_sha256"),
            },
        }
    )

    effort_responses: dict[str, dict[str, Any]] = {}
    for effort in ("low", "high", "max"):
        payload = {
            "model": MODEL,
            "input": "Reply with exactly OK and nothing else.",
            "reasoning": {"effort": effort},
            "max_output_tokens": 64,
        }
        rec = request_json(ENDPOINT, key, payload=payload, session_id=session_id)
        summed = summarize_response(rec)
        effort_responses[effort] = summed
        tests.append(
            {
                "name": f"responses_text_{effort}",
                "request": payload,
                "result": summed,
            }
        )

    tool_payload = {
        "model": MODEL,
        "input": (
            "You must call both tools in this same turn: ping with {} and "
            'echo with {"value":"a"}. Do not answer with prose.'
        ),
        "reasoning": {"effort": "low"},
        "max_output_tokens": 128,
        "tools": [
            {
                "type": "function",
                "name": "ping",
                "description": "Return pong.",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "additionalProperties": False,
                },
            },
            {
                "type": "function",
                "name": "echo",
                "description": "Echo the given value.",
                "parameters": {
                    "type": "object",
                    "properties": {"value": {"type": "string"}},
                    "required": ["value"],
                    "additionalProperties": False,
                },
            },
        ],
        "tool_choice": "auto",
    }
    tool_rec = request_json(ENDPOINT, key, payload=tool_payload, session_id=session_id)
    tool_summary = summarize_response(tool_rec)
    tests.append(
        {
            "name": "responses_two_tools_low",
            "request": tool_payload,
            "result": tool_summary,
        }
    )

    calls = [
        item
        for item in tool_summary.get("output_summary", [])
        if item.get("type") == "function_call" and item.get("call_id")
    ]
    tool_result_rec: dict[str, Any] | None = None
    if tool_summary.get("http_status") == 200 and len(calls) >= 2:
        input_items = [
            {
                "type": "function_call_output",
                "call_id": calls[0]["call_id"],
                "output": "pong",
            },
            {
                "type": "function_call_output",
                "call_id": calls[1]["call_id"],
                "output": "echo:a",
            },
        ]
        continuation_payload: dict[str, Any] = {
            "model": MODEL,
            "input": input_items,
            "reasoning": {"effort": "low"},
            "max_output_tokens": 64,
            "previous_response_id": tool_summary.get("id"),
        }
        cont_rec = request_json(
            ENDPOINT, key, payload=continuation_payload, session_id=session_id
        )
        tool_result_rec = summarize_response(cont_rec)
        tests.append(
            {
                "name": "responses_tool_result_loop_single_step",
                "request": {
                    "model": MODEL,
                    "input": input_items,
                    "reasoning": {"effort": "low"},
                    "max_output_tokens": 64,
                    "previous_response_id_present": bool(tool_summary.get("id")),
                },
                "result": tool_result_rec,
            }
        )
    else:
        tests.append(
            {
                "name": "responses_tool_result_loop_single_step",
                "status": "NOT_RUN",
                "reason": "two function_call items were not both present",
                "result": tool_result_rec,
            }
        )

    usage_after = usage_summary(key)
    changed = {
        k: usage_after.get("_percent", {}).get(k) != usage_before.get("_percent", {}).get(k)
        for k in sorted(set(usage_after.get("_percent", {})) | set(usage_before.get("_percent", {})))
    }
    public_before = {k: v for k, v in usage_before.items() if k != "_percent"}
    public_after = {k: v for k, v in usage_after.items() if k != "_percent"}

    doc = {
        "schema_version": 1,
        "kind": "CMITPR4OfficialDirectProbe",
        "probed_at": utc_now(),
        "authorization_ref": "user:2026-12-26-r4-ambp-authorization",
        "endpoint": ENDPOINT,
        "model_requested": MODEL,
        "session_id": session_id,
        "credential_source": {
            "used": True,
            "content_recorded": False,
            "owner_file_bytes": key_path.stat().st_size,
            "authorization_header_recorded": False,
        },
        "usage_before": public_before,
        "usage_after": public_after,
        "usage_percent_changed": changed,
        "tests": tests,
        "limitations": [
            "Billed /responses calls were made only under the Owner's explicit authorization for this direct-route validation.",
            "This is HTTP-level direct route evidence, not Desktop/Hermes native E2E, Code Mode, Subagent, Compaction or A/B gain.",
            "Response fields are allowlisted; Authorization and credential values are never recorded.",
            "A single tool-result continuation, if present, is one API round-trip only and does not qualify full Codex tool-loop behavior.",
        ],
    }
    out_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    expectations = [
        next(t["result"].get("http_status") == 200 for t in tests if t["name"] == "models_public"),
        next(t["result"].get("http_status") == 200 for t in tests if t["name"] == "models_auth"),
        next(t["result"].get("http_status") in (401, 403) for t in tests if t["name"] == "usage_without_credential_negative"),
    ]
    print(
        json.dumps(
            {
                "out": str(out_path),
                "tests": [
                    {
                        "name": t["name"],
                        "http_status": (t.get("result") or {}).get("http_status"),
                        "status": (t.get("result") or {}).get("status"),
                        "model": (t.get("result") or {}).get("model"),
                        "output_summary": (t.get("result") or {}).get("output_summary"),
                        "error": (t.get("result") or {}).get("error"),
                    }
                    for t in tests
                ],
                "basic_preconditions_ok": all(expectations),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if all(expectations) else 2


if __name__ == "__main__":
    raise SystemExit(main())
