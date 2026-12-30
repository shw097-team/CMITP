# Ticket 65｜CMITP 卡58 disclosure additive errata index（原件不動）

**Errata ID**：`T65-E-01`｜**分類**：`RESIDUAL_DISCLOSURE`（殘餘揭露／證據文字不一致＋本機路徑衛生）；`claim_discrepancy=false`（無「宣稱不存在之憑證」被推翻）
**宣稱上限**：卡58 原件 `TEST_ENV_ONLY`；`owner_acceptance=PENDING_OWNER`；`formal_qualification=false`；`production_release=false`。本 errata 不改任何結案原文、不改封存 bytes、不升級宣稱。

## 揭露事實（票63 收據列為待裁定；票65 子件 5 分類入收據）

1. `report/r4/implementation/ticket58-next-stage-enablement/scripts/03_secretscan.py`（3128 B，sha256 `14eebc2094cbb36a179b91eafff38432ddfa9b7a4db1b9204f874909a067c780`）：
   - L11 `KEYSTORE = Path(r"<LOCAL_KEYSTORE_PATH_MASKED>")`（本機絕對路徑；本索引遮罩不重印）
   - L25 `def read_store(path)`；L41 `store = read_store(KEYSTORE)`；L74 輸出 `keystore_exact_value_check_performed`
2. `report/r4/implementation/ticket58-next-stage-enablement/canary/run_canary.py`（25892 B，sha256 `1dc65dcbff4c0a87d80264b22a2072cb69f7253b0c9deddbd6a55b306bfa7e8f`）：
   - L37 同一本機 KEYSTORE 路徑常數；L76 `def read_store`；L335 `store = read_store(KEYSTORE)`；L374 `"CMITP_KEYSTORE_FILE": str(KEYSTORE)`
3. `.../evidence/secret-pii-scan.json`（504 B，sha256 `cdcf693ec00f9682d517e7a6f249dd02878281e3bb61a14f3c32e644eac2b3aa`）：
   - `files_scanned=63`、`hit_count=0`、`hits=[]`、`keystore_exact_value_check_performed=true`、`value_recorded=false`、`claim_ceiling=TEST_ENV_ONLY`。
   - 註：旗標為 true 代表 `read_store` 未拋例外（缺檔回空 map 亦為 true），不構成「已逐值比對」的證明。
4. `.../review/second-seat/SECOND-SEAT-REVIEW.md`（3898 B，sha256 `102195d2eacac0d2758c14ceb638ea1873feb4702b15e440cc7f7cccc7a8b7d3`）L8：「未讀 keystore」；`.json`（10002 B，sha256 `194ef2ecfcddd29d42caf5f66aefc77c3bb58d50bb9cf381ce8fbfc9cbdf3eeb`）L78/L80 同義。
   - 與 `evidence/secret-pii-scan.json` 的 `keystore_exact_value_check_performed=true` 並列時文字張力：second seat 自身未讀屬實，但掃描證據文字讀來像整個 evidence pass 亦未讀。
5. `.../seal/TICKET58-SEAL.zip`（112917 B，sha256 `4301e337b4782793da85a3aa8f66942006750724141273140d7a7291c3273e00`）內含同一 script bytes；`.../seal/SEAL-MANIFEST.json`（6802 B，sha256 `56f5899a7dfdec6ecb2a9e8ee2bca58a9d44d0c326bb7a992be3447e1cc09875`）；`.../README.md`（799 B，sha256 `fff3345282bc4e6439dcf60b19e91490e9b377f943a47416d5eece3160ba894b`）；票63新增 `.../TICKET63-README.md`（1575 B，sha256 `65060d3951d8f5c66c7bccec12efb96d26be058c9951e51ddfdcff94d6f9d061`）。

## 分類與處置

- **分類**：殘餘揭露（documentation/provenance 不一致＋本機路徑衛生），**非**憑證值外洩；`claim_discrepancy=false`。
- **敏感資訊盤點**：無 key／token／密碼值（憑證樣式命中 0；`value_recorded=false`）；有：本機絕對 keystore 路徑（檔名在 errata 遮罩；原 bytes 已由票63 commit `994d7f78` 上推，本票不改歷史）、環境變數名稱（無值）。
- **原件處置**：**原件不動**——不改封存 bytes、不回改結案原文／README／second-seat 文字；僅新增本 additive errata 索引。
- **原件扣留登記**：`original_bytes_withheld=false`（無憑證值；且原件已於票63上推，禁止重寫歷史），於 `ERRATA-INDEX.json` `sensitive_content_register` 照實登記；本 errata 衍生文字對路徑遮罩（去識別）。
- **Owner 裁定項**（本票不做）：是否另票將 keystore 路徑參數化、修正 `SECRET_SCAN` 證據用語（區分 second-seat pass 與 scan generator pass）、以及本機路徑衛生後續。
- **不改宣稱**：卡58 掃描結果仍為真憑證命中 0（`hit_count=0`），但 `keystore_exact_value_check_performed=true` 的證明力照上述註記保留，不升級為「已逐值比對通過」。

## 對照核銷

- 以上 9 檔 sha256／bytes 已在 clone（anchor `994d7f78cba3af4a2716c542a78d5a3d61fa2f77`）與本地逐檔重算相符（`TICKET63-README.md` 僅存在遠端 clone，票63新增）；逐檔清單見 `ERRATA-INDEX.json` `involved_files`。
