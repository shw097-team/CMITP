# CMITP v0.1.0 R3 — New Session HANDOFF

> 你正在接手 **CMITP v0.1.0 R3**。  
> 請先讀 `AGENTS.md`，再讀 `AMBP/ADMISSION.json`、`VERIFY.md`、`CLOSEOUT.md` 與本檔。不要重跑已完成的 R1/R2/R3 研究或已通過的 smoke，除非發現版本/證據漂移。

## 1. 目前基線（一句話）

- **AMBP 准入：** `ADMITTED_FOR_AMBP_COMPILATION`（`AMBP/ADMISSION.json`）。
- **Execution scope：** `HOLD`（尚未 Desktop/Hermes native E2E、完整工具 loop、A/B gain、Assurance）。
- **唯一正式路線：** Codex → OpenCode Go 官方 Responses direct (`https://opencode.ai/inference/go/openai/v1/responses`) → OpenCode Go Gateway → `deepseek-v4.1-flash`。
- **Legacy Loopback：** baseline A / Owner 手動 fallback only；禁止自動 fallback、禁止 direct profile 選 Legacy。
- **當前 active branch：** `main`；R3 technical/admission commit `a71cc88` 已通過 public clone 驗證；最新 status commit/remote readback 見 `VERIFY.md` 與 `git log -1`。

## 2. 權威入口

1. [`AGENTS.md`](AGENTS.md) — 操作規則、停止條件、變更流程。
2. [`AMBP/ADMISSION.json`](AMBP/ADMISSION.json) — 准入、hash、toolchain、promoted vs HOLD。
3. [`run/research-report.md`](run/research-report.md) — canonical 研究/AMBP 主報告。
4. [`direct-revision/research-report.md`](direct-revision/research-report.md) — direct-route delta。
5. [`report/ambp-bundle/bundle.json`](report/ambp-bundle/bundle.json) — R3 four-PACK bundle。
6. [`report/traceability.json`](report/traceability.json) — 46 REQ → 61 AC → 24 WO → tests/receipts。
7. [`RELEASE-MANIFEST.json`](RELEASE-MANIFEST.json) — repo-level active technical manifest。
8. [`VERIFY.md`](VERIFY.md) — 最終命令/結果與 commit。

## 3. 已具備的事實（可直接使用）

- 官方 Go endpoint contract：base `/inference/go/openai/v1`、`wire_api=responses`、`env_key=OPENCODE_API_KEY`；Codex 追加 `/responses`。
- 官方 Go metadata：`deepseek-v4.1-flash`（canonical `deepseek/deepseek-v4.1-flash-1214`）；context 1,000,000、output 384,000、tools supported、reasoning low/high/max、`system_updates=true`、`effort_updates=false`、recommended native API `chat-completions`（Responses 由官方 Go Gateway 轉譯）。
- 本地 key（路徑已記於 Owner 環境，勿輸出內容）成功完成非計費 `GET /models`、`GET /usage`。
- Owner 授權計費 smoke：high text 回 `OK`；low two-tool 同 response 回 `ping` + `echo` 兩個 `function_call`；`billing_source=go`。完整結果在 `direct-revision/evidence/official-responses-smoke.json`。
- 現行本地有效 Codex 設定仍是 Legacy baseline `desktop_router`，**尚未改動**；這是刻意保持 baseline A/fallback。
- 現行環境是 AES `1.1.2` / r20、CKRS `0.9.0`、PA Blueprint `0.6.1`、PA FDE `0.5.1`；不要假設舊 v111 plugin cache 還在。

## 4. 尚未完成（下一 session 的實作主線）

按依賴順序：

