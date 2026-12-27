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
- 安全核對：使用者環境變數與密鑰檔同一使用者邊界（同使用者程序可讀、子程序繼承），暴露面不小於檔案但零操作；`codex login --with-api-key`/auth.json 屬 OpenAI 帳號 auth，catalog 自訂 provider `env_key` 仍只讀環境變數，明文寫 config `api_key` 被政策禁止；故 User env 為現行官方機制下最小可行零操作方案。
- 移除回退：`[Environment]::SetEnvironmentVariable("OPENCODE_API_KEY",$null,"User")` + 同 WM_SETTINGCHANGE → 新程序讀不到；乾跑（移除→fresh 程序 false→自密鑰檔重建→fresh 程序 present true、長度匹配）通過（`evidence/credential-delivery-state.json.removal_dryrun`）。
- rollback 指向：`cmitp.ps1 rollback --host desktop --to-lkg` 還原 baseline（legacy provider 用 `OPENCODE_GO_API_KEY`，不引用 `OPENCODE_API_KEY`）；殘留 User env var 無錯誤指向；重裝 official direct 後再次被使用。無憑證交付殘留壞指向。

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

## 8. 剩餘 HOLD / 未宣稱
- 產品仍 `NOT_RELEASED`/`CANDIDATE_HOLD`；91 AC 仍 44 PASS/47 HOLD（disposition 只加備註）；A/B `NO_GAIN` 不變。
- cognitive acceptance 仍 `PENDING_CONTINUATION`（Stage5 確定性探測 PASS 但未宣稱認知驗收全數完成）。
- Hermes codex-home baseline 缺 `[windows] sandbox="elevated"`（目前 probe 以 per-invocation `-c` 對齊）；正式下一步可經產品正常路徑把此 baseline key 納入 template（未在本票擴張改產品 template 行為）。
- 正式 AES/CKRS/J5、late security blockers、其餘 47 HOLD 條目未變。
