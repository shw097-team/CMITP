# CMITP Vercel Token Pass second-provider mission brief research

## summary

Mission scope covers tickets VT-01 through VT-10 for a second provider profile named vercel-token-pass.
The provider contract is base_url https://ai-gateway.vercel.sh/codex/v1, wire_api responses, env_key AI_GATEWAY_API_KEY.
The target model slug is deepseek/deepseek-v4.1-flash-1214 with a 1048576-token context window; reasoning level effectiveness is decided by qualification Q5.
The default provider remains opencode-go until VT-05 finalizes catalog declarations.

## findings

- Provider contract and secret separation: the inference key is referenced only as env_key AI_GATEWAY_API_KEY, while the monitor key is read-only for /v1/credits and never used for inference (file:mission-brief.md:3, file:mission-brief.md:7).
- Default provider remains opencode-go until VT-05 finalization (file:mission-brief.md:5).
- Frozen qualification thresholds include parallel tool calls in Q2, freeform apply_patch in Q3, Code Mode exec in Q4, cache hit ratio at least 85 percent in Q6, bounded subagents in Q7, and clean 429 stop with unchanged credits in Q8 (file:mission-brief.md:6).
- No router or proxy enters the inference path and no purchase or recharge is performed (file:mission-brief.md:8).
- Evidence is stored under qualification/vercel-2026-12-29/ and report/r4/implementation/vercel-token-pass/ (file:mission-brief.md:9).

- Qualification thresholds are frozen and may not be loosened without Owner report (file:qualification-thresholds.md:3, file:qualification-thresholds.md:4, file:qualification-thresholds.md:5, file:qualification-thresholds.md:6, file:qualification-thresholds.md:7, file:qualification-thresholds.md:8, file:qualification-thresholds.md:9, file:qualification-thresholds.md:10, file:qualification-thresholds.md:11).
- Key and route rules forbid multi-account pooling, CC Switch, setup command, and automatic real-money fallback (file:key-and-route-rules.md:3, file:key-and-route-rules.md:4, file:key-and-route-rules.md:5, file:key-and-route-rules.md:7).

## evidence

- Provider contract excerpt: `Provider: vercel-token-pass; base_url https://ai-gateway.vercel.sh/codex/v1; wire_api responses; env_key AI_GATEWAY_API_KEY.` (file:mission-brief.md:3)
- Default provider excerpt: `Default provider remains opencode-go until VT-05 finalizes catalog declarations.` (file:mission-brief.md:5)
- Threshold excerpt: `Qualification thresholds: Q2 parallel tool calls in same turn; Q3 freeform apply_patch; Q4 code mode exec; Q6 cached input ratio at least 85 percent; Q7 subagents bounded; Q8 429 clean stop with unchanged credits.` (file:mission-brief.md:6)
- Monitor key rule excerpt: `Rule: monitor key is read-only for /v1/credits and is never used for inference.` (file:mission-brief.md:7)

## limitations

- This governance run reads only the authorized mission-brief corpus file; it does not substitute for the real qualification Q1-Q8 evidence.
- Claim ceiling is TEST_ENV_ONLY with host_authenticity_verified=false; no formal J5 or host attestation is claimed.
- Semantic alignment verification was not performed in this governance run.
