# CMITP Vercel Token Pass 第二供應 profile 施工結案報告（2026-12-29）

> 宣稱上限：**私人自用／私人夠用運行版**。CMITP 仍為 `NOT_RELEASED / CANDIDATE_HOLD`；本報告不宣稱 release、不宣稱 Native E2E、不宣稱 A/B 增益、不宣稱雙宿主全綠。所有「已證」只指對應證據檔中的實測；未跑即 HOLD，不以推論補位。

## 1. 白話摘要（做了什麼）
1. 修掉上一輪審計的三個 HIGH「假完成級」洞：TOML 引號／多行字串遮蔽、launch 子程序樹（含 timeout 與殘留孫程序）擊殺（Windows Job Object + 追蹤清理）、毀損 state 全面 fail-closed；另修 publish clone 契約、plan/profile 宣告面、provider/profile 不匹配 fail-closed、既有外來 profile 檔衝突 fail-closed。
2. 憑證收斂：Owner 密鑰目錄（含 `shw0968` Go key 與 Vercel 雙 key）ACL 收斂為僅本機 Owner 帳號；Vercel 兩把 key 合併到單一 `cmitp-keys.env`，舊檔移入 `archive-superseded-20261229/`；列明每把 key 來源與去向，不存放任何值。
3. 新增第二供應 profile（不建新管道、不進推理路徑）：`vercel-token-pass`（`base_url=https://ai-gateway.vercel.sh/codex/v1`、`wire_api=responses`、`env_key=AI_GATEWAY_API_KEY`）、profile 檔 `vercel-token-pass.config.toml`、派生 catalog `config/vercel-models.json`、`launch --provider vercel-token-pass` 憑證分離注入；預設 root 維持 `opencode-go`。
4. 隔離 `CODEX_HOME` 跑完 Q1–Q8 資格測試並依證據定版 catalog：Q1/Q2/Q5/Q6/Q7 PASS；Q3/Q4 FAIL→保守降級（`apply_patch_tool_type=null`、`tool_mode=null`）；Q8 上下文 PASS、429 窗撞牆未實測→人工確認降級。
5. 雙池額度預警：`doctor --quota` 讀 Go 三窗＋Vercel `/v1/credits`（僅監控 key），80% 告警、exit 10，查詢失敗 exit 3；`doctor --usage` 接釘版 ccusage 側車。
6. ccusage 釘版 v20.1.5（`tools/ccusage/`、`VERSION.json` 指紋、`DO_NOT_TRACK=1`、`--offline --json`），不替代推理供應；與 rollout `input_tokens` 加總交叉驗證一致。
7. 分流規則落 `CMITP/ROUTING.md`；403 模型範圍撞牆演練乾淨中止且 credits 不變；429 未實測如實降級。91 條 AC 以收據重標（50 PASS／41 HOLD），殘餘表 11 列含影響／觸發／負責工單／補償。推送＋fresh clone 讀回（含 clone 內 82/82 CLI 測試）後停止。

