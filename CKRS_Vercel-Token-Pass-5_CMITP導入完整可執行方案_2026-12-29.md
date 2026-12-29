# CKRS：Vercel Token Pass $5 導入 CMITP 完整可執行方案

- 日期：2026-12-29；Owner 裁決：採用 Vercel Token Pass $5（2026-12-29 10:44）
- 方法：CKRS thin post-hoc。三線平行探索（Token Pass 官方條款／近 2 週開源輪子／1214 第三方供應實測），合計 searches 30+、官方頁與 GitHub 原件直接讀取；本地對照 CMITP 鑑定（2026-12-28）、供應排行（2026-12-29）、AES／L1~L3 現況記憶。資料窗 2026-12-01 後。
- 研究 only：未購買、未註冊、未登入 Owner 帳號、未改 PC 設定。訂閱與建 key 是 Owner 動作，步驟在 §6，Owner 只需動手約 5 下。

---

## 一、白話裁決（結論先行）

1. **形狀定版：不裝新管道，CMITP 加第二供應 profile。** Vercel 有官方 Codex 專用端點（`https://ai-gateway.vercel.sh/codex/v1`，Responses API），與現行 OpenCode Go 官方直連同形狀。CMITP 現有管理面（設定／profile／doctor／憑證注入／交易式 install-rollback）直接擴充，不建 router、不進推理路徑、不引入 CC Switch 這類第二寫入者。
2. **$5 買到的是每月 $50 非高峰等值的 1214**（10 倍），全天非高峰計價、無週上限（官方只列月額度＋5 小時窗）、1214 可釘版（`deepseek/deepseek-v4.1-flash-1214`）、Wafer 供應、ZDR。標題的 $100 是高峰價換算或全花 GLM 5.3 的上限，不是 1214 的量——先講清，免得期待落差。
3. **真正的節奏約束是 5 小時窗：月額度 20%，換算 1214 每窗最多燒 $10 等值。** 你在 Go 很少打到 5 小時上限（Go 窗約 $20 計額），Vercel 窗只有一半，AES 長工作流爆發時可能先撞 Vercel 窗。所以分流不是「白天全壓 Vercel」，是「白天新 session 先燒 Vercel、窗快滿時新 session 回 Go、進行中的工作流永不中途換供應」（中途換＝快取歸零）。
4. **兩把 key，缺一不可，且用途不可混：** 推理只用 Token Pass 專用 key（建 key 時開 Restrict to Token Pass only，撞牆回 429/403 乾淨停、絕不 fallback 真金）；額度監控另備一把標準 key 只讀用量端點、永不用於推理（專用 key 讀不到額度 API，實測回 403）。**絕不盲跑 `vercel ai-gateway setup --agent codex`**——它預設建標準 key（撞牆自動真金計費）還會改寫 `~/.codex/config.toml` 預設 provider，兩個坑一起踩。
5. **上線前必過資格測試，快取是命門。** 社群實測（2026-12-21，vercel/ai #26561）Token Pass prompt cache 會間歇性整段 miss；Codex→Vercel→Wafer→1214 這條路徑的長工作流快取命中率、freeform patch／Code Mode custom tools 是否透傳，公開資料**無直接實測**。Command GOAT 3.8% 快取崩壞就是前車之鑑：規格表看不出來，長工作流真跑才以額度暴燒現形。資格測試不過，Vercel 降級為短／中任務池，長工作流留 Go（Codex 快取旁證 94%），$5 仍划算但分流形狀不同——這由測試證據決定，不丟回 Owner 裁決。
6. **開源輪子只導入一件：ccusage**（唯讀側車量用量與快取）。CC Switch（164k stars、社群標準切換器）明確不導入：第二寫入者＋key 明文進設定檔＋自帶本機路由，三樣正面衝撞 CMITP 唯一管理面與憑證收斂。其餘逐項裁決在 §5。
7. **時機：Owner 訂閱與建 key 現在就能做（不碰 PC 設定）；CMITP 施工排在安靜窗口。** CMITP 管 Codex 設定與憑證，軌一主票與 AES P1 續跑正吃現行直連線；施工前確認目標宿主安靜（quiesce），資格測試全程在隔離 CODEX_HOME 跑，不抽施工中的地基。

