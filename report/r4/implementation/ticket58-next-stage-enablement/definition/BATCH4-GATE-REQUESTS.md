# 批4 逐門呈請清單（真門 7 列，皆未按）

> 來源：`OWNER-TRUE-GATE-QUEUE.tsv`（7 列，sha256 `dc7b2e63b34f694318b647197336886138c8af335c802de17c24b24ad825ee55`）。
> `GENIE-MAKER-EXPANSION` `BATCH-SEQUENCE.tsv` 載 BATCH-4 = 0 列（真門批不入 73 分母）；本清單為 CARD21 真門佇列逐門呈請，非分母擴張。
> 每門四欄：做什麼／不可逆點／金額憑證發布面／回退。本票只備呈請、不按、不執行。

## C21-OTG-01（HCS-S5-006／NEW；MEDIUM；到期 2027-01-15）
- **做什麼**：Owner ACCEPT 或 REJECT MODEL-CHAIN-DECISION 候選（TUNED-PACKAGE / MODEL-CHAIN-DECISION）；本票只備呈請，不代按。
- **single act**：Owner ACCEPT or REJECT MODEL-CHAIN-DECISION
- **不可逆點**：否（決策記錄 owner_acceptance；未改 active routing、未切換模型鏈）。若 ACCEPT 後才進入後續實作/呈請；本票不執行。
- **金額／憑證／發布面**：金額：本門無新購（維持已付額度）；憑證：不新增/不輸入；發布：不發布。active_routing_changed=false 不變。
- **回退**：維持 direct official route 現狀；router 仍僅 fallback-only；不改任何 config/路由。
- **未按後果**：Direct official route remains; router fallback-only; no active routing change；到期後：到期未按：自動失效、重新分類並自動呈報 Owner
- **狀態**：petition_ready=True pressed=False；`PETITION_READY_NOT_PRESSED`
- **原件錨點**：`C:\Projects\Agent_Workspace\AES_Workspace\CARD21-B-LEDGER-2026-12-29\queues\OWNER-TRUE-GATE-QUEUE.tsv#C21-OTG-01`；evidence: `AES/evidence/p2/MODEL-CHAIN-DECISION.json; AES/evidence/p2/TUNED-PACKAGE.json; construction/SWNF-GENIE-L1L2-L3-FLEET-2026-12-28-01/evidence/T02/DUAL-RUN-DIFF.json`

## C21-OTG-02（HCS-S7-038／R-06；MEDIUM；到期 2027-01-05T00:00:00Z）
- **做什麼**：Owner 在場按一次 UAC（S-grade thin signing / T12 前置）；需 present window + subject re-verify。
- **single act**：Owner presses one UAC once in present window
- **不可逆點**：是（提權/簽章面動作，需本人 OS 提示；本票不觸發）。
- **金額／憑證／發布面**：金額：無；憑證：OS 提權面（不接觸金鑰值）；發布：無。
- **回退**：窗到期自動失效；未按則 S-grade thin signing 維持凍結、TEST_ENV_ONLY。
- **未按後果**：S-grade thin signing stays frozen; TEST_ENV_ONLY；到期後：到期未按：自動失效、重新分類並自動呈報 Owner
- **狀態**：petition_ready=True pressed=False；`PETITION_READY_NOT_PRESSED`
- **原件錨點**：`C:\Projects\Agent_Workspace\AES_Workspace\CARD21-B-LEDGER-2026-12-29\queues\OWNER-TRUE-GATE-QUEUE.tsv#C21-OTG-02`；evidence: `AES/AMBP/governance/R-01..R-14-DISPOSITION.tsv; P1 以 freeze subject 綁定＋審查前後 subject 對照；protected runner 更新打包入一次 UAC 預驗包，未啟用 S 簽章`

## C21-OTG-03（HCS-S7-047／NEW；MEDIUM；到期 2027-01-05T00:00:00Z）
- **做什麼**：Owner 完成 gh login（如需要）以驗證 T11 remote facts 並評估 6 conditions（條件式 push）。
- **single act**：Owner completes gh login (if needed) so T11 remote facts can be verified and 6 conditions evaluated
- **不可逆點**：是（若條件全過且 push 即對外送出版本；本票不執行 push）。
- **金額／憑證／發布面**：金額：無；憑證：gh 登入會話（Owner 自理，本票不碰）；發布：remote push/readback 面。
- **回退**：不 push 即無外部變更；未按則授權 2027-01-05 失效，local sealed baseline 保留。
- **未按後果**：No push/remote readback; local sealed baseline remains; authorization lapses 2027-01-05；到期後：到期未按：自動失效、重新分類並自動呈報 Owner
- **狀態**：petition_ready=True pressed=False；`PETITION_READY_NOT_PRESSED`
- **原件錨點**：`C:\Projects\Agent_Workspace\AES_Workspace\CARD21-B-LEDGER-2026-12-29\queues\OWNER-TRUE-GATE-QUEUE.tsv#C21-OTG-03`；evidence: `construction/AES-P2-UPGRADE-2026-12-29-01/evidence/T11/CONDITIONAL-PUSH-RESULT.json; AES/evidence/p2/P2-POLICY-PACK-STANDING.json`