## 2. VT-01～VT-10 逐工單與證據
| 工單 | 結果 | 主要證據 |
|---|---|---|
| VT-01 | DONE：3 HIGH + 多項 MEDIUM 修復；新增 audit hardening 測試；82/82 CLI 測試綠（含 clone 內） | `report/r4/implementation/evidence/vercel-token-pass/cli-qualification-final.json`；`CMITP/scripts/cmitp.ps1`；`CMITP/tests/qualification/test_cmitp_cli.py`；`scripts/publish_implementation.py` |
| VT-02 | DONE（介面僅登記不施工）：ACL 僅 Owner、單一 key store、舊檔 archive、Go 基線雜湊一致；換 KEY 機械介面契約已登記 | `evidence/vercel-token-pass/key-inventory.json`；`evidence/vercel-token-pass/vt02-key-rotation-interface.md`；`evidence/vercel-token-pass/acl-evidence.json` |
| VT-03 | DONE（真實宿主寫入見殘餘）：profile 檔、catalog、`--provider`、憑證分離與負測；孤立宿主 doctor 綠；預設 opencode-go | `evidence/vercel-token-pass/dual-provider-doctor-isolated.json`；`evidence/vercel-token-pass/cli-qualification-final.json`；`CMITP/scripts/cmitp.ps1` |
| VT-04 | DONE：Q1 PASS、Q2 PASS、Q3 FAIL（降級）、Q4 FAIL（降級）、Q5 PASS、Q6 PASS、Q7 PASS、Q8 PASS_CONTEXT/WALL降級 | `qualification/vercel-2026-12-29/qualification-report.json`；`evidence/vercel-token-pass/qualification-report.json`；`qualification/vercel-2026-12-29/{runs,logs}/` |
| VT-05 | DONE：catalog 依證據定版；Desktop 分流判分支 B；context 1M 依方案暫存宣告並列殘餘 | `evidence/vercel-token-pass/vt05-catalog-finalization.json`；`CMITP/config/vercel-models.json` |
| VT-06 | DONE：雙池額度真讀回；80% 告警／exit 10；缺監控 key fail-closed；C4 假設落差如實登記 | `evidence/vercel-token-pass/vt06-quota-readback.json` |
| VT-07 | DONE：ccusage v20.1.5 釘版、telemetry off、offline JSON、token 交叉核對一致、doctor --usage rc0、attribution ledger | `evidence/vercel-token-pass/vt07-ccusage-evidence.json`；`tools/ccusage/VERSION.json` |
| VT-08 | DONE（429 未實測降級）：分流規則落地；403 範圍拒絕乾淨中止 credits 不變 | `CMITP/ROUTING.md`；`evidence/vercel-token-pass/vt08-wall-drill.json` |
| VT-09 | DONE（HOLD 保留）：91 AC 重標 50 PASS／41 HOLD；殘餘表 11 列；Hermes 真實 rollback 與 sandbox 模板狀態如實列出 | `evidence/vercel-token-pass/vt09-ac-relabel-91.json`；`evidence/vercel-token-pass/vt09-residual-table.tsv`；`report/r4/implementation/implementation-disposition.tsv` |
| VT-10 | DONE：commit＋push＋fresh clone 讀回（clone 自身 verify＋clone 內 82/82 測試）＋結案報告 | `evidence/vercel-token-pass/fresh-clone-readback.json`；本報告；git commit（見第 11 節） |
| REVIEW | Orca Codex 唯讀獨立審計（初版位元）有實際產出落盤；finding 由 Hermes 修補；最終位元 fresh-context 再審為殘餘 | `scratch/orca-lanes/vt-audit/AUDIT-REPORT.md`（scratch 排除版控，重點已摘錄於本報告與 disposition） |

## 3. Q1–Q8 原始數據摘要（門檻未放寬）
- **Q1 PASS**：隔離 `CODEX_HOME` base install rc0／doctor rc0；`codex exec --profile vercel-token-pass` 真實 shell 迴圈完成（`model_provider=vercel-token-pass`），253,394 tokens；內層 `codex exec` 阻塞於 stdin 已由 timeout 收斂非產品 CLI 缺陷。
- **Q2 PASS**：同回合 5 個平行 `exec_command` 全部執行，5 個輸出 5/5 正確；catalog 宣告 `supports_parallel_tool_calls=true`。
- **Q3 FAIL→降級**：`exec_command` 通（14 次，寫入 8,776 bytes）；`apply_patch` custom tool 未被 Codex 0.180 對此 provider 暴露（模型自述無該工具；catalog schema 只接受 `freeform`/null，`function` 被拒）。宣告 `apply_patch_tool_type=null`；需 freeform 編輯者留 Go 或用 shell 編輯。
- **Q4 FAIL→降級**：`tool_mode=code_mode_only` 無 `exec` tool（0 次）且收到 `ShellExecuteExW 1223` 變體臂錯誤。宣告 `tool_mode=null`；Code Mode 負載留 Go。
- **Q5 PASS**：low/high/max reasoning tokens 實測 21/22/58（分層可辨）；宣告保留 low/high/max。
- **Q6 PASS**：59 requests、max context 904,664 tokens、後半 cached/input 93.15%、cache miss 2/59；接近 900k 自動壓縮後續跑完成（`DONE-Q6-55`）；isolation child rc0。
- **Q7 PASS**：4 個 `spawn_agent` 平行子代理（read-only、不同檔）＋`wait_agent` 收回 4 tokens；0 個 429。
- **Q8 PASS_CONTEXT_WALL_DEGRADED**：256k/512k 針尖回憶皆正確（286,251→537,421 input tokens）；5h 窗 429 撞牆未自然觸發（Vercel 窗用量極低，未故意燒）→人工確認降級；context 宣告 1,048,576 依方案 §4.4 附條件，1M 飽和未測列殘餘。

