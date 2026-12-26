from __future__ import annotations

import argparse
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from r4_direct_probe import ENDPOINT, MODEL, request_json, summarize_response  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key-file", required=True)
    ap.add_argument("--evidence", required=True)
    args = ap.parse_args()
    key = Path(args.key_file).read_text(encoding="utf-8-sig").strip()
    evidence_path = Path(args.evidence)
    doc = json.loads(evidence_path.read_text(encoding="utf-8"))
    tools_test = next(t for t in doc["tests"] if t["name"] == "responses_two_tools_low")
    tool_result = tools_test["result"]
    calls = [
        item
        for item in tool_result.get("output_summary", [])
        if item.get("type") == "function_call"
    ]
    if len(calls) < 2:
        raise SystemExit("two tool calls not present in existing evidence")
    prompt = tools_test["request"]["input"]
    full_input = [
        {"role": "user", "content": prompt},
        {
            "type": "function_call",
            "call_id": calls[0]["call_id"],
            "name": calls[0]["name"],
            "arguments": calls[0]["arguments"],
        },
        {
            "type": "function_call",
            "call_id": calls[1]["call_id"],
            "name": calls[1]["name"],
            "arguments": calls[1]["arguments"],
        },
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
    payload = {
        "model": MODEL,
        "input": full_input,
        "reasoning": {"effort": "low"},
        "max_output_tokens": 256,
    }
    rec = request_json(
        ENDPOINT,
        key,
        payload=payload,
        session_id="cmitp-r4-" + str(uuid.uuid4()),
    )
    summary = summarize_response(rec)
    doc["tests"] = [
        t for t in doc["tests"] if t["name"] != "responses_tool_result_loop_full_conversation"
    ]
    doc["tests"].append(
        {
            "name": "responses_tool_result_loop_full_conversation",
            "request": {
                "model": MODEL,
                "input_summary": {
                    "items": [
                        {"type": x.get("type", "message"), "role": x.get("role")}
                        for x in full_input
                    ],
                    "previous_response_id_present": False,
                    "tool_call_count": len(calls),
                },
                "reasoning": {"effort": "low"},
                "max_output_tokens": 256,
            },
            "result": summary,
        }
    )
    doc["updated_at"] = datetime.now(timezone.utc).isoformat()
    doc["tool_loop_finding"] = {
        "previous_response_id_supported": False,
        "gateway_message": "requires a native Responses target; portable routing requires the full conversation in input",
        "design_consequence": "CMITP and native Codex tests must not assume server-side prior-response chaining through the official Go portable Responses route; preserve full conversation replay or validate actual Codex behavior before claiming it.",
    }
    evidence_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "test": "responses_tool_result_loop_full_conversation",
                "http_status": summary.get("http_status"),
                "status": summary.get("status"),
                "model": summary.get("model"),
                "output_summary": summary.get("output_summary"),
                "error": summary.get("error"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if summary.get("http_status") == 200 else 2


if __name__ == "__main__":
    raise SystemExit(main())
