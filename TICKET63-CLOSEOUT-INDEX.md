# Ticket 63｜CMITP 結案 delta 索引（additive-only）

**宣稱上限**：`TEST_ENV_ONLY`／`NOT_RELEASED`／`CANDIDATE_HOLD`（依各原件）；`host_authenticity_verified=false`；`formal_qualification=false`；`production_release=false`。未改 root 既有檔、未打 tag、未 force-push。

## 已推包

| 路徑 | 卡／項目 | 原件 manifest／receipt SHA-256 | 備註 |
|---|---|---|---|
| `report/r4/implementation/card34-key-switch/`＋`CMITP/scripts/cmitp_key_switch*.py`＋`CMITP/tests/qualification/test_cmitp_key_switch.py` | 卡34 GUI | subject `sealed-evidence.json=baba92ada7b7f5bc49853d794ec0afa168b34795739bf273b3c0eae6208e9d50`；readback `9c870121e81bcca738601e2603762659f5c0dec5e4ebc8fb532f7b8826c00a0d` | 45 個新增檔；不改既有產品檔 |
| `report/r4/implementation/ticket51-residual-clearance/` | 卡51 closeout | readback `0942f9933d2e3e85b0df6fc8dd733c9b5eff13a3734109e361f70f4b0468c255` | 28 個新增檔（27 report＋readback snapshot）；root `README/HANDOFF/CLOSEOUT/RELEASE-MANIFEST` 因嚴格 additive-only 不覆寫，root sync 留在本地 |
| `report/r4/implementation/ticket58-next-stage-enablement/` | 卡58 | manifest `56f5899a7dfdec6ecb2a9e8ee2bca58a9d44d0c326bb7a992be3447e1cc09875`；反向18 delta `50bb0df4b3e467b82225ebc12bcdec2a188e6541457bb855984dccc2564b5b9b` | 60/60 manifest 驗過＋4 seal metadata；含 `delta/AMBP-DELTA-v0.2-REVERSE-GAP-18.md` |

## 未推／誠實揭露

- **票61／62**、票8+5、SQS、卡53、卡56：未入包、未推。
- 卡51 原件的四個 root sync 檔（`README.md`、`HANDOFF.md`、`CLOSEOUT.md`、`RELEASE-MANIFEST.json`）與既有遠端同名不同內容，依「同名衝突／additive-only」不覆寫；卡34 readback 指向的舊 root manifest `b26a42b5…` 只存在於本地 scratch ZIP，本包不冒充已上推。
- 卡58 封存腳本 `scripts/03_secretscan.py`／`canary/run_canary.py` 含本機 keystore 路徑與 `read_store` 呼叫，且 `evidence/secret-pii-scan.json` 記 `keystore_exact_value_check_performed=true` 與 second-seat 文字「不讀 keystore」不一致；**未包含任何 key 值**，本包不改封存 bytes，照實揭露供 Owner 裁定。
- 宣稱上限依原件：卡34 `PRIVATE_SELF_USE/NOT_RELEASED/CANDIDATE_HOLD`；卡51 `NOT_RELEASED/CANDIDATE_HOLD/TEST_ENV_ONLY`；卡58 `TEST_ENV_ONLY`、`owner_acceptance=PENDING_OWNER`、`formal_qualification=false`、`production/public_release=false`。

## Secret scan

- 新增 137 檔（含 code/test/report）：真憑證命中 0、PII 命中 0；卡58 上述 keystore **路徑／讀取程式碼**不是 key 值，已列為 disclosure。
- CMITP 既有遠端檔案另有 placeholder／公開文件 email；非本次新增。

## 重跑入口

卡34：`python -B -m pytest CMITP/tests/qualification/test_cmitp_key_switch.py`。卡51／卡58：以各自 manifest／closeout 與 repo 根 `TICKET63-PUSH-MANIFEST.json` 重驗；卡58 可依 `FINAL-REPORT.md`／`seal/READBACK.json` 重跑。
