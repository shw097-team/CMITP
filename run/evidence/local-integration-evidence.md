# Lane M2 本機證據摘要

- **產生時間（Asia/Taipei）**：`2026-12-26T17:59:43+08:00`
- **範圍**：唯讀檢查 Codex config、model router/catalog、loopback health/models、Codex/OpenCodex 安裝、AES/CKRS plugins、憑證檔 metadata。
- **安全邊界**：未讀取憑證內容、未計算憑證 hash、未做任何推論呼叫；`env_key` 名稱與權杖值不落盤。
- **完整機器可讀證據**：`run/evidence/local-integration-evidence.json`

## 1. 來源檔案與雜湊

| 來源 | 路徑 | Bytes | LastWriteTimeUtc | SHA-256 |
|---|---|---:|---|---|
| Codex config | `<USER_HOME>\.codex\config.toml` | 20735 | 2026-12-26T09:44:51.326327500Z | `c7455943c3e76fcb9d39ec065f845b11c063899cac0b1fd2c8b5f7a4b0dce5b4` |
| Router catalog | `<USER_HOME>\.codex\desktop-model-router\catalog.json` | 156152 | 2026-12-05T13:28:42.209745100Z | `fc2c196e65233b985ce48c0bdb5c64531328399a12ef028cb57ff82bce606d85` |
| Router config | `<USER_HOME>\.codex\desktop-model-router\config.json` | 8997 | 2026-11-14T07:13:36.901398800Z | `867e628edbedc623c7a6f8da1313d662cf5eaaaf89e79ed624d8979177dc33bc` |
| Router source | `<USER_HOME>\.codex\desktop-model-router\router.ts` | 4113 | 2026-10-27T03:19:55.883895600Z | `3ecb99ed8c519e3f3ab2a0e8ab0bef557d3476ee20f76eec6ff49b7d291b1dc5` |
| Router 啟動腳本 | `<USER_HOME>\.codex\desktop-model-router\start-router.ps1` | 776 | 2026-12-25T17:48:39.936927000Z | `c70dc7b954c40494b410ac6a52b2c955b06b14821026ab7e92937bca6f5a6f4b` |
| Router runtime Codex config | `<USER_HOME>\.codex\desktop-model-router\runtime-codex\config.toml` | 84 | 2026-10-25T10:17:32.691040200Z | `a3e5fbba1926ecd161b77e01054ccb1a73ef33b1b4c4536295227da05aa32436` |
| AES 1.1.1 manifest | `<USER_HOME>\.codex\plugins\cache\aes-fullstack-v111-20261226\aes\1.1.1\plugin.json` | 1030 | 2026-12-26T06:23:27.528750400Z | `7f3c10b556703b68f449597ec747bf2d96093f868c94cc12405885dd31b1007d` |
| CKRS 0.8.1 manifest | `<USER_HOME>\.codex\plugins\cache\aes-fullstack-v111-20261226\ckrs\0.8.1\plugin.json` | 1197 | 2026-12-26T06:23:28.434534600Z | `b6fbc4e89e7ee55b08ed67074fd9a7133d1161848d4657f3d87feab28ecfd0cf` |
| PA Blueprint 0.6.1 manifest | `<USER_HOME>\.codex\plugins\cache\aes-fullstack-v111-20261226\pa-ases-blueprint-compiler\0.6.1\plugin.json` | 996 | 2026-12-26T06:23:28.302358400Z | `51cbfa322f9ee5e89fe90a3dd478e8bfc4e2c297f84cf6aa158c19100326aa4d` |
| PA FDE 0.5.1 manifest | `<USER_HOME>\.codex\plugins\cache\aes-fullstack-v111-20261226\pa-ases-fde-stack\0.5.1\plugin.json` | 1067 | 2026-12-26T06:23:28.363218500Z | `04800fbdda3b796bc85091de99fd317ec76aaa0b2f921e0b49fc134ec03eb442` |
| CKRS 0.9.0（快取，未啟用） | `<USER_HOME>\.codex\plugins\cache\created-by-me-remote\ckrs\0.9.0\plugin.json` | 1203 | 1970-01-01T00:00:01.000000000Z | `18c2fb15975fdd8fa53b2f0a32146d4d3632729b767ba7d1ad8ee2af63bad2fc` |
| @openai/codex package.json | `<USER_HOME>\AppData\Roaming\npm\node_modules\@openai\codex\package.json` | 1082 | 2026-12-24T09:27:25.260482900Z | `deda8be0bf268351c41ee8d9be3210c1ae0aeeafed382992b7751f151ea9b067` |
| @bitkyc08/opencodex 2.11.0 package.json | `<USER_HOME>\AppData\Roaming\npm\node_modules\@bitkyc08\opencodex\package.json` | 3079 | 2026-10-31T01:45:35.348735800Z | `a6c71ead458ac9e6307a0c62c7f25c3c2d4a7751ea22b1a617df7c3d46c0c557` |
| vendor @bitkyc08/opencodex 2.92.0 package.json | `<USER_HOME>\.codex\desktop-model-router\vendor\opencodex-2.92.0\package.json` | 4469 | 2026-10-27T03:15:39.248458600Z | `64e406cbce98ea3cc78b95bfa15c0a5aa2f81b9a0c7f379f7fe72ff8c426082d` |