### catalog 最終宣告對照
| 欄位 | 初版 | 定版 | 依據 |
|---|---|---|---|
| supports_parallel_tool_calls | false | true | Q2 PASS |
| apply_patch_tool_type | function（schema 拒絕）→ null | null | Q3 FAIL（降級） |
| tool_mode | code_mode_only | null | Q4 FAIL（降級） |
| supported_reasoning_levels | low/high/max | low/high/max | Q5 PASS |
| context_window | 1,048,576 | 1,048,576（附條件） | 方案 §4.4＋Q8 256k/512k PASS；1M 飽和列殘餘 |
| auto_compact_token_limit | 900,000 | 900,000 | Q6 實測近 900k 壓縮續跑 |

## 4. Desktop 分流判定與宿主狀態（雙房對帳後邊界）
- **判定：分支 B（降級並列殘餘）**。理由：Desktop Codex 真宿主運行中（quiesce 紀律禁中斷 Owner session）；無已驗證 Desktop session-list 切換 API；Go 切換已生效不得回滾。落地：Desktop 預設維持 `opencode-go`；Vercel 只供 CLI／Hermes lane 新 session 以 `codex exec --profile vercel-token-pass`＋`cmitp.ps1 launch --provider vercel-token-pass` 選用。
- **Desktop 真宿主寫入**：未執行（殘餘 R-04）。現行 Desktop 安裝（舊 lock）對新產品 lock 會 drift；待安靜窗口交易式 `install --host desktop` 收斂；本次不中斷 Owner session。
- **Hermes 真宿主綁定**：未於本 session 重寫（殘餘 R-05）。看門員金鑰檔已指 shw0968；新的 lock 經既有看門員自我重啟路徑套用；本次未觸發自我重啟以免中斷正在進行的對話。
- **Orca 驗證 lane**：初版位元獨立審計報告有實際落盤（`scratch/orca-lanes/vt-audit/AUDIT-REPORT.md`），非空轉；其 finding 已修，並新增 red→green 測試；最終位元 fresh-context 再審仍列 R-10 未完成。

## 5. 雙池額度讀回與成本
- **Vercel Token Pass**（即時）：`granted=5`、`remaining=4.936290062`、`total_used=0.063709938` USD、`resets_at=2027-01-28T08:00:00Z`；1h 窗 `limit=1`、`used=0.063709938`。來源：`/v1/credits`（監控標準 key，唯讀）。推理 key 實測也可讀 200（方案 C4 假設落差，已登錄 R-06；產品只用監控 key 讀額度並以負測隔離）。
- **Go 三窗**（即時）：rolling 15%（reset 2026-12-29T08:49:47Z）、weekly 6%（reset 2027-01-04T00:00:00Z）、monthly 53%（reset 2027-01-23T12:01:04Z）。來源：`/go/v1/usage`（需自有 UA）。
- **ccusage Q6 估算**：`costUSD=0.27455364`、inputTokens=1,796,647、cacheReadTokens=23,865,600、outputTokens=3,497、reasoning=814、totalTokens=25,665,744。
- **實際 Token Pass credit 扣除**（含所有失敗臂與探測）：`$0.063709938`；無購買、無訂閱變更、無充值；Go 帳面為方案比例非發票金額。完整記錄：`evidence/vercel-token-pass/vt-cost-record.json`。

