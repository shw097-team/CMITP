# Key and route rules

Inference key is restricted to Token Pass only and injected as AI_GATEWAY_API_KEY.
Monitor key is standard read-only key used only for GET /v1/credits; it is never used for inference.
No multi-account or multi-team quota pooling.
No CC Switch and no vercel ai-gateway setup command.
No automatic fallback to real-money credits on Token Pass wall hit.
Rollback keeps Vercel profile file and provider table present but unselected.
