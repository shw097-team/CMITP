# CMITP R2 修正 Fresh-Context Review

- 審查日期：2026-12-26
- 審查範圍：R2 canonical／delta 報告、交叉比對、AMBP sources／traceability／bundle／packs、官方 direct evidence、auth probe、README／PLAN／TASKS、report-audit、jit-state；並讀取 README 所連結的驗證入口。
- 審查方式：唯讀核對；重新計算 bundle 成員雜湊、traceability 與 DAG、report-audit 綁定、官方 raw snapshot 與模型 metadata；未執行任何計費推論。
- **裁決：BLOCKED（方向正確，但 R2 尚不可宣告完成／通過複審）。**

## 一、六項檢查結論

| 檢查項 | 結果 | 摘要 |
|---|---|---|
| 1. 正式目標與 Legacy 角色 | **PASS** | 所有 R2 主文件一致把 OpenCode Go 官方 Responses 直連列為 v0.1 唯一正式目標；Legacy Loopback 僅既有 baseline A／Owner 手動 fallback。`CONFLICT-DIRECT-ROUTE` 明確 supersede R1 Legacy-primary 基線；未見 R1 主線殘留於 R2 主文件。 |
| 2. 官方事實與 claim ceiling | **PASS** | 官方 endpoint、`wire_api="responses"`、`OPENCODE_API_KEY`、`deepseek-v4.1-flash`／canonical ID、metadata 與非計費 auth/usage 事實均與 raw evidence 相符；明確未跑計費 `/responses`、工具 E2E 與 A/B，沒有把 preflight 200 說成生成 E2E。 |
| 3. 配置／Profile／Desktop／Hermes／憑證／Rollback 契約 | **BLOCKED** | 上位方向合理，但有 AC-042、D-AC-09、備份秘密契約與 WO 相依性的內部衝突（見 B-02～B-05）。Desktop env 與 Hermes binding 已正確列為未證／HOLD，不是隱性過度宣稱。 |
| 4. AMBP R2 計數、追溯、相依、bundle／digest | **PARTIAL／BLOCKED** | 46 REQ、61 AC、24 WO、46 條 trace、bundle digest 與 HOLD 均正確；但契約數誤報為 14（實際 15）、WO-024 缺 WO-013 相依、JIT 所記 manifest hash 過期（見 B-05～B-07）。 |
| 5. README／TASKS／PLAN | **PARTIAL／BLOCKED** | 核心技術方向與「no billed E2E」一致；但 README 的驗證總表／重現命令仍指向 R1 `VERIFY.md` 與過期 root manifest，PLAN／TASKS 狀態亦未與已產出的 R2 工件對齊（見 B-01、A-01）。 |
| 6. Secret 與舊 R1 宣稱 | **Secret PASS；舊宣稱 BLOCKED** | 指定檔案與 repo 的關鍵 token 樣式掃描未發現 secret；auth probe 僅保留 metadata。惟 README 所連結的 `VERIFY.md` 仍留下完整 R1 計數與舊 bundle digest，屬可誤導的舊宣稱。 |

## 二、阻斷問題（Blocking）

### B-01｜README／TASKS 的驗證入口仍停留在 R1，root manifest 已失效

- `README.md` 把 `VERIFY.md` 連為「驗證總表」，重現命令則要求對 `run/delivery-manifest.json` 執行 `manifest-verify`。
- `VERIFY.md` 仍寫 R1 的 **43 REQ／57 AC／22 WO／13 contracts**、舊 bundle digest `e0260ac7…` 與舊報告 hash；與 R2 的 46／61／24、15 contracts、`4d7a…` 不一致。
- `run/delivery-manifest.json` 建立於 10:36:29，僅列 221 個舊檔，完全未涵蓋 `run/direct-revision/`；且目前至少 5 個條目 hash 已不符（含 `research-report.md`、`run/report-audit.json`、`cross-comparison.md`、兩個 lanes 檔），重跑 verify 不會通過。
- `TASKS.md` T17 仍把 root `run/delivery-manifest.json` 與 R1 `VERIFY.md` 當交付證據。`run/direct-revision/delivery-manifest.json` 本身可驗，但只涵蓋 delta 目錄，不能替代完整 R2 交付 manifest。
- **必要修正：** 更新 R2 `VERIFY.md`／重建包含 R2 工件的 root manifest，README／TASKS 指向正確且可驗的 R2 manifest；在此之前不得引用舊入口作為 R2 PASS 證據。

