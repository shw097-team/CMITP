# CMITP v0.1.0 — A/B Gain Verification & Real-Host Activation（Ticket Goal）

| 欄位 | 值 |
|---|---|
| Ticket | `CMITP-v0.1.0-AB-2026-12-26`（sealed protocol） |
| Workspace | `C:\Projects\Agent_Workspace\CMITP_Workspace` |
| Authority | `report/r4/construction-lease.json`；Owner 指示（本 ticket）；Hermes main agent 監督 |
| Control dir | `report/r4/implementation/ab-ticket/`（additive ticket 控制文件；不改寫 R4／R5 既有證據） |
| Status snapshot | 2026-12-27 00:13 local（UTC 2026-12-26T16:13Z）：**PAUSED by Owner** — pair 1 arm B 完成 OK、arm A 因 sandbox setup popup 中止（`infra_invalidated`）；等待單一測試 lane 驗證 sandbox 修正 |

## 1. Goal

在**已封存**的 protocol（`report/r4/implementation/evidence/ab-protocol.json`，protocol_sha256 `b5ff0aa5710e14a4e8c8015629760afe59a966050c4db26d5258d13fbcac57ed`）下，以 **6 組配對（AB-T1..AB-T6）、交錯隨機順序、每臂隔離 `CODEX_HOME`** 的 A/B 實測，判定 CMITP official direct（B）相對 Legacy loopback baseline（A）是否有可重現增益。
**若且唯若** gate 判定 GAIN，才可在真實宿主以 `cmitp.ps1 install --host desktop` 安裝 official direct primary（保留 Legacy 手動 fallback），並以 fresh Codex session 驗證 text + real shell tool loop + real Apply Patch real edit；任一驗證失敗 → 立即 rollback。
若 NO_GAIN／HOLD → **真實宿主完全不觸碰**，產品維持 `CANDIDATE_HOLD`／`RELEASED=false`。

## 2. Arms 與固定控制

| Arm | 內容 |
|---|---|
| **A — Legacy loopback baseline** | Legacy desktop_router／OpenCodeX loopback，`127.0.0.1:10102`；legacy config family；每 attempt 隔離 `CODEX_HOME`；使用前必須 listener trust preflight PASS |
| **B — CMITP official direct** | `https://opencode.ai/inference/go/openai/v1/responses` → `deepseek-v4.1-flash`；以 `cmitp.ps1` transactional install 在隔離 `CODEX_HOME` 安裝 managed official direct config |

固定控制（protocol `controls_fixed`）：相同 task prompts／oracles／repo commit；相同 codex binary（`codex-cli 0.180.0`）與 sandbox／approval policy；相同 model `deepseek-v4.1-flash` + effort `high`；相同 host class 與時限。

順序（`plan.json`，seed `20261226`）：pair1 AB-T1 `B→A`、pair2 AB-T2 `B→A`、pair3 AB-T3 `A→B`、pair4 AB-T4 `A→B`、pair5 AB-T5 `A→B`、pair6 AB-T6 `B→A`。

## 3. Success condition（Owner 原文，逐條可檢核）

> sealed protocol CMITP-v0.1.0-AB-2026-12-26 executed: 6 matched pairs, interleaved randomized order, isolated per-arm CODEX_HOME, A=Legacy loopback baseline (127.0.0.1:10102), B=CMITP official direct; hard budget max 8 paid calls/attempt, max 512 output tokens/request, 0 paid retries, 0 auto fallback; stop immediately on 401/402/403/429 or quota uncertainty; all attempts/failures/timeouts in denominator; gate: B success rate >= A and >=4 of 6 pairs reproducible improvement on >=1 pre-registered metric, else NO_GAIN; if gain -> require all Codex processes ended (never force-kill Owner processes), backup real host config, cmitp.ps1 install official direct primary, keep Legacy manual fallback, fresh Codex session verifies text + real shell tool loop + Apply Patch real edit, any fail -> immediate rollback; if NO_GAIN/HOLD -> real host untouched, product stays CANDIDATE_HOLD/RELEASED=false. Credential discipline: key only via env_key mechanism, never echo/write to evidence/log. Boundaries: no AMBP edits, no new REQ/AC/WO, no product feature expansion, no AES/CKRS/PA/FDE chain, only Hermes native subagents + Codex CLI/git/PowerShell/ab_harness/cmitp.ps1.

