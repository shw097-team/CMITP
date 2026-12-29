# 【票51】CMITP 殘餘無主核銷 — 結案報告

> **狀態**：CLOSED（交付停點＝本報告＋第二席 review＋封存讀回）  
> **宣稱上限**：私人自用／私人夠用運行版；`NOT_RELEASED / CANDIDATE_HOLD`；`TEST_ENV_ONLY`。不宣稱發布、不宣稱 Native E2E、不宣稱 A/B gain、不宣稱正式 J5。  
> **Scope executed**：VT-01～VT-10 結案殘餘 11 列全量核銷、點名 6 項逐項核銷、卡34 收據對照、根目錄 3 份 stale 文件同步、必要隔離實測、第二席 fresh-context 審查、封存讀回。

## 1. 白話結論

1. VT 結案殘餘 `R-01`～`R-11` **11 列全部有 disposition**，零無主；沒有把未跑項目偽裝成 PASS。
2. 點名必核項目全部處理：
   - **Stage5 認知驗收**：以既有 Desktop/Hermes 四項行為收據交叉核銷（`已驗銷帳`）；不重跑付費企業級驗收。
   - **Hermes sandbox 正式寫入／seeding 產品化**：現行產品與 host 仍缺正式 `[windows]` 寫入，且卡23 綁定進行中不得改鎖；**擱置綁觸發**，隔離先驗資料與後續 patch 路徑已登記。
   - **Hermes 真機 rollback**：本票完成「真 Hermes config/state 位元副本」隔離副本 rollback 實測 PASS；真機段與卡23 綁定衝突，**擱置綁觸發**，未硬闖、未中斷 session。
   - **AES/CKRS 雙入口實呼叫**：Desktop AES/CKRS＋Hermes AES/CKRS 共 4 入口實跑 `version` 全 exit 0，呼叫前後 plugin tree hash 不變（`本票實測結清`）。
   - **R-10**：原始定義已定位到 `vt09-residual-table.tsv:11`／`closeout-report.md:83`（最終位元 fresh-context 再審）；本票第二席 fresh-context 審查覆蓋最終工作位元（`本票實測結清`）。
   - **根目錄 stale 同步**：`README.md`／`HANDOFF.md`／`CLOSEOUT.md` 已同步最新口徑；舊文原文保留並明標 `SUPERSEDED`（`本票實作結清`）。
3. 卡23 綁定保護：`CMITP/cmitp.lock.json` sha256 全程維持 `d2428ea4928f085fca64f075b634e497f2e3d54b45639dc96cbe6ff64f1c1166`；standing gate 唯讀查詢 `gate=WAIT`；未跑 tick/apply、未改 lock/profile/host config。
4. 未碰真 KEY、未上推、未新增 router/proxy/gateway/vault/daemon、未重開 v0.2。
5. 第二席 fresh-context 唯讀審查結果：以 `review/second-seat-review.json` 為準；交付前 `blocking=0`，並明標「同模型 bounded，不冒充異源 assurance」。封存讀回見 `TICKET51-SEALED-READBACK.json`。

## 2. 原件真相與九維先行門

- 九維簡表：`NINE-DIM.md`（用戶現況／原始意圖／設計原意／需求痛點／技術選型／目標／要求／功能／能力，逐維原件錨點）。
- 原始對照核銷：`SOURCE-RECONCILIATION.tsv`（20 列）＋ `SOURCE-RECONCILIATION.md`。
- 原件核對：
  - `implementation-disposition.tsv`：91 列、91 unique id；`PASS_ISO=43`、`PASS_AUDIT=7`（50 PASS）、`PARTIAL_HOLD=35`、`NOT_RUN_HOLD=6`（41 HOLD）；與 `vt09-ac-relabel-91.json` 逐 id 一致（`evidence/source-audit.json`）。
  - 殘餘表 `vt09-residual-table.tsv`：表頭 6 欄＋11 列 `R-01..R-11` 完整、無空欄。
  - R-10 原始定義：`vt09-residual-table.tsv:11`（並見 `closeout-report.md:83`）＝「Independent fresh-context re-review of final committed bytes pending」；與 AES 治理 R-10（host attestation）分開，不混用。
  - 卡34 收據：`CARD34-SEALED-READBACK.json`、`card34-key-switch/closeout-report.md`；本票重算 sealed-evidence、舊 manifest snapshot、seal zip（45 entries）與 43 檔 subject 全 match；35/35 與 82/82 收據存在（`evidence/card34-seal-readback.json`）。
  - 衍生層：1 號看板卡51/36/23 卡面與 Muse CKRS 報告在 workspace 未找到獨立檔，記 `UNAVAILABLE_NOT_FOUND / UNVERIFIED`；卡34 以原件結案正本核銷，不以卡面自證。

## 3. 本票實測與收據

