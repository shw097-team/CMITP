# 憑證交付修復票報告（credential-fix；接續雙宿主完成票）

- 完成/證據時間：2026-12-27T02:30:20Z
- Authority：Owner 指令；不改 AMBP、不加 REQ/AC/WO、不宣稱增益/發布；產品維持 `NOT_RELEASED`/`CANDIDATE_HOLD`；`NO_GAIN` 原樣保留。

## 1. 根因（Owner 直接開 Codex Desktop 被要求 API KEY）
- 真宿主 config（`$USER_HOME/.codex/config.toml`）managed provider `opencode-go`：`base_url=https://opencode.ai/inference/go/openai/v1`、`wire_api=responses`、`env_key="OPENCODE_API_KEY"`；model `deepseek-v4.1-flash`、catalog `$PRODUCT_ROOT/config/models.json`。
- `cmitp.ps1 launch` 驗證/探測時以 `CMITP_OPENCODE_KEY_FILE` 讀 Owner 密鑰檔，僅注入子程序環境 `OPENCODE_API_KEY`（不回顯、不入 argv/config/log）。
- Owner 直接開 Desktop/CLI 時無此注入，環境無 `OPENCODE_API_KEY` → Codex 無法取得 env_key → 要求 API KEY。
- 證據：`evidence/credential-delivery-state.json`（env_key 名稱、provider、密鑰檔存在/大小、User env 存在/長度匹配、移除乾跑；無值）。

## 2. 修復（零操作）
- 以 `[Environment]::SetEnvironmentVariable("OPENCODE_API_KEY", <自密鑰檔讀取>, "User")` 寫入 Windows 使用者環境變數（HKCU Environment），並以 `SendMessageTimeout(HWND_BROADCAST, WM_SETTINGCHANGE, "Environment")` 廣播。
- 憑證值不經對話、不寫入 config.toml、repo、log、receipt、evidence、備份；只存於既有 Owner 密鑰檔與同使用者 HKCU 環境變數（Windows env_key 機制）。
- 驗證：新程序/registry-only 環境可見 `OPENCODE_API_KEY`；與密鑰檔 sha256 比對 true；值長度 51；未回顯。
- 安全核對（已納入獨立唯讀 Lane A ACL 稽核修正）：密鑰檔現況 ACL 並非僅限本人——`BUILTIN\Users:(RX)`、`Authenticated Users:(M)`、`CodexSandboxUsers:(M)` 及一個未解析 SID `(M)`，父目錄同寬鬆；User env 只為 HKCU 登入使用者可讀並由子程序繼承（與 Owner 同 session 邊界），**不會新增第二份明文檔**，相對現有密鑰檔 ACL 反而較窄，但具持久性（登錄檔）與程序繼承面；本票依 Owner 明示採 User env。`codex login --with-api-key`/auth.json/keyring 屬 `requires_openai_auth`/OpenAI-auth 路徑，對現行 `env_key` 自訂 provider 無效且會改變 provider 契約；明文 `api_key` 入 config 被政策禁止；`auth` command-backed 也無法與 `env_key` 併用。故 User env 為零操作下唯一不改 provider 契約的方案。另註：`cmitp.ps1 launch` 憑證來源判定先看 process env 再看 `CMITP_OPENCODE_KEY_FILE`，User env 存在的新 shell 可能回報 `credential_source=process_env`（值與密鑰檔相同，仍只注入子程序，無回顯/落盤）；列為殘留契約觀察，未改 launcher（改動需重建 lock/requalify 超出本票）。
- 移除回退：`[Environment]::SetEnvironmentVariable("OPENCODE_API_KEY",$null,"User")` + 同 WM_SETTINGCHANGE → 新程序讀不到；乾跑（移除→fresh 程序 false→自密鑰檔重建→fresh 程序 present true、長度匹配）通過（`evidence/credential-delivery-state.json.removal_dryrun`）。
- rollback 指向（含 Lane A/B 唯讀稽核）：`rollback --host desktop --to-lkg` 移除 managed block/root keys（不再有 `env_key=OPENCODE_API_KEY` 指向）、還原 legacy baseline `model_provider=desktop_router`（legacy plugin provider 用 `OPENCODE_GO_API_KEY`）；**rollback 不動 env var、密鑰檔、auth.json**，殘留 User env var 不被 baseline 引用（無錯誤指向），重裝後再被使用。Rollback 會保留外部非管理編輯（doctor 可能 warning `EXTERNAL_NON_MANAGED_CHANGES_PRESERVED`；目前桌面 config 全檔 sha 與 state last_applied 因外部非管理差異不同、但 managed block `196ad003…` 一致）。Hermes rollback 證據為隔離乾跑（`DRYRUN_ROLLBACK_PATH_OK`）；Desktop 為實測一次 rollback→install requalify。