### B-02｜AC-042 把 Legacy listener trust 無條件變成 direct plan/preflight 的前置阻塞

- `AC-042` 要求 `plan/preflight` 在寫入前「loopback trust 不合格即 fail-closed」。
- 但 `D-REQ-08` 明定只有 Owner 明確使用 fallback 時才需 listener PID／path／hash／user／commandline 驗證；`D-AC-08`、`AC-049` 亦同；報告 §3.2 D 也說 Legacy listener trust 不再是 direct 主線的前置阻塞。
- 結果會讓不健康的 Legacy listener 阻擋官方 direct 安裝，與 R2「Legacy 僅 fallback」相矛盾。
- **必要修正：** 將 AC-042 的 listener trust 條件限定於 Owner 啟用 fallback／baseline A 啟動；direct plan/preflight 僅驗 direct provider/profile/env/route，不得以 Legacy 健康度作為通用前置條件。

### B-03｜D-AC-09 的「active direct config 不得含 desktop_router」與保留 Legacy blocks 衝突

- `D-AC-09` 要求 active direct config 不得含 `/zen/go/v1`、`desktop_router` 或 `127.0.0.1:10102`。
- 但 `D-REQ-09`、`AC-043`、`C-PROVIDER-BINDING` 與 `C-OWNERSHIP` 同時要求在同一 user `config.toml` **保留**舊 `[model_providers.desktop_router]` 與 underscore `opencode_go` 區塊不刪。合併後的 config 文字必然仍含這些字串；照 D-AC-09 字面驗收，只能刪掉 Legacy 才能通過。
- **必要修正：** 明確定義何謂 active：應檢查解析後的 profile／root 選擇、實際 provider／model／base_url、session 有效配置與請求 trace；並明文允許未選用的 Legacy provider 定義留存。

### B-04｜秘密備份規則互相衝突

- `D-REQ-05` 允許「原始含秘密備份限本人 ACL」。
- `C-SECRET` 卻要求 `Plan/log/backup/receipt/public repo` 均不得出現 secret；`D-AC-05` 也要求 sentinel secret 不出現在任何備份。
- 目前無法判定備份到底可否保留原始秘密：若不可，D-REQ-05 的例外失效；若可，C-SECRET／D-AC-05 與 sentinel 驗收即不成立。
- **必要修正：** 擇一並統一所有契約與 AC：建議所有 CMITP 備份一律遮罩／不得含 secret，或明定僅本機 owner-only raw backup 例外、其加密／ACL／不公開與測試方式。

### B-05｜WO-024 的 rollback 退出條件缺少 WO-013 相依

- `WO-024` 的 expected 包含「一鍵 rollback 回 Legacy LKG」，但目前 `depends_on` 只有 `WO-008,WO-009,WO-012,WO-023`。
- 實作／測試 doctor 與 rollback 還原的是 `WO-013`；DAG 目前無 cycle，但允許 WO-024 在 WO-013 前被排程，屬缺少必要邊。
- **必要修正：** 將 `WO-013` 加入 `WO-024` 相依（或在 WO-024 移除 rollback 退出條件，另設後續驗收）。

### B-06｜Canonical 報告契約計數錯誤

- `run/research-report.md` §7.1 寫 `14 contracts`；`report/ambp-sources.json` 與 PACK03 實際有 **15** 條 `C-*` contracts（含 `C-DIRECT-ROUTE`、`C-CREDENTIAL-ENV`、`C-LEGACY-FALLBACK` 等）。
- **必要修正：** 將 canonical 計數改為 15，並在後續重編後同步任何衍生摘要。

### B-07｜`jit-state.json` 記錄的 delivery-manifest hash 與現檔不符

- `run/direct-revision/jit-state.json` O8 artifact 記錄 `delivery-manifest.json` 為 `2b1b1349…`，但現檔 SHA-256 為 `ea93a8df…`（兩者同為 7,797 bytes）。
- 其餘 JIT artifact hash 與現檔相符，delta report-audit 亦與現報告 hash 相符；問題集中在 O8「manifest verified」後又重寫了 manifest，導致 JIT evidence 過期。
- **必要修正：** 最終 manifest 定稿後重新更新／驗證 JIT state 的 artifact hash，否則不能把該 JIT 狀態當作最終完整性的證明。