## 二、交叉比對：你的現況 × Token Pass × CMITP × AES／L1~L3

### 2.1 用量現況對照

| 項目 | 現況 | Token Pass $5 加入後 |
|---|---|---|
| 燒量 | Go $100 計額 3–5 天用完（週燒約 $140–233 計額口徑），白天晚上都跑，週上限綁定、5 小時窗少撞 | 新增 $50/月非高峰等值、無週上限的池；白天高峰（TW 09–12、14–18，Go 扣額加倍）先燒 Vercel，每美元用量約 Go 兩倍 |
| 主力形狀 | Codex＋AES 長工作流、多子代理、長 context | 快取命中率決定實際價值；資格測試量 miss 頻率，不只平均 |
| 第二席 | Claude Code 經 Go 跑 1214，1214 硬門（53 列全 deepseek-v4.1-flash） | **不動。** 第二席不切 Vercel、不共用 Token Pass 池（池是全 team 共用，第二席進來會跟主席搶 5 小時窗） |
| 第三席 | OpenCode 備援（L1~L3 已結案，故障注入 42.8 秒接手） | 不動；OpenCode 接 Vercel 有 base URL 組錯 404 的社群案例，備援席不加新變數 |

### 2.2 CMITP 現況對照（2026-12-28 鑑定口徑）

- 已在真機跑：Desktop＋Hermes 雙入口 official_direct（opencode-go、`https://opencode.ai/inference/go/openai/v1`、wire_api=responses、env_key=OPENCODE_API_KEY），六項能力實測 PASS（平行工具／Code Mode／子代理／Compaction／圖片／長 context 97,766 tokens 針尖；1M 飽和未驗）。44 PASS／47 HOLD 與 NOT_RELEASED 是凍結標籤，非即時進度。
- 本方案＝已定案 v0.2「憑證與額度生命週期」的自然擴充：第二供應 profile＋雙池額度預警＋憑證收斂一次做。**不做**換 KEY 路由／多 KEY 輪換 proxy（已裁決不成立；Vercel 條款亦明禁多 team 拼額度）。
- 動工前置（假完成級，先修）：①引號 TOML key 繞 regex guard ②launch 600s timeout 殺不掉程序樹 ③publish manifest 驗錯對象；另 corrupt state fail-closed、doctor `no_raw_secret_backup` 真查、密鑰檔 ACL 收緊（現況 BUILTIN\Users 可讀、Authenticated Users 可改，是全艦隊最實在的暴露面——新 key 進來前必須先收）。
- Desktop profile 切換面未證：CLI 有 `--profile`（疊加 `~/.codex/<name>.config.toml`），Desktop 無官方切換面且手動換 provider 可能讓舊 session 從清單消失（Vercel 官方文件明載，CLI setup 會複製 session）。→ 設計成證據分支（§4.3），不賭。

### 2.3 AES／L1~L3 接口邊界

- AES 唯一控制面不動；本方案只動 CMITP（供應接入層），不碰 AES 本體、帳本、判定。AES P1 HOLD 續跑與軌一主票施工中 → CMITP 改設定施工排安靜窗口，資格測試隔離跑。
- L1~L3 簡易版已結案 Owner 接受（T00–T11、TEST_ENV_ONLY、公開 repo 已推）。三席編制不變：第一席 Codex+AES（新增 Vercel profile 選項）、第二席 Claude Code 經 Go（硬門不動）、第三席 OpenCode 備援（不動）。L2 派工標籤加一欄供應商標記即可（投影層，刪掉零真相損失），不建新真相源。
- 宣稱上限維持私人運行版／TEST_ENV_ONLY；不追求產品發布門。

## 三、架構形狀（定版）

```
                        ┌─ profile: opencode-go（現行預設，晚上/週末/第二席同池）
Codex（Desktop/CLI/     │
 Hermes lane）─ CMITP ──┤
   設定/profile/doctor/  └─ profile: vercel-token-pass（白天新 session）
   憑證注入（不進推理路徑）        │
                                  ├─ 推理：專用 key（Restrict to Token Pass only）
                                  │        → ai-gateway.vercel.sh/codex/v1 → Wafer → 1214 釘版
                                  └─ 監控：標準 key（唯讀，doctor 專用，永不推理）
                                           → GET /v1/credits（餘額/5h窗/重置時間）
```

