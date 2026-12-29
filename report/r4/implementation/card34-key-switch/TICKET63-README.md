# 卡34｜GUI Key Switch（票63 索引）

**宣稱上限**：`PRIVATE_SELF_USE / NOT_RELEASED / CANDIDATE_HOLD / LOCAL_TEST_ENV_ONLY`。

## 做了什麼／沒做什麼

- 上推 GUI scripts、qualification test、41 檔 closeout/evidence/aes/review，以及 `CARD34-SEALED-READBACK.json` snapshot。
- 原件封存 zip 與 `CARD34-SEALED-READBACK` 記舊 root manifest `b26a42b5…`（549 entries）；本包不覆寫 root `RELEASE-MANIFEST.json`，以本包與 repo 根 manifest 為本次上推表。
- 殘餘：真 KEY 實測未跑、未上推、無帳號身分驗證、備份政策張力、Go 舊 process env、WindowsApps 捷徑、R7/R8、卡23 standing gate WAIT；承接 Owner／main／卡23。

## 證據 manifest 與重跑入口

- 原件 manifest SHA-256：`baba92ada7b7f5bc49853d794ec0afa168b34795739bf273b3c0eae6208e9d50`（原檔如在本包內，以原件為準；未改 bytes）。
- 本次上推全樹逐檔 sha256 見 repo 根 `TICKET63-PUSH-MANIFEST.json`；fresh clone 可用同一表逐檔重算。
- 重跑入口：以 `evidence/sealed-evidence.json`（43 檔）與 repo 根 manifest 重驗；`python -B -m pytest CMITP/tests/qualification/test_cmitp_key_switch.py`。

## 原始對照與例外

`CARD34-SEALED-READBACK.json` SHA-256：`9c870121e81bcca738601e2603762659f5c0dec5e4ebc8fb532f7b8826c00a0d`。
