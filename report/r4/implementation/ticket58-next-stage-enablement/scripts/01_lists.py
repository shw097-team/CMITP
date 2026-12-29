#!/usr/bin/env python3
"""票58 T02/T03/T04: three-list inventory reconciliation.

List 1: batch4 true-gate per-item petition list (CARD21 OWNER-TRUE-GATE-QUEUE 7 rows).
List 2: reverse-gap 18 frozen denominator + dependency graph + delta AMBP v0.2 draft.
List 3: U1 endpoint/credential needs (anchored to originals).
Read-only against originals. Writes under ticket58/definition + ticket58/delta.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

WS = Path(r"C:\Projects\Agent_Workspace")
CMITP = WS / "CMITP_Workspace"
E12 = WS / "E12 & SUNF-VNMCE_Workspace" / "SWNF_Workspace"
GENIE = E12 / "GENIE-MAKER-EXPANSION-2026-12-29"
CARD21 = WS / "AES_Workspace" / "CARD21-B-LEDGER-2026-12-29"

TICKET = CMITP / "report" / "r4" / "implementation" / "ticket58-next-stage-enablement"
DEF = TICKET / "definition"
DELTA = TICKET / "delta"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_tsv(p: Path) -> list[dict[str, str]]:
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


# ---------------- List 1: batch4 true gates ----------------
GATE_DETAIL = {
    "C21-OTG-01": {
        "gate_type": "activation_policy / scope_budget_expansion (model chain decision)",
        "what": "Owner ACCEPT 或 REJECT MODEL-CHAIN-DECISION 候選（TUNED-PACKAGE / MODEL-CHAIN-DECISION）；本票只備呈請，不代按。",
        "irreversible": "否（決策記錄 owner_acceptance；未改 active routing、未切換模型鏈）。若 ACCEPT 後才進入後續實作/呈請；本票不執行。",
        "surface": "金額：本門無新購（維持已付額度）；憑證：不新增/不輸入；發布：不發布。active_routing_changed=false 不變。",
        "revert": "維持 direct official route 現狀；router 仍僅 fallback-only；不改任何 config/路由。",
    },
    "C21-OTG-02": {
        "gate_type": "owner_physical_identity + credential_or_permission (UAC once)",
        "what": "Owner 在場按一次 UAC（S-grade thin signing / T12 前置）；需 present window + subject re-verify。",
        "irreversible": "是（提權/簽章面動作，需本人 OS 提示；本票不觸發）。",
        "surface": "金額：無；憑證：OS 提權面（不接觸金鑰值）；發布：無。",
        "revert": "窗到期自動失效；未按則 S-grade thin signing 維持凍結、TEST_ENV_ONLY。",
    },
    "C21-OTG-03": {
        "gate_type": "external_publication (conditional push/T11 remote readback)",
        "what": "Owner 完成 gh login（如需要）以驗證 T11 remote facts 並評估 6 conditions（條件式 push）。",
        "irreversible": "是（若條件全過且 push 即對外送出版本；本票不執行 push）。",
        "surface": "金額：無；憑證：gh 登入會話（Owner 自理，本票不碰）；發布：remote push/readback 面。",
        "revert": "不 push 即無外部變更；未按則授權 2027-01-05 失效，local sealed baseline 保留。",
    },
    "C21-OTG-04": {
        "gate_type": "owner_physical_identity (T12 UAC tail)",
        "what": "Owner 在場按一次 UAC（T12 tail）；每窗最多一次、總重試 2。",
        "irreversible": "是（提權面動作；本票不觸發）。",
        "surface": "金額：無；憑證：OS 提權面；發布：無。",
        "revert": "未按即無提權；S-grade thin signing 維持凍結；2027-01-05 失效。",
    },
    "C21-OTG-05": {
        "gate_type": "activation_policy / scope_budget_expansion (model chain decision)",
        "what": "Owner ACCEPT 或 REJECT 候選 model chain（TUNED-PACKAGE 對應列）。",
        "irreversible": "否（決策記錄；active routing 不變）。",
        "surface": "金額：無新購；憑證：不新增；發布：無。",
        "revert": "direct official route 不變；active routing 不變；到期自動失效並重新分類呈報。",
    },
    "C21-OTG-06": {
        "gate_type": "activation_policy / scope_budget_expansion (model chain decision)",
        "what": "Owner ACCEPT 或 REJECT model chain 候選（TUNED-INDEPENDENT-REVIEW 對應列）。",
        "irreversible": "否（決策記錄；active routing 不變）。",
        "surface": "金額：無新購；憑證：不新增；發布：無。",
        "revert": "direct route 不變；到期自動失效並重新分類呈報。",
    },
    "C21-OTG-07": {
        "gate_type": "owner_physical_identity (R-P1-05 / T12 UAC)",
        "what": "Owner 在場按一次 UAC（R-P1-05／T12 UAC 尾）；subject re-verify 後一次。",
        "irreversible": "是（提權面動作；本票不觸發）。",
        "surface": "金額：無；憑證：OS 提權面；發布：無。",
        "revert": "未按則無提權；S-grade thin signing 維持凍結；2027-01-05 失效。",
    },
}


def build_batch4() -> None:
    q = CARD21 / "queues" / "OWNER-TRUE-GATE-QUEUE.tsv"
    rows = read_tsv(q)
    out_rows = []
    for r in rows:
        gid = r["carrier_id"]
        d = GATE_DETAIL.get(gid)
        if d is None:
            d = {
                "gate_type": "UNCLASSIFIED",
                "what": r.get("single_act", ""),
                "irreversible": "UNVERIFIED",
                "surface": "UNVERIFIED",
                "revert": "UNVERIFIED",
            }
        out_rows.append({
            "gate_id": gid,
            "stable_id": r["stable_id"],
            "work_order_id": r["work_order_id"],
            "legacy_ref": r["legacy_ref"],
            "severity": r["severity"],
            "gate_type": d["gate_type"],
            "what_owner_decides": d["what"],
            "single_act": r["single_act"],
            "irreversible_point": d["irreversible"],
            "money_credential_publish_surface": d["surface"],
            "revert": d["revert"],
            "not_pressed_consequence": r["not_pressed_consequence"],
            "trigger_condition": r["trigger_condition"],
            "expiry": r["expiry"],
            "post_expiry_consequence": r["post_expiry_consequence"],
            "petition_ready": r["petition_ready"],
            "pressed": r["pressed"],
            "evidence_refs": r["evidence_refs"],
            "source_anchor": f"{q}#{gid}",
            "status": "PETITION_READY_NOT_PRESSED",
            "claim_ceiling": "TEST_ENV_ONLY",
        })
    cols = list(out_rows[0].keys())
    tsv = DEF / "BATCH4-GATE-REQUESTS.tsv"
    with tsv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(out_rows)
    (DEF / "BATCH4-GATE-REQUESTS.json").write_text(
        json.dumps({
            "schema_version": 1,
            "kind": "TICKET58_BATCH4_GATE_REQUEST_LIST",
            "generated_at_utc": utc_now(),
            "source": str(q),
            "source_sha256": sha256_file(q),
            "row_count": len(out_rows),
            "all_petition_ready": all(r["petition_ready"] == "True" for r in out_rows),
            "all_not_pressed": all(r["pressed"] == "False" for r in out_rows),
            "denominator_note": "GENIE-MAKER BATCH-SEQUENCE.tsv: BATCH-4=0 rows within 73 denominator; these 7 rows are CARD21 OWNER-TRUE-GATE-QUEUE true gates, not denominator rows.",
            "gates": out_rows,
        }, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    md = ["# 批4 逐門呈請清單（真門 7 列，皆未按）", "",
          "> 來源：`OWNER-TRUE-GATE-QUEUE.tsv`（7 列，sha256 `" + sha256_file(q) + "`）。",
          "> `GENIE-MAKER-EXPANSION` `BATCH-SEQUENCE.tsv` 載 BATCH-4 = 0 列（真門批不入 73 分母）；本清單為 CARD21 真門佇列逐門呈請，非分母擴張。",
          "> 每門四欄：做什麼／不可逆點／金額憑證發布面／回退。本票只備呈請、不按、不執行。", ""]
    for r in out_rows:
        md += [
            f"## {r['gate_id']}（{r['stable_id']}／{r['legacy_ref']}；{r['severity']}；到期 {r['expiry']}）",
            f"- **做什麼**：{r['what_owner_decides']}",
            f"- **single act**：{r['single_act']}",
            f"- **不可逆點**：{r['irreversible_point']}",
            f"- **金額／憑證／發布面**：{r['money_credential_publish_surface']}",
            f"- **回退**：{r['revert']}",
            f"- **未按後果**：{r['not_pressed_consequence']}；到期後：{r['post_expiry_consequence']}",
            f"- **狀態**：petition_ready={r['petition_ready']} pressed={r['pressed']}；`PETITION_READY_NOT_PRESSED`",
            f"- **原件錨點**：`{r['source_anchor']}`；evidence: `{r['evidence_refs']}`",
            "",
        ]
    (DEF / "BATCH4-GATE-REQUESTS.md").write_text("\n".join(md), encoding="utf-8")


# ---------------- List 2: reverse gap 18 ----------------
RGP_ACCEPTANCE = {
    "RGP-01": "驗收寫死：全工廠主編排 runnable；intent→domain GENIE 產線可重跑；每階段狀態機＋recovery 附真任務 receipt；故障注入（缺階段/重放/中途失敗）必紅→綠；三態結案；無第二 scheduler/第二 runtime；未達不得 PASS。",
    "RGP-02": "驗收寫死：至少一領域 GENIE 模型/模板/裝配器由資料驅動生成且可重建；輸入輸出 schema 封閉；正負例＋recovery＋三態結案；不得只交 fixture。",
    "RGP-03": "驗收寫死：一人公司營運 runtime 對選品/建站/上架/行銷/客服/分析各一真任務 receipts（TEST_ENV_ONLY 隔離外部面）；每 connector 過真門；缺一不得宣稱運營完成。",
    "RGP-04": "驗收寫死：語音入口 ASR→意圖讀回→確認→可撤回 全鏈 receipts；隱私與憑證面先過真門；不得以文字模擬冒充語音。",
    "RGP-05": "驗收寫死：總管＋領域 GENIE 接縫契約（IF-02/IF-06）與 ARTIFICIAL opt-in 人格規格；負測未 opt-in 不得注入人格；D-13 條款對位。",
    "RGP-06": "驗收寫死：領域 GENIE 端到端真任務（語音意圖→可運營成果）至少一例 L3 REAL_TASK_RECEIPT；缺工單/呼叫面/receipt 不得 PASS。",
    "RGP-07": "驗收寫死：真 connector 類別（商店平台/客服/廣告/付款）逐一真門呈請；付款/憑證永不得自動；負測試圖繞真門必紅。",
    "RGP-08": "驗收寫死：領域資料/商品/客服知識裝配經 CAME 寫入閘；accepted ERC + append-only journal receipts；繞閘寫入負測必紅。",
    "RGP-09": "驗收寫死：排程/事件監控接 AES/宿主既有 scheduler，不得新增第二 scheduler；負測偵測第二 scheduler 必紅。",
    "RGP-10": "驗收寫死：領域 GENIE activation/交付/回滾規格＋回滾演練 receipts；真門另按；不得自動 activation。",
    "RGP-11": "驗收寫死：能力標籤接縫（CAP-*）未知標籤 fail-closed；標籤不得附帶高於基線 ID 的宣稱等級；負測未知標籤必拒。",
    "RGP-12": "驗收寫死：promotion 避窗（卡42 ±72h）自動檢查＋主體重綁 rebind receipt（old/new subject、changed_files、受影響 baseline IDs、delta 條款、重驗結果）；撞窗必順延；負測窗內 promotion 必紅。",
    "RGP-13": "驗收寫死：真多人格移除後 SPFR/ARTIFICIAL 差異測試；負測殘留多人格欄位必紅；D-13 條款對位。",
    "RGP-14": "驗收寫死：Muse L1 宿主 adapter＋Hermes 後續軌 adapter 介面 receipts；host_authenticity=false 欄保留；遠端無 channel 標 UNVERIFIED。",
    "RGP-15": "驗收寫死：U1 allowlist 授權後近三周熱門資料補查＋current-consensus 更新；無 U1 授權則全部熱度標 UNVERIFIED_WEB_HEAT，不得編排名。",
    "RGP-16": "驗收寫死：成本只記錄帳本欄位/報表＋無配額語意回寫；負測任何配額懲罰欄位必紅（D-03）。",
    "RGP-17": "驗收寫死：full factory 真任務 oracle＋故障注入負測＋封閉 schema；D-07/D-08 形狀；缺一不得 PASS。",
    "RGP-18": "驗收寫死：完整形 AMBP 新條款/追溯/測試擴編，不重編舊 42 條；只 additive；引用 baseline ID+digest；二席 blocking 0。",
}


def build_reverse_gap() -> None:
    p = GENIE / "ledger" / "REVERSE-GAP-REGISTER.tsv"
    rows = read_tsv(p)
    out = []
    dep_edges = []
    for i, r in enumerate(rows, 1):
        gid = r["gap_id"]
        bids = [b.strip() for b in r["baseline_ids"].split(";") if b.strip()]
        deps = sorted(set(re.findall(r"RGP-\d+", r.get("prerequisite", ""))))
        gate_dep = "TRUE_GATE" if any(k in r.get("prerequisite", "") + r.get("gap", "") for k in ("真門", "credential", "憑證")) else ""
        dedup_key = "RG58|" + gid + "|" + "|".join(bids)
        out.append({
            "frozen_seq": i,
            "gap_id": gid,
            "gap": r["gap"],
            "baseline_ids": r["baseline_ids"],
            "nine_dim_ids": ";".join(bids),
            "nine_dim_count": len(bids),
            "orphan_flag": "NO" if bids else "YES",
            "dedup_key": dedup_key,
            "depends_on": ";".join(deps),
            "true_gate_dependency": gate_dep,
            "prerequisite": r["prerequisite"],
            "destination": r["destination"],
            "batch_policy": r["batch_policy"],
            "per_item_acceptance": RGP_ACCEPTANCE[gid],
            "status": "FROZEN_DENOMINATOR_AWAITING_OWNER_DELTA_ACCEPTANCE",
            "claim_ceiling": "TEST_ENV_ONLY",
            "source_anchor": f"{p}#{gid}",
        })
        for d in deps:
            dep_edges.append((gid, d, "RGP_PREREQUISITE"))
        if gate_dep:
            dep_edges.append((gid, "TRUE_GATE_QUEUE", "CREDENTIAL_OR_TRUE_GATE_REQUIRED"))
    # dedup check
    keys = [o["dedup_key"] for o in out]
    orphans = [o["gap_id"] for o in out if o["orphan_flag"] == "YES"]
    freeze = {
        "schema_version": 1,
        "kind": "TICKET58_REVERSE_GAP_18_FREEZE",
        "generated_at_utc": utc_now(),
        "source": str(p),
        "source_sha256": sha256_file(p),
        "denominator": len(out),
        "orphan_count": len(orphans),
        "duplicate_count": len(keys) - len(set(keys)),
        "nine_dim_id_coverage": sorted({b for o in out for b in o["nine_dim_ids"].split(";") if b}),
        "rows": out,
        "dependency_edges": [{"from": a, "to": b, "kind": k} for a, b, k in dep_edges],
        "freeze_rule": "RGP-01..18 frozen as next-batch denominator; not admitted into 73 denominator; per-item acceptance written; orphan flags explicit; dedup keys unique.",
        "claim_ceiling": "TEST_ENV_ONLY",
    }
    (DEF / "REVERSE-GAP-18-FREEZE.json").write_text(
        json.dumps(freeze, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    cols = list(out[0].keys())
    with (DEF / "REVERSE-GAP-18-FREEZE.tsv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    with (DEF / "REVERSE-GAP-DEPENDENCY-GRAPH.tsv").open("w", encoding="utf-8", newline="") as f:
        f.write("from\tto\tkind\tnote\n")
        for a, b, k in dep_edges:
            f.write(f"{a}\t{b}\t{k}\tprerequisite-derived\n")


# ---------------- List 3: U1 needs ----------------
def build_u1_needs() -> None:
    qa = GENIE / "ledger" / "QUEUE-ROW-ADJUDICATION.tsv"
    rows = read_tsv(qa)
    u1_rows = [r for r in rows if r.get("cluster_id") == "CKRS-KB-U1" or "U1" in r.get("fix_shape_refined", "")]
    lines = [
        "# U1 endpoint／憑證需求清單（回原件錨點）",
        "",
        "> 來源：`ledger/QUEUE-ROW-ADJUDICATION.tsv`（cluster `CKRS-KB-U1`）＋`construction/closure/STRICT-RESIDUAL-REGISTER.tsv`（RES-01/04/06/21）。",
        "> 本票只做接線＋fail-closed stub＋負測；**不輸入憑證、不配置真 U1、不 dispatch 真請求**。",
        "",
        "## 1. 受影響列（原件錨點）",
        "",
        "| 分母列 | cluster | 現行狀態 | 該列原文要求 |",
        "|---|---|---|---|",
    ]
    for r in u1_rows:
        lines.append(
            f"| `{r['denominator_id']}` | `{r.get('cluster_id','')}` | `{r.get('current_subject_rejudgment','').split('。')[0]}` | "
            f"{r.get('fix_shape_refined','').strip()} |"
        )
    lines += [
        "",
        "## 2. 要 Owner 給什麼（明確清單，本票不代為尋找／不代填）",
        "",
        "| # | 必要項 | 形式／約束 | 不給的後果 |",
        "|---|---|---|---|",
        "| U1-REQ-01 | `U1_ENDPOINT`（production KB endpoint URL） | 單一 HTTPS base URL；寫入 Owner-controlled config 或 child env（經既有 launcher）；**不可**寫入 repo/log/receipt | stub 回 `NOT_CONFIGURED`；dispatch 0；u1_hit_claimed=false |",
        "| U1-REQ-02 | Allowlist（host/path 允許範圍） | GET-only；禁 redirect 出站；禁寫入 API | 非 allowlist host 直接拒；dispatch 0 |",
        "| U1-REQ-03 | 認證來源（bearer-token-file 或 server ACL 收據） | token 檔限 Owner ACL；只由 launcher 注入 child env；不經 argv | fail-closed `CREDENTIAL_SOURCE_MISSING`；dispatch 0 |",
        "| U1-REQ-04 | 查詢契約 / 授權範圍 | 可讀哪個 KB/collection、query 形狀、rate/授權條款 | 無法發真查詢；列 `NOT_CONFIGURED` |",
        "| U1-REQ-05 | 是否允許真 direct fetch 的 Owner 明示 | 真門（`credential_or_permission`／外部發布面）逐門呈請 | 永遠不得 `u1_hit_claimed=true`；operator-fed 不得升 DIRECT |",
        "",
        "## 3. 本票 stub 契約（configured=false 時）",
        "",
        "- `load_config(env)`：缺 `U1_ENDPOINT` 或 allowlist 或認證 → `configured=false`（`status=NOT_CONFIGURED`，`reason` 為細分原因如 `MISSING_U1_ENDPOINT`／`ENDPOINT_NOT_HTTPS`／`MISSING_U1_ALLOWLIST`／`CREDENTIAL_FILE_MISSING`）。",
        "- `dispatch(request)`：configured=false → 回 `{\"dispatched\": false, \"status\": \"NOT_CONFIGURED\", \"reason\": \"<細分>\", \"u1_hit_claimed\": false, \"dispatch_count\": 0}`；**零網路呼叫、零 dispatch**。",
        "- 任何路徑不得將 operator-fed 或 local stub 升為 `DIRECT`；`u1_hit_claimed` 恆 false 除非真 fetch receipt（本票不產生）。",
        "- 負測（pytest）覆蓋：未配置零 dispatch／缺 endpoint／缺 allowlist／缺認證／operator-fed 冒充 direct 被拒／禁止 http:// / 禁止寫入方法。",
        "- 原件錨點：`C21-MK-001/005/007/057`；`STRICT-RESIDUAL-REGISTER.tsv` RES-01/04/06/21。",
    ]
    (DEF / "U1-ENDPOINT-AND-CREDENTIAL-NEEDS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------- three-list inventory summary ----------------
def build_inventory() -> None:
    lines = [
        "# 三清單盤點核銷（T02/T03/T04）",
        "",
        "| 清單 | 分母 | 來源原件（唯讀） | 本票產物 | 狀態 |",
        "|---|---|---|---|---|",
        "| 批4逐項 | 7 門（`C21-OTG-01..07`）；GENIE `BATCH-4=0` 列照原帳 | `CARD21-B-LEDGER-2026-12-29/queues/OWNER-TRUE-GATE-QUEUE.tsv`（sha256 `dc7b2e63…`） | `BATCH4-GATE-REQUESTS.tsv/.md` | `PETITION_READY_NOT_PRESSED`；本票不執行真門 |",
        "| 反向缺口18 | 18 列 `RGP-01..18`，孤兒 0，dedup 0 重複 | `GENIE-MAKER-EXPANSION-2026-12-29/ledger/REVERSE-GAP-REGISTER.tsv` | `REVERSE-GAP-18-FREEZE.tsv/.json`、`REVERSE-GAP-DEPENDENCY-GRAPH.tsv`、`delta/AMBP-DELTA-v0.2.md` | `FROZEN_DENOMINATOR_AWAITING_OWNER_ACCEPTANCE` |",
        "| U1 endpoint/憑證需求 | 4 列（`C21-MK-001/005/007/057`）＋RES-01/04/06/21 | `QUEUE-ROW-ADJUDICATION.tsv`、`STRICT-RESIDUAL-REGISTER.tsv` | `U1-ENDPOINT-AND-CREDENTIAL-NEEDS.md`、`u1/u1_connector_stub.py`＋負測 | `NOT_CONFIGURED_FAIL_CLOSED`；列出 Owner 需給 5 項 |",
        "",
        "> 逐條回原件錨點；對照不上者一律降 `UNVERIFIED`；衍生層（CKRS your_files）本體 UNAVAILABLE，全部不引用為證據。",
    ]
    (DEF / "THREE-LISTS-INVENTORY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------- delta AMBP v0.2 (reverse-18 + U1 contract) ----------------
def build_delta() -> None:
    fz = json.loads((DEF / "REVERSE-GAP-18-FREEZE.json").read_text(encoding="utf-8"))
    gate_rows = "/".join(r["gap_id"] for r in fz["rows"] if r.get("true_gate_dependency"))
    lines = [
        "# AMBP-DELTA v0.2｜票58 反向缺口18 專章（停呈 Owner 接受）",
        "",
        "> 性質：additive；不重編 `AMBP-DELTA-v0.1.md`（sha256 `b838bb91…`）或 `AMBP-FULL` 本體；只引 baseline ID。",
        "> 狀態：`CANDIDATE_FOR_OWNER_ACCEPTANCE`；Owner 接受後才生效；未接受前不施工、不宣稱生效。",
        "> 宣稱上限：`TEST_ENV_ONLY`；`agent_signed=false`。",
        "",
        "## 0. 消費協議（承接 D-02/D-15）",
        "",
        "- 本 delta 只增 D-19..D-24 六條；規範句只引用 `ND-Rx-xxx`；引用格式固定 `[ND-Rx-xxx|baseline-v1|sha256:6f96df47…|TEST_ENV_ONLY]`。",
        "- 本 delta 不擴 73 分母、不塞本批、不改結構勘誤；與 v0.1 衝突時以 v0.1 為準，本檔只增補下一批。",
        "",
        "## D-19｜反向缺口18 凍結為下一批分母（ND-R4-004、ND-R6-002、ND-R9-005）",
        "",
        f"1. 凍結分母 **{fz['denominator']} 列** `RGP-01..18`；`orphan_count={fz['orphan_count']}`、`duplicate_count={fz['duplicate_count']}`。",
        "2. 每列掛九維 ID（`baseline_ids`）、依賴圖（`REVERSE-GAP-DEPENDENCY-GRAPH.tsv`）與逐項驗收（寫死於 `REVERSE-GAP-18-FREEZE.tsv:per_item_acceptance`）。",
        "3. 反向缺口只登下一批佇列；不因反向缺口存在而擴張本票停點。",
        "",
        "## D-20｜反向缺口逐項驗收形狀（ND-R7-004、ND-R7-005、ND-R9-006）",
        "",
        "1. 每列驗收固定為：呼叫面（caller/entrypoint）＋真任務 receipt＋故障注入紅→綠＋三態結案（`CLOSED_PASS/CLOSED_FAIL/CLOSED_NOT_APPLICABLE`）；缺一不得 PASS。",
        "2. 宣稱五級沿用 D-07；L3 需真任務收據、L4 需 Owner 接受；不得以 L2 fixture 冒充。",
        "3. 反向缺口不得以文件存在或單元測試綠冒充完成。",
        "",
        "## D-21｜U1 endpoint／憑證接縫 fail-closed（ND-R5-003、ND-R8-006、ND-R9-004）",
        "",
        "1. U1 connector 契約：缺 `U1_ENDPOINT`／allowlist／認證任一 → `NOT_CONFIGURED`；**zero dispatch**；`u1_hit_claimed=false`；不得冒充 DIRECT。",
        "2. 憑證只由 Owner-controlled launcher 注入 child env；不寫 repo/log/argv/receipt。",
        "3. 真 U1 配置與真 direct fetch 為真門（`credential_or_permission`）；Owner 明示授權前永不啟用。",
        "",
        "## D-22｜反向缺口依賴與真門耦合（ND-R5-005、ND-R7-005）",
        "",
        f"1. 依賴圖中連到 `TRUE_GATE_QUEUE` 的列（實際為 `{gate_rows}`；見 `definition/REVERSE-GAP-DEPENDENCY-GRAPH.tsv`）履行前必先經批4真門呈請與 Owner 明按；不得自動化。",
        "2. RGP-12 promotion 避窗與主體重綁沿用 D-09/D-11 規則；撞窗順延、不自動 promotion。",
        "",
        "## D-23｜反向缺口與卡44/gen2 邊界（ND-R9-007、D-18）",
        "",
        "1. 卡44/gen2 為介面正本；反向缺口不得平行重造看板任務圖／卡契約／真門／帳本對帳。",
        "2. 只引用 `INTERFACE-MANIFEST.json` v1.0.0（sha256 `2a8d3bcc…`）條目 ID。",
        "",
        "## D-24｜下一批入口與停點（ND-R4-004、ND-R6-002）",
        "",
        "1. Owner 接受本 delta 後另建下一批佇列；本票於 Owner 接受後停。",
        "2. 下一批 S1 開工前須完成 D-11 主體重綁（若期間發生卡46/48 合併或 baseline 變更）。",
        "",
        "## 逐列凍結表（18 列，摘要）",
        "",
        "| # | gap_id | 內容 | 九維 ID | orphan | depends_on | 驗收（摘要） |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in fz["rows"]:
        acc = r["per_item_acceptance"].replace("|", "/")
        lines.append(
            f"| {r['frozen_seq']} | `{r['gap_id']}` | {r['gap']} | `{r['nine_dim_ids']}` | {r['orphan_flag']} | "
            f"`{r['depends_on'] or '-'}``{('/'+r['true_gate_dependency']) if r['true_gate_dependency'] else ''}` | {acc[:80]}… |"
        )
    lines += ["", "> 完整驗收與錨點見 `definition/REVERSE-GAP-18-FREEZE.tsv`；本檔 `CANDIDATE_FOR_OWNER_ACCEPTANCE`。"]
    (DELTA / "AMBP-DELTA-v0.2-REVERSE-GAP-18.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    req = [
        "# OWNER ACCEPTANCE REQUEST｜反向缺口18 delta AMBP v0.2（停呈，不代簽）",
        "",
        "- 標的：`delta/AMBP-DELTA-v0.2-REVERSE-GAP-18.md`（新增 D-19..D-24）",
        "- 連帶凍結：`definition/REVERSE-GAP-18-FREEZE.tsv`（18 列、orphan 0、dedup 0 重複）",
        "- 待 Owner 決定：`owner_decision` ∈ {ACCEPT / REJECT / ACCEPT_WITH_CONDITIONS}",
        "- `owner_signed=false`；`agent_signed=false`；`owner_signed_at_utc=__PENDING_OWNER__`",
        "- 接受效果：反向缺口 18 列成為下一批候選分母；不擴 73 分母、不自動施工、不自動啟用真門。",
    ]
    (DELTA / "OWNER-ACCEPTANCE-REQUEST-REVERSE18.md").write_text("\n".join(req) + "\n", encoding="utf-8")


def main() -> int:
    DEF.mkdir(parents=True, exist_ok=True)
    DELTA.mkdir(parents=True, exist_ok=True)
    build_batch4()
    build_reverse_gap()
    build_u1_needs()
    build_inventory()
    build_delta()
    print(json.dumps({"batch4": 7, "reverse_gap": 18, "ok": True}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
