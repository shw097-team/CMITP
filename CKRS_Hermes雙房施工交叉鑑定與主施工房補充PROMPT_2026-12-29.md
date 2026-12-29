# CKRS Hermes 雙房施工交叉鑑定（2026-12-29 11:56）

對象：主施工房「施工 Vercel Token Pass 第二供應 profile」（11:19:37 開工，進行中）× 切換房「將 Codex 從官方管道切換為 OpenCode Go」（約 11:32 開工，11:51:39 結束）× 方案《CKRS_Vercel-Token-Pass-5_CMITP導入完整可執行方案_2026-12-29》VT-01～VT-10。
證據：Hermes agent.log（CLI）、CMITP_Workspace 落盤檔案、~/.codex/config.toml、Owner 確認（Codex 正常運作、已吃新 KEY）。CKRS thin post-hoc：主張分級＋缺口揭露，未宣稱通過程式閘門。

## 裁決

雙房工作與方案對齊、無方向錯誤；切換房已結案且經 Owner 實證，主施工房 VT-01 已有紅→綠證據。唯一實質風險是兩房 11:32–11:51 並行寫同一套 CMITP/Codex 設定，主施工房的憑證盤點基線可能早於切換。處置不是重做，而是主施工房在 VT-02 重新對帳基線（補充 PROMPT 已備）。

## 主張分級

VERIFIED（多源一致）：
- 主施工房 AES 編制落盤：goal/plan/execplan/CKRS binding（11:32）、preflight-quiesce、toolchain receipt；execplan 兩條唯讀 lane（Orca 審查＋獨立驗證）分工，maker/verifier 分離形狀成立（同模型，獨立性 bounded）。
- VT-01 紅→綠：vt01-red（11:40）→ cmitp.ps1/test_cmitp_cli.py/publish_implementation.py 修改 → vt01-green 70/70 PASS（11:51），claim_scope 明標 ISOLATED/TEST_ENV_ONLY，未冒充真宿主 E2E，宣稱紀律合格。
- 切換房結案：39 calls、11:51:39 turn ended、回報送出；config.toml 現為 model_provider=opencode-go、model=deepseek-v4.1-flash；Owner 確認 Codex 正常運作且吃到新 KEY（shw0968 檔）。
- quiesce 判定正確：Desktop codex.exe 自 12-27 运行中，主施工房明文不中斷、真宿主寫入延後；Hermes 監工存活不擋。

UNVERIFIED／缺口：
- 切換房自己的 Codex E2E 實測 11:48 因 stdin 等待 180s timeout，未乾淨證明；已被 Owner 實證取代，記錄為 owner-verified 即可，不需重跑干擾性測試。
- VT-02～VT-10 尚無落盤證據；Q1–Q8（尤其 Q6 快取 ≥85% 命門）未開始產數據，VT-01 綠不得外推整票健康。
- Orca lane 實際產出未查（scratch/orca-lanes 目錄存在，內容未驗）；lane 若空轉，verifier 獨立性降級。
- 主施工房 context 11:52 已 415k、單次 terminal 超過 3 分鐘，帳本/TASK 同步與 compaction 風險上升。
- scratch/test_toml_helpers*.ps1 三支臨時檔未清，封存時須排除或清理。

## 交叉衝突點

1. 基線時序：主施工房 11:33 前的憑證盤點若已做，早於切換房 11:45 寫入，VT-02 必須以 11:51 後狀態重新對帳，現行 Go 憑證來源＝shw0968 檔。
2. 真宿主寫入：主施工房延後 Desktop/Hermes 真宿主寫入（quiesce/watchdog），但切換房已寫入 Desktop 設定且運作正常。VT-03/VT-05 定版時須區分「已生效的切換」與「待 quiescent 的 Vercel profile 寫入」，不得把延後寫成完成，也不得回滾切換。
3. ACL 範圍：VT-02 密鑰收斂須納入新增的 shw0968 KEY 檔與整個 API KEY 目錄，不只 Vercel 雙 key。

## 補充 PROMPT（貼入主施工房）

見同目錄 HERMES_主施工房補充PROMPT_雙房對帳_2026-12-29.md。