原則：供應選擇以 **session／工作流為單位**（啟動時定，中途不換）；CMITP 啟動時記錄 session 供應商歸屬（ccusage 事後拆不出供應商，記帳靠 CMITP 自己記）；撞牆處置是「新 session 換池」，不是「進行中 session 換供應」。

## 四、設定內容（施工照此，資格測試後微調宣告）

### 4.1 base `config.toml` 新增 provider（雙 provider 並列，預設不變）

```toml
# 預設維持現行，不改
model_provider = "opencode-go"
model = "deepseek-v4.1-flash"

[model_providers.vercel-token-pass]
name = "Vercel Token Pass"
base_url = "https://ai-gateway.vercel.sh/codex/v1"
env_key = "AI_GATEWAY_API_KEY"   # 值＝Token Pass 專用 key，經 CMITP 憑證收斂注入，不落檔
wire_api = "responses"
# 不設 supports_websockets（官方明載 open-weight 模型須移除此項）
# 不設 model_catalog_url 全量目錄（570 列含不可用 fast variant，宣告≠可用）；用本地 catalog
```

### 4.2 CLI profile 檔 `~/.codex/vercel-token-pass.config.toml`（只放 top-level key，不賭 profile 內 provider 表）

```toml
model_provider = "vercel-token-pass"
model = "deepseek/deepseek-v4.1-flash-1214"
model_catalog_json = "<CMITP 管理的 catalog 路徑>"
model_reasoning_effort = "high"
```

啟動：`codex --profile vercel-token-pass`。舊 `[profiles.*]` 寫法 0.134.0 起不讀，禁用。

### 4.3 Desktop 分流（證據分支，資格測試決定）

- 分支 A（session 清單切換後完整可見）：CMITP 新增交易式 `switch-provider`（改 base 的 model_provider/model/catalog 三欄、LKG 備份、一鍵切回），白天切 Vercel、晚上切回 Go，切換只在無進行中 session 時做。
- 分支 B（session 消失或不可靠）：Desktop 留 Go 不動；Vercel 只供 CLI／Hermes lane 的新 session（AES 長工作流多為此形狀，照樣卸掉 Go 白天壓力）。不建雙 CODEX_HOME（會分裂 session／plugin／AES 狀態）。

### 4.4 catalog 條目（由現行 CMITP DeepSeek 條目衍生，宣告分段開啟）

- `slug` 逐字 `deepseek/deepseek-v4.1-flash-1214`（與 model 一致）；context_window 1,048,576（宣告值，資格測試驗 256k/512k 實際可用，1M 飽和不作首輪門檻）。
- `supports_parallel_tool_calls`：資格測試 Q2 過才 true（欄位名是 supports 複數形）。
- freeform `apply_patch`／`tool_mode=code_mode_only`：Q3/Q4 分段驗，過一段開一段；未驗前 catalog 保守宣告，寧可少手腳不可假宣告（catalog 缺必填欄位整份解析失敗，施工須以現行條目為母版改 slug，不手寫新檔）。
- reasoning levels low/high/max：Q5 驗分層生效（reasoning tokens／延遲隨 effort 變）才全宣告；被靜默忽略就只宣告實際生效檔。

### 4.5 憑證

- 專用 key → 使用者環境變數 `AI_GATEWAY_API_KEY`（比照 OPENCODE_API_KEY 修復路徑，Desktop 直開也吃得到）；監控標準 key → `VERCEL_GATEWAY_MONITOR_KEY`，只供 doctor 讀 `/v1/credits`，程式碼層面禁止作 provider env_key（負測驗證）。
- 兩把 key 來源收斂進 CMITP 單一密鑰檔（ACL 先收緊至僅本人）；換 key 一鍵化含 doctor 驗證＋舊值失效確認，全程不回顯值。
- auth helper（`[model_providers.<id>.auth]` command）列實驗臂：隔離實測雙入口通才提案轉正，不阻塞主線（不可與 env_key 併用）。

## 五、近 2 週開源輪子逐項裁決（2026-12-15～29 熱度）