## 3. Owner 路徑驗證（不經 cmitp.ps1 launch；不手動注入）
- 方法：以 Machine+User registry 重建全新程序環境（`OPENCODE_API_KEY` 只來自 HKCU Environment；移除所有 CMITP_*/HERMES_*/CODEX_HOME 覆寫），直接跑 `codex` 對真宿主 `$USER_HOME/.codex`（未指定 CODEX_HOME）：
  - 純文字：`OWNER-TEXT-OK` PASS
  - 真實 shell 工具迴圈：`shell_owner.txt=OWNER-SHELL-OK`、command_completed exit 0、final `OWNER-SHELL-DONE` PASS
  - Apply Patch 真改檔：`patch_owner.txt` → `one\nTWO-CHANGED\nthree\n`、file_change PASS、final `OWNER-PATCH-DONE` PASS
- 結果：**3/3 PASS**（`evidence/owner-path-verification.json`；raw captures hash 已記，無 secret）。

## 4. Hermes 入口同驗（不經 launch/不手動注入）
- 方法：registry-only 環境 + `CODEX_HOME=$HERMES_HOME/codex-home`（Hermes host binding，state 已安裝並 doctor ok），直接跑 Codex CLI；憑證只來自 HKCU `OPENCODE_API_KEY` env_key；Shell/patch 以 `-c windows.sandbox="elevated"` 補齊（Hermes 最小 baseline 無 desktop 的 `[windows] sandbox=elevated` 區段，見剩餘 HOLD）。
- 結果：純文字 `HERMES-ENTRY-TEXT-OK`、shell loop `HERMES-ENTRY-OK`/`HERMES-ENTRY-DONE`（seed 後 5.3s rc0）、Apply Patch `TWO-CHANGED`/`HERMES-ENTRY-PATCH-DONE` **3/3 PASS**（`evidence/hermes-entry-verification.json`）。

## 5. 沙盒安裝提示連環彈出（Owner 已點是仍反覆）— 根因與修復
- 根因：每個 CODEX_HOME 需要完整已安裝 sandbox 狀態（`.sandbox/setup_marker.json` + `.sandbox-secrets/sandbox_users.json` DPAPI；`.sandbox-bin`、`deny_read_acl_state`、`sandbox_migration`）。Hermes codex-home 先前只有 marker 而無 `sandbox_users.json`（setup helper exited status 1）→ 每次 probe 重新觸發 elevated setup/UAC；多個 home / 重試造成連環彈窗。
- 修復：將桌面真宿主 `$USER_HOME/.codex` 現行完整有效狀態（marker+secrets+bin 等）預種入 Hermes codex-home（舊狀態已備份 `$LOCALAPPDATA/CMITP/watchdog/hermes-sandbox-backup-20261227-102507`）；建立穩定 template `$LOCALAPPDATA/CMITP/watchdog/sandbox-template-valid` 與 `seed-sandbox-state.ps1`；本票所有 lane/探測只使用此兩個 CODEX_HOME（desktop default、Hermes codex-home），無新建 home；開 lane 前確認 marker+secrets 存在且 hash 相同。
- 驗證：兩 home marker sha `c58dad97…`、sandbox_users sha `da9a4d4b…` 相同；Hermes shell probe/seeding probe 及 Stage5 四項探測 marker hash 全程不變；無 `codex-windows-sandbox-setup.exe` 常駐；Hermes sandbox log 只有非提權 `setup refresh errors=[]`；零新安裝彈窗（`evidence/sandbox-seeding-verification.json`）。
- 註：Owner 的 Codex Desktop app-server 正在運行（既有程序，未終止）；其 ~/.codex 狀態已完整（marker+secrets）。

