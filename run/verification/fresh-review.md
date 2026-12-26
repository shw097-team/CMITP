# CMITP v0.1.0 研究交付物：Fresh-context 獨立審查

## 裁決

**有條件不通過：`DRAFT / HOLD` 的狀態判斷誠實且應維持，但目前不可宣稱「完整追溯、研究交付全部完成、可直接交棒施工」。** 需先修正下列阻斷項；修正後可繼續以 `DRAFT / HOLD` 作為候選藍圖，而不是解除 HOLD 或發布。

審查範圍僅含指定檔案；未開啟外部網頁、`discovery.json` 內容、`ambp-sources.json`、各 lane 原文或遠端 GitHub。`report-audit.json` 的 bytes/lines/SHA-256 與 `run/research-report.md` 一致；`bundle.json` 所列四份 pack 與 `dag.tsv` 的 SHA-256 一致；REQ 42（35+7）、AC 47（40+7）、WO 22 計數一致，DAG 無懸空依賴。

## 狀態與秘密檢查

- **DRAFT/HOLD：PASS（實質狀態）。** `bundle.json` 的 `scope_state=HOLD`、`scope_ref=.../DRAFT-HOLD`，與本機證據 `local-integration-evidence.json`（未推論、Hermes 未驗、Go 能力未證、1214 僅別名）及報告限制 `research-report.md:12-15,405-425` 一致。
- **研究／交付完成度書面狀態：FAIL（見 B3）。**
- **秘密掃描：PASS。** 指定檔案未偵測到 API key、token、私鑰或 bearer 字面值；憑證內容未被讀取。惟 `local-integration-evidence.json` 仍含本機憑證檔完整路徑與 Windows 使用者名稱；這不是秘密值，但公開前應泛化（見 A3）。

## 阻斷項（Blocking）

### B1. REQ→AC 追溯不完整，不能宣稱「完整追溯」

- `research-report.md:332-348` 宣稱「完整分組追溯」且下游可機械解析，但表格只有需求群組區間，沒有逐條 REQ→AC→WO→evidence 對應；`report-audit.json` 亦明言只做確定性涵蓋檢查，不證明語意完整。
- 多項關鍵需求只有 WO 退出條件，沒有對應 AC：
  - **REQ-034（AES Assurance 正式驗收）**：僅見 `WO-021` 退出條件（`packs/04-implementation-verification.md:27`）；AC 清單無正式 Assurance 驗收條款。`AC-040` 只檢查工件/digest 一致（同檔 `:71`），不等於 Assurance 已執行。
  - **REQ-035（無驗收證據不得發布）**：僅見 `WO-022` 退出條件（同檔 `:28`）；缺「未全數通過即不得 `RELEASED`」的 AC。
  - **REQ-019（安裝前遮蔽差異／預覽）**、**REQ-018（唯讀盤點）**：只見 `WO-001/002/011` 退出條件（同檔 `:7-8,17`），AC 清單無直接驗收。
  - **REQ-005（保留 Go 訂閱接入）**、**REQ-011（有效 Context）**、**REQ-021（保留非 CMITP 欄位）**與 **D-REQ-03（identity receipt 欄位完整）**：僅有原則、契約或相鄰 AC，缺直接且可判定通過/失敗的驗收映射；`C-OWNERSHIP`/`C-IDENTITY-EVIDENCE`（`packs/03-architecture-contracts.md:20,23`）本身不是 AC。
- **修正：** 新增／補強上述 AC（或建立明確的 REQ→AC 連結），並產出逐條、機器可讀的追溯矩陣；將 `AC-040` 擴充為完整 release gate，且把 Assurance 執行結果列為 release 必需 receipt。重新編譯 bundle 與 audit。

### B2. Loopback router 的本機認證／監聽器冒用風險未進入報告與 AC