| 工具 | 熱度 | 裁決 | 理由 |
|---|---|---|---|
| ccusage（ccusage/ccusage） | 20,082 stars、MIT、持續更新 | **導入**（唯讀側車） | 社群標準用量量測，分開統計 cache read/creation；CMITP doctor 子程序呼叫釘版、`DO_NOT_TRACK=1 --offline --json`。限制：算本機 log 估算成本、看不到訂閱餘額、拆不出供應商——額度真相靠供應商 API，歸屬靠 CMITP 啟動記錄 |
| CC Switch（farion1231/cc-switch） | 164,702 stars、日更、教學密度最高 | **不導入**，只借鑑 preset 形狀 | 第二寫入者改同一份 config.toml 使 doctor 失效；key 明文 `experimental_bearer_token` 進設定檔（官方 discouraged）；自帶本機路由 proxy＋WebDAV/S3 同步擴大秘密面；近期版還在修切換弄丟對話事故 |
| Usage Monitor | 22 stars、覆蓋 Go 額度 API | 不導入，借鑑 `check` exit-code 與警報形狀 | 要讀 auth.json／credentials 並保管各家 key＝CMITP 外第二憑證保管者，信任等級不足 |
| Go Usage Pin（OpenCode 插件） | 1 star、2026-12-24 v1.1.2 | 不進 CMITP；第三席可選裝 | 綁 OpenCode Desktop 與實驗端點；其讀法（實驗用量端點、app-server rateLimits）值得 CMITP 額度預警借鑑，插件本身不作依賴 |
| Tokazer／Token Larper | 1 star 級、出生一週 | 不導入 | ccusage 的 GUI 皮；CMITP 需要 JSON 不是儀表板 |
| 快取保全工具 | 無此品類 | 不導入（無輪子可買） | 社群共識＝機制理解＋欄位量測：session 單位切換保 prefix、ccusage 量 cache read、資格測試對照 Go 基線 |

## 六、Owner 前置動作（只需這幾下，其餘全自動）

1. Vercel 帳號（Hobby 即可）→ AI Gateway → Token Pass tab → 訂閱 Token Pass $5（注意：不要選 Plus、不要 Holiday Bundle 的 Pro 組合；價格不含稅、自動月續訂、取消不退當期）。
2. 建推理 key：AI Gateway → API Keys → Create → Advanced Configuration 開 **Restrict to Token Pass only**（或 CLI `npx vercel@latest ai-gateway api-keys create --name cmitp-codex --token-pass --scope <team-slug>`）。**不要**跑 `ai-gateway setup --agent codex`。
3. 建監控 key：同處再建一把標準 key（不開 restrict），命名如 `cmitp-monitor-readonly`。不要給它充值 AI Gateway credits（餘額為零時即使誤用也燒不了真金——雙保險）。
4. 兩把 key 交給 CMITP 施工 session 的憑證收斂流程注入（貼入施工 session 指定的安全位置，不進聊天紀錄、不進 repo）。
5. 施工完成後 accept/reject 結案報告。就這樣，沒有第 6 下。

## 七、CMITP 升級工單清單（編號＋路徑＋停點＋驗收方式）

對象根目錄：`C:\Projects\Agent_Workspace\CMITP_Workspace`（HANDOFF.md 末節為現況口徑）。施工前確認 Codex 目標宿主安靜（quiesce），不得中斷 Owner 運行中 session；資格測試（VT-04）在隔離 CODEX_HOME。