## 6. Stage5 Hermes 入口探測重跑（正確沙盒權限）
- 修正：補 `-c windows.sandbox="elevated"`（對齊 desktop `[windows] sandbox=elevated`）＋預種 sandbox 狀態＋child 用 vendor codex.exe 直接執行（避開 npm cmd/node wrapper 懸掛）。
- 結果（`evidence/stage5-hermes-rerun.json`）：
  - 平行工具呼叫：同回合 2 shell starts 重疊（max concurrent=2）、p_a/p_b 內容 A/B（PowerShell 寫入含 CRLF，trim 比對 A/B）、final `PARALLEL-DONE` PASS
  - Code Mode：`--enable code_mode`、tool `exec`、12*12=144、`CODEMODE-144-DONE` PASS
  - 原生子代理：`--subagents` spawn/wait、391、`SUBAGENT-391-DONE` PASS
  - Compaction/Resume：同 thread_id、ORBIT-731、resumed.txt 寫入、compaction`compacted` 記錄>0 PASS
- 雙入口一致性：parallel/code_mode/subagents/compaction-resume 四項 Desktop PASS ↔ Hermes PASS 全一致。

## 7. AES/CKRS plugin 與 rollback 證明
- Hermes profile plugins 有 `aes`、`ckrs` 目錄與 plugin.json；Codex desktop `~/.codex/plugins/cache` 有 `aes-fullstack-v112-20261226`、`created-by-me-remote/ckrs` 等；見 `evidence/plugin-rollback-evidence.json`。
- Desktop rollback 已實測（rollback→install requalify，receipt+doctor 23/23）；Hermes rollback 乾跑 `DRYRUN_ROLLBACK_PATH_OK`（rc0、還原 baseline bytes）；兩邊 state/config 分離互不影響。

## 7b. 獨立唯讀子代理稽核（Lane A/B）
- Lane A（`scratch/lanes/cf-laneA/`）：ACL/替代方案/移除與 rollback 稽核，修正上述暴露比較並指出 launcher precedence 與 rollback 殘留（env var/key file/auth.json 不動）；皆已納入本報告。
- Lane B（`scratch/lanes/cf-laneB/`）：AES/CKRS plugin 雙宿主讀回（Desktop/Hermes manifests byte-identical、doctor 兩邊 23/23 ok）、rollback 獨立性（desktop 實測、hermes 乾跑；state/config 分開）、Stage5 Hermes 根因確認（缺 `[windows]` sandbox；`-c windows.sandbox="elevated"` 修正）；皆與主執行證據一致。Lane B 觀察：desktop config 全檔 sha 與 state 因外部非管理編輯不同（managed block 一致，doctor warning）；Hermes 無實機 rollback（僅乾跑）。以上列為殘留觀察，不影響本票機械驗證。

## 8. 剩餘 HOLD / 未宣稱
- 產品仍 `NOT_RELEASED`/`CANDIDATE_HOLD`；91 AC 仍 44 PASS/47 HOLD（disposition 只加備註）；A/B `NO_GAIN` 不變。
- cognitive acceptance 仍 `PENDING_CONTINUATION`（Stage5 確定性探測 PASS 但未宣稱認知驗收全數完成）。
- Hermes codex-home baseline 缺 `[windows] sandbox="elevated"`（目前 probe 以 per-invocation `-c` 對齊）；正式下一步可經產品正常路徑把此 baseline key 納入 template（未在本票擴張改產品 template 行為）。
- 正式 AES/CKRS/J5、late security blockers、其餘 47 HOLD 條目未變。
