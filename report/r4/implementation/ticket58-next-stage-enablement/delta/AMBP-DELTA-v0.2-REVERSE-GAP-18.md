# AMBP-DELTA v0.2｜票58 反向缺口18 專章（停呈 Owner 接受）

> 性質：additive；不重編 `AMBP-DELTA-v0.1.md`（sha256 `b838bb91…`）或 `AMBP-FULL` 本體；只引 baseline ID。
> 狀態：`CANDIDATE_FOR_OWNER_ACCEPTANCE`；Owner 接受後才生效；未接受前不施工、不宣稱生效。
> 宣稱上限：`TEST_ENV_ONLY`；`agent_signed=false`。

## 0. 消費協議（承接 D-02/D-15）

- 本 delta 只增 D-19..D-24 六條；規範句只引用 `ND-Rx-xxx`；引用格式固定 `[ND-Rx-xxx|baseline-v1|sha256:6f96df47…|TEST_ENV_ONLY]`。
- 本 delta 不擴 73 分母、不塞本批、不改結構勘誤；與 v0.1 衝突時以 v0.1 為準，本檔只增補下一批。

## D-19｜反向缺口18 凍結為下一批分母（ND-R4-004、ND-R6-002、ND-R9-005）

1. 凍結分母 **18 列** `RGP-01..18`；`orphan_count=0`、`duplicate_count=0`。
2. 每列掛九維 ID（`baseline_ids`）、依賴圖（`REVERSE-GAP-DEPENDENCY-GRAPH.tsv`）與逐項驗收（寫死於 `REVERSE-GAP-18-FREEZE.tsv:per_item_acceptance`）。
3. 反向缺口只登下一批佇列；不因反向缺口存在而擴張本票停點。

## D-20｜反向缺口逐項驗收形狀（ND-R7-004、ND-R7-005、ND-R9-006）

1. 每列驗收固定為：呼叫面（caller/entrypoint）＋真任務 receipt＋故障注入紅→綠＋三態結案（`CLOSED_PASS/CLOSED_FAIL/CLOSED_NOT_APPLICABLE`）；缺一不得 PASS。
2. 宣稱五級沿用 D-07；L3 需真任務收據、L4 需 Owner 接受；不得以 L2 fixture 冒充。
3. 反向缺口不得以文件存在或單元測試綠冒充完成。

## D-21｜U1 endpoint／憑證接縫 fail-closed（ND-R5-003、ND-R8-006、ND-R9-004）

1. U1 connector 契約：缺 `U1_ENDPOINT`／allowlist／認證任一 → `NOT_CONFIGURED`；**zero dispatch**；`u1_hit_claimed=false`；不得冒充 DIRECT。
2. 憑證只由 Owner-controlled launcher 注入 child env；不寫 repo/log/argv/receipt。
3. 真 U1 配置與真 direct fetch 為真門（`credential_or_permission`）；Owner 明示授權前永不啟用。

## D-22｜反向缺口依賴與真門耦合（ND-R5-005、ND-R7-005）

1. 依賴圖中連到 `TRUE_GATE_QUEUE` 的列（實際為 `RGP-04/RGP-07/RGP-10`；見 `definition/REVERSE-GAP-DEPENDENCY-GRAPH.tsv`）履行前必先經批4真門呈請與 Owner 明按；不得自動化。
2. RGP-12 promotion 避窗與主體重綁沿用 D-09/D-11 規則；撞窗順延、不自動 promotion。

## D-23｜反向缺口與卡44/gen2 邊界（ND-R9-007、D-18）

1. 卡44/gen2 為介面正本；反向缺口不得平行重造看板任務圖／卡契約／真門／帳本對帳。
2. 只引用 `INTERFACE-MANIFEST.json` v1.0.0（sha256 `2a8d3bcc…`）條目 ID。

## D-24｜下一批入口與停點（ND-R4-004、ND-R6-002）

1. Owner 接受本 delta 後另建下一批佇列；本票於 Owner 接受後停。
2. 下一批 S1 開工前須完成 D-11 主體重綁（若期間發生卡46/48 合併或 baseline 變更）。

## 逐列凍結表（18 列，摘要）