| 工單 | 做什麼 | 路徑 | 停點 | 驗收方式 |
|---|---|---|---|---|
| VT-01 | 修 3 HIGH＋2 MEDIUM：引號 TOML guard、launch timeout 程序樹終止（taskkill /T 或 Job Object）、fresh-clone 驗證對象、corrupt state fail-closed、doctor no_raw_secret_backup 真查 | CMITP_Workspace\CMITP\cmitp.ps1 及測試 | 每項負測先紅後綠 | 負測：引號寫法非直連設定被攔、timeout 後無殘留程序持 key、clone 驗證指向 clone 本體 |
| VT-02 | 密鑰檔 ACL 收緊至僅本人＋全艦隊 KEY 來源盤點（含第二席 wrapper）收斂單一來源 | CMITP_Workspace 密鑰檔與父目錄 | ACL 讀回僅本人 | icacls 讀回證據；盤點表列明每把 key 來源與去向，不回顯值 |
| VT-03 | 新增 vercel-token-pass provider＋CLI profile 檔＋catalog 衍生條目（保守宣告版）＋雙 key 注入（推理/監控分離，監控 key 禁作 provider 負測） | %USERPROFILE%\.codex\config.toml、vercel-token-pass.config.toml、CMITP catalog | doctor 雙 provider 綠、預設仍 opencode-go | doctor 讀回；git/檔案掃描無 key 值；監控 key 誤用負測被攔 |
| VT-04 | 資格測試 Q1–Q8（§八），隔離 CODEX_HOME，專用 key | CMITP_Workspace\qualification\vercel-2026-12-29\ | 報告落盤，逐項 PASS/FAIL＋原始數據 | 見 §八門檻；FAIL 項觸發對應降級分支，不宣稱未驗能力 |
| VT-05 | 依 VT-04 結果定版 catalog 宣告（平行工具/freeform/Code Mode/reasoning 分段開啟）＋Desktop 分流分支 A/B 實測與落地 | 同 VT-03 路徑 | 宣告與實測一致 | catalog 宣告逐欄對 VT-04 證據；分支 A 須 session 清單切換前後對照證據 |
| VT-06 | 雙池額度預警：doctor 加 Go 三窗＋Vercel /v1/credits（監控 key）查詢，門檻告警（窗 80%/月 80%），exit-code 契約借鑑 Usage Monitor 形狀 | cmitp.ps1 doctor | 唯讀查詢雙池綠 | 真帳戶讀回百分比與重置時間；專用 key 讀 credits 回 403 的負測記錄在案 |
| VT-07 | ccusage 釘版導入唯讀側車（DO_NOT_TRACK=1 --offline --json）＋CMITP session 供應商歸屬記錄 | CMITP_Workspace\tools\（釘版 binary＋版本指紋） | doctor 用量報表含 cache read 分拆 | 與 session log cached_input_tokens 抽查對照一致；telemetry 關閉證據 |
| VT-08 | 分流規則落地（§九）＋撞牆處置演練（429/403 行為、Retry-After、Codex 重試不重複燒額） | CMITP 文件與 doctor 提示 | 演練報告落盤 | 專用 key 撞窗乾淨 429、無真金 fallback（帳戶 credits 餘額前後不變證據） |
| VT-09 | 標籤重整：91 AC 依收據重新標籤＋殘餘四欄位列帳；Hermes 真機 rollback、sandbox template 一併結清或列帳 | CMITP_Workspace 文件 | 私人運行版口徑定版 | 逐 AC 綁收據連結；殘餘表含影響/觸發/負責工單/補償 |
| VT-10 | 封存推送讀回＋結案報告（白話：做了什麼/證據/殘餘/放掉的東西最壞會怎樣） | GitHub shw097-team/CMITP（既有 repo） | fresh clone 讀回一致後停 | clone 本體驗證（VT-01 修後路徑）；秘密掃描 0 命中 |

## 八、資格測試設計（VT-04，門檻先凍結，修到過或降級分支）

| # | 測什麼 | 方法 | 過門檻 | 不過的降級 |
|---|---|---|---|---|
| Q1 | 基本連通與釘版 | 隔離 CODEX_HOME、專用 key、真 shell 迴圈＋Observability 查 provider=token-pass | 完成真任務且 provider 證據正確 | 停，查端點/key 形狀，不進後續 |
| Q2 | 平行工具 | 任務須同時讀 3–5 獨立檔案 | 同一 turn 多 tool calls，非依序 | catalog supports_parallel_tool_calls=false，Vercel 限非平行任務 |
| Q3 | freeform apply_patch | 只准 apply_patch 改檔 | custom tool 到達模型且成功套用 | catalog 改 function 形狀或宣告無 freeform，速度代價入帳 |
| Q4 | Code Mode exec | tool_mode=code_mode_only 真任務 | exec custom tool 可用 | 不開 code_mode_only |
| Q5 | reasoning 分層 | 同任務 low/high/max | reasoning tokens/延遲分層可辨 | 只宣告實際生效檔 |
| Q6 | 快取命中與 miss 頻率 | 同 session ≥50–100 requests、context 成長至 200k+，ccusage＋log 雙量 | 後半段 cached/input ≥85%，且無長期停在 4k–15k tools prefix、整段 miss 頻率記錄在案 | Vercel 降短/中任務池，長工作流留 Go |
| Q7 | 子代理併發 | 2、4 個唯讀子代理平行探索 | 無 429 風暴、重試有界、額度消耗記錄 | 子代理型工作流留 Go，Vercel 限單線 |
| Q8 | 長 context 與撞牆 | 256k→512k 針尖回憶；專用 key 撞 5h 窗觀察 429/Retry-After | 不截斷、TTFT 與扣額記錄；429 乾淨停、credits 餘額不變 | context 宣告下修至實測值；撞牆處置改人工確認 |

