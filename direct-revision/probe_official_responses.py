from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path

ENDPOINT = "https://opencode.ai/inference/go/openai/v1/responses"
MODELS = "https://opencode.ai/inference/go/v1/models"
USAGE = "https://opencode.ai/inference/go/v1/usage"
MODEL = "deepseek-v4.1-flash"


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def request_json(url: str, key: str, *, payload: dict | None = None,
                 session_id: str | None = None) -> dict:
    data = None
    method = "GET"
    headers = {
        "Authorization": "Bearer " + key,
        "Accept": "application/json",
        "User-Agent": "CMITP-direct-probe/0.2",
    }
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        method = "POST"
        headers["Content-Type"] = "application/json"
    if session_id:
        headers["x-opencode-session"] = session_id
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            raw = resp.read(2_000_000)
            status = resp.status
            resp_headers = {k.lower(): v for k, v in resp.headers.items()}
    except urllib.error.HTTPError as exc:
        raw = exc.read(1_000_000)
        status = exc.code
        resp_headers = {k.lower(): v for k, v in exc.headers.items()}
    except Exception as exc:  # network/timeout
        return {
            "url": url, "status": None, "error": type(exc).__name__,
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
        "status": status,
        "elapsed_ms": elapsed_ms,
        "bytes": len(raw),
        "response_sha256": hashlib.sha256(raw).hexdigest(),
        "response_headers": {
            k: resp_headers[k] for k in sorted(resp_headers)
            if k in {
                "content-type", "date", "server", "x-request-id",
                "x-opencode-session", "x-opencode-usage",
                "x-opencode-allowance", "openai-processing-ms",
            }
        },
        "json": parsed,
        "text_preview": None if parsed is not None else text[:500],
    }


def usage_status(key: str) -> dict:
    rec = request_json(USAGE, key)
    usage = ((rec.get("json") or {}).get("usage") or {})
    return {
        "status": rec.get("status"),
        "response_sha256": rec.get("response_sha256"),
        "windows": {k: (v.get("status") if isinstance(v, dict) else None)
                    for k, v in usage.items()},
        "_percent": {k: v.get("percent") for k, v in usage.items()
                     if isinstance(v, dict)},
    }


def summarize_response(rec: dict) -> dict:
    data = rec.get("json") or {}
    output = data.get("output") if isinstance(data, dict) else None
    summary = {
        "http_status": rec.get("status"),
        "elapsed_ms": rec.get("elapsed_ms"),
        "bytes": rec.get("bytes"),
        "response_sha256": rec.get("response_sha256"),
        "response_headers": rec.get("response_headers"),
        "id": data.get("id") if isinstance(data, dict) else None,
        "object": data.get("object") if isinstance(data, dict) else None,
        "status": data.get("status") if isinstance(data, dict) else None,
        "model": data.get("model") if isinstance(data, dict) else None,
        "usage": data.get("usage") if isinstance(data, dict) else None,
        "error": data.get("error") if isinstance(data, dict) else None,
        "output_summary": [],
    }
    if isinstance(output, list):
        for item in output:
            if not isinstance(item, dict):
                continue
            entry = {"type": item.get("type"), "id": item.get("id"), "status": item.get("status")}
            if item.get("type") == "message":
                texts = []
                for c in item.get("content") or []:
                    if isinstance(c, dict) and c.get("type") in ("output_text", "text"):
                        texts.append(c.get("text"))
                entry["text"] = "".join(t for t in texts if isinstance(t, str))
            elif item.get("type") == "function_call":
                entry.update({
                    "name": item.get("name"),
                    "arguments": item.get("arguments"),
                    "call_id": item.get("call_id"),
                })
            elif item.get("type") == "reasoning":
                entry["summary_count"] = len(item.get("summary") or [])
            summary["output_summary"].append(entry)
    if summary["http_status"] != 200:
        summary["error_preview"] = rec.get("text_preview")
        if isinstance(data, dict) and data.get("error"):
            summary["error"] = data.get("error")
    return summary


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key-file", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    key_path = Path(args.key_file)
    key = key_path.read_text(encoding="utf-8-sig").strip()
    session_id = "cmitp-" + str(uuid.uuid4())
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    before = usage_status(key)
    tests = []
    text_payload = {
        "model": MODEL,
        "input": "Reply with exactly OK and nothing else.",
        "reasoning": {"effort": "high"},
        "max_output_tokens": 64,
    }
    text_rec = request_json(ENDPOINT, key, payload=text_payload,
                            session_id=session_id)
    tests.append({"name": "responses_text_high", "request": text_payload,
                  "result": summarize_response(text_rec)})
    if text_rec.get("status") == 200:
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
                    "type": "function", "name": "ping",
                    "description": "Return pong.",
                    "parameters": {
                        "type": "object", "properties": {},
                        "additionalProperties": False,
                    },
                },
                {
                    "type": "function", "name": "echo",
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
        tool_rec = request_json(ENDPOINT, key, payload=tool_payload,
                                session_id=session_id)
        tests.append({"name": "responses_two_tools_low",
                      "request": tool_payload,
                      "result": summarize_response(tool_rec)})
    after = usage_status(key)
    delta = {
        k: (after.get("_percent", {}).get(k) != before.get("_percent", {}).get(k))
        for k in sorted(set(before.get("_percent", {})) |
                        set(after.get("_percent", {})))
    }
    public_before = {k: v for k, v in before.items() if k != "_percent"}
    public_after = {k: v for k, v in after.items() if k != "_percent"}
    doc = {
        "schema_version": 1,
        "kind": "CMITPOfficialResponsesDirectSmoke",
        "probed_at": now(),
        "endpoint": ENDPOINT,
        "model_requested": MODEL,
        "session_id": session_id,
        "credential_source": {
            "used": True, "content_recorded": False,
            "file_bytes": key_path.stat().st_size,
        },
        "usage_before": public_before,
        "usage_after": public_after,
        "usage_percent_changed": delta,
        "tests": tests,
        "limitations": [
            "Billed Responses completion(s) were made only with explicit Owner authorization for direct-route validation.",
            "Authorization header is never recorded in this artifact.",
            "This is a direct HTTP smoke, not Desktop/Hermes native task or A/B quality qualification.",
        ],
    }
    out_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
    print(json.dumps({
        "out": str(out_path),
        "usage_before_status": public_before.get("status"),
        "usage_after_status": public_after.get("status"),
        "usage_changed": delta,
        "tests": [
            {
                "name": t["name"],
                "http_status": t["result"].get("http_status"),
                "response_status": t["result"].get("status"),
                "model": t["result"].get("model"),
                "usage": t["result"].get("usage"),
                "output_summary": t["result"].get("output_summary"),
                "error": t["result"].get("error"),
            }
            for t in tests
        ],
    }, ensure_ascii=False, indent=2))
    return 0 if all(t["result"].get("http_status") == 200 for t in tests) else 2


if __name__ == "__main__":
    raise SystemExit(main())
