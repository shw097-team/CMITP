# U1 endpoint／憑證需求清單（回原件錨點）

> 來源：`ledger/QUEUE-ROW-ADJUDICATION.tsv`（cluster `CKRS-KB-U1`）＋`construction/closure/STRICT-RESIDUAL-REGISTER.tsv`（RES-01/04/06/21）。
> 本票只做接線＋fail-closed stub＋負測；**不輸入憑證、不配置真 U1、不 dispatch 真請求**。

## 1. 受影響列（原件錨點）

| 分母列 | cluster | 現行狀態 | 該列原文要求 |
|---|---|---|---|
| `C21-MK-001` | `CKRS-KB-U1` | `現行 subject 仍無授權 production KB endpoint；為 full factory 研究/知識供給地基，維持實質批1` | 設定授權 KB endpoint＋bearer-token-file/server ACL 收據；跑正負 connector probe；未配置即 NOT_CONFIGURED，不得拿 header fixture 充 production。 |
| `C21-MK-005` | `CKRS-KB-U1` | `U1-dependent；現行無 real U1 HIT，維持實質批1但受 U1 gate` | 待 U1 allowlist 後跑所有 specialist branches；全 HIT 才准 COMPLETE，LIMITED/HIT 不足不得正 PASS；保留 negative/UNKNOWN。 |
| `C21-MK-007` | `CKRS-KB-U1` | `現行無 real U1 HIT；此列為 U1 系列地基` | 配置 U1 allowlist/GET-only 並跑真 direct receipt；若 Owner 未給 endpoint 則明標 NOT_CONFIGURED；operator-fed 永遠不升 DIRECT。 |
| `C21-MK-057` | `CKRS-KB-U1` | `U1 evidence store 存在，但無 real U1 HIT；列實質` | U1 evidence store 與 U1-FETCH-RECEIPTS 綁定；真 direct fetch 才可 u1_hit_claimed=true；local stub/operator-fed 維持 false，負測冒充 direct 必紅。 |

## 2. 要 Owner 給什麼（明確清單，本票不代為尋找／不代填）

| # | 必要項 | 形式／約束 | 不給的後果 |
|---|---|---|---|
| U1-REQ-01 | `U1_ENDPOINT`（production KB endpoint URL） | 單一 HTTPS base URL；寫入 Owner-controlled config 或 child env（經既有 launcher）；**不可**寫入 repo/log/receipt | stub 回 `NOT_CONFIGURED`；dispatch 0；u1_hit_claimed=false |
| U1-REQ-02 | Allowlist（host/path 允許範圍） | GET-only；禁 redirect 出站；禁寫入 API | 非 allowlist host 直接拒；dispatch 0 |
| U1-REQ-03 | 認證來源（bearer-token-file 或 server ACL 收據） | token 檔限 Owner ACL；只由 launcher 注入 child env；不經 argv | fail-closed `CREDENTIAL_SOURCE_MISSING`；dispatch 0 |
| U1-REQ-04 | 查詢契約 / 授權範圍 | 可讀哪個 KB/collection、query 形狀、rate/授權條款 | 無法發真查詢；列 `NOT_CONFIGURED` |
| U1-REQ-05 | 是否允許真 direct fetch 的 Owner 明示 | 真門（`credential_or_permission`／外部發布面）逐門呈請 | 永遠不得 `u1_hit_claimed=true`；operator-fed 不得升 DIRECT |

## 3. 本票 stub 契約（configured=false 時）

- `load_config(env)`：缺 `U1_ENDPOINT` 或 allowlist 或認證 → `configured=false`（`status=NOT_CONFIGURED`，`reason` 為細分原因如 `MISSING_U1_ENDPOINT`／`ENDPOINT_NOT_HTTPS`／`MISSING_U1_ALLOWLIST`／`CREDENTIAL_FILE_MISSING`）。
- `dispatch(request)`：configured=false → 回 `{"dispatched": false, "status": "NOT_CONFIGURED", "reason": "<細分>", "u1_hit_claimed": false, "dispatch_count": 0}`；**零網路呼叫、零 dispatch**。
- 任何路徑不得將 operator-fed 或 local stub 升為 `DIRECT`；`u1_hit_claimed` 恆 false 除非真 fetch receipt（本票不產生）。
- 負測（pytest）覆蓋：未配置零 dispatch／缺 endpoint／缺 allowlist／缺認證／operator-fed 冒充 direct 被拒／禁止 http:// / 禁止寫入方法。
- 原件錨點：`C21-MK-001/005/007/057`；`STRICT-RESIDUAL-REGISTER.tsv` RES-01/04/06/21。