註：Q6 是全案命門。對照基線：Go Codex 快取旁證 94%（magpie #11713 單一樣本）、OpenCode 經 Vercel 小樣本 87%（非 Codex 路徑）、Token Pass cache 間歇整段 miss 實測（vercel/ai #26561）。85% 門檻是私人夠用口徑的定版值，施工 session 不得自行放寬；要改門檻須附證據回報 Owner。

## 九、分流規則與撞牆處置（定版）

- **白天（TW 09–18 工作日）新 session**：先 Vercel（高峰免疫）。doctor 顯示 Vercel 5h 窗已用 ≥80% → 新 session 改 Go。進行中 session 不遷移。
- **晚上／週末新 session**：Go（非高峰同為 10 倍，保 Vercel 窗與月額給白天）。
- **第二席**：永遠 Go，不進 Token Pass 池。**第三席**：不變。
- **長工作流歸屬**：Q6 過 → 白天長工作流可綁 Vercel；Q6 不過 → 長工作流綁 Go，Vercel 只吃短/中任務。
- **撞牆**：Vercel 429（5h 窗）→ 新 session 切 Go，等窗重置（doctor 顯示 resets_at）；403（月額用完）→ 全回 Go 至下帳期，並在結案/月報檢討是否需第二池（OpenDesign Go Plus $20 為既有排行下一順位，另案授權，不在本方案自動購買）。Go 撞週窗 → 新 session 切 Vercel（若窗有餘）或等重置；Use balance 按量屬預算，須 Owner 定數字才開。
- **監控節奏**：doctor 雙池查詢併入既有盯守；窗 80%／月 80% 告警只提示分流建議，不自動切換進行中 session、不自動購買任何東西。

## 十、Rollback

- 一鍵切回：CMITP 既有交易式 rollback 回 LKG（預設 opencode-go、原 catalog、原憑證路徑）；Vercel profile 檔與 provider 段保留但不選用，不刪（重啟用零成本）。
- 訂閱層：取消 Token Pass 當期可用到期末、不退費；專用 key 可隨時在 dashboard 撤銷，撤銷即斷推理路徑（監控 key 一併撤）。
- 最壞情況：Vercel 資格測試全滅 → 損失 $5 一個月＋施工時間，現行 Go 線全程未被抽地基（隔離測試＋預設不變＋quiesce）。

## 十一、風險與殘餘

| 風險/殘餘 | 影響 | 處置 |
|---|---|---|
| Wafer 快取間歇整段 miss（已實測案例） | 長工作流燒額與延遲同時惡化 | Q6 門檻＋降級分支；miss 頻率持續由 ccusage 盯 |
| custom tools 被 gateway 丟棄/拒絕 | Code Mode/freeform 退化回 shell 編輯 | Q3/Q4 分段宣告，不假宣告 |
| 5h 窗 $10 等值比 Go 窗窄 | AES 爆發先撞 Vercel 窗 | 分流規則 80% 提前切新 session；Plus 不買（倍率 5x，賣點用不到） |
| featured models/倍率/供應商可變（條款明文，下帳期生效） | 1214 可能被移出或倍率下修 | doctor 定期查模型清單；月報檢討；rollback 路徑常備 |
| Desktop profile 切換面未證、session 清單消失風險 | Desktop 分流形狀未定 | VT-05 證據分支 A/B，不賭 |
| 監控標準 key 若被誤用推理 | fallback 真金計費 | 不充值 credits＋程式負測＋命名隔離三重保險 |
| 台灣付款/稅費未驗 | 實際月費略高於 $5 | Owner 訂閱時結帳頁為準，差額入月報 |
| 1M context 飽和、max output 口徑不一（262k–384k） | 超長任務截斷風險 | Q8 驗 256k/512k，宣告以實測為準 |

