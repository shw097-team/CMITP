# 05 — Feasibility, single-Owner and unattended automation audit（R4）

## 1. Construction feasibility

- `R4-REQ-01..26` 與 91 AC、42 WO 均有 trace/oracle 欄位；DAG 42 nodes 無循環，spike/oracle/minimal loop 排在 install/rollout 前。
- 介面契約已補齊：`acceptance/cli-interface.tsv` + `acceptance/cli-json-envelope.schema.json` + `acceptance/receipt-contract.tsv`（CMITPReceiptV2）。
- Host binding、transaction、quiesce、rollback/LKG、Hermes remediation、credential canary 均有具名 WO 與 exit gate。

## 2. Single Owner and role separation

- RACI：Owner（保留決策）、Maker/canonical writer（唯一內容 writer）、三條 read-only research lanes、Controller（loop/receipt only）、Independent reviewer、AES/FDE Assurance、Publisher。
- 共享 artifact 同一時間只有一個 writer；controller 不改內容；reviewer read-only/no-repair；A/B 兩臂隔離 CODEX_HOME/session/cache。

## 3. Unattended automation envelope

- `report/r4/construction-lease.json` 固定：allowed/read-only paths、route、bounds（wall time、paid calls/stage、max output tokens、retry limits、per-run validity）、stop conditions、checkpoint/resume/UNKNOWN 規則。
- routine 步驟為 inspect、plan、isolated qualification、bounded tests、RCA/repair/regression；Owner 保留發布、secret、安全、scope、預算/多 Key、真宿主 mutation 超出 lease。
- `R4-AC-23` 必須涵蓋 S1→S5 的隔離/受控閉環、故障注入、checkpoint/resume、rollback、零 routine Owner intervention；僅 S0-S2 不足以 PASS。
- 目前尚未實際執行下游 S1-S5 無人值守 run；列為 implementation qualification，不冒充 PASS。

## 4. Source future-intent handling

- `future-intents.tsv` 為 non-normative，保留來源長期項目與定位；不捏造版本、不加入本次 CMITP v0.1.0 驗收 gate。

## 5. Result

**FEASIBILITY / AUTOMATION DESIGN = PASS**；unattended implementation dry-run 是後續產品 qualification HOLD，非本次 AMBP 施工准入缺口。