憑證檔 metadata（不計算 hash）：`<WORKSPACE_ROOT>/API KEY/<OPENCODEGO_KEY_FILE>`；exists=True，size_bytes=51，last_write_time_utc=2026-12-25T17:46:48.528964700Z，nonempty_by_size=True。

## 2. 即時 loopback 探測（GET only）

- Probe time：`2026-12-26T17:57:04.493544+08:00`
- `GET http://127.0.0.1:10102/router/health` → HTTP 200，121 bytes，`ready=true`，`goModels=["opencode-go/deepseek-v4.1-flash","opencode-go/mimo-v2.6-flash"]`，`openai="direct-passthrough"`，SHA-256 `603f8706a64cbca84467a6ae199eccca5fb870a9c9a316368475be73c309fd17`。
- `GET http://127.0.0.1:10102/v1/models` → HTTP 200，156152 bytes，36 個模型，SHA-256 `fc2c196e65233b985ce48c0bdb5c64531328399a12ef028cb57ff82bce606d85`，與磁碟 `catalog.json` 完全一致；目標模型 1 筆：`opencode-go/deepseek-v4.1-flash` / `OpenCode Go · DeepSeek V4.1 Flash` / visibility=`list` / priority=20 / context_window=1000000。
- 主機視角 listener：PID 15380，`bun.exe` 執行 `<USER_HOME>\.codex\desktop-model-router\router.ts`，啟動於 `2026-12-26T17:19:37.6696438+08:00`。
- 受限制 sandbox 視角：看不到 listener，HTTP GET timeout（約 2.5 s）；非 sandbox 主機視角之 GET 成功。未呼叫 POST 或推論端點。

## 3. 觀測事實（FACT）