- 本地證據指出 `desktop_router` 為 `requires_openai_auth=true` 的 loopback provider，且 router 需手動/腳本啟動（`local-integration-evidence.json`：F03、F07、R02、R08）；R08 明示應確保 `127.0.0.1:10102` 只由受信任本機程式持有、未被其他 process 冒用。
- 報告只記錄設定值（`research-report.md:130-131`）與 restart/doctor 一般要求，未把 R08 列入風險或限制；`packs/04` 的 `AC-030` 僅泛指 router/權限異常，沒有 listener PID/path/hash/user 驗證、port 被占用時 fail-closed、或「不得把 OpenAI auth 送往未驗證 loopback」的明確測試。
- **修正：** 將 R08 納入報告風險與限制；新增安全契約／AC／WO 測試，要求 doctor 與 install 前驗證 10102 listener 的 PID、執行檔路徑/hash、使用者與預期命令列，缺失或不符即停手，並加入冒用／錯誤 listener／port 佔用的負向測試。

### B3. 交付與任務狀態自相矛盾，且公開 GitHub 交付未見驗證

- 報告宣稱研究狀態 `COMPLETE_FOR_RESEARCH`（`research-report.md:12`），並把公開 GitHub 倉庫列入「本研究交付物」（`:478`）；交叉比對亦稱研究完成（`cross-comparison.md:7`）。
- 但 `TASKS.md:8-16` 將 M1–M7 的 T02–T10 全列 `TODO`，T10 的公開倉庫與遠端驗證尚未完成，T11 亦 `TODO`；`PLAN.md:19,29` 要求遠端 visibility/clone/fetch/readback。指定證據中沒有 remote readback 結果。另 `TASKS.md:13` 的報告產物路徑與實際 canonical `run/research-report.md` 不一致。
- **修正：** 要嘛完成並記錄遠端 readback 後才更新狀態；要嘛把報告 `:478` 改為「未驗證／預計交付」，並把 `COMPLETE_FOR_RESEARCH` 限定為研究內容完成、交付驗證未完成。同步更新 `TASKS.md`（含正確報告路徑與實際完成狀態）。

## 建議項（Advisory）

- **A1（狀態語意）**：`research-report.md:322` 稱三個 missing 為「非 blocking missing」卻同時 `HOLD`，易與 `packs/01-intent-outcomes.md` 的「缺件（阻斷相依結論）」混淆。請改寫為「不阻斷編譯，但阻斷執行／發布」。
- **A2（證據數字／索引對齊）**：`research-report.md:204` 寫 LeanZero Gauntlet `64 req`，但 `public-evidence.json` 的 S07 摘要記為 `63 requests`；請校正或保留 raw 定位。報告提到的 PR `#68939` 未見於 `public-evidence.json` 的獨立來源列；請補來源或移除未索引編號。另「只顯示 9 個 visible」未見於本地證據 JSON 摘要，應補 locator。
- **A3（公開前隱私）**：`local-integration-evidence.json` 的憑證檔路徑與使用者名稱宜改為泛化路徑／遮罩名稱；即使不構成秘密值，也不應原樣進公開 repo。
- **A4（宿主模型釐清）**：架構只列兩個正式宿主（Desktop、Hermes CLI），但 DAG/AC 另有 npm CLI E2E（WO-015/AC-023）。請明註 CLI 是獨立驗證路徑或 Hermes 前置，不是第三個正式宿主，以免下游重複或誤配宿主。

## 下游工程師必須知道的主要缺口

1. Owner 尚未核定命名、REQ/AC/WO、範圍與 release gate。
2. Hermes 實際 binary、版本、執行使用者、`CODEX_HOME`、profile 與獨立 receipt 均未取得。
3. OpenCode Go 上游有效能力（context、reasoning、tools/Code Mode、parallel、image）、認證有效性與 `1214` snapshot identity 未驗；目前只能是 `DOCUMENTED_ALIAS`。
4. Profile 疊層覆蓋 `model_catalog_json` 時是否保留其他 36 個模型，尚未在隔離 `CODEX_HOME` 驗證。
5. Legacy `desktop_router` 為手動啟動的既有依賴，且 OpenCodex npm `2.11.0` 與 vendor `2.92.0` 版本分歧、sandbox 看不到 loopback；不可把 sandbox timeout 判為 router down。
6. 尚無 CMITP 實作、雙宿主 Native E2E、真工具 oracle、A/B gain、AES Assurance 或 Release Grant；不得把可編譯 bundle 當成可安裝或已驗證產品。