## 十二、主張分級（CKRS thin）

| # | 主張 | 分級 | 依據 |
|---|---|---|---|
| C1 | $5＝1214 每月 $50 非高峰等值、全天不加倍、5h 窗 20%、無週上限、Wafer、ZDR、1214 釘版 id | VERIFIED | Vercel 官方文件直接讀取（2026-12-29） |
| C2 | 專用 key 鎖定後撞牆 429/403 無 fallback；標準 key 自動真金 fallback | VERIFIED | 官方文件＋條款 |
| C3 | 官方 Codex 端點 ai-gateway.vercel.sh/codex/v1、wire_api=responses | VERIFIED | Vercel Academy 官方頁 |
| C4 | 專用 key 讀不到 /v1/credits，監控須標準 key | INSUFFICIENT（社群多工具實測一致，未官方明文） | QuotaBar/CodexBar 等 2026-12-20～28 實測 |
| C5 | Token Pass cache 間歇整段 miss | INSUFFICIENT（單一完整實測） | vercel/ai #26561（2026-12-21） |
| C6 | Codex→Vercel→Wafer 長工作流快取/custom tools/子代理可用 | UNVERIFIED（無直接實測） | 公開資料缺席；Q2–Q7 驗證 |
| C7 | CC Switch 不導入、ccusage 導入 | VERIFIED（裁決推導） | repo 直接讀取＋CMITP 邊界對照 |
| C8 | 白天先燒 Vercel 每美元約 Go 兩倍 | VERIFIED（算術推導） | C1＋Go 高峰加倍窗 |
| C9 | Desktop 可交易式切 provider 且 session 不消失 | UNVERIFIED | VT-05 實測分支 |

逐主張 challenge query（已執行反證方向）：C1「Vercel Token Pass weekly limit hidden catch」；C2「Token Pass scoped key still billed credits」；C5「Token Pass cache miss fixed December 2026」；C6「Codex Vercel gateway apply_patch custom tool broken」；C7「CC Switch Codex config overwrite issue」。

## 十三、缺口揭露

- 無 Codex→Vercel→Wafer→1214 直接實測（C6），本方案以資格測試補，不以文件宣稱代替。
- arXiv 無相關論文；證據主體為官方文件＋GitHub issue 原始數據＋repo 直接讀取。
- Owner 燒量口徑（月額 vs 週窗先到）未區分，分流門檻以百分比呈現、首月帳單校準。
- 未登入任何帳戶；Vercel 帳戶現況（是否已有 team/credits）未知，Owner 訂閱步驟以 Hobby 新訂為準，已有 team 者同路徑。
- CMITP PC 原件本輪未重讀（沿用 2026-12-28 鑑定口徑），施工 session 開工先讀 HANDOFF 對帳，口徑衝突以原件為準並回報。

## 十四、來源

官方一手：
- https://vercel.com/docs/ai-gateway/token-pass
- https://vercel.com/academy/ai-gateway/codex-with-gateway
- https://vercel.com/changelog/token-pass-now-starts-at-5-for-up-to-100-in-tokens
- https://vercel.com/changelog/deepseek-v4-1-flash-1214-is-now-available-in-token-pass
- https://vercel.com/changelog/glm-5-4-from-z-ai-is-now-available-on-vercel-token-pass
- https://developers.openai.com/codex/local-config
- https://learn.chatgpt.com/codex/config-file/config-advanced

社群實測／repo 直接讀取：
- https://github.com/vercel/ai/issues/26561 （cache 整段 miss）
- https://github.com/yetone/magpie/issues/11713 （快取分段原始數據，GOAT 3.8% 出處）
- https://github.com/ccusage/ccusage
- https://github.com/farion1231/cc-switch
- https://github.com/sunpole/opencode-go-usage-pin
- https://www.pgupai.com/guides/ai-code-review-model-comparison （OpenCode 經 Vercel 1214，87% cached 小樣本）

