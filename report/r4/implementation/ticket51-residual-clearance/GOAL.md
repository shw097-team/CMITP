# 【票51】CMITP 殘餘無主核銷 — GOAL

> 狀態：ACTIVE  
> 宣稱上限：私人自用／私人夠用運行版；`NOT_RELEASED / CANDIDATE_HOLD`；`TEST_ENV_ONLY`  
> 單一寫者：main agent；研究／審查子代理唯讀或只寫各自指定 evidence 檔。

## 目標

以 `CMITP_Workspace` 內原件為唯一事實層，完成：

1. VT-01～VT-10 結案殘餘 11 列（`R-01`～`R-11`）逐列 disposition，零無主；
2. 點名項目逐項核銷：Stage5 認知驗收、Hermes sandbox 正式寫入／seeding 產品化、Hermes 真機 rollback、AES/CKRS 雙入口實呼叫、R-10、根目錄文件 stale 同步；
3. 根目錄 `README.md`、`HANDOFF.md`、`CLOSEOUT.md` 同步至最新結案正本，舊口徑明標 supersede、不刪歷史；
4. 必要的小修補／隔離實測、秘密掃描 0 命中、第二席 fresh-context 審查 blocking 0、封存讀回、結案報告交付。

## 不做

- 不碰真 KEY，不讀取或記錄任何真 KEY 值；所有測試只用假值／既有非秘密收據。
- 不改 `CMITP/cmitp.lock.json`、locked product files、indices/profile 指紋，不弄失效卡23（R-04／R-05）常設綁定。
- 不中斷 Owner 運行中 session；不跑 standing tick/apply；不做多帳號輪換、撞牆自動換帳號、router/proxy、派工判別。
- 不擴新功能、不重開 v0.2、不上推發布、不追求 release gate。

## 完成條件

- 殘餘 11 列全有 disposition（已驗銷帳／本票實作或實測結清／過規格降照帳／擱置綁觸發）。
- 點名項目 6 項全數核銷或具名擱置（含觸發條件、最遲檢視日期、承接者）。
- 第二席 fresh-context 審查 blocking = 0（同模型 bounded，明標不冒充異源 assurance）。
- 封存 zip＋manifest＋readback 一致，secret/PII 掃描 0 命中。
- 結案報告交付即停；下一階段待 Owner 授權。