## 6. 雙房對帳（Owner 追加）
- **切換時序**：另一施工房於 11:32–11:51 把 Codex 由官方管道切到 OpenCode Go（Owner 已以新 KEY 實證）；本票不重複切換、不回滾。
- **基線重對帳（VT-02）**：以 11:51 切換後狀態為基線；現行 HKCU `OPENCODE_API_KEY` 與 `shw0968` 檔僅比對雜湊，結果**一致（true）**；本票未覆蓋 Go key（版本軌跡未寫入該檔），僅把整個 API KEY 目錄 ACL 收斂、並新建 `cmitp-keys.env` 收斂 Vercel 雙 key；舊 Vercel 檔 archive 不刪。
- **衝突收斂證據**：`~/.codex/config.toml` root `model_provider=opencode-go` 與 `[profiles.cmitp-direct]` 未動；`cmitp.ps1` 預設 provider 保持 `opencode-go`；`default_provider_unchanged_opencode_go` doctor check PASS；Vercel 以額外 profile 與 `--provider` 並存、不經推理路由；Desktop 真宿主寫入依 quiesce 規矩延期並於殘餘 R-04/R-05 明列，不寫成完成。`scratch/test_toml_helpers*.ps1` 臨時檔已清除；`scratch/` 整體為 gitignored 排除區（審計/qualification 工作目錄不入版控）。

## 7. 憑證、ACL 與未來換 KEY 介面
- 密鑰目錄 ACL 已 `icacls /inheritance:r` 收斂為僅 Owner 帳號（檔案與子目錄逐項 ACE 證據：`evidence/vercel-token-pass/acl-evidence.json`）。
- 單一來源：`cmitp-keys.env`（`AI_GATEWAY_API_KEY` 推理專用 key；`VERCEL_GATEWAY_MONITOR_KEY` 監控 key，永不推理；環境以 `CMITP_KEYSTORE_FILE` 指定）。Go key 來源仍為 `shw0968` key 檔＋使用者環境變數（Owner launcher 邊界）。
- 換 KEY 快捷 GUI（tkinter）**本票不做**；VT-02 僅登記機械介面契約於 `evidence/vercel-token-pass/vt02-key-rotation-interface.md`：給 KEY 檔路徑→備份→寫入→實測→失敗切回→回報成功/失敗，全程不回顯 key 值，後續 GUI 與 agent 共用同一核心。本次不新增換 KEY 程式或 GUI。

## 8. 殘餘與 HOLD（11 列，完整表見 `evidence/vercel-token-pass/vt09-residual-table.tsv`）
| ID | 殘餘 | 影響 | 觸發 | 負責工單 | 補償 |
|---|---|---|---|---|---|
| R-01 | Q3 無 freeform apply_patch | Vercel 編輯工具較少 | 需 apply_patch 的 session | VT-05/VT-08 | 宣告 null；留 Go 或用 shell 編輯 |
| R-02 | Q4 無 code_mode_only exec | Code Mode 不能在 Vercel | Code Mode 任務 | VT-05/VT-08 | 留 Go（Go probe PASS） |
| R-03 | Q8 429 窗撞牆未實測 | 429/Retry-After 行為未驗 | 真實 5h 窗耗盡 | VT-06/VT-08 | 80% 告警＋resets_at；人工確認；不自動買 |
| R-04 | Desktop 真宿主未寫入 | Desktop 仍 Go-only、doctor drift | 安靜窗口 | VT-03/VT-05/VT-09 | 分支 B：Vercel 只 CLI/Hermes lane |
| R-05 | Hermes 真宿主綁定未重寫 | Hermes host 尚未套新 lock | 下次自我重啟 | VT-03/VT-09 | 看門員 key 已指 shw0968；經自我重啟路徑套用 |
| R-06 | 推理 key 可讀 /v1/credits（200） | 分離靠政策非伺服端 | 誤用/外洩 | VT-02/VT-06 | 只用監控 key 讀；等值 fail-closed；balance=0；推理 key 模型範圍 403 |
| R-07 | 孫程序環境隔離 UNVERIFIED_PENDING | 直系子程序 key 可能被孫程序繼承 | 長駐 detached 子程序 | VT-01/VT-04/VT-09 | 環境最小化＋launch 子樹清理（Job Object 實測）；仍列 HOLD |
| R-08 | Q 臂用 danger-full-access（隔離暫存） | 不宣稱 sandbox 隔離 | 安全宣稱 | VT-04/VT-09 | 僅暫存目錄；不升格為 Native E2E |
| R-09 | 1M context 飽和未測 | 近 1M 可能截斷 | 超長任務 | VT-04/VT-05 | 900k auto-compact 實測；1M 僅方案暫存宣告 |
| R-10 | 最終位元 fresh-context 再審未做 | 最終位元獨立保證未完成 | 驗收/發布 | VT-09/VT-10 | R4-AC-30 留 HOLD；本地 82/82＋scan＋manifest |
| R-11 | 產品仍 NOT_RELEASED / HOLD | 不可宣稱發布 | 對外宣稱 | VT-09/VT-10 | 宣稱上限私人運行版；不升格 |

