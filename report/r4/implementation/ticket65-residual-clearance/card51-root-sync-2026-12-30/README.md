# Ticket 65｜CMITP 卡51 同名 4 檔 root-sync 快照（dated namespace，additive-only）

**宣稱上限**：`TEST_ENV_ONLY`／`NOT_RELEASED`／`CANDIDATE_HOLD`（依卡51 原件）；`host_authenticity_verified=false`；`formal_qualification=false`；`production_release=false`。未覆寫 repo root 既有檔、未改任何結案原文、未打 tag、未 force-push。

## 為什麼有這個包（同名 4 檔處置）

- 票63 結案收據列 CMITP 卡51 root sync 4 檔（`README.md`、`HANDOFF.md`、`CLOSEOUT.md`、`RELEASE-MANIFEST.json`）與既有遠端同名不同內容，依 additive-only 未覆寫、root sync 留本地。
- 票65 子件 4 先做 hash 比對（local root vs remote root @ anchor `994d7f78cba3af4a2716c542a78d5a3d61fa2f77`）：4 檔全部**不同**（無去重項目）。依規則 **root 不動**，整包 4 檔入本 dated 命名空間子目錄上推，並附原路徑→repo 路徑對照。
- **repo root 的 `README.md`／`HANDOFF.md`／`CLOSEOUT.md`／`RELEASE-MANIFEST.json` 未被修改、未被取代、未被刪除**；本包只新增 `report/r4/implementation/ticket65-residual-clearance/card51-root-sync-2026-12-30/` 之下檔案。

## 原路徑 → repo 路徑對照（逐檔 hash）

| 原路徑（CMITP root） | repo 路徑（本包） | 本地 bytes | 本地 sha256 | 遠端 root bytes | 遠端 root sha256 | 判定 |
|---|---|---:|---|---:|---|---|
| `README.md` | `report/r4/implementation/ticket65-residual-clearance/card51-root-sync-2026-12-30/root/README.md` | 8131 | `221ebadbab268c46ea344ba753b904b415ab79564170cdea0daa6f34dc892365` | 5917 | `a1a66bd7ec8ece6d868ff15680bdb7bf6de9db380c3cacdf0ce0a4bfe01f1810` | 不同；本地＝遠端原bytes為後綴＋前置 CURRENT STATUS（+12 行、0 刪） |
| `HANDOFF.md` | `.../card51-root-sync-2026-12-30/root/HANDOFF.md` | 24330 | `a8833da22aa3a4495f3bb304fa224d56c12d21d1493d0b3da408702c9a5585f9` | 21805 | `b162cf52d2738b808c2c7386701ee280491c99d554a08b815ba3d4f65a2a444d` | 不同；本地＝遠端原bytes為後綴＋前置 CURRENT STATUS（+36 行、0 刪） |
| `CLOSEOUT.md` | `.../card51-root-sync-2026-12-30/root/CLOSEOUT.md` | 21785 | `5ac81d492c182c7bf02386112c8eeb3b2bd1712274fd5c2221fab7b1ff203a39` | 20214 | `aba9e1e7133aac603017b3d93c8dc44cb4770bb4012277d9a0decaf4a129fdf7` | 不同；本地＝遠端原bytes為後綴＋前置 CURRENT STATUS（+19 行、0 刪） |
| `RELEASE-MANIFEST.json` | `.../card51-root-sync-2026-12-30/root/RELEASE-MANIFEST.json` | 427092 | `b4a8df390ab3c45dc7d2841eeb8c665e0b8a9a1caf24c176965883d9ad897332` | 106511 | `cdb589e2a39baf25098d356597442c28c006733ea6ade4f27e7c0652d28105e2` | 不同；本地為遠端結構超集（1751 vs 505 entries；shared 505 全含、僅 README.md 不同；local-only 1246） |

（capture：`2026-12-30T05:51Z` 前後；逐檔 `capture_utc` 見 `ROOT-SYNC-MANIFEST.json`。本地 3 檔 mtime 2026-12-29 22:04:28 +08:00＝卡51 root sync 時間；`RELEASE-MANIFEST.json` mtime 2026-12-30 13:18:33 +08:00。）

## 重要保留（照實揭露，不升級宣稱）

1. **本包的 `RELEASE-MANIFEST.json` 是 dated 快照，不是 canonical root manifest，也不是卡51 封存 readback 釘版的那一份**：
   - 卡51 `TICKET51-SEALED-READBACK.json` 所記 `release_manifest.sha256=1a2a0a73…`（121,528 B／576 entries）只存在於本地 `scratch/ticket51-seal/ticket51-residual-clearance-seal.zip` 內，未上推（票63 已揭露）。
   - 本地 root `RELEASE-MANIFEST.json`（本包快照 `b4a8df39…`、427,092 B／1751 entries）在捕獲時對現行工作區檔案重算：**0 missing、47 mismatches**（卡51 之後由非卡51 的後續工作改動 47 檔；捕獲瞬間值）。因此本包**不宣稱**此 manifest 通過自身驗證；如需 canonical manifest 由 Owner 另行授權重生。
2. 3 個文件（README/HANDOFF/CLOSEOUT）本地內容為遠端 bytes 原樣保留於後、僅前置 CURRENT STATUS 區塊（`remote_bytes_are_suffix_of_local=true`；0 刪行；舊內容標 SUPERSEDED 保留不刪）。
3. 4 檔皆為「同名不同內容」；本包未覆寫任何 root 路徑；若未來 Owner 要同步 root 需另行明示授權。
4. 本包與票63 既有 `report/r4/implementation/ticket51-residual-clearance/`（28 檔）互不重複、互不覆寫；本包僅新增 dated 命名空間子目錄。

## 掃描與邊界

- 全層掃描（4 檔，原始 bytes strings／utf-16／解碼文字／編碼還原／base64／archive）：憑證、email、手機、身分證規則候選 0，真命中 0。
- 未含真 KEY、商業課程原文、casting names、個資、憑證檔內容；未改結案原文。
- 檔案清單與逐檔 sha256 見 `ROOT-SYNC-MANIFEST.json`；repo path 對照亦列於該 manifest `files[].original_root_path` → `files[].repo_path`。
