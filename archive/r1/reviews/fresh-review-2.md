# CMITP v0.1.0 複審：Fresh-context Verification Review 2

## 裁決

**B1：PASS。B2：PASS。B3：有條件 PASS。**  
先前的 B1、B2 阻斷已實質修正；B3 的初始公開讀回屬真實且時間序合理，研究／藍圖狀態亦已改為誠實表述。惟**最終交付仍有一項阻斷**：`run/delivery-manifest.json` 已落後目前檔案，實跑 `manifest-verify` 失敗。另最終 status/VERIFY commit 尚待完成；在該 commit 實際包含 `VERIFY.md`、推送成功並完成最終讀回前，不得無條件宣稱 T10/T11 與 PLAN 已完成。

## B1 — 完整 REQ→AC→WO 追溯：PASS

- `report/ambp-sources.json` 實際含 **43 REQ（REQ-001..035＋D-REQ-01..08）、57 AC（AC-001..049＋D-AC-01..08）、22 WO**，與 `bundle.json`、`packs/02`、`packs/04` 及報告計數一致。
- `report/traceability.json` 為 43 個唯一 REQ 列；程式核對結果：
  - missing/unknown REQ：無；重複列：無。
  - 未映射 AC：無；未知 AC：無；全部 57 AC 均被映射。
  - 未使用 WO：無；未知 WO：無；每列均有 `acceptance[]`、`work_orders[]`、`tests` 與 `receipts`。
- 先前點名的缺口已有直接映射：
  - `REQ-034 → AC-047 → WO-021`（既有 AES Assurance 實際 receipt）。
  - `REQ-035 → AC-048 → WO-022`（合取式 release gate）。
  - `REQ-018/019`、`REQ-005/011/021`、`D-REQ-03` 均有直接 AC、WO、測試與 required receipt。
  - `D-REQ-08 → AC-049, D-AC-08 → WO-001/002/011/013/014`，含 listener 負向測試與無 auth 外送。
- `packs/04-implementation-verification.md` 已含 AC-047、AC-048、AC-049、D-AC-08 全文；`bundle.json` 六個檔案 SHA-256 全部吻合，`bundle-info` 回傳 `bundle_digest=e0260ac7…43bc15` 與檔內一致。

## B2 — Loopback 認證信任風險：PASS

- `run/research-report.md` 已把 R08 寫入有效鏈路表、方案衝突表、安裝安全段與限制清單（約第 132、177、301、314、434 行），明列：
  - `requires_openai_auth=true` 與 Authorization 經 loopback 的風險；
  - PID、executable path/SHA-256、使用者、commandline、`127.0.0.1` 綁定查驗；
  - port 佔用、錯誤 listener、缺失即 fail-closed；
  - 不得把 OpenAI auth 送往未驗證 loopback，且 host/sandbox 視角分離。
- 同一要求已落入 `D-REQ-08`、`C-LOOPBACK-TRUST`、`AC-049`、`D-AC-08`，存在於 `ambp-sources.json`、四 PACK 與 `traceability.json`；並註明本研究尚未做負向測試，沒有冒充已驗收。

## B3 — 初始公開讀回與狀態：有條件 PASS

### 已核實

- 以唯讀 `git ls-remote`、GitHub API、raw.githubusercontent.com 及目前本機狀態交叉核對：
  - repo `shw097-team/CMITP` 確為 **public**、`private=false`、default branch `main`。
  - remote `HEAD`/`main` 與 local HEAD 均為 `15ae90779c01e96087a2eb3d4dbc69891ef631ce`。
  - HEAD tracked file count 為 **237**，與 initial readback 相符；raw README 與 report 均 HTTP 200。
  - 推送時間 `2026-12-26T10:22:37Z`；readback 記錄 `18:23:03+08:00`（`10:23:03Z`），時序合理。
- `remote-readback-initial.json` 已明確限定為 **final verification/status commit 前的初始公開讀回**，未把它冒充最終 commit 的讀回；此點表述誠實。
- 報告／README／bundle 仍一致維持 `DRAFT/HOLD`、`IMPLEMENTATION NOT_RUN`、`NOT_RELEASED` 與 `LIMITED_ON_EMPIRICAL_QUALIFICATION`，沒有把編譯成功冒充產品驗收。