## 9. 放掉的東西最壞會怎樣（誠實揭露）
- Q3/Q4 降級：Vercel lane 沒有原生 apply_patch 與 code_mode_only；最壞是某些自動編輯/Code Mode 任務需回 Go，不會壞資料；catalog 已保守宣告避免超標。
- Q8 429 未實測：最壞是窗真的撞牆時行為與文件預期不同；有 80% 告警、resets_at 可讀、人工確認與新 session 切回 Go 作補償，不會自動購買真錢。
- 推理 key 可讀 credits（C4 落差）：最壞是取得餘額元資料（唯讀），不能拿去做非 Token Pass 推理（403 演練證實）且 balance=0 無真錢 fallback；若 key 洩漏仍須輪替（未來 GUI/介面即為此）。
- 孫程序環境隔離未完全證實：最壞是 detached 孫程序繼承 key 留在環境；launch 已用 Job Object 終止子樹，仍列 HOLD 待安全審查。
- Desktop/Hermes 真宿主尚未套新 lock：最壞是宿主暫時仍用舊安裝，doctor 對新產品會 drift；預設仍 Go 可正常用，待安靜窗口/看門員自我重啟收斂，未寫成完成。
- 1M context 未飽和：最壞是近 1M 任務截斷或失敗；900k 壓縮已實測，不把 1M 當性能承諾。

## 10. 驗證與掃描
- CLI 測試：82/82 PASS（本機 `cli-qualification-final.json`；fresh clone 內同套 82/82）。
- secret/PII 掃描：`exact_credential_hits=0`、`pattern_hits=0`、`active_pii_hits=0`、`ok=true`（511 files / ~40.6 MB；R3 不可變原始 HTML 的公開 vendor client-id 常數 3 筆分類為 `PUBLIC_VENDOR_CONSTANT` 不計入）。報告：`evidence/vercel-token-pass/secret-pii-scan.json`。
- 未跑（誠實列）：真實 1M 飽和、真實 429 視窗撞牆、Desktop 真宿主交易式寫入、Hermes 看門員自我重啟、最終位元 fresh-context 再審、Native E2E 與 A/B增益（產品非 release）。

## 11. 結案狀態與停點
- 已完成 Owner 本票 VT-01～VT-10 全量可施工範圍與證據落盤；全量可跑測試綠；推送後 fresh clone 讀回一致（見 `evidence/vercel-token-pass/fresh-clone-readback.json`）。
- fresh clone 讀回（2026-12-29）：最終 HEAD commit `eb5663d113316a027462d073aafe7d6003d86796`；`ok=true`；clone head 與 local/remote 一致；clone clean=true；clone 內 `build_cmitp_lock.py` 可重現（lock_reproduces=true）；clone 內 manifest verify 495/495 全綠；clone 內 CLI 測試 82/82 PASS（exit 0）。證據：`evidence/vercel-token-pass/fresh-clone-readback-final.json`（前一個技術 commit `5af1e5e9f788b71fc06e33e537b2221ee41bc6d3` 的 readback 為 `fresh-clone-readback.json`，manifest 494/494）。
- 停點＝本票結案；下一階段（含換 KEY GUI）待 Owner 授權。AES 帳本保持 `LOCAL_TEST_ENV_ONLY`、`host_authenticity_verified=false`，未更動 AES 本體。

## 12. Owner 接受入帳與常設條件授權（2026-12-29，一次按壓、兩筆帳；不重開不重做）
### 12.1 Owner 接受入帳
- 帳目：`owner-acceptance.json`（entry `OWNER-ACCEPT-20261229-VTP`）；兩筆帳帳本 `owner-ledger.tsv` 第 1 列；日期 **2026-12-29**。
- 接受內容：VT-01～VT-10 全 DONE、82/82 測試、上推 `shw097-team/CMITP` 最終 commit `eb5663d113316a027462d073aafe7d6003d86796` fresh clone 讀回全綠、Q3/Q4 降級宣告、宣稱上限維持私人運行版／`NOT_RELEASED` 不變。
- 殘餘 11 列照帳（`evidence/vercel-token-pass/vt09-residual-table.tsv` 未改列）；`implementation-disposition.tsv` 91 列保留（50 PASS／41 HOLD），僅在 AC-024／R4-AC-30 note 同步接受入帳與常設授權引用，狀態不升格。