- **F01 [Codex 有效設定]** <USER_HOME>\.codex\config.toml 目前有效設定為 model_provider="desktop_router"、model="opencode-go/deepseek-v4.1-flash"、model_catalog_json="<USER_HOME>\.codex\desktop-model-router\catalog.json"、model_reasoning_effort="high"、service_tier="default"（行 34/36/38/47/48）。
- **F02 [註解與有效設定不一致]** 同檔註解仍稱根層 model_provider 刻意留空以維持原廠官方路由（例如行 541-548），並有舊的 OpenCode Go/還原說明（行 3-18、24-29、40-45）；這些註解與行 38/47/48 的有效值矛盾。
- **F03 [Provider 定義]** config.toml 有兩個 provider：opencode_go 直連 https://opencode.ai/zen/go/v1（wire_api="responses", requires_openai_auth=false, env_key 值已遮蔽），以及 desktop_router 指向 http://127.0.0.1:10102/v1（wire_api="responses", requires_openai_auth=true, supports_websockets=false）（行 550-562）。
- **F04 [直接 provider 的環境變數]** config.toml 中 opencode_go.env_key 所指環境變數在目前 process、HKCU Environment、HKLM Session Manager Environment 之名稱檢查皆不存在；其名稱未寫入證據。
- **F05 [Router 設定]** desktop-model-router/config.json：port=10102, hostname=127.0.0.1, defaultProvider="openai"；opencode-go provider disabled=false, adapter="openai-chat", baseUrl="https://opencode.ai/zen/go/v1", authMode="key", defaultModel="deepseek-v4.1-flash", selectedModels=["deepseek-v4.1-flash","mimo-v2.6-flash"]。
- **F06 [Router 憑證表示法]** router config.json 的 opencode-go.apiKey 是 ${...} 形式之環境變數模板（名稱已遮蔽），且與 config.toml 的 opencode_go.env_key 為同一引用；不是內嵌字面權杖。
- **F07 [Router 能力/開關]** router config.json 的 subagentModels 包含 opencode-go/deepseek-v4.1-flash；deepseek-v4.1-flash 的 modelReasoningEfforts 為 ["low","high","max"]，reasoning map 為 low→low、medium→high、high→high、xhigh→max、max→max；codexAutoStart=false、clientIntegrations.codex=false；deepseek-v4.1-flash 列於 noVisionModels 與 preserveReasoningContentModels。
- **F08 [即時 loopback 健康與模型清單]** 在主機/非 sandbox 網路視角，2026-12-26T17:57:04.493544+08:00 對 127.0.0.1:10102 做 GET：/router/health 回 HTTP 200、121 bytes、ready=true、goModels 含 opencode-go/deepseek-v4.1-flash 與 opencode-go/mimo-v2.6-flash、openai="direct-passthrough"；/v1/models 回 HTTP 200、156152 bytes、36 個模型，SHA-256 與磁碟 catalog.json 完全相同（fc2c196e…606d85）。
- **F09 [Router 行程]** 主機視角顯示 127.0.0.1:10102 由 PID 15380 的 bun.exe 監聽，命令行執行 <USER_HOME>\.codex\desktop-model-router\router.ts，啟動時間 2026-12-26T17:19:37.6696438+08:00。
- **F10 [Sandbox 視角差異]** 受限制 sandbox 內（CODEX_SANDBOX_NETWORK_DISABLED=1）的 TCP 查詢看不到 10102 listener，且無 proxy 的 HTTP GET 在 /router/health、/v1/models、/health、/ 均約 2.5 秒 timeout；同一時段主機視角 GET 成功 200。
- **F11 [Router 原始碼行為]** router.ts 定義 GET /router/health 與 GET /v1/models（後者每次讀取 ROUTER_CATALOG_PATH 檔）；goModels 集合含 opencode-go/deepseek-v4.1-flash；對 deepseek-v4.1-flash 的 chat/completions 請求會設定 thinking.type（low 時 disabled，其餘 enabled）並在 low 時移除 reasoning_effort；OpenAI 模型請求以 direct-passthrough 轉往 chatgpt.com（行 6-72）。
- **F12 [Router 啟動腳本與憑證路徑]** start-router.ps1 設定隔離 CODEX_HOME=...\runtime-codex、OPENCODEX_HOME=...\desktop-model-router、ROUTER_CATALOG_PATH=...\catalog.json、ROUTER_PORT=10102，並從 <WORKSPACE_ROOT>/API KEY/<OPENCODEGO_KEY_FILE> 讀入文字設定名稱已遮蔽的環境變數，空白則拋錯（行 3-9）。
- **F13 [憑證檔 metadata]** 憑證檔存在，大小 51 bytes、LastWriteTimeUtc 2026-12-25T17:46:48.5289647Z（Python 取樣精度見 JSON）、Mode=-a---；未讀取內容、未計算雜湊。
- **F14 [Codex 安裝與版本]** PATH 上 codex 來自 npm shim；npm 全域 @openai/codex 版本 0.180.0，codex --version 輸出 codex-cli 0.180.0（sandbox 下伴隨 arg0 暫存清理/ PATH alias 寫入被拒警告）。
- **F15 [Codex 執行環境指標]** 目前 process 環境有 CODEX_VERSION=0.180.0-alpha.5.1、CODEX_APP_RUNTIME_CLI_PATH 指向 WindowsApps OpenAI.Codex_26.1218.6710.0...\app\resources\codex.exe、CODEX_INTERNAL_ORIGINATOR_OVERRIDE=Codex Desktop、CODEX_SANDBOX_NETWORK_DISABLED=1；該 exe 的 FileVersion/ProductVersion 欄位為空，檔案時間 2026-12-23T19:21:19.2884779Z。
- **F16 [OpenCode/OpenCodex 存在性]** opencode 指令不存在；常見 official OpenCode 設定/快取路徑（.opencode、.config/opencode、AppData 的 opencode/opencode-ai、.cache/opencode、npm 的 opencode/opencode-ai/@opencode-ai 等）皆不存在。相對地，opencodex 指令存在，npm 全域 @bitkyc08/opencodex 版本 2.11.0，description 為通用 provider proxy。
- **F17 [Router 使用之 OpenCodex 版本]** desktop-model-router/vendor/opencodex-2.92.0/package.json 顯示 @bitkyc08/opencodex 2.92.0；router.ts 直接 import 該 vendor 目錄，而 start-router.ps1 的 bun.exe 路徑取自 npm 的 @bitkyc08/opencodex@2.11.0 套件內部。
- **F18 [Router 隔離設定]** desktop-model-router/runtime-codex/config.toml 只有 model_catalog_json 指向 desktop-model-router/catalog.json（84 bytes，mtime 2026-10-25T10:17:32Z 左右）。
- **F19 [AES/CKRS 最新啟用版本]** config.toml 啟用 aes-fullstack-v111-20261226 marketplace 的 AES 1.1.1、CKRS 0.8.1、PA Blueprint 0.6.1、PA FDE 0.5.1（行 109、226-236；各 enabled=true）。
- **F20 [AES/CKRS CLI 版本]** 以 python -B 執行 cache 中 v111 CLI：AES version 回報 ok=true, version=1.1.1, ambp_revision=2026.12.26-r19-fullstack-audit-remediation, profile=aes-joint；CKRS version 回報 0.8.1（runtime/manifest/runtime_module 皆 0.8.1）、release_class=local_construction、foundation_level=CONSTRUCTION_VERIFIED_HOLD_NO_RELEASE、release_status=HOLD_NO_RELEASE、claim_ceiling=TEST_ENV_ONLY、plugin_tree_sha256=cd1d4a52d7493ac8b0e4ebe34bcddcb49e9fcfa37df15fb7f30358a8f558aca1。
- **F21 [AES/CKRS 多版本並存]** AES/CKRS cache 中存在多個版本且設定中多個舊 marketplace 仍 enabled：AES 0.11.0/1.0.0/1.1.0/1.1.1；CKRS 0.6.0/0.7.0/0.8.0/0.8.1。另有 created-by-me-remote 快取 CKRS 0.9.0，但未出現在 config 的已啟用 plugins 清單。
- **F22 [模型別名 1214]** 在 config.toml、catalog.json、router config.json、router.ts、start-router.ps1 搜尋字串 "1214" 與 "deepseek-v4.1-flash-1214" 均為 0 次；唯一模型 slug 為 opencode-go/deepseek-v4.1-flash，display_name 為 OpenCode Go · DeepSeek V4.1 Flash。