### 阻斷（Blocking）

1. **Delivery manifest 已失效，與 T09 的 DONE 及 README 重現指令矛盾。**  
   實際執行 `ckrs.py manifest-verify --manifest run/delivery-manifest.json --run-dir run` 回傳 `ok=false`：
   - `hash_mismatch`：`report-audit.json`、`research-report.md`；
   - `bytes_mismatch`：`research-report.md`（manifest 53,674 bytes；現行 53,647 bytes）；
   - `unlisted`：`verification/remote-readback-initial.json`。  
   必須在最終 commit 前、所有修正與本複審檔就位後重新產生 manifest，再重跑 `manifest-verify` 至 PASS。
2. **最終完成狀態尚待實際落地。**  
   `README.md`、`PLAN.md` M8、`TASKS.md` T11 引用的 `VERIFY.md` 目前不存在；T10/T11 已標 `DONE`、PLAN 已標 `COMPLETED`，但 final status/VERIFY commit 尚未建立、推送或完成最終讀回。此 workflow 可在複審後補做，但最終 commit 必須實際加入 `VERIFY.md`、更新最終遠端讀回；若推送或讀回失敗，必須把狀態降回 `DOING`/未完成，不得保留 DONE。

## 建議（Advisory，不阻斷 B1/B2）

- **Readback 欄位名不精確**：`remote-readback-initial.json` 的 `readme_raw_bytes=3995`、`report_raw_bytes=38129` 實際是 UTF-8 解碼後**字元數**；HEAD 真正 bytes 為 README 5,101、report 53,674。核心 commit、visibility、HTTP 200 與檔數均已證實，但最終 commit 前宜改名為 `*_chars` 或記錄真正 bytes。
- **殘留舊 claim ceiling**：`run/research-report.md:53` 仍寫 `PUBLIC_READBACK_UNVERIFIED`，易與第 12 行 `RESEARCH_AND_PUBLICATION_COMPLETE` 及已核實的 repo 讀回衝突；若僅指外部來源 origin 未驗，應明註或改字。
- **6.2 分組總覽非 traceability 的精確投影**：例如安全／驗收群的 AC 欄未列 AC-047/048，部分群組的 AC/WO 也非逐列聯集。既有 `traceability.json` 已完整，不影響 B1；建議改標「示意摘要」或由 JSON 自動產生。
- **缺件語意不一致**：`packs/01-intent-outcomes.md` 仍用「缺件（阻斷相依結論）」，與 `discovery.json` 的 `blocked=false` 及報告所稱「不阻斷編譯、但阻斷執行／發布」不一致；宜統一措辭。
- **舊版支持文件未同步**：`run/cross-comparison.md:80` 仍寫 `D-REQ-01..07` 與舊 40 AC 計數（同檔第 76 行已有 D-REQ-08）；建議更新，或明註其為較早 lane 快照。
- **非秘密隱私**：指定檔案未見 API key、token、私鑰、bearer 字面值或憑證內容；`local-integration-evidence.json` 已泛化為 `<USER_HOME>`／`<OPENCODEGO_KEY_FILE>` 且 credential hash 為 null。全 repo 高精掃描另見 `run/brief.json` 仍有 `C:/Users/user/...` 使用者名稱路徑，屬非秘密但可再泛化。

## 秘密與秘密值掃描

- 指定檔案與四 PACK 掃描：未偵測到本專案 API key、GitHub token、AWS key、bearer token、私鑰或真實憑證值；也未讀取憑證內容。
- 全 repo 掃描命中的 `AIza…` 均位於公開 YouTube HTML 快照，屬第三方頁面內嵌前端識別碼，不是本案憑證；未列為秘密洩漏。

## 最終閘門

B1、B2 可關閉。B3 的初始公開讀回可接受；**但在重新產生並通過 delivery manifest、完成含 `VERIFY.md` 的最終 commit/push 與最終讀回前，最終交付仍不可標示為全部完成。**