## C21-OTG-04（HCS-S7-048／NEW；MEDIUM；到期 2027-01-05T00:00:00Z）
- **做什麼**：Owner 在場按一次 UAC（T12 tail）；每窗最多一次、總重試 2。
- **single act**：Owner presses one UAC prompt once in present window
- **不可逆點**：是（提權面動作；本票不觸發）。
- **金額／憑證／發布面**：金額：無；憑證：OS 提權面；發布：無。
- **回退**：未按即無提權；S-grade thin signing 維持凍結；2027-01-05 失效。
- **未按後果**：No elevation; S-grade thin signing remains frozen; TEST_ENV_ONLY；到期後：到期未按：自動失效、重新分類並自動呈報 Owner
- **狀態**：petition_ready=True pressed=False；`PETITION_READY_NOT_PRESSED`
- **原件錨點**：`C:\Projects\Agent_Workspace\AES_Workspace\CARD21-B-LEDGER-2026-12-29\queues\OWNER-TRUE-GATE-QUEUE.tsv#C21-OTG-04`；evidence: `construction/AES-P2-UPGRADE-2026-12-29-01/evidence/T12/UAC-TAIL-RESULT.json; AES/evidence/p2/P2-POLICY-PACK-STANDING.json`

## C21-OTG-05（HCS-S8-008／NEW；MEDIUM；到期 2027-01-15）
- **做什麼**：Owner ACCEPT 或 REJECT 候選 model chain（TUNED-PACKAGE 對應列）。
- **single act**：Owner ACCEPT or REJECT MODEL-CHAIN-DECISION
- **不可逆點**：否（決策記錄；active routing 不變）。
- **金額／憑證／發布面**：金額：無新購；憑證：不新增；發布：無。
- **回退**：direct official route 不變；active routing 不變；到期自動失效並重新分類呈報。
- **未按後果**：Direct official route remains; router fallback only; active routing unchanged；到期後：到期未按：自動失效、重新分類並自動呈報 Owner
- **狀態**：petition_ready=True pressed=False；`PETITION_READY_NOT_PRESSED`
- **原件錨點**：`C:\Projects\Agent_Workspace\AES_Workspace\CARD21-B-LEDGER-2026-12-29\queues\OWNER-TRUE-GATE-QUEUE.tsv#C21-OTG-05`；evidence: `AES/evidence/p2/MODEL-CHAIN-DECISION.json; AES/evidence/p2/TUNED-PACKAGE.json; probes/RESULTS.json#model_chain`

## C21-OTG-06（HCS-S8-009／NEW；MEDIUM；到期 2027-01-15）
- **做什麼**：Owner ACCEPT 或 REJECT model chain 候選（TUNED-INDEPENDENT-REVIEW 對應列）。
- **single act**：Owner ACCEPT or REJECT model chain candidate
- **不可逆點**：否（決策記錄；active routing 不變）。
- **金額／憑證／發布面**：金額：無新購；憑證：不新增；發布：無。
- **回退**：direct route 不變；到期自動失效並重新分類呈報。
- **未按後果**：No active routing change; direct route remains；到期後：到期未按：自動失效、重新分類並自動呈報 Owner
- **狀態**：petition_ready=True pressed=False；`PETITION_READY_NOT_PRESSED`
- **原件錨點**：`C:\Projects\Agent_Workspace\AES_Workspace\CARD21-B-LEDGER-2026-12-29\queues\OWNER-TRUE-GATE-QUEUE.tsv#C21-OTG-06`；evidence: `AES/evidence/p2/TUNED-PACKAGE.json; AES/evidence/p2/TUNED-INDEPENDENT-REVIEW.json`

## C21-OTG-07（HCS-S8-022／R-P1-05；MEDIUM；到期 2027-01-05T00:00:00Z）
- **做什麼**：Owner 在場按一次 UAC（R-P1-05／T12 UAC 尾）；subject re-verify 後一次。
- **single act**：Owner presses one UAC prompt once in present window
- **不可逆點**：是（提權面動作；本票不觸發）。
- **金額／憑證／發布面**：金額：無；憑證：OS 提權面；發布：無。
- **回退**：未按則無提權；S-grade thin signing 維持凍結；2027-01-05 失效。
- **未按後果**：No elevation; S-grade thin signing remains frozen; TEST_ENV_ONLY；到期後：到期未按：自動失效、重新分類並自動呈報 Owner
- **狀態**：petition_ready=True pressed=False；`PETITION_READY_NOT_PRESSED`
- **原件錨點**：`C:\Projects\Agent_Workspace\AES_Workspace\CARD21-B-LEDGER-2026-12-29\queues\OWNER-TRUE-GATE-QUEUE.tsv#C21-OTG-07`；evidence: `AES/AMBP/governance/RESIDUAL-LEDGER.jsonl; AES/evidence/p2/P2-TRUST-PREPACKAGE-REPORT.json; construction/AES-P2-UPGRADE-2026-12-29-01/evidence/T12/UAC-TAIL-RESULT.json`
