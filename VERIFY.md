# CMITP v0.1.0 研究與公開交付 Verification

> 基準：2026-12-26（Asia/Taipei）  
> 本檔只陳述已實際執行/讀回的證據；產品 Blueprint 仍為 `DRAFT / scope_state=HOLD`，不是已實作或正式驗收的 CMITP。

## 1. 最終裁決

- **研究／AMBP 編制／公開交付：PASS（有明示限制）**。雙來源、本地唯讀盤點、2026-12-15 後公開來源、多子代理工程評審、AMBP bundle 編譯、CKRS audit、manifest verify、fresh-context 複審與 GitHub 公開讀回均完成。
- **實作／E2E／Gain／正式發布：NOT_RUN／NO-CLAIM**。沒有 CMITP 業務程式、沒有模型 inference、沒有 Desktop/Hermes Native E2E、沒有 A/B gain、沒有 Release Grant。
- **Blueprint：`DRAFT / HOLD`**。阻斷編譯的三個 missing 為 Owner 核定、Hermes Host Binding、OpenCode Go 有效能力/上游 identity；它們不阻斷本研究編譯，但在執行/發布前必須解除。

## 2. 本地工具鏈與來源綁定

| 項目 | 讀回 | 狀態 |
|---|---|---|
| AES | `1.1.1` / AMBP `2026.12.26-r19-fullstack-audit-remediation`；doctor profile、AMBP bundle、CKRS live binding、v1 bindings 均 ok | PASS（結構/讀回，不是 host attestation） |
| CKRS | `0.8.1`；plugin tree hash `cd1d4a52…58aca1`；brief `READY_FOR_RESEARCH`；JIT `COMPLETE` | PASS（研究 runtime） |
| PA Blueprint Compiler | `0.6.1` | PASS |
| PA FDE Stack | `0.5.1` | PASS（工具鏈可用；本研究未執行 FDE 施工） |
| 來源文件 | `方案.md` 1,652 行、`討論.md` 6,410 行，原始 SHA-256 記於 `run/toolchain.json` | PASS |
| 本地秘密處理 | credential 僅 metadata；未讀內容/未 hash/未推論；本機證據的 `<USER_HOME>`/credential filename 已泛化；GitHub token 未出現於 commit/artifact | PASS |

## 3. CKRS OutcomeContract 與動態 DAG

| 項目 | 結果 |
|---|---|
| Brief / OutcomeContract | `run/brief.json`：`READY_FOR_RESEARCH`；dimensions=`tradeoffs, recommendation, evidence, limitations` |
| JIT nodes | O0–O8 全 DONE；O4 發現 `Hermes host binding`、`OpenCode Go effective capability and identity` 兩個 coverage gap，動態加入 **O1b/O3b** 並完成 targeted reread/ synthesis 後 O4 recheck |
| Triggered challenge | `run/verification/challenge/challenge-result.json`：`challenge_executed=true`、`COUNTEREXAMPLE_FOUND`、`REVISED`；挑戰「donor `supports_parallel_tool_calls=true` 可直接複製」由本地 `false` 反例推翻。工具自動改寫句較生硬，實際工程結論以本報告/交叉比對為準：在真工具證據前不得改 true |
| Final JIT state | `COMPLETE`；SHA-256 `85c84df4f6c2301a37ff97da095642c9b402b2d1a8a2ef4ac0ebaabbc796aa41` |

## 4. Canonical report 與 evidence checks

| 檢查 | 結果 | SHA-256 / 位置 |
|---|---|---|
| CKRS strict report-audit | `ok=true`；missing dimensions=[]；locators=15、distinct=15；source coverage=1.0；explicit file locators 6/6 valid、0 invalid、0 unresolved | receipt `run/report-audit.json`，`e52cf6a8…d074c6` |
| Query coverage | 6 exact lexical queries / 258 hits / 6 ledgers；沒有將 fallback/平台提取冒充 U1 直接 | `run/query-summary.json` |
| Canonical report | 唯一、自足、位於 run dir | `run/research-report.md`，`2beb8c46…610d0e` |
| Delivery manifest | `ok=true`；file_count=221；23,296,366 bytes；missing/unlisted/hash/bytes/unsafe/duplicate 全空 | `run/delivery-manifest.json`，`76c7a6a3…b754bf` |
| Public evidence index | 25 sources；with raw bytes/SHA-256/status；分級 official/primary/community/video/benchmark/paper；Reddit 直讀 failed→UNAVAILABLE | `run/evidence/public-evidence.json` |

> Manifest hash 是「最後一次 O8 完成後重新 build + verify」的值；O8 之後不得再修改 `run/` 內檔案，除非重跑 manifest。Root `VERIFY.md`、`TASKS.md` 於最終 commit 推送，不屬 `run/` manifest。

## 5. AMBP Blueprint 與 Traceability