### 3.1 執行條件檢查清單

- [ ] 6 matched pairs 全部完成（AB-T1..AB-T6 × A/B）
- [ ] 每 pair 內臂順序依 plan.json 交錯／隨機（pair 配對內順序不可事後更改）
- [ ] 每 attempt 使用獨立 `CODEX_HOME` + workdir + state
- [ ] A = Legacy loopback `127.0.0.1:10102`（listener trust preflight PASS 才可執行）
- [ ] B = CMITP official direct（經 `cmitp.ps1` install 隔離安裝）
- [ ] 每 attempt paid calls ≤ 8；每次請求 output tokens 受 512 上限約束（實測 envelope `output_tokens ≤ 512 × paid_calls_upper_bound`；CLI 0.180 無法送 `max_output_tokens`，已於 protocol／runner limitations 明記）
- [ ] paid retries = 0；auto fallback = 0
- [ ] 遇 401／402／403／429 或 quota uncertainty 立即停止（不重試放大、不 fallback）
- [ ] 所有 attempts／failures／timeouts 全部計入 denominator（唯一可重跑者：經獨立驗證、屬臂外之基礎設施故障；原紀錄仍保留）
- [ ] gate 判定：B success rate ≥ A，且 ≥4/6 pairs 在至少 1 個 pre-registered metric 上有可重現改善 → 否則 NO_GAIN

### 3.2 預註冊 metrics（protocol `design.primary_endpoints`）

1. `success_rate`：oracle 成功率
2. `wall_clock_duration_successful`：成功任務 wall-clock
3. `total_tokens_cost_proxy`：每任務 billed tokens／成本代理
4. `failed_attempts_and_retries`：失敗次數與 retries

Gate 實作：`ab_paid_runner.py compute_gate()`；`gain = (pairs_completed == 6) and quality_non_inferior and (no stop) and any_metric_ge4`。
**樣本僅 6 對，屬最低工程訊號，不是統計認證**（protocol power_rationale）。

## 4. Hard budget caps（不得以任何理由放寬）

| 項目 | 上限 | 超出處置 |
|---|---|---|
| Paid calls / attempt | **8** | 立即中止該 attempt，記為超限失敗，入 denominator |
| Output tokens / request | **512** | 以 bounded task + 實測 envelope 強制；超 envelope 記失敗 |
| Paid retries | **0** | 任何重試皆違規；只能由 Owner 重新授權新 attempt |
| Auto fallback | **0** | 禁止 B↔A 或 B→Legacy 自動 fallback |
| Attempt timeout | 210 s（plan.json） | 記 timeout 入 denominator |
| Owner intervention（routine） | 0 | 僅 stop／pause／activation 授權屬 Owner 決策 |

## 5. Stop rules（立即停止、不得稀釋）

1. **401／402／403／429 或 quota uncertainty** → 立即停止（runner `write_stop`），不得重試放大或 fallback；停止後不自動恢復，需 Owner 決定。
2. **Legacy listener trust preflight 未通過或無法重現** → A/B HOLD（不得以「逾時即未監聽」誤判；沙盒 loopback TIMEOUT 非 not-listening）。
3. **任一 oracle 出現品質退步（A 成功而 B 失敗）** → 停止並判 NO_GAIN。
4. **證據出現 secret／PII** → 停止、不發布。
5. **預算超限、attempt timeout、sandbox popup／基礎設施異常** → 標記該 attempt；不得事後刪除。
6. **Owner pause**（本次即為此）→ 停止一切 Codex 付費 lane，僅允許非付費診斷／審計。

## 6. Gate 與分支結果