## 三、建議問題（Advisory）

- **A-01｜PLAN／TASKS 狀態落後：** `PLAN.md` 仍為 `R2_REVISION_IN_PROGRESS`，`TASKS.md` T12～T17 全部 `DOING`；但 R2 報告、AMBP、audit、delta manifest 均已存在。建議將 T12～T16 標為 DONE／實際狀態，T17 保留 DOING 或 BLOCKED，直到 B-01／B-07 關閉。此為狀態一致性問題，不是 billed E2E 過度宣稱。
- **A-02｜`acceptance_ref` 錨點不存在：** `report/ambp-sources.json` 與 `bundle.json` 使用 `run/research-report.md#revision-2-official-responses-direct-route`，但 canonical 報告沒有這個標題／錨點。請改指實際存在的章節或完整檔案路徑。
- **A-03｜AC-010 措辭與 baseline／fallback 使用有張力：** AC-010 說既有 legacy router「僅被盤點」，但 WO-004 要跑 baseline A、WO-024 要測 rollback/fallback、D-AC-08／AC-049 要驗手動 fallback。建議改成「不由 direct install 新增或修改 Legacy proxy；僅盤點及在 Owner 明確路徑下作 baseline／fallback」。
- **A-04｜D-AC-10 的 `returned model` 假設：** D-AC-10 要求 requested/returned model 為 Standard，但 `C-IDENTITY-EVIDENCE`／AC-046 容許 `returned(可得)`。應明定上游 response 未回傳 model 欄位時的收據語義，避免把「欄位不存在」誤判為 Fast/Free，或無故判失敗。
- **A-05｜auth probe 可重播性：** `openai-go-auth-probe.json` 只有摘要欄位與狀態，沒有去識別化 raw response hash 或可重播命令紀錄；在不得保存 secret 下可接受為本地證據，但目前 repo 內無法獨立重算 200 結果。建議增加不含秘密的 request timestamp／URL／status／bytes／去識別化 body hash。

## 四、已核對通過的事實

- **官方 direct 事實：** D01～D05 raw SHA-256 均相符；D05 為 42 models，`deepseek-v4.1-flash` metadata 與報告一致：顯示名 `DeepSeek V4.1 Flash 1214`、canonical `deepseek/deepseek-v4.1-flash-1214`、context 1,000,000、output 384,000、text+image 輸入、tools、reasoning low/high/max、`system_updates=true`、`effort_updates=false`、`recommended_api="chat-completions"`、base URL `https://opencode.ai/inference/go/openai/v1`。報告正確區分「模型原生 chat-completions」與「Codex Responses 經官方 Gateway 轉譯」。
- **Auth preflight 邊界：** `/models`、`/usage` 為非計費 GET；本地 probe 記載 200、42 models、DeepSeek 存在、三個 usage window `ok`；未有任何 `/responses` completion 作為 E2E 證據。
- **AMBP 核心：** `ambp-sources.json` 為 46 REQ（35 + D-REQ-01..11）、61 AC（49 + D-AC-01..12）、24 WO；traceability 46 rows 完整且無懸空 AC／WO、tests/receipts 非空；DAG 無 cycle。`bundle-info` 回讀 digest 為 `4d7a941a…657cbd1`，六個 bundle members hash 均符合，`scope_state=HOLD` 正確。
- **秘密：** 指定檔案與 repo 的 `oc_sk_`、`sk-`、GitHub token、AWS key、literal Bearer 樣式掃描未發現 secret；auth probe 僅記存在性、bytes 與 response 狀態，未記憑證內容。目前 process 未設 `OPENCODE_API_KEY`，與報告所述需要受控 launcher／實機 qualification 一致。

## 五、最終意見

**方向與證據口徑正確：OpenCode Go 官方 Responses 直連是唯一正式目標，Legacy 僅 baseline A／手動 fallback；官方 metadata 與非計費 auth preflight 已補證，未過度宣稱計費 Responses E2E。** 但在 B-01～B-07 修正、重新產生一致的 source／bundle／trace／manifest／JIT 證據前，R2 仍應維持 **HOLD／BLOCKED**，不可宣告已完成最終驗證。計費 `/responses` smoke、Desktop／Hermes direct native E2E、真工具 oracle 與 A/B gain 仍全部是 NOT_RUN。