## 4. 推論（INFERENCE）

- **I01** 目前有效路徑是 Codex → desktop_router（127.0.0.1:10102）→ OpenCode Go openai-chat adapter；config.toml 的舊註解不能作為目前路由的事實來源，應以有效 key 與 live GET 為準。
- **I02** opencode_go 直連 provider 的 env_key 未在一般 shell/registry 設定，可能是刻意只在 start-router.ps1 啟動 router 子行程時注入；若直接選用該 provider 而未注入環境變數，可能無法認證。
- **I03** sandbox 內看不到 10102 listener/HTTP timeout 較可能是 sandbox 網路隔離造成，不能據此判定主機 router 關閉；主機視角 200 與 listener 支持 router 正在運行。
- **I04** 本機設定只證明使用浮動別名 opencode-go/deepseek-v4.1-flash；無法僅憑本機檔案確認上游實際指向「1214」快照，需 OpenCode Go 上游文件/模型中繼資料或日後授權的推論回應佐證。
- **I05** AES/CKRS 多版本同時 enabled 且 CKRS 0.9.0 單獨存在快取，代表「最新版」不能只依 plugin 名稱判定；本次以 AES fullstack v111 的 manifest/CLI 版本 1.1.1 與 CKRS 0.8.1 為最新配對工具鏈。
- **I06** Codex npm CLI 0.180.0 與 Desktop process 環境標示 0.180.0-alpha.5.1 可能是不同元件/通道版本；報告與後續自動化應分開記錄，不應互相取代。
- **I07** OpenCode 官方 CLI 未安裝；本案實際使用的是 OpenCodex 通用 provider proxy（npm 2.11.0 + vendor 2.92.0）作為 loopback adapter，而非 opencode 官方 CLI。
- **I08** router.ts 的 /router/health ready=true 是本地 server 啟動後 gate.markReady() 的結果；不代表 OpenCode Go 上游認證、配額或模型推論已驗證。

