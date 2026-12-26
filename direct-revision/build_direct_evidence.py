from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EVID = ROOT / "evidence"


def load_summary(path: Path) -> dict[str, dict]:
    rows = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(rows, dict):
        rows = [rows]
    return {r["url"]: r for r in rows}


raw = load_summary(EVID / "raw" / "fetch-summary.json")
go = load_summary(EVID / "go-models" / "fetch-summary.json")
existing = load_summary(ROOT.parent / "run" / "evidence" / "public-raw" / "fetch-summary.json")
probe = json.loads((EVID / "openai-go-auth-probe.json").read_text(encoding="utf-8"))
models = json.loads((EVID / "go-models" / next(iter(go.values()))["body"]).read_text(encoding="utf-8"))
ds = next(m for m in models["data"] if m.get("id") == "deepseek-v4.1-flash")

sources = []
for sid, url, cls, supports, limits in [
    (
        "D01", "https://opencode.ai/docs/console/harnesses/codex/", "official_primary_undated_current",
        "Codex speaks Responses; Go base URL is https://opencode.ai/inference/go/openai/v1; env_key OPENCODE_API_KEY; wire_api responses; Codex appends /responses; providers only in user config; profile layering; Go is validated client with native session header",
        "current official page; page publication date is not proven; actual DeepSeek /responses completion not executed by this research",
    ),
    (
        "D02", "https://raw.githubusercontent.com/anomalyco/opencode/dev/services/site/src/docs/content/console/harnesses/codex.mdx", "official_source_markdown",
        "same official Codex/Go configuration text as rendered page, preserving exact source wording and profile/provider distinction",
        "development branch snapshot; no publication date",
    ),
    (
        "D03", "https://opencode.ai/docs/console/go/", "official_primary_undated_current",
        "Go API base https://opencode.ai/inference/go; Go/Go Plus/Go Teams plans; every text model works through other APIs with Console translation; Codex validated with native session header; some proxy setups omit session header; GET /inference/go/v1/models and /v1/usage are documented",
        "current official page; does not replace a billed end-to-end Responses qualification",
    ),
    (
        "D04", "https://opencode.ai/docs/console/api/models/", "official_primary_undated_current",
        "Inference model list returns OpenAI list shape plus models.dev metadata: context/output limits, modalities, capabilities, api base_url, release_date, go monthly_usage/training/zdr/limited_regions",
        "current official page; metadata may be temporarily reduced if models.dev unavailable",
    ),
    (
        "D05", "https://opencode.ai/inference/go/v1/models", "official_go_api_public_read",
        "Public unauthenticated GET 200: 42 Go models; deepseek-v4.1-flash name DeepSeek V4.1 Flash 1214, canonical deepseek/deepseek-v4.1-flash-1214, release/last_updated 2026-12-14, context 1,000,000, output 384,000, text+image input, tools+reasoning low/high/max, system_updates true, effort_updates false, recommended_api chat-completions, base_url /inference/go/openai/v1",
        "model metadata lists chat-completions as native/recommended API; Codex Responses path relies on documented official Go/Console translation; does not by itself prove a Responses completion",
    ),
]:
    if url in raw:
        meta = raw[url]
        raw_file = f"raw/{meta['body']}"
    elif url in go:
        meta = go[url]
        raw_file = f"go-models/{meta['body']}"
    elif url in existing:
        meta = existing[url]
        raw_file = f"../../run/evidence/public-raw/{meta['body']}"
    else:
        raise SystemExit(f"missing fetched metadata for {url}")
    sources.append({
        "id": sid,
        "url": url,
        "source_class": cls,
        "status": meta.get("status"),
        "sha256": meta.get("sha256"),
        "bytes": meta.get("bytes"),
        "raw_file": raw_file,
        "supports": supports,
        "limits": limits,
    })

sources.append({
    "id": "D06",
    "url": "local existing credential -> GET https://opencode.ai/inference/go/v1/models and /v1/usage",
    "source_class": "local_nonbillable_auth_probe",
    "status": "200/200",
    "sha256": None,
    "bytes": (EVID / "openai-go-auth-probe.json").stat().st_size,
    "raw_file": "openai-go-auth-probe.json",
    "supports": "Existing local OpenCode Go key authenticated successfully; models list returned 42 and contains deepseek-v4.1-flash; usage endpoint returned rolling/weekly/monthly status ok; credential content was never recorded",
    "limits": "GET only; no /responses completion sent; usage percentages/timestamps omitted from public copy; not a formal credential audit",
})

smoke_path = EVID / "official-responses-smoke.json"
smoke = json.loads(smoke_path.read_text(encoding="utf-8"))
sources.append({
    "id": "D07",
    "url": "POST https://opencode.ai/inference/go/openai/v1/responses",
    "source_class": "local_authorized_billed_responses_smoke",
    "status": "200/200",
    "sha256": hashlib.sha256(smoke_path.read_bytes()).hexdigest(),
    "bytes": smoke_path.stat().st_size,
    "raw_file": "official-responses-smoke.json",
    "supports": "deepseek-v4.1-flash direct /responses: high text smoke returned completed/model=deepseek-v4.1-flash/text=OK; low two-tool smoke emitted ping + echo function_call items in one response; billing_source=go in both; request/response hashes, usage tokens and sanitized output recorded",
    "limits": "Direct HTTP smoke only; not full tool-result loop, not Desktop/Hermes native task, not Code Mode/Subagent/Compaction/A-B; Authorization token never recorded; billed only under explicit Owner authorization",
})

out = {
    "schema_version": 1,
    "kind": "CMITPDirectRouteEvidenceIndex",
    "created_for": "Owner correction: v0.1 target is official OpenCode Go Responses direct route; legacy loopback is baseline A/fallback only",
    "claim_ceiling": "OFFICIAL_DOCUMENTED + LOCAL_NONBILLABLE_AUTH_PROBE + MINIMAL_BILLED_RESPONSES_TEXT_AND_2_TOOL_SMOKE; FULL HOST/TOOL/A-B QUALIFICATION NOT_RUN",
    "sources": sources,
    "deepseek_model_metadata": ds,
    "auth_probe": probe,
    "no_repeated_research_note": "Reuses prior local config/catalog/router evidence in run/evidence/local-integration-evidence.json and prior Codex/DeepSeek official evidence; this supplement only fills direct-route gaps.",
}
dest = EVID / "official-go-evidence.json"
dest.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"wrote {dest}: sources={len(sources)} bytes={dest.stat().st_size}")
