# Ticket 65｜CMITP 殘餘核銷索引（additive-only）

**宣稱上限**：`TEST_ENV_ONLY`／`NOT_RELEASED`／`CANDIDATE_HOLD`（依卡51／卡58原件）；`host_authenticity_verified=false`；`formal_qualification=false`；`production_release=false`；`owner_acceptance=PENDING_OWNER`（卡58）。未改 repo root 既有檔、未改任何結案原文／封存 bytes、未刪檔、未打 release tag、未 force-push、未重寫歷史。

## 1. 卡51 同名 4 檔 root sync（票63 HOLD 殘餘）→ dated 命名空間快照

- hash 比對（local root vs remote root @ anchor `994d7f78`）：`README.md`、`HANDOFF.md`、`CLOSEOUT.md`、`RELEASE-MANIFEST.json` **4/4 不同**（0 去重）。
- 處置：**root 不動**（不覆寫、不取代、不刪除）；整包 4 檔以 dated 命名空間子目錄新增上推：
  `report/r4/implementation/ticket65-residual-clearance/card51-root-sync-2026-12-30/`
- 原路徑→repo 路徑對照（原始 root 路徑 → repo 路徑）：

| 原始 root 路徑 | repo 路徑 | 本地 sha256 | 遠端 root sha256 |
|---|---|---|---|
| `README.md` | `report/r4/implementation/ticket65-residual-clearance/card51-root-sync-2026-12-30/root/README.md` | `221ebadb…` | `a1a66bd7…` |
| `HANDOFF.md` | `report/r4/implementation/ticket65-residual-clearance/card51-root-sync-2026-12-30/root/HANDOFF.md` | `a8833da2…` | `b162cf52…` |
| `CLOSEOUT.md` | `report/r4/implementation/ticket65-residual-clearance/card51-root-sync-2026-12-30/root/CLOSEOUT.md` | `5ac81d49…` | `aba9e1e7…` |
| `RELEASE-MANIFEST.json` | `report/r4/implementation/ticket65-residual-clearance/card51-root-sync-2026-12-30/root/RELEASE-MANIFEST.json` | `b4a8df39…` | `cdb589e2…` |

- 逐檔完整 sha256、diff 分類、capture 時間見 `…/card51-root-sync-2026-12-30/ROOT-SYNC-MANIFEST.json`。
- 保留揭露：本包之 `RELEASE-MANIFEST.json` 是 dated 快照，**非** canonical root manifest，也**非**卡51 封存 readback 釘版（readback 記 `1a2a0a73…`／121,528 B／576 entries 僅存本地 scratch ZIP）；本地快照捕獲時對現行工作區重算 0 missing、47 mismatches（後續非卡51工作改動）。前 3 檔本地 bytes＝遠端原 bytes 為後綴＋前置 CURRENT STATUS（+12／+36／+19 行、0 刪）。本包不宣稱 root status 已同步至遠端根。

## 2. 卡58 disclosure 一處 → additive errata（原件不動）

- Errata：`report/r4/implementation/ticket65-residual-clearance/card58-errata/ERRATA-INDEX.md`／`.json`（`T65-E-01`）。
- 分類：`RESIDUAL_DISCLOSURE`（證據文字／出處不一致＋本機路徑衛生）；`claim_discrepancy=false`；**無 key／token／密碼值**（憑證樣式命中 0；`value_recorded=false`）。
- 事實：`scripts/03_secretscan.py` L11/L25/L41 與 `canary/run_canary.py` L37/L76/L335/L374 含本機 absolute keystore 路徑（本索引遮罩，不重印）與 `read_store()` 呼叫；`evidence/secret-pii-scan.json` 記 `keystore_exact_value_check_performed=true`（`hit_count=0`）與 second-seat 文字「未讀 keystore」不一致（second seat 自身未讀屬實，但掃描證據文字會讀成整個 evidence pass 亦未讀）。
- 處置：**原件不動**（不改封存 bytes、不回改結案原文／summary／README）；僅新增本 errata 索引；敏感項（本機路徑）在 errata 遮罩去識別；無憑證值可扣留，原件已於票63上推（不重寫歷史），扣留／遮罩狀態於 `ERRATA-INDEX.json` `sensitive_content_register` 登記；交 Owner 決定是否另票參數化路徑與修正證據用語。
- 卡58 掃描結論維持照原件：真憑證命中 0；但不把 `keystore_exact_value_check_performed=true` 升級為「已逐值比對通過」。

機器可讀對照見各包 manifest；本索引不重構任何原缺少件、不以衍生摘要冒充正本。
