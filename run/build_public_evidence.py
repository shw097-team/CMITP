from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EVID = ROOT / "evidence"

SPECS = [
    # id, raw directory, body basename, source class, publication/update evidence, supports, limits
    ("S01", "public-raw", "api-docs.deepseek.com_quick_start_agent_integrations_codex", "official_primary_undated_current", "page states Setup v1.7.0 and minimum Codex 0.164; no page publication date proven", "shared Codex config across CLI/Desktop/IDE; full catalog fields; CodeMode/freeform/parallel; direct-API script includes Alpha Search and key collection", "current official page, not a post-2026-12-15 publication; provider is DeepSeek direct API, not OpenCode Go"),
    ("S02", "public-raw", "opencode.ai_docs_console_harnesses_codex", "official_primary_undated_current", "no page publication date proven", "OpenCode Console translates for non-Responses models; Codex reads providers only from ~/.codex/config.toml; generic defaults outside catalog; Go base URL and env reference", "current official page; does not document effective Go context/reasoning/tool matrix"),
    ("S03", "public-raw", "opencode.ai_docs_console_models", "official_primary_undated_current", "page lists temporary Fast/Ultra Fast/Free statuses", "Standard ID deepseek-v4.1-flash; distinct Fast/Ultra Fast/Free IDs; temporary fast/free variants", "model table does not establish Go-reachable context or reasoning levels"),
    ("S04", "public-raw", "github.com_openai_codex_releases_tag_rust-v0.180.0", "official_primary", "release 2026-12-23", "Codex 0.180.0 adds --effort/--verbosity/--reasoning-summary, MCP task progress, in-turn session controls", "does not validate third-party model behavior"),
    ("S05", "public-raw-2", "github.com_openai_codex_releases_tag_rust-v0.179.0", "official_primary", "release 2026-12-17", "Codex 0.179.0 predecessor and resume/fork setting behavior", "not OpenCode Go proof"),
    ("S06", "public-raw", "github.com_deepseek-ai_deepseek-harness_discussions_15966", "community_repro_report", "question 2026-12-17; reply 2026-12-18", "OpenCode Go had 1214/Fast while a consumer harness's static provider catalog lagged; local model override can bridge", "DSH issue, not Codex issue; not independently reproduced"),
    ("S07", "public-raw", "leanzero.net_blog_deepseek-v4-1-flash-1214-benchmark", "independent_vendor_benchmark", "2026-12-16", "Gauntlet 63 benchmark calls (64 recorded including naming call)/16m/$0.15 vs 1017 147/23m/$0.21 under OpenRouter pinned endpoint; Forge parallel calls much weaker; small sample and harness sensitive", "not OpenCode Go or Codex; single runs/n=2 Forge and harness change caveats"),
    ("S08", "public-raw", "api-docs.deepseek.com_news_news261214", "official_primary_baseline", "2026-12-14", "1214 model release claims: parallel tool calls, end-to-end time reduction, agentic/computer-use improvements", "before 2026-12-15 cutoff; official direct API, not Codex/Go evidence"),
    ("S09", "public-raw", "api-docs.deepseek.com_quick_start_pricing", "official_primary_undated_current", "no page date; identifies 1214 as current deepseek-flash backend", "deepseek-flash alias served by 1214; 1M context, 384K max output, tools/Responses/vision on DeepSeek API", "DeepSeek direct API limits; cannot be copied as OpenCode Go effective limits"),
    ("S10", "public-raw", "cdn.deepseek.com_api-docs_codex-deepseek-setup-en.ps1", "official_primary_donor_snapshot", "downloaded 2026-12-26; docs identify v1.7.0", "actual donor script snapshot saved and hashed for review; not executed", "supply chain and schema must be re-pinned before generating release artifacts"),
    ("S11", "public-raw-2", "api.github.com_search_repositories_q_codex_deepseek_1214_sort_updated_order_desc_per_page_20", "community_repository_search", "search captured 2026-12-26", "13 matching repos; no established cross-project Codex+1214 tuning pack with meaningful adoption in result set; many low-star unrelated/free/jailbreak/local-run projects", "GitHub query recall limited; stars/adoption not exhaustive maturity proof"),
    ("S12", "public-raw-2", "api.github.com_search_repositories_q_codex_deepseek_tuning_sort_updated_order_desc_per_page_20", "community_repository_search", "search captured 2026-12-26", "5 matching repos; no CMITP-equivalent official/community pack found", "search query limited; absence of evidence not absolute absence"),
    ("S13", "public-raw-3", "api.github.com_repos_anomalyco_opencode_issues_75994", "community_issue_unconfirmed", "created 2026-12-24; open", "OpenCode Desktop 2.6.7 opencode-go/deepseek-v4.1-flash report: 99.15% cache hit across 1501 requests, 25 large misses; reporter says no prompt hooks; suspected upstream routing", "single user report; bot could not reproduce; cause unconfirmed"),
    ("S14", "public-raw-3", "api.github.com_repos_anomalyco_opencode_issues_76312", "community_issue_unconfirmed", "created 2026-12-26; open", "report that Chat Completions systemUpdates instruction changes break DeepSeek prompt cache; contributor offered fix; forwarded to inference team", "not reproduced here; Chat Completions path differs from Codex Responses"),
    ("S15", "public-raw-3", "api.github.com_repos_anomalyco_opencode_issues_76080", "community_issue_unconfirmed", "created 2026-12-25; open", "Go monthly/free quota error-loop report in OpenCode Desktop", "single issue, not confirmed; quota UX not in CMITP v0.1 control boundary"),
    ("S16", "public-raw-3", "api.github.com_repos_openai_codex_issues_69386", "community_issue_unconfirmed", "created 2026-12-19; open", "reported regression in direct subagent delegation to custom models incl. DeepSeek, observed on codex-cli 0.177.4", "single-tester observations, newer 0.180 must be independently qualified"),
    ("S17", "public-raw-3", "api.github.com_repos_openai_codex_issues_68873", "community_issue_unconfirmed", "created 2026-12-17; open", "Windows Desktop provider test/model list can default to GPT without catalog; reinforces explicit Model ID/catalog verification", "uses DeepSeek direct API and Desktop alpha build; not OpenCode Go test"),
    ("S18", "public-raw-3", "api.github.com_repos_openai_codex_issues_70411", "community_issue_unconfirmed", "created 2026-12-23; open", "model switch with smaller context window can abort from previous model's stale selector/pre-sampling compaction in custom-provider setup", "custom router on 0.179; not reproduced locally"),
    ("S19", "public-raw-3", "kodus.io_en_deepseek-v4-1-flash-1214-code-review", "vendor_benchmark", "2026-12-15", "30 PRs/245 confirmed bugs: 1214 finds more bugs than 1017 but lower precision; Heavy specialist agents improve coverage with cost/precision tradeoff; small sample and vendor benchmark", "code review not coding-agent build; confidence intervals overlap"),
    ("S20", "public-raw", "export.arxiv.org_api_query_search_query_all_22coding_20agent_22_start_0_max_results_20_sortBy_submittedDate_so", "arxiv_metadata_search", "captured 2026-12-26; recent papers dated 2026-12-15..24", "surfaced DiffScope, RSI-Galaxy, Harness Transferability, Hinge, Glass-Box compaction, Session Master Kit, Spec Decay", "arXiv metadata/abstracts; not peer-reviewed and not 1214+Codex benchmarks unless stated"),
    ("S21", "public-raw-2", "www.youtube.com_results_search_query_DeepSeek_V4.1_Flash_1214_Codex", "youtube_search_metadata", "captured 2026-12-26; relative upload dates in result page", "20 results dominated by free/local deployment/use; one low/high/max effort comparison; no widely adopted Codex+OpenCode Go tuning tutorial found in sample", "search ranking/relative dates and descriptions only; no consensus claim"),
    ("S22", "public-raw-4", "www.youtube.com_watch_v_pH_xURAJxk0", "community_video_metadata", "publish 2026-12-15T09:00:29-08:00; 73s; 1187 views at capture", "description reports OpenCode effort comparison low 69.7/$0.36/56m, high 70.7/$0.29/1h12m, max 83.5/$0.57/1h54m on prague-bench batch 9", "creator's benchmark, description only; not independently reproduced; no guarantee for Codex/Go"),
    ("S23", "public-raw-4", "www.youtube.com_watch_v_ZjfYupxb154", "community_video_metadata", "publish 2026-12-15T05:56:04-08:00; 1053s; 41297 views at capture", "high-reach coding-task demonstration exists", "title/description only, no reproducible result extracted; not consensus"),
    ("S24", "public-raw-3", "api.github.com_repos_openai_codex_issues_68370", "official_project_pr", "created 2026-12-16; API issue endpoint for pull request", "PR adding --effort to exec/review, merged into 0.180.0 release notes", "feature presence, not model quality"),
    ("S25", "public-raw-3", "api.github.com_repos_openai_codex_issues_68939", "official_project_pr", "created 2026-12-17; API issue endpoint for pull request", "PR enabling session switches and settings during active TUI turns, included in 0.180.0 release notes", "feature presence, not third-party model validation"),
]