| 項目 | 結果 |
|---|---|
| Bundle | `report/ambp-bundle/`，由 PA-ASES Blueprint Compiler 產生；`scope_state=HOLD` |
| Bundle digest | `e0260ac7e018e3429f46991f24ce49994ad2d0c09846e9ee93acd76a2043bc15` |
| Bundle file verify | `bundle.json` digest 重算一致；四 PACK + `dag.tsv` + `discovery.json` 六個 members 全部 hash 相符 |
| Candidate import | `pa-ases import --bundle report/ambp-bundle --root run/verification/ambp-import-root --candidate` 成功（只讀結構 smoke；不執行、不授權） |
| Counts | **43 REQ**（35 原始 + D-REQ-01..08）、**57 AC**（AC-001..049 + D-AC-01..08）、**22 WO**、13 contracts、11 turns（5 Owner explicit、2 conflict/supersession、3 missing、1 AI inferred） |
| Traceability | `report/traceability.json` 43 rows；程式 assert：每個 REQ 有 row、每個 AC 被映射、所有 mapped AC 集合=57、所有 WO 存在、tests/receipts 非空 |
| Scope honesty | 3 個 missing 不阻斷編譯但阻斷執行/發布；未通過 AC-048（全 AC＋AES Assurance receipt＋無 OPEN HOLD）不得 RELEASED |

## 6. Fresh-context 反查與修正

### First fresh review（`run/verification/fresh-review.md`）

- 初始裁決：有條件不通過；秘密掃描 PASS。
- B1 REQ→AC 追溯缺漏 → 已新增 AC-041..049、`report/traceability.json`、43/57/22 集合 assert；Assurance/Release/loopback 等皆有直接 AC。
- B2 loopback `requires_openai_auth=true` listener 冒用/認證外送風險未進驗收 → 已加入報告風險/限制、`D-REQ-08`、`C-LOOPBACK-TRUST`、`D-AC-08`、`AC-049`、WO-001/002/011/013/014 與 traceability。
- B3 交付/任務狀態與公開 repo 未驗 → 已實際建立 public repo、推送 initial commit 並遠端 clone/raw GET 讀回；`TASKS.md` 更新為實際狀態；最終 status/VERIFY commit 由本次推送完成。
- Advisory：狀態語意（不阻斷編譯但阻斷執行）、LeanZero 63 benchmark calls vs 64 recorded、PR #68939 索引、visible count 無證據、本機路徑隱私、CLI 非第三正式宿主，均已修正/明示。

### Second fresh review（`run/verification/fresh-review-2.md`）

- B1 **PASS**（43/57/22 與 bundle hash/digest 一致）。
- B2 **PASS**（loopback trust 已進報告、契約、AC/D-REQ/D-AC/trace，未冒充已驗收）。
- B3 **有條件 PASS**：初始公開讀回經獨立核實為真；尚有兩項流程阻斷：manifest 因後續修正過期、`VERIFY.md` 尚未存在。→ 本檔已建立；manifest 已於 LF 位元組對齊後重建/verify 為 221 files `76c7a6a3…`，狀態與本 commit 同步。最終 commit 推送後再做一次 `git ls-remote` + 公開 clone 讀回。
- Advisory 已處理：`remote-readback-initial.json` 改記 UTF-8 bytes 與 chars；報告 claim ceiling 改為來源 origin 未證（不與 repo 公開讀回混淆）；6.2 增加 Assurance/Release 投影；PACK01 缺件措辭註明；cross-comparison 更新 D-REQ-01..08 與風險 R-11。
- 秘密檢查：PASS。

## 7. GitHub 公開發布與讀回

| 項目 | 證據 |
|---|---|
| Repository | https://github.com/shw097-team/CMITP |
| Visibility | PUBLIC（`private=false`、`visibility=public`、default branch `main`） |
| Initial published commit | `15ae90779c01e96087a2eb3d4dbc69891ef631ce` |
| Initial readback | `git ls-remote`、public shallow clone（237 files、dirty=0）、`raw.githubusercontent.com` README/report HTTP 200、GitHub API visibility；記於 `run/verification/remote-readback-initial.json` |
| Final status/verify commit | 本檔/`TASKS.md` 所在後續 commit；推送後以 `git ls-remote` + public clone + raw GET 再驗，結果在最終交付回覆 |
| Cross-platform byte fidelity | `.gitattributes` 設 `* -text`，停用 Git EOL 轉換；避免 Windows `core.autocrlf` checkout 把 LF 改 CRLF，造成 manifest/bundle hash 假不符。最終以 fresh public clone 重跑 manifest-verify、report-audit、bundle-info 驗證。 |
| Token handling | 只由 process env 注入授權；未寫入 remote URL、git config、產物或 commit |

## 8. 不可宣稱清單

- 不可宣稱 CMITP 已實作、可安裝或已通過 Native E2E。
- 不可宣稱「最佳協作調校」、固定 20/30% 增益、Go 有效能力已證或 `1214` 權重已凍結。
- 不可把 Blueprint 可編譯/可 candidate import 說成 execution grant、正式 assurance 或 J5。
- 不可把 loopback healthy 說成上游認證、額度、模型 identity 或 listener 信任已完整驗證；AC-049 負向測試尚未執行。
- 不可把 fresh-review 複審 PASS 說成產品驗收；它是研究交付的獨立文字/證據反查。
