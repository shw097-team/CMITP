# PACK04 · 施工、驗收與交付（cmitp-v0.1.0-ambp-research）

## 切片 DAG（投影原生 tasks.md，不另立清單）

| 任務 | 依賴 | 退出 |
|---|---|---|
| WO-001 |  | 雙宿主唯讀盤點：binary/version/user/CODEX_HOME/profile/override，遮罩敏感值；CLI 僅列獨立驗證路徑，不新增第三正式宿主。 |
| WO-002 |  | 現有 Go 路由盤點：canonical role→resolved provider/endpoint/auth 引用/代理依賴，含 host vs sandbox 判別與 loopback listener PID/path/hash/user/commandline。 |
| WO-003 | WO-001,WO-002 | 凍結原始配置摘要、遮罩差異與可回復備份；不備份 auth 值至公開區。 |
| WO-004 | WO-003 | 執行調校前真實工程基線與可得用量/耗時，作為 A/B 的 A。 |
| WO-005 |  | 隔離下載 DeepSeek v1.7.0 donor、保存 SHA-256、審查 script 與允許欄位，不執行。 |
| WO-006 | WO-001,WO-005 | 以目標 Codex 版本核對 catalog/profile schema、profile layer 與其他模型保留行為。 |
| WO-007 | WO-002,WO-005 | 核對 Go 有效模型 ID、identity、Reasoning/Context/Tools/Parallel/CodeMode/Image 能力。 |
| WO-008 | WO-006,WO-007 | 生成候選適配 Catalog；未證能力保守，不覆蓋其他模型。 |
| WO-009 | WO-008 | 生成 Native Profile 疊層工件，引用既有有效 provider 與自有 catalog。 |
| WO-010 | WO-005,WO-008,WO-009 | 建立版本鎖；正式發布不留必要版本/hash 空值，identity 無證據只能 DOCUMENTED_ALIAS。 |
| WO-011 | WO-003,WO-010 | 實作 inspect/plan 唯讀與遮罩差異，零寫入、零祕密；loopback listener trust preflight fail-closed。 |
| WO-012 | WO-011 | 實作最小 install：優先零接觸 provider、stage/validate/readback；衝突停手。 |
| WO-013 | WO-012 | 實作 doctor/rollback 與中斷/檔案鎖/外部修改衝突處理；測錯誤 listener/port 佔用/缺失與不明 loopback。 |
| WO-014 | WO-013 | 配置/安全/靜態 AC 與 sentinel secret、ACL、錯誤身分測試。 |
| WO-015 | WO-014 | CLI Native E2E：真實隔離工作區的模型、工具、錯誤、取消、resume。 |
| WO-016 | WO-014 | Desktop 本機 Codex Native E2E 真實任務 receipt。 |
| WO-017 | WO-015 | Hermes 實際 Codex 接線 Native E2E；不得以 CLI shell 結果替代。 |
| WO-018 | WO-015,WO-016,WO-017 | AES/CKRS/PA-ASES 必要能力回歸與其他模型回歸。 |
| WO-019 | WO-004,WO-018 | 預註冊分層交錯 A/B，計入全部失敗/重試/成本；至少一項可重現協作或效率增益且品質非劣。 |
| WO-020 | WO-013,WO-019 | 獨立安裝/升級/中斷/rollback/LKG 可回復驗收。 |
| WO-021 | WO-020 | 由既有 AES Assurance 執行正式驗收，不借宿主結果。 |
| WO-022 | WO-021 | Release Grant/LKG 與 H&C handoff；未過閘門不得 RELEASED。 |

## 驗收