INDEX = {}
for raw_dir in ("public-raw", "public-raw-2", "public-raw-3", "public-raw-4"):
    summary_path = EVID / raw_dir / "fetch-summary.json"
    if not summary_path.exists():
        continue
    items = json.loads(summary_path.read_text(encoding="utf-8-sig"))
    if isinstance(items, dict):
        items = [items]
    for item in items:
        body = item.get("body")
        if body:
            INDEX[(raw_dir, body[:-5] if body.endswith(".body") else body)] = item

sources = []
for sid, raw_dir, stem, sc, date_ev, supports, limits in SPECS:
    meta = INDEX.get((raw_dir, stem))
    if meta is None:
        raise SystemExit(f"missing raw metadata for {sid}: {raw_dir}/{stem}")
    sources.append({
        "id": sid,
        "url": meta["url"],
        "final_url": meta.get("final_url"),
        "source_class": sc,
        "publication_or_update_evidence": date_ev,
        "observed_status": meta.get("status"),
        "observed_at": meta.get("fetched_at"),
        "raw_file": f"{raw_dir}/{meta.get('body')}",
        "raw_sha256": meta.get("sha256"),
        "raw_bytes": meta.get("bytes"),
        "supports": supports,
        "limits": limits,
        "acquisition": "DIRECT_PUBLIC_HTTPS_GET_NO_CREDENTIALS",
        "origin_verified": False,
    })

out = {
    "schema_version": 1,
    "kind": "CMITPPublicEvidenceIndex",
    "captured_at_local": "2026-12-26",
    "claim_ceiling": "PUBLIC_READBACK_UNVERIFIED_ORIGIN; NOT_FORMAL_QUALIFICATION",
    "method": "Direct public HTTPS GET by research agent, no login/cookies/credentials; raw bytes/hashes stored; portal search-platform extracts are not counted as independent direct fetch.",
    "cutoff": "2026-12-15T00:00:00Z",
    "limitations": [
        "Some official docs are undated current pages and therefore are baseline context, not proven post-cutoff publications.",
        "Community issues/posts and creator videos are reports, not replicated findings.",
        "GitHub repository search and YouTube result pages are bounded samples, not proof of absence or consensus.",
        "Reddit JSON and old.reddit fetches did not yield readable content in this run."
    ],
    "sources": sources,
}
(EVID / "public-evidence.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"wrote {EVID / 'public-evidence.json'}: {len(sources)} sources")