本地對照：CKRS_CMITP實作進度與下一階段裁決_2026-12-28.md；CKRS_AES_Codex_DeepSeek1214_最划算供應排行_2026-12-29.md；CKRS_DeepSeek1214供應方案_Codex可用_對比OpenCodeGo_2026-12-29.md；MEMORY.md AES/L1~L3 現況。

---

## 附：可直接貼 Codex 新 SESSION 的薄 PROMPT

```text
使用AES。CMITP 導入 Vercel Token Pass $5 第二供應 profile 施工（工單 VT-01～VT-10）。
先設置可用的 goal、plan、TASKS、TASK LIST；啟用原生多子代理並行協作與相關工具鏈；以 JIT orchestration＋HARNESS＋LOOP＋動態 DAG 高自動化自主循環「執行→審查/檢查→研究→RCA→修補→回歸→驗收」，直到完成 goal 與任務清單。每 N 輪未結案強制自我 RCA 後續跑，不設輪次上限停等授權；不設 token/時間/成本配額，成本只記錄回報。

做什麼：依 C:\Projects\Agent_Workspace\CMITP_Workspace 外的方案檔「CKRS_Vercel-Token-Pass-5_CMITP導入完整可執行方案_2026-12-29.md」§七工單清單 VT-01～VT-10 全量施工：修 3 HIGH 假完成級洞＋密鑰 ACL 收緊與憑證收斂→新增 vercel-token-pass provider（base_url https://ai-gateway.vercel.sh/codex/v1、wire_api=responses、env_key=AI_GATEWAY_API_KEY 專用 key）＋CLI profile 檔＋catalog 衍生條目→隔離 CODEX_HOME 資格測試 Q1–Q8（門檻照方案 §八凍結，不得自行放寬）→依證據定版 catalog 宣告與 Desktop 分流分支→雙池額度預警（Go 三窗＋Vercel /v1/credits 監控 key）→ccusage 釘版唯讀側車→分流與撞牆演練→標籤重整→封存推送讀回。開工先讀 CMITP HANDOFF.md 對帳，方案口徑與原件衝突以原件為準並在結案報告註明。施工前確認 Codex 目標宿主安靜（quiesce），不得中斷 Owner 運行中 session；資格測試全程隔離 CODEX_HOME，預設 provider 全程維持 opencode-go 直到 VT-05 定版。
意圖錨點：私人自用、私人夠用標準（不假完成／功能實測綠／可追溯可回滾／殘餘誠實列清／宣稱不超標）；零裁決，範圍內自主決策不推回 Owner；宣稱上限私人運行版。
停哪：VT-01～VT-10 全量完成、全量測試綠、雙宿主 doctor 綠、資格測試報告與降級分支落盤、封存推送 fresh clone 讀回一致、結案報告（白話：做了什麼/證據/殘餘/放掉的東西最壞會怎樣）交付後即停，下一階段待 Owner 授權。停點＝結案條件全滿足，LOOP 修到過為止，誠實停工（HOLD/UNVERIFIED 當終點）不算結案；外部依賴轉 recheck 迴圈輸入並平行推進其他工單。
不做什麼：不建 router/proxy、不進推理路徑、不做多帳號/多 team 輪換拼額度、不引入 CC Switch、不盲跑 vercel ai-gateway setup、不動第二席（Claude Code 經 Go 硬門）與第三席、不動 AES 本體與帳本、不購買/訂閱/充值任何東西（訂閱已付費生效，帳期 2026-12-28～2027-01-28；兩把 key 已建好，推理專用 key cmitp-codex 在 C:\Projects\Agent_Workspace\API KEY\vercel_API KEY_shw097.txt、監控標準 key cmitp-monitor-readonly 在 C:\Projects\Agent_Workspace\API KEY\cmitp-monitor-readonly.txt，只讀取注入、全程不回顯值、不入 repo）、監控標準 key 永不用於推理、不回顯任何 key 值。
回報什麼：結案報告含 VT-01～VT-10 逐工單證據、Q1–Q8 原始數據與 PASS/FAIL、catalog 最終宣告對照表、Desktop 分流分支判定、雙池額度讀回、rollback 演練結果、殘餘四欄位表、實際成本記錄。僅意圖衝突／不可逆動作／預算支出／對外發布才升級 Owner。
```
