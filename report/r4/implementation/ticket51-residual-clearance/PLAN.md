# 【票51】CMITP 殘餘無主核銷 — PLAN

## 1. 執行形狀

AES 全棧施工紀律：Goal → Plan → TASKS → TASK-LIST → JIT 動態 DAG → 執行 → 審查／檢查 → 研究 → RCA → 修補 → 回歸 → 驗收。

- **證據優先**：原件 > 結案正本 > 既有收據 > 衍生層待驗主張。
- **零無主**：每一列只能落在四類 disposition 之一：`已驗銷帳`、`本票實作或實測結清`、`過規格降照帳`、`擱置綁觸發`。
- **不假完成**：未跑的實機段不得寫 PASS；`UNVERIFIED_PENDING` 維持 observe；不升格宣稱。
- **鎖定指紋保護**：本票不得修改 `CMITP/cmitp.lock.json`、`CMITP/scripts/cmitp.ps1`、locked config/catalog；以 readback 證明 lock sha 維持 `d2428ea4928f085fca64f075b634e497f2e3d54b45639dc96cbe6ff64f1c1166`。

## 2. 動態 DAG（依賴）

| Wave | Node | 目的 | 前置 | 出口 |
|---|---|---|---|---|
| W0 | A | 建 Goal/Plan/TASKS/TASK-LIST；工具鏈收據 | — | 檔案落盤、AES/工具鏈版本可讀 |
| W0 | B | 九維簡表＋原始對照核銷（含衍生層定位） | A | 九維齊全；原件錨點可重算；unavailable 登 UNVERIFIED |
| W1 | C | 91 AC disposition＋11 殘餘＋卡34 收據核對 | B | 91 列完整、11 列全量、卡34 seal readback 可驗 |
| W1 | D | 點名實測：AES/CKRS 雙入口實呼叫 | B | 兩宿主各自 AES/CKRS CLI 實跑 exit 0；不改 host |
| W1 | E | 點名實測：Hermes rollback 隔離副本 | B | 用真實 Hermes config/state 的隔離 copy 實跑 rollback 成功 |
| W1 | F | Stage5 認知驗收收據核銷 | B | 既有 Desktop/Hermes 四項探測一致；保留 superseded 初版記錄 |
| W1 | G | 卡23／standing 綁定唯讀 gate 查核 | B | 不跑 tick/apply、不改 lock/profile；記 WAIT 與原因 |
| W2 | H | 殘餘 disposition 表逐列填寫 | C,D,E,F,G | R-01..R-11 全有 disposition＋錨點；點名項全核 |
| W2 | I | 根目錄文件 stale 同步 | B,H | README/HANDOFF/CLOSEOUT 最新口徑＋舊文 superseded 保留 |
| W2 | J | 必要小修補／缺口 RCA | H,I | 假完成級修完；不能修者具名擱置並記錄理由 |
| W3 | K | 秘密/PII 掃描＋manifest rebuild/verify | J | 0 命中；manifest verify ok |
| W3 | L | 第二席 fresh-context 審查（R-10） | K | blocking=0；R-10 結清或列出阻斷 |
| W4 | M | 封存 zip＋sealed readback＋結案報告 | L | 封存讀回一致；報告交付即停 |

## 3. LOOP／RCA 規則

- 每 3 輪或遇到同根因重複失敗（同根因最多 2 策略）即記錄 `LOOP-LOG.md`，強制自我 RCA：事實→根因→最小修補→回歸→收據。
- 不以 HOLD/UNVERIFIED 當整體停工理由；能既有收據銷帳則銷帳，不能者誠實列殘餘。
- 真門保留：Owner release 授權、真 KEY 操作、上推發布、真實宿主非安靜窗口寫入。