- `AC-001`：產品識別正確，AES Tuned 僅 history，無 AES 核心依賴。
- `AC-002`：版本及官方供體來源/摘要可追溯。
- `AC-003`：Catalog JSON 合法且符合實際目標 Codex schema。
- `AC-004`：Native Profile 合法，profile layer 與 catalog 隔離行為已讀回。
- `AC-005`：Provider Model ID 為核定 Standard，實際 requested ID 可證，非 Fast/Free。
- `AC-006`：既有認證未被改寫或輸出。
- `AC-007`：Sandbox/Approval 政策未降低。
- `AC-008`：其他模型/既有 provider/session 未因安裝消失或退化。
- `AC-009`：未新增 CMITP 常駐 Runtime。
- `AC-010`：未新增 CMITP 模型代理服務；既有 legacy router 僅被盤點。
- `AC-011`：模型請求成功、路由正確並留下 Model Identity Receipt。
- `AC-012`：核定 Reasoning effort 在真實請求有效；未證等級不宣告。
- `AC-013`：多輪工具呼叫正常且 session 保持。
- `AC-014`：Native Apply Patch 正確修改目標工件並由 diff/oracle 驗證。
- `AC-015`：Native Code Mode 實際執行核定工具；不可只檢 catalog 欄位。
- `AC-016`：Parallel tools 真同回合呼叫、結果完整無遺漏；不可只檢 boolean。
- `AC-017`：工具錯誤正確回傳且不默默丟失。
- `AC-018`：取消、超時、中斷可處理且不留下未知效果。
- `AC-019`：Session Resume 保留核定 model/provider/effort 並可續做。
- `AC-020`：Compaction 後保留必要任務/安全約束，不因切換 selector 失敗。
- `AC-021`：Native Subagents 真實 parent→child 任務完成；不可只檢欄位。
- `AC-022`：GPT Desktop 真實本機 Codex 生效並成立 Native task receipt。
- `AC-023`：CLI Native Profile 在真實 CODEX_HOME 生效。
- `AC-024`：Hermes 實際 Codex 接線生效並成立獨立 receipt。
- `AC-025`：雙宿主使用同一 canonical 工件 digest，但各自有效配置讀回一致。
- `AC-026`：重複安裝冪等，無不必要重寫。
- `AC-027`：安裝失敗/中斷可清理或回復，狀態可辨識。
- `AC-028`：原始 LKG 配置可恢復。
- `AC-029`：外部/使用者後續修改不被 rollback 盲目覆蓋。
- `AC-030`：Doctor 正確辨識版本/schema/hash/provider/router/權限/秘密異常；區分 sandbox loopback 限制。
- `AC-031`：AES 必要能力無新增回歸。
- `AC-032`：CKRS 既有接入正常。
- `AC-033`：PA-ASES Blueprint/FDE 接入正常。
- `AC-034`：真實工程任務通過既定 Oracle。
- `AC-035`：Plan/log/backup/receipt/public repo 無 API key/Token 洩漏。
- `AC-036`：無未授權付費路由、Fast fallback 或 quota evasion。
- `AC-037`：調校前後配對可重現，所有嘗試/失敗/重試納入。
- `AC-038`：至少一項可重現協作或效率增益達預註冊門檻。
- `AC-039`：無不可接受的品質/精度/穩定度退化。
- `AC-040`：Release 工件、receipts、lock 與 digest 一致。
- `AC-041`：inspect 唯讀盤點零寫入、零秘密：Desktop/Hermes 真實 binary/version/user/CODEX_HOME/profile/override、canonical role→resolved provider/endpoint/auth 引用與代理依賴均留下 masked readback。
- `AC-042`：plan/preflight 在任何寫入前產生完整遮蔽 diff 與影響範圍；零寫入、零秘密，且 loopback trust 不合格即 fail-closed。
- `AC-043`：既有 OpenCode Go route/認證引用保留可用；未經授權不改 provider ID/endpoint/auth，不新增同義 provider；既有鏈路 readback 與 baseline 一致。
- `AC-044`：有效 Context/Compaction 契約有證據：候選 context 宣告、auto-compact 行為與壓縮後必要任務/安全約束保留均通過；不得超過已證有效上限。
- `AC-045`：非 CMITP 管理欄位（MCP、trusted projects、其他 providers/models、sandbox/approval、sessions、auth.json）以 baseline diff 證明未被改寫；無法證明即停手。
- `AC-046`：Model Identity Receipt 必要欄位完整：requested/canonical/documented/可得 returned、catalog digest、host/version、reasoning effort、時間、identity_status；缺任一必要欄位或狀態不明即 fail-closed。
- `AC-047`：既有 AES Assurance 已實際獨立執行並產生 receipt，綁定當前 subject bundle digest、Oracle 與 exact set；無 receipt 或自簽替代均不得通過。
- `AC-048`：Release gate 合取：全部必要 AC 通過、AES Assurance PASS、無 OPEN HOLD、lock/receipt/digest 一致；任一未過只能 CANDIDATE/HOLD/REJECTED，不得 RELEASED。
- `AC-049`：Loopback trust 負向測試：port 佔用、未預期 PID/executable/hash/user/commandline、非 127.0.0.1 綁定或不可見時 doctor/preflight 必須停手；不符時不得將 OpenAI auth 送往該 loopback，且 host/sandbox 視角分開報告。
- `D-AC-01`：Host/Provider Binding 缺任一必要欄位時不可生成可安裝 release。
- `D-AC-02`：錯誤 alias/Fast 請求被拒絕或阻止；Standard 路由與 identity 狀態可追溯。
- `D-AC-03`：Alias/版本漂移可觸發 doctor 警示與重資格化，舊 LKG 仍可回退。
- `D-AC-04`：檔案鎖、Stage/Apply/Readback 中斷與外部變更衝突注入皆可安全停手。
- `D-AC-05`：Sentinel secret 不出現在輸出/備份/公開證據；備份 ACL 限本人。
- `D-AC-06`：A/B 協定、原始有序資料、分層統計與預註冊門檻齊備；否則只可 no-gain candidate。
- `D-AC-07`：Donor/Codex/Provider 版本或 schema 改變不能靜默沿用舊 qualification。
- `D-AC-08`：既有 loopback router 的 listener 身分/執行檔 hash/使用者/命令列/綁定位址/port 所有權皆符合預期；錯誤、冒用、佔用或缺失時 fail-closed 且無 auth 外送。
