# Qualification thresholds (frozen)

Q1 basic connectivity and pinned model completion.
Q2 parallel tool calls: 3-5 independent files read in same turn.
Q3 freeform apply_patch custom tool reaches model and applies successfully.
Q4 Code Mode exec custom tool usable when tool_mode=code_mode_only.
Q5 reasoning levels low/high/max distinguishable by reasoning tokens and latency.
Q6 cache hit: second half cached/input at least 85 percent, miss frequency recorded.
Q7 native subagents 2 and 4 read-only workers parallel without 429 storm.
Q8 long context 256k to 512k recall and clean 429 with unchanged credits balance.
Threshold changes require evidence and Owner report; implementation may not loosen.
