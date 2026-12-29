# CMITP Vercel Token Pass mission brief
Mission: CMITP Vercel Token Pass $5 second-provider profile (tickets VT-01 through VT-10).
Provider: vercel-token-pass; base_url https://ai-gateway.vercel.sh/codex/v1; wire_api responses; env_key AI_GATEWAY_API_KEY.
Model slug: deepseek/deepseek-v4.1-flash-1214; context window 1048576; reasoning levels validated by qualification Q5.
Default provider remains opencode-go until VT-05 finalizes catalog declarations.
Qualification thresholds: Q2 parallel tool calls in same turn; Q3 freeform apply_patch; Q4 code mode exec; Q6 cached input ratio at least 85 percent; Q7 subagents bounded; Q8 429 clean stop with unchanged credits.
Rule: monitor key is read-only for /v1/credits and is never used for inference.
Rule: no router or proxy enters the inference path; no purchase or recharge is performed.
Evidence path: qualification/vercel-2026-12-29/ and report/r4/implementation/vercel-token-pass/.