### 12.2 常設條件授權（真宿主綁定 R-04／R-05）
- 授權正本：`standing-authorization.json`（`OWNER-AUTH-20261229-HOST-BINDING-R04-R05`）；Owner 授權引用：2026-12-29「結案定案＋常設條件授權」訊息；帳本第 2 列在 `owner-ledger.tsv`。
- 政策包常設區：`policy/HOST-BINDING-STANDING-POLICY.md`（含範圍釘死、確定性查核、順序、到期兜底、關閉條件）。
- Accepted lock digest：`d2428ea4928f085fca64f075b634e497f2e3d54b45639dc96cbe6ff64f1c1166`（`CMITP/cmitp.lock.json` sha256；與 accepted commit 一致）。任何 lock 內容變更／預設 provider 變更／對外動作自動回升 Owner；不修改 lock 內容、不切換預設 provider、不建換 KEY GUI、不支出真金。
- 確定性觸發：lock digest 相符 ＋ 宿主 root `model_provider=opencode-go` ＋ Hermes 無 active session entries 且相關狀態檔閒置 ≥600 秒 ＋ Desktop 零 `codex.exe` 進程；條件不成立即排隊，永不中斷任何進行中 session、不升級。
- 順序：Hermes 看門員自我重啟先行（canary）→ 醒來 `doctor --host hermes` rc0＋真任務驗證（`codex exec` 回 `HERMES_BINDING_OK`）→ Desktop 交易式 install（備份→寫入→`doctor --host desktop`→失敗自動 `rollback --to-lkg`）。
- 到期兜底：自 2026-12-29 起 3 天，deadline `2027-01-01T23:59:59+08:00`；到期仍無安靜窗口由 tick 主動呈報 Owner 一次（只報事件與選項：維持等待／Owner 指定窗口／調整撤銷授權）。
- 落地自動化：`standing/standing_host_gate.py`（gate）、`standing/standing_host_tick.py`（Hermes cron no_agent 每 10 分鐘）、`standing/standing_host_apply.py`（detached apply）；本機狀態 `%LOCALAPPDATA%/CMITP/standing/state.json`；本機路徑 `%LOCALAPPDATA%/CMITP/standing/local-paths.json`（repo 內無 key 值、無使用者絕對路徑）。本機看門員已加 `-SkipPostStage5` 與 lock-aware idempotent skip，供 standing 模式使用（備份 `watchdog.ps1.pre-standing-20261229.bak`）。
- 初始安靜窗口查核（2026-12-29）：`evidence/vercel-token-pass/standing-initial-gate.json` — `gate=WAIT`，lock_match=true，provider 無漂移，`hermes_quiet=false`（進行中回合／狀態檔新鮮），`desktop_quiet=false`（2 個 codex.exe 進程；LOOP-tail=0）。未做任何宿主寫入，排隊等安靜窗口。
- 獨立唯讀稽核（2 lanes）與硬化：修掉 worker recheck 自我死鎖（改 `ignore_applying=True` 重算）、加入 `state.lock` 單寫者鎖＋合併式狀態寫回、1800 秒 stale applying 重排、程序探測／設定檔／active_sessions／到期解析全部 fail-closed、Desktop 新增 LOOP-tail 進程檢查、apply 保留 `HERMES_HOME`、文件 stale commit/494→495 修正並補 `fresh-clone-readback-final.json`（eb5663d，495/495）。
- 關閉條件：只有 Hermes 與 Desktop 兩宿主都套用 accepted lock 且 doctor 全綠，才關閉 R-04／R-05。之前宣稱維持「CLI/Hermes lane 可用、Desktop Go-only」；drift 為已知殘餘，不得誤讀為故障。
- 本授權不含：lock 內容變更、預設 provider 切換、換 KEY GUI 施工、真金支出、對外發布宣稱升格。停等安靜窗口觸發，不主動中斷任何 session。