1. **Owner execution authorization**：下一步會修改真實 Codex config/宿主，需 Owner 明確允許；R3 admission 不是 execution grant。
2. **Host preflight（只讀）**：確認 Desktop 與 Hermes 實際 binary/version/user/CODEX_HOME/profile/override；確認 `OPENCODE_API_KEY` 在目標啟動環境的路徑/注入方式（不能輸出 key）。
3. **Managed direct config（隔離先行）**：
   - user `$CODEX_HOME/config.toml` 新增 `[model_providers.opencode-go]`（message: name OpenCode Go; base_url https://opencode.ai/inference/go/openai/v1; env_key OPENCODE_API_KEY; wire_api responses）。
   - 保留既有 `desktop_router` / underscore `opencode_go` Legacy blocks 不動。
   - 生成 `cmitp-deepseek-go.config.toml` 與 direct catalog（context 1M；parallel/code_mode/subagent 未證前保持保守）。
   - Desktop 以交易式 root switch 或實測原生等價；Hermes 用 direct profile；先 isolated CODEX_HOME 驗證其他模型保留與 rollback。
4. **Desktop/Hermes native receipt**：各自執行真實 direct task（不經 loopback）；保存 effective config/model/provider/route/digest、env 布林存在、receipt；兩宿主不互代。
5. **Full tool qualification**：Apply Patch/freeform、完整 tool-result loop、Code Mode、同回合同時多工具完整回傳、Native Subagent parent→child、Context/Compaction/Resume/error/cancel；未證前不開 catalog 能力。
6. **A/B gain**：A = Legacy baseline；B = official direct + candidate config；預註冊、分層、交錯、全嘗試分母；未達門檻只 candidate/no-gain。
7. **Assurance / release gate**：新 revision 的 `AMBP/ADMISSION.json`、bundle、trace、manifest、fresh review；未過不得 `RELEASED`。

## 5. 檔案操作與重建順序（避免 manifest 過期）

1. 更新報告/證據/AMBP sources；若 scope/decision 變更，建立 **R4**，不要覆寫 R3 收據。
2. 用 CKRS `0.9.0` 重跑 `report-audit`（主與 delta）→ 更新 `run/`、`direct-revision/` manifests。
3. 如 admission 依賴變更，執行 `python -B scripts/build_admission.py`。
4. `python -B scripts/build_release_manifest.py build` → `verify`。
5. Secret scan → commit/push（Owner credential）→ public clone 驗證。
6. `archive/` 只讀；`PLAN.md/TASKS.md/VERIFY.md/CLOSEOUT.md/HANDOFF.md` 不在 release manifest，可作 status-only commit。

### 常見陷阱

- **`OPENCODE_API_KEY` 不在一般 process/user/machine env**：必須實作/驗證受控 launcher 的 child-process env 注入或原生安全路徑；Desktop Store app 是否繼承 env 需實測。
- **不要直接把 donor catalog 的 parallel/code_mode/multi_agent 全設 true**：Go metadata 只證 tools/reasoning；真工具 oracle 後才開。
- **不要把 `/models` 或 `/usage` 200 當推論成功**：只有 `/responses` smoke 證明了 direct HTTP 文字與工具 emission；不等於完整 agent E2E。
- **不要覆寫 Legacy blocks 或 auth**：保留 Legacy 定義供 rollback，但 direct effective selection 不得指向 `/zen/go/v1`、`desktop_router` 或 127.0.0.1:10102。
- **Manifest 位元組保真**：`.gitattributes` `* -text` 與 LF-normalized manifest 必須保留；Windows CRLF 轉換會讓 hash 驗證失敗。
- **Archive 不可改**：`archive/README.md` + `archive/SHA256SUMS.txt` 是歷史快照；只讀。

## 6. 本 session 完成標記（交給新 session）

- R3 admission record / bundle / trace：完成。
- R3 repo-level README/AGENTS 重構：完成。
- R3 engineering hygiene：完成（archive/r1,r2 + active r3 import + scratch removed）。
- R3 GitHub push / remote clone verification：見 `VERIFY.md` 與最終回覆記錄。
- 下一 session 第一件事：`git status`、`git log -2 --oneline`、讀 `AMBP/ADMISSION.json`，然後向 Owner 確認 execution 授權與首個 host（Desktop 或 Hermes）驗收順序。
