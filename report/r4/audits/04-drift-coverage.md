# 04 — Drift, naming, tool and public-evidence coverage audit（R4）

## 1. Naming and route drift

- 污染名稱與誤植版本號掃描：active `report/r4/` 與 scripts 的命中數為 **0**。
- AMBP revision 是 R4（`2026.12.26-cmitp-v010-r4-full-executable`）；CMITP 產品版本是 `v0.1.0`；來源長期延展不新增版本。
- 正式 endpoint 全篇一致：`https://opencode.ai/inference/go/openai/v1`、`wire_api=responses`、`env_key=OPENCODE_API_KEY`、model `deepseek-v4.1-flash`。
- Legacy `desktop_router` / `opencode_go` / `127.0.0.1:10102` 只可在 baseline A、手動 fallback、負向 gate、歷史盤點中出現，不是 direct 的目標。

## 2. Named tool/technology/workflow coverage

- Tool ledger：59 rows，含 42 原始 rows 與補齊的具名項目（ripgrep、ast-grep、Semgrep、Knip、Ruff、pytest、OpenTelemetry、Langfuse、RepoDiet、Transparent Compaction、Git Worktree、Windows Credential Manager、PowerShell SecretManagement、DPAPI、`.env`、VS Code Codex Extension、model identity selection 等）。
- `decision` 使用封閉 enum；每列有 `closure_class` 與 `in_v01_dependency_closure`；只有 `V01_PRODUCT_SCOPE` 為 `yes`。
- Donor、reference、evidence-only、future intent、rejected 項目不進必要 install/runtime closure。
- 每個 tool evidence locator 必須指向存在檔案（由 `validate_r4_ledgers.py` 機械檢查）。

## 3. Evidence privacy and secret boundary

- `host-readonly-inventory.json`：OS user 為 `<redacted>`、home path 為 `$USER_HOME`，且標記 `raw_host_inventory_committed=false`。
- `toolchain-readback.json`：plugin root 使用 `$USER_HOME` 遮罩，`raw_credential_content_recorded=false`。
- `direct-route-r4.json`、`native-cli-probe.json` 與其他 evidence：未記錄 Authorization header、API key、Bearer token 或憑證檔內容。
- `scripts/scan_r4_secrets.py` 不再內嵌具體 credential file 路徑，改由命令列注入路徑、只落 present 布林；PII 掃描亦檢查 credential-path reference。
- 掃描器包含 Owner exact-token、OpenAI-style `sk-`、GitHub token、`oc_`、AWS key、private key、Bearer 與 Google API-key shape。Google shape 僅在三個 R3 `public-raw*/www.youtube.com*.body` 公開 HTML 快照命中；其為 vendor public web-client 公開識別值、非 Owner 憑證。因 R3 bytes 不可改寫，於 `RISK-22`／`F-26` 以 `VENDOR_PUBLIC_WEB_CLIENT_ID_IN_IMMUTABLE_R3_RAW` 明示揭露，不輸出值；active/authored 與 Owner credential 命中仍為 0 並 fail-closed。
- push 前另以實際 credential 值做不輸出內容的 exact-token scan 與 regex/PII scan。

## 4. Coverage result

**DRIFT / COVERAGE = PASS**；formal host attestation 與產品 release 不在本 audit 的 claim ceiling 內。