| 項目 | 結果 | 收據 |
|---|---|---|
| 工具鏈與 lock 指紋 | AES 1.1.2 / CKRS 0.9.0 / PA 0.6.1 / FDE 0.5.1；lock sha 不變；AES doctor `reviewer_gate=READY` | `evidence/toolchain-receipt.json` |
| AES/CKRS 雙入口實呼叫 | Desktop AES/CKRS＋Hermes AES/CKRS 四入口 `version` 全 exit 0；pre/post tree hash 全不變 | `evidence/aes-ckrs-dual-entry-call.json` |
| Hermes rollback 隔離副本 | 真 config/state copy；`rollback --host hermes --to-lkg --json` exit 0；`lkg_restored=true`；還原 sha `fc914a30…`＝baseline；preserved digest `73e2fd2f…`；真 host 全不變 | `evidence/hermes-rollback-isolated.json`、`.stdout.raw.json`、`.stderr.raw.txt` |
| Stage5 認知驗收 | Desktop 四項 PASS、Hermes 四項 PASS、雙宿主 consistency 四項 PASS；初版 degraded 由 rerun 收據 supersede | `evidence/stage5-cognitive-acceptance.json`、`capability-probes.json`、`stage5-hermes-rerun.json` |
| 卡23 / standing gate | 唯讀查詢 `gate=WAIT`、`lock_match=true`、Hermes/Desktop 均非安靜；查詢前後 state/lock/config hashes 不變 | `evidence/standing-gate-readonly.json` |
| 卡34 封存讀回 | sealed-evidence sha、manifest snapshot sha、seal zip sha／45 entries、43 subject 全 match；35/35＋82/82 在場 | `evidence/card34-seal-readback.json` |
| 根目錄文件同步 | README/HANDOFF/CLOSEOUT 前置 CURRENT STATUS；舊文 bytes 原樣保留為 superseded；舊口徑 marker 仍在 | `evidence/root-docs-sync.json` |
| 秘密/PII 掃描 | 0 命中（見 `evidence/secret-pii-scan.json`） | `evidence/secret-pii-scan.json` |
| 第二席審查 | fresh-context 唯讀；verdict／blocking 見 review 檔 | `review/second-seat-review.json`、`review/second-seat-review.md` |
| 封存讀回 | manifest verify ok；seal zip readback 一致 | `TICKET51-SEALED-READBACK.json`、`scratch/ticket51-seal/` |

## 4. 殘餘 11 列 disposition 摘要

完整逐列（含理由、錨點、觸發、最遲檢視日期、承接者）見 `RESIDUAL-DISPOSITION.tsv`。

| ID | Disposition | 一句話 |
|---|---|---|
| R-01 | 過規格降照帳 | Vercel 無 freeform apply_patch；catalog 已 null；Go 主線承擔 freeform／shell 可編輯；provider/Codex 變更時重驗。 |
| R-02 | 過規格降照帳 | Vercel 無 code_mode_only exec；Code Mode 留 Go；provider/Codex 變更時重驗。 |
| R-03 | 過規格降照帳 | 不故意燒 5h 窗；403 演練乾淨、credits 不變；80% 告警／resets_at／人工確認；自然撞牆才補錄。 |
| R-04 | 擱置綁觸發 | Desktop 真宿主新 lock 寫入由卡23 綁定負責；gate WAIT；最遲 `2027-01-01T23:59:59+08:00`；承接 `standing-host-binding system / main`。 |
| R-05 | 擱置綁觸發 | Hermes 真宿主新 lock／Vercel profile 綁定同由卡23 綁定負責；gate WAIT；同上期限與承接者。 |
| R-06 | 已驗銷帳 | 推論 key 可讀 credits 屬供應商行為；監控 key 分離、等值 fail-closed、owner-only ACL、403 演練已證。 |
| R-07 | 過規格降照帳 | Thin pack 不是安全沙箱；Job Object／timeout tree kill／orphan grandchild 測試已列 82 案；native detached boundary 明列未證不升格。 |
| R-08 | 過規格降照帳 | Q 臂在 disposable scratch 用 danger-full-access；不宣稱 sandbox isolation；真 host 用自身 sandbox。 |
| R-09 | 過規格降照帳 | 1M 飽和未測；900k auto-compact 與 256k/512k 記憶已證；1M 僅 metadata 且附條件；長任務逼近時重驗。 |
| R-10 | 本票實測結清 | 第二席 fresh-context 對最終位元審查；blocking=0（同模型 bounded 明標）。 |
| R-11 | 過規格降照帳 | Release 不在本票；維持 `NOT_RELEASED / CANDIDATE_HOLD`、`NO_GAIN` 不變。 |

## 5. 點名項目 disposition 摘要

完整表見 `NAMED-ITEM-DISPOSITION.tsv`；卡34 13 列另見 `CARD34-RECONCILIATION.tsv`。