| 結果 | 條件 | 動作 |
|---|---|---|
| **GAIN** | 6 pairs 完成、無 stop、B success rate ≥ A、≥4/6 pairs 在 ≥1 metric 可重現改善 | 進入 §7 activation；`result=GAIN_CERTIFIED`、`gain_certified=true` |
| **NO_GAIN** | 上述任一不成立 | **真實宿主不觸碰**；產品維持 `CANDIDATE_HOLD`／`NOT_RELEASED`；完整 writeback 與最終報告 |
| **HOLD** | preflight 失敗、Owner pause、sandbox／infra 阻塞、budget 未授權 | 同 NO_GAIN（宿主不觸碰）；記錄 HOLD 原因與下一步 |
| **ROLLBACK** | activation 後任一 fresh-session 驗證失敗 | 立即還原備份；驗證回到 Legacy baseline；`NOT_RELEASED` 不變；記錄 receipt |

## 7. Activation preconditions（僅在 GAIN 分支）

1. **所有 Codex 程序已自然結束**（quiesce）；**絕不 force-kill Owner 程序**；無法確認結束 → 停止並回報，不 install。
2. **備份真實宿主 config**（`$USER_HOME\.codex\config.toml`，出廠基線 sha256 `29cac2e330fb04ec3dde5d2c27fe42599625cdb164d0ee63d2f2779808c00d56`，18,817 bytes，以實測為準），記錄 hash 與備份位置。
3. `cmitp.ps1 install --host desktop` 安裝 **official direct primary**（transactional install，產生 receipt）。
4. **保留 Legacy 手動 fallback**（僅手動、不得自動 fallback）。
5. **fresh Codex session 驗證**：text、real shell tool loop、real Apply Patch real edit 三項全部 PASS。
6. **任一項失敗 → 立即 rollback**（`cmitp.ps1 rollback --host desktop`），驗證 config 回到備份 hash、`effective_route=legacy_or_invalid`、doctor 回到基線差異；記錄 receipt。

## 8. Boundaries／Prohibitions

- 寫入範圍：Lane 3 僅寫 `report/r4/implementation/ab-ticket/**`；canonical 產品／證據僅 main agent 寫。
- **不得**修改 AMBP；**不得**新增 REQ／AC／WO；**不得**擴張產品功能。
- **不得**執行 AES／CKRS／PA／FDE governance 命令。
- 僅可使用：Hermes native subagents、Codex CLI、git、PowerShell、`ab_harness.py`、`cmitp.ps1`（及 runner）。
- **不得** force-kill Owner 程序；**不得**繞過 sandbox；**不得**付費重試／auto fallback。
- Credential discipline：金鑰僅經 `env_key`（`OPENCODE_API_KEY`）機制注入 child env；**絕不** echo／寫入 argv、stdout、stderr、evidence、log、backup、receipt。
- Lane 3 不執行 Codex CLI lane／付費呼叫。Claim ceiling：即使 GAIN，發布仍需 Owner release authorization。

## 9. 目前 live status（2026-12-27 00:13 local）

- **Step 1（listener identity）DONE**：PID 15380 `bun.exe` `router.ts`；`127.0.0.1:10102` LISTEN；`::1` TIMEOUT；executable／script hash 與 `ab-status.json` 一致；Lane 3 於 00:11 重跑 preflight（輸出至 scratch）再確認 `listener_trust_preflight_passed=true`。
- **Protocol／plan DONE**：protocol sealed（b5ff0aa5…）；`$SCRATCH/ab-run/plan.json`（seed 20261226）。
- **Pair 1**：arm B PASS（oracle ok、2 paid calls、52,139 ms、ledger total_tokens 12,679）；arm A 被 supervisor abort（`stop_flag=infra_sandbox_setup_popup`、`infra_invalidated=true`、0 paid calls），ledger 保留該列。
- **Paused by Owner**：無 Codex lane 執行，直到 sandbox popup 修正以「單一測試 lane」驗證。
- `ab-status.json` 仍為執行前快照（attempts 0）；最終值由 finalize 於 T-11 寫入。
- 逐項狀態見 [`TASKS.tsv`](TASKS.tsv)。

## 10. 參考

- `report/r4/implementation/evidence/ab-protocol.json`、`ab-status.json`
- `CMITP/tests/qualification/ab_harness.py`、`ab_paid_runner.py`
- `report/r4/construction-lease.json`、`AGENTS.md`、`CLOSEOUT.md`、`HANDOFF.md`、`VERIFY.md`
- 本目錄：`PLAN.md`、`TASKS.tsv`、`toolchain-receipt.json`、`writeback-templates.md`