| # | gap_id | 內容 | 九維 ID | orphan | depends_on | 驗收（摘要） |
|---|---|---|---|---|---|---|
| 1 | `RGP-01` | 全自動工廠主編排：意圖→領域 GENIE 產線、階段狀態與 recovery | `ND-R3-001;ND-R8-001` | NO | `-``` | 驗收寫死：全工廠主編排 runnable；intent→domain GENIE 產線可重跑；每階段狀態機＋recovery 附真任務 receipt；故障注入… |
| 2 | `RGP-02` | 領域 GENIE 模型／模板／裝配器（不限電商） | `ND-R2-005;ND-R8-002` | NO | `RGP-01``` | 驗收寫死：至少一領域 GENIE 模型/模板/裝配器由資料驅動生成且可重建；輸入輸出 schema 封閉；正負例＋recovery＋三態結案；不得只交 fixt… |
| 3 | `RGP-03` | 一人公司自動營運 runtime：選品/建站/上架/行銷/客服/分析 | `ND-R2-002;ND-R4-003;ND-R8-002` | NO | `RGP-02``` | 驗收寫死：一人公司營運 runtime 對選品/建站/上架/行銷/客服/分析各一真任務 receipts（TEST_ENV_ONLY 隔離外部面）；每 conn… |
| 4 | `RGP-04` | 60 歲長者語音優先入口：ASR、意圖讀回、確認、可撤回 | `ND-R1-001;ND-R2-002` | NO | `-``/TRUE_GATE` | 驗收寫死：語音入口 ASR→意圖讀回→確認→可撤回 全鏈 receipts；隱私與憑證面先過真門；不得以文字模擬冒充語音。… |
| 5 | `RGP-05` | GENIE 總管＋領域 GENIE 接縫與 ARTIFICIAL opt-in 人格規格 | `ND-R1-003;ND-R3-002;ND-R3-005` | NO | `-``` | 驗收寫死：總管＋領域 GENIE 接縫契約（IF-02/IF-06）與 ARTIFICIAL opt-in 人格規格；負測未 opt-in 不得注入人格；D-1… |
| 6 | `RGP-06` | 領域 GENIE 端到端真任務驗收：從語音意圖到可運營成果 | `ND-R4-003;ND-R6-001;ND-R9-004` | NO | `RGP-01``` | 驗收寫死：領域 GENIE 端到端真任務（語音意圖→可運營成果）至少一例 L3 REAL_TASK_RECEIPT；缺工單/呼叫面/receipt 不得 PAS… |
| 7 | `RGP-07` | 真 connector 類別：商店平台、客服、廣告、付款（付款／憑證走真門） | `ND-R5-005;ND-R8-002` | NO | `-``/TRUE_GATE` | 驗收寫死：真 connector 類別（商店平台/客服/廣告/付款）逐一真門呈請；付款/憑證永不得自動；負測試圖繞真門必紅。… |
| 8 | `RGP-08` | 領域資料／商品／客服知識裝配與 CAME 寫入閘 | `ND-R8-003;ND-R8-004` | NO | `-``` | 驗收寫死：領域資料/商品/客服知識裝配經 CAME 寫入閘；accepted ERC + append-only journal receipts；繞閘寫入負測… |
| 9 | `RGP-09` | 營運自動化排程／事件監控（不得新增第二 scheduler；需接 AES/宿主） | `ND-R5-001;ND-R8-001` | NO | `-``` | 驗收寫死：排程/事件監控接 AES/宿主既有 scheduler，不得新增第二 scheduler；負測偵測第二 scheduler 必紅。… |
| 10 | `RGP-10` | 領域 GENIE activation／交付／回滾真門規格 | `ND-R5-005;ND-R6-004` | NO | `-``/TRUE_GATE` | 驗收寫死：領域 GENIE activation/交付/回滾規格＋回滾演練 receipts；真門另按；不得自動 activation。… |
| 11 | `RGP-11` | 能力標籤接縫：領域能力→factory 能力→host adapter 標籤 | `ND-R8-003;ND-R9-005` | NO | `-``` | 驗收寫死：能力標籤接縫（CAP-*）未知標籤 fail-closed；標籤不得附帶高於基線 ID 的宣稱等級；負測未知標籤必拒。… |
| 12 | `RGP-12` | promotion 避窗與主體重綁：卡42 ±72h、卡46/48 hotfix | `ND-R7-005;ND-R9-004` | NO | `-``` | 驗收寫死：promotion 避窗（卡42 ±72h）自動檢查＋主體重綁 rebind receipt（old/new subject、changed_file… |
| 13 | `RGP-13` | 真多人格移除後的 SPFR/ARTIFICIAL 差異測試 | `ND-R3-005;ND-R8-004` | NO | `-``` | 驗收寫死：真多人格移除後 SPFR/ARTIFICIAL 差異測試；負測殘留多人格欄位必紅；D-13 條款對位。… |
| 14 | `RGP-14` | Muse L1 宿主 adapter 與 Hermes 後續軌 adapter | `ND-R5-002;ND-R9-005` | NO | `-``` | 驗收寫死：Muse L1 宿主 adapter＋Hermes 後續軌 adapter 介面 receipts；host_authenticity=false 欄… |
| 15 | `RGP-15` | 外部輪子近三周熱門資料補查與 current-consensus 更新 | `ND-R5-003;ND-R5-006` | NO | `-``` | 驗收寫死：U1 allowlist 授權後近三周熱門資料補查＋current-consensus 更新；無 U1 授權則全部熱度標 UNVERIFIED_WEB… |
| 16 | `RGP-16` | 成本只記錄的帳本欄位／報表與無配額語意回寫 | `ND-R5-004;ND-R8-005` | NO | `-``` | 驗收寫死：成本只記錄帳本欄位/報表＋無配額語意回寫；負測任何配額懲罰欄位必紅（D-03）。… |
| 17 | `RGP-17` | full factory 真任務 oracle、故障注入負測與封閉 schema | `ND-R7-004;ND-R8-006` | NO | `RGP-01``` | 驗收寫死：full factory 真任務 oracle＋故障注入負測＋封閉 schema；D-07/D-08 形狀；缺一不得 PASS。… |
| 18 | `RGP-18` | 完整形 AMBP 新條款/追溯/測試擴編（不重編舊 42 條） | `ND-R6-002;ND-R7-006` | NO | `-``` | 驗收寫死：完整形 AMBP 新條款/追溯/測試擴編，不重編舊 42 條；只 additive；引用 baseline ID+digest；二席 blocking… |

> 完整驗收與錨點見 `definition/REVERSE-GAP-18-FREEZE.tsv`；本檔 `CANDIDATE_FOR_OWNER_ACCEPTANCE`。