| 項目 | Disposition | 證據／限制 |
|---|---|---|
| Stage5 認知驗收 | 已驗銷帳 | 以既有 Desktop/Hermes 四項行為及一致性收據核銷；`evidence/stage5-cognitive-acceptance.json`。 |
| Hermes sandbox 正式寫入／seeding 產品化 | 擱置綁觸發 | 改 locked template 會破壞 accepted lock；改 Hermes host profile 會與卡23 綁定衝突。觸發＝卡23 結案或下一個 accepted lock revision；最遲 `2027-01-01`；承接 main / standing system。 |
| Hermes 真機 rollback | 擱置綁觸發 | 隔離副本實測 PASS；真機段需安靜窗口＋LKG＋失敗回退，與卡23 綁定衝突；同上觸發／期限／承接者。 |
| AES/CKRS 雙入口實呼叫 | 本票實測結清 | 四入口 `version` 全 exit 0、零寫入；`evidence/aes-ckrs-dual-entry-call.json`。 |
| R-10 | 本票實測結清 | 第二席 fresh-context review；原件定義 `vt09-residual-table.tsv:11`。 |
| 根目錄文件 stale 同步 | 本票實作結清 | README/HANDOFF/CLOSEOUT 最新口徑＋舊文 superseded；`evidence/root-docs-sync.json`。 |
| 密鑰檔 ACL 收緊（R8 PENDING 第 5 項） | 已驗銷帳 | VT-02 `acl-evidence.json` 19 項 owner-only、inheritance protected。 |

## 6. RCA／修補紀錄

- **修補 1（文件假現況）**：根目錄 README/HANDOFF/CLOSEOUT 仍寫 44 PASS/47 HOLD、Desktop/Hermes 未啟用、A/B 未執行等舊口徑。RCA：後續票只改各自子目錄，未回寫根入口。修補：前置 CURRENT STATUS，舊文原樣保留並標 `SUPERSEDED`；以 suffix byte equality 驗證未刪歷史（`evidence/root-docs-sync.json`）。
- **修補 2（證據產生器漏遮罩）**：子代理初版 `aes-ckrs-dual-entry-call.json` 與工具鏈 receipt 的 nested stdout JSON 含 workspace/user 絕對路徑。RCA：先解析後遮罩流程漏了 nested JSON。修補：遞迴遮罩為 `<USER_HOME>`/`<WORKSPACE_ROOT>`，保留原 stdout hash 並註記「post-capture sanitized」；掃描 0 命中。
- **無其他 blocking 級缺陷**：未發現需要修改 locked 產品檔、鎖或真實 host config 的假完成級問題；需真機寫入/回滾者依硬約束擱置綁觸發，未越界。

## 7. 放掉的東西最壞會怎樣

- **卡23 綁定未收斂（R-04/R-05）**：Desktop 仍 Go-only、Hermes 仍舊 lock；新的 Vercel provider/profile 可能要等安靜窗口或到期呈報才套用；不影響現行 Go 正式路線。
- **Hermes sandbox `[windows]` 未產品化、真機 rollback 未跑**：若新 Hermes home 未 seed 且未帶 override，可能重觸發 UAC 提示；真機 rollback 仍需維護窗口實證。現有 seeded state 與隔離副本測試降低風險，未宣稱全完成。
- **Vercel Q3/Q4 與 429/1M**：某些自動編輯／Code Mode 長任務需回 Go；真正 5h 撞牆或近 1M 任務可能行為不同，已有配額告警與 900k 壓縮補償，不宣稱性能承諾。
- **R-07／R-08**：Thin pack 不提供安全沙箱邊界；若執行長期 detached 子程序或把隔離 Q 臂當安全證明，會超標；本票明文不升格。
- **真 KEY 實測／上推／release**：未做；在 Owner 授權前不得宣稱真供應商換 KEY 已驗、遠端已更新或產品可發布。

## 8. 硬約束遵守聲明

- 未讀取、未記錄、未輸出任何真 KEY 值；測試／掃描全用假值或既有非秘密收據。
- 未改 `CMITP/cmitp.lock.json` 與 locked product files；lock sha 維持 accepted digest；未改 host profile；未跑 standing tick/apply；未中斷 Owner session。
- 未做多帳號輪換、撞牆自動換帳號、router/proxy、派工判別；未擴新功能；未重開 v0.2。
- 未 push；未改 AMBP/ADMISSION、未升格 product release、未宣稱 Native E2E/A/B gain/J5。

## 9. 看板卡51／卡36 回寫建議

- **卡51**：建議回寫 `DONE / 私人運行版殘餘核銷完成`，附：
  - `report/r4/implementation/ticket51-residual-clearance/RESIDUAL-DISPOSITION.tsv`（11/11）
  - `review/second-seat-review.json`（blocking=0）
  - `TICKET51-SEALED-READBACK.json`（封存讀回）
  - 宣稱上限：`NOT_RELEASED / CANDIDATE_HOLD`；下一真門：Owner 上推／真 KEY 實測／release 授權。
- **卡36**：卡面原件在 workspace 未找到（`UNAVAILABLE_NOT_FOUND`）；本票不臆造其內容。若卡36 為本殘餘承接／追蹤卡，建議只回寫「由票51收斂，詳見卡51結案；卡36原件待補」；若無原件，不得由本票代簽完成。

## 10. 停點

本票到「逐列 disposition＋第二席 blocking 0＋封存讀回＋結案報告」即停。後續真 KEY 在場實測、上推發布、release 或卡23 綁定後真機寫入，均待 Owner 另行授權；不自動續跑、不擴張範圍。
