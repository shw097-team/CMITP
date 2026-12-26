# 03 — Destructive-gap and failure-mode tests（R4）

> 目的：以破壞性情境測 R4 是否會沉默降級、提前宣稱、越權、洩密、覆寫 R3 或產生不可施工鏈路。

## 1. Adversarial cases and controls

| ID | 破壞情境 | 檢查／對策 | 結果 |
|---|---|---|---|
| DG-01 | 尚未 install 就先做 capability spike | DAG 重排：`R4-WO-04` → `R4-WO-06` → `R4-WO-07` → 最小 LOOP `R4-WO-14`，均先於 `WO-012` install | FIXED |
| DG-02 | 將 `previous_response_id` 直接當成可用 | HTTP probe 實證 400；native CLI 單回合 200 成功，但工具回合被 policy 阻擋；`R4-WO-04` 先做 native successful tool-result gate，否則 HOLD；禁止自建 adapter/proxy | GATED / LIMITED |
| DG-03 | Hermes install-state lock 導致不可執行卻仍宣稱雙宿主 | `RISK-03` 記 `UNAVAILABLE_NOT_RUN`；`R4-WO-08` 加 install-owner remediation gate 與 fail-closed HOLD | GATED |
| DG-04 | `OPENCODE_API_KEY` 未注入但仍產生 receipt | `C-CREDENTIAL-SOURCE`、`construction-lease.json`、`R4-WO-03`/`R4-WO-11` 要求 missing/401/403/429 fail-closed；無 secret fallback | GATED |
| DG-05 | 把舊 `desktop_router` / loopback 當 direct，或 A/B 將 auth 送往未驗 listener | direct endpoint 唯一化；`R4-AC-14/15`、`RISK-19`、`WO-004`/`R4-WO-12` 要求 listener trust + per-arm isolation | FIXED IN DESIGN |
| DG-06 | 同一個推理行程 quiesce/改寫自己的 config | `C-CONTROLLER-QUIESCE` 定義獨立薄 controller、lock、quiesce、重啟、readback；`R4-WO-10` 擴充中斷/重啟演練 | FIXED IN DESIGN |
| DG-07 | 未證能力以 catalog boolean 或 `observe/false` 冒充處理完畢 | `R4-REQ-26`/`R4-AC-29` 拆 `UNVERIFIED_PENDING` 與 `CONFIRMED_UNSUPPORTED`；後者必須 HOLD + Owner 新 revision/waiver | FIXED |
| DG-08 | 第三方 proxy/gateway/launcher 偷偷進 dependency closure | Tool ledger 封閉 `decision` + `closure_class` + `in_v01_dependency_closure`；非 `V01_PRODUCT_SCOPE` 不得進必要 closure | FIXED |
| DG-09 | 把來源 roadmap 的版本號誤當本次 AMBP 版本 | future-intents 全部標 `NON_NORMATIVE_FUTURE`，不含版本號、不進 gate；active R4 掃描 0 命中 | FIXED |
| DG-10 | 覆寫 R3 或 archive 以讓 manifest 過關 | R4 additive 路徑；validator 依 R3 history 重算 9 個歷史 artifacts；archive 不進 active 寫域 | VERIFIED |
| DG-11 | host inventory 洩漏本機 user/path | `inspect_host.py` 遮罩 `$USER_HOME` 與 `<redacted>`；R4 evidence 不含原始路徑 | FIXED |
| DG-12 | 缺少 raw receipt、skip、stale、self-signed 取代獨立審查 | `CMITPReceiptV2` 增加 subject/candidate/run/env/oracle/test/result/raw；pre-open gate 由 fresh-context reviewer 執行 | GATED |

## 2. Non-blocking implementation limits

- 真 Desktop/Hermes native E2E、真實 tool 成功結果、Code Mode、Subagent、Compaction/Resume、A/B gain、正式 J5 均 **IMPLEMENTATION_NOT_RUN**；R4 只宣稱施工 AMBP 准入，不宣稱產品完成。
- `native-cli-tool-probe-write.json` 顯示模型在官方 Responses 直連下可發起多輪 tool call/error 回合並結束，但命令被 codex sandbox policy 阻擋，不能升格為「實際工具執行成功」。

## 3. Result

**DESTRUCTIVE-GAP AUDIT = PASS for construction AMBP scope**，所有施工前必要控制已具名；未執行的產品 qualification 明確保留為 IMPLEMENTATION HOLD，不冒充 PASS。