## 5. 不可用／未證實（UNAVAILABLE）

- **U01** 未做任何推論呼叫（未 POST /v1/responses 或 chat/completions），因此模型端到端回覆、tools/skills 相容性、reasoning=high 實際接受度與上游認證成功均未驗證。
- **U02** 未查詢 OpenCode Go 上游模型 API；/v1/models 的 36 筆是 router 磁碟 catalog 的鏡像，不是上游即時模型清單。
- **U03** 本機 config/catalog/router 檔中不存在 "1214" 或 "deepseek-v4.1-flash-1214"；上游 alias→snapshot 對應關係 UNAVAILABLE。
- **U04** App runtime exe 的 FileVersion/ProductVersion 為空；只能記錄路徑所含 package 標示 26.1218.6710.0 與環境變數版本字串。
- **U05** 官方 OpenCode CLI/設定/快取不存在，因此沒有 official OpenCode CLI config/cache 可讀；僅有 OpenCodex adapter 的 desktop-model-router 設定與 runtime-codex 設定。
- **U06** 憑證有效性、到期、scope、餘額、上游速率限制皆未檢查；只確認檔案存在且大小 51 bytes，未讀內容或算雜湊。

## 6. 風險（RISK）

- **R01 [HIGH]** 設定註解與實際有效的 model_provider/model 值直接矛盾，後續維護者若依註解會誤判為原廠官方路由。
- **R02 [HIGH]** Codex 預設依賴手動/腳本啟動的 loopback router；router config 顯示 codexAutoStart=false、clientIntegrations.codex=false。Router 未運行時，模型請求可能整體失敗。
- **R03 [MEDIUM]** sandbox 內 loopback 測試會 timeout/看不到 listener；若把 sandbox 測試失敗誤判為 router down，會造成錯誤告警或無效重啟。
- **R04 [HIGH]** 模型別名只寫 deepseek-v4.1-flash，無 1214 鎖定；浮動別名可能隨上游更新，研究/重現實驗需另存上游版本證據與日期。
- **R05 [MEDIUM]** live /router/health ready=true 只證明本地 adapter 就緒，不能證明憑證仍有效或可商業推論；本次未做 billable call。
- **R06 [MEDIUM]** OpenCodex 版本分歧：npm 全域 2.11.0 提供 bun.exe 路徑，router 實際 import vendor 2.92.0；升級 npm 套件可能移動/移除 bun 路徑，造成 start-router.ps1 無法啟動。
- **R07 [MEDIUM]** 多個 AES/CKRS 舊版 marketplace/plugin 仍同時 enabled，且 remote CKRS 0.9.0 存在快取但未啟用，可能造成技能/插件版本解析歧義。
- **R08 [MEDIUM]** desktop_router requires_openai_auth=true，官方 OpenAI 請求的 Authorization 會先到 loopback router 再到 chatgpt.com；需確保 127.0.0.1:10102 只由信任的本機程式持有且未被其他本機 process 冒用。
- **R09 [MEDIUM]** 直接 opencode_go provider 的 env_key 參照在目前 process/user/machine 環境不存在；若未來切到直接 provider，需先注入對應環境變數，否則可能缺少認證。

## 7. 重現命令摘要

1. PowerShell：`Get-Date`、`Get-TimeZone`、`Get-Item -Force`、`Get-FileHash -Algorithm SHA256`、`Get-Command -All`、`codex --version`、`npm ls -g --depth=0`。
2. Python 3.11：`tomllib` 解析設定，只輸出安全欄位；`json` 解析 catalog/router config/manifests/package.json；`hashlib.sha256` 計算非憑證檔。
3. 主機視角 listener/process：`Get-NetTCPConnection -LocalPort 10102 -State Listen`、`Get-CimInstance Win32_Process`。
4. HTTP：Python `urllib.request`，停用 proxy、GET only、timeout 3 s、回應上限 512 KiB，只打 `/router/health` 與 `/v1/models`。
5. Plugin CLI：`python -B ...\fullstack-v111...\aes\1.1.1\scripts\aes_cli.py version`；`python -B ...\ckrs\0.8.1\scripts\ckrs.py version`、`plugins`。
6. 憑證：僅 `Get-Item -Force` / `stat`；未讀取內容。
