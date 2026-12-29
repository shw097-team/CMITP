#!/usr/bin/env python3
"""票58 T01 Preflight: truth-layer rehash, derived-layer reconciliation,
conflict register, window check (card42 ±72h / card48 subject rebind).

Read-only against truth layer. Writes only under ticket58/preflight/.
No credential values; hashes only.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

WS = Path(r"C:\Projects\Agent_Workspace")
CMITP = WS / "CMITP_Workspace"
E12 = WS / "E12 & SUNF-VNMCE_Workspace" / "SWNF_Workspace"
GENIE = E12 / "GENIE-MAKER-EXPANSION-2026-12-29"
SWNF_GENIE = E12 / "SWNF GENIE_Workspace"
CASE38 = SWNF_GENIE / "research" / "2026-12-29_總管看板能力"
CARD21 = WS / "AES_Workspace" / "CARD21-B-LEDGER-2026-12-29"
AES_CB01 = WS / "AES_Workspace" / "construction" / "AES-CB01-2026-12-29"

TICKET = CMITP / "report" / "r4" / "implementation" / "ticket58-next-stage-enablement"
PRE = TICKET / "preflight"

TRUTH_FILES = {
    "genie_closeout_report": GENIE / "construction" / "CLOSEOUT-REPORT.md",
    "genie_owner_acceptance_request": GENIE / "construction" / "OWNER-ACCEPTANCE-REQUEST.md",
    "genie_construction_manifest": GENIE / "construction" / "MANIFEST.json",
    "genie_owner_acceptance_20261229_2216": GENIE / "construction" / "control" / "OWNER-ACCEPTANCE-2026-12-29-2216.json",
    "genie_manifest_top": GENIE / "MANIFEST.json",
    "genie_final_report": GENIE / "FINAL-REPORT.md",
    "baseline_v1_json": GENIE / "baseline" / "NINE-DIM-BASELINE-v1.json",
    "baseline_v1_md": GENIE / "baseline" / "NINE-DIM-BASELINE-v1.md",
    "delta_ambp_v01": GENIE / "delta" / "AMBP-DELTA-v0.1.md",
    "denominator_freeze_json": GENIE / "ledger" / "DENOMINATOR-FREEZE.json",
    "denominator_freeze_tsv": GENIE / "ledger" / "DENOMINATOR-FREEZE.tsv",
    "batch_sequence": GENIE / "ledger" / "BATCH-SEQUENCE.tsv",
    "reverse_gap_register": GENIE / "ledger" / "REVERSE-GAP-REGISTER.tsv",
    "queue_row_adjudication": GENIE / "ledger" / "QUEUE-ROW-ADJUDICATION.tsv",
    "orphan_rows": GENIE / "ledger" / "ORPHAN-ROWS.tsv",
    "dependency_graph": GENIE / "ledger" / "DEPENDENCY-GRAPH.tsv",
    "item_closure_73": GENIE / "construction" / "closure" / "ITEM-CLOSURE-73.tsv",
    "strict_residual_register": GENIE / "construction" / "closure" / "STRICT-RESIDUAL-REGISTER.tsv",
    "frozen_classification_table": GENIE / "construction" / "closure" / "FROZEN-CLASSIFICATION-TABLE.tsv",
    "batch2_vt": GENIE / "construction" / "closure" / "BATCH2-VT.tsv",
    "call_surface_audit": GENIE / "construction" / "evidence" / "CALL-SURFACE-AUDIT.tsv",
    "fault_injection": GENIE / "construction" / "evidence" / "FAULT-INJECTION.tsv",
    "mutation_redgreen": GENIE / "construction" / "evidence" / "MUTATION-REDGREEN.json",
    "vt_results": GENIE / "construction" / "evidence" / "VT-RESULTS.json",
    "vt11_receipt": GENIE / "construction" / "receipts" / "C21-VT-11.json",
    "vt12_receipt": GENIE / "construction" / "receipts" / "C21-VT-12.json",
    "vt13_receipt": GENIE / "construction" / "receipts" / "C21-VT-13.json",
    "vt14_receipt": GENIE / "construction" / "receipts" / "C21-VT-14.json",
    "vt15_receipt": GENIE / "construction" / "receipts" / "C21-VT-15.json",
    "vt_module": GENIE / "construction" / "src" / "maker_expansion" / "vt.py",
    "vt_tests": GENIE / "construction" / "tests" / "test_vt_acceptance_shape.py",
    "case38_ambp_v10": CASE38 / "02_總管看板能力_AMBP_v1.0.md",
    "case38_residual_true_gates": CASE38 / "04_殘餘與真門清單.md",
    "case38_delivery_manifest": CASE38 / "DELIVERY-MANIFEST.json",
    "card44_interface_manifest": SWNF_GENIE / "gen2" / "INTERFACE-MANIFEST.json",
    "card21_owner_true_gate_queue": CARD21 / "queues" / "OWNER-TRUE-GATE-QUEUE.tsv",
    "card21_queue_carriers": CARD21 / "queues" / "QUEUE-CARRIERS.json",
    "card21_closeout_report": CARD21 / "CLOSEOUT-REPORT.md",
    "card48_owner_ticket": AES_CB01 / "OWNER-TICKET-CARD48.md",
    "card48_tasks": AES_CB01 / "TASKS.tsv",
    "card48_goal": AES_CB01 / "GOAL.md",
}

DERIVED_CANDIDATES = [
    r"C:\Projects\Agent_Workspace\CMITP_Workspace\your_files",
    r"C:\Projects\Agent_Workspace\CMITP_Workspace\scratch",
    r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace",
    r"C:\Users\user\.codex\attachments",
]
DERIVED_NAME_PATTERNS = ("票55", "三線整包", "下一階段啟用")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def main() -> int:
    PRE.mkdir(parents=True, exist_ok=True)

    # --- truth layer rehash ---
    files = {}
    missing = []
    for key, p in TRUTH_FILES.items():
        if p.is_file():
            st = p.stat()
            files[key] = {
                "path": str(p),
                "sha256": sha256_file(p),
                "bytes": st.st_size,
                "mtime_utc": datetime.fromtimestamp(st.st_mtime, timezone.utc).isoformat(),
            }
        else:
            missing.append({"key": key, "path": str(p)})
    truth = {
        "schema_version": 1,
        "kind": "TICKET58_TRUTH_LAYER_BASELINE",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "read_only": True,
        "file_count": len(files),
        "files": files,
        "missing": missing,
        "digest_of_digests": hashlib.sha256(
            json.dumps({k: v["sha256"] for k, v in sorted(files.items())}, sort_keys=True).encode()
        ).hexdigest(),
    }
    (PRE / "TRUTH-LAYER-BASELINE.json").write_text(
        json.dumps(truth, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # --- derived layer reconciliation ---
    found_derived = []
    for root in DERIVED_CANDIDATES:
        rp = Path(root)
        if not rp.exists():
            continue
        if rp.is_file():
            if any(pat in rp.name for pat in DERIVED_NAME_PATTERNS):
                found_derived.append(str(rp))
            continue
        for dirpath, dirnames, filenames in os.walk(rp):
            dirnames[:] = [d for d in dirnames if d not in (".git", "node_modules", "__pycache__")]
            for fn in filenames:
                if any(pat in fn for pat in DERIVED_NAME_PATTERNS) or (
                    fn.startswith("CKRS_") and "票55" in fn
                ):
                    found_derived.append(os.path.join(dirpath, fn))

    derived = {
        "schema_version": 1,
        "kind": "TICKET58_DERIVED_LAYER_RECONCILIATION",
        "generated_at_utc": utc_now(),
        "derived_reference": "CKRS_【票55】下一階段啟用幫我選_三線整包_2026-12-29.md（your_files）",
        "location_status": "UNAVAILABLE",
        "search_roots": DERIVED_CANDIDATES,
        "search_patterns": list(DERIVED_NAME_PATTERNS) + ["CKRS_*票55*"],
        "found_paths": found_derived,
        "derived_claims_status": "ALL_UNVERIFIED_NOT_USED_AS_EVIDENCE",
        "policy": "DERIVED_LAYER_NOT_SELF_AUTHENTICATING; TRUTH_LAYER_ORIGINALS_WIN; NOT_FOUND_DOWNGRADES_TO_UNVERIFIED",
        "conflicts_registered": [
            {
                "id": "CF-T58-01",
                "topic": "衍生層 CKRS 三線整包文件本體未檢得（your_files 未落磁碟、attachments 無此檔）",
                "derived_claim": "三線整包（三清單/active routing canary/真provider trial）之主張待對照原件核銷",
                "truth_layer_status": "UNVERIFIED (derived file unavailable)",
                "resolution": "全部改以 truth layer 原件為準；本票三線範圍以 Owner 票面授權文字 + 原件錨點為準，衍生層 0 條被引用為證據",
                "claim_ceiling": "TEST_ENV_ONLY",
            }
        ],
    }
    (PRE / "DERIVED-LAYER-RECONCILIATION.json").write_text(
        json.dumps(derived, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # --- conflict register tsv ---
    conflicts = [
        ("CF-T58-01", "derived_total", "CKRS_票55三線整包.md not found", "UNVERIFIED", "truth originals only", "Owner may attach file for later reconciliation"),
        ("CF-T58-02", "batch4_denominator", "GENIE-MAKER BATCH-SEQUENCE: BATCH-4=0 rows", "BATCH4=0 in 73 denominator; CARD21 OWNER-TRUE-GATE-QUEUE has 7 rows (C21-OTG-01..07)", "批4逐項 = C21-OTG-01..07 true-gate queue; BATCH-4=0 kept as original", "no denominator change"),
        ("CF-T58-03", "card42_window", "D-09 §3 ±72h window; no card42 receipt located on disk", "UNVERIFIED_NOT_LOCATED", "no promotion/subject-rebind/enforce performed; isolated canary only; one-click revert", "if Owner provides card42 receipt showing active window -> defer canary expansion"),
        ("CF-T58-04", "card48_rebind", "D-11 subject rebind after card48 hotfix merge; AES-CB01 still in progress (files updating 23:40+)", "IN_PROGRESS", "zero write overlap: we do not write AES/SWNF; snapshot hash recorded; no rebind claimed", "post-card48 receipt rebind handled by next ticket"),
    ]
    lines = ["id\ttopic\tstatement_a\tverdict\tresolution\tnext_trigger"]
    for row in conflicts:
        lines.append("\t".join(row))
    (PRE / "CONFLICT-REGISTER.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # --- window check ---
    # Card48 active state: snapshot key files + mtimes; no write overlap.
    card48_snapshot = {}
    for p in [AES_CB01 / "TASKS.tsv", AES_CB01 / "GOAL.md", AES_CB01 / "OWNER-TICKET-CARD48.md"]:
        if p.is_file():
            st = p.stat()
            card48_snapshot[str(p)] = {
                "sha256": sha256_file(p),
                "mtime_utc": datetime.fromtimestamp(st.st_mtime, timezone.utc).isoformat(),
            }
    newest = max((v["mtime_utc"] for v in card48_snapshot.values()), default=None)

    window = {
        "schema_version": 1,
        "kind": "TICKET58_WINDOW_CHECK",
        "generated_at_utc": utc_now(),
        "rules_source": {
            "D-09": "卡42 首啟/enforce 前後 ±72 小時窗內禁止 promotion／升級／subject 重綁／排程切換",
            "D-11": "卡42 ±72h 窗結束、卡46 hotfix 合併、卡48 hotfix 合併、Owner 接受 delta、AES baseline 變更、sealed artifact 變更 → 必重算 subject digest + rebind receipt",
        },
        "card42": {
            "status": "UNVERIFIED_NOT_LOCATED",
            "basis": "limited disk search for CARD42/卡42 receipts across authorized workspaces returned no card42 receipt; only delta references",
            "treatment": "no promotion, no subject rebind, no schedule switch, no enforce performed; isolated canary routing only with one-click revert to all-Go",
        },
        "card48": {
            "workspace": str(AES_CB01),
            "status": "IN_PROGRESS_AT_TICKET58_START",
            "snapshot": card48_snapshot,
            "newest_mtime_utc": newest,
            "write_surface_overlap": False,
            "treatment": "read-only; zero writes to AES/SWNF; no AES subject rebind claimed; rebind receipt deferred to post-card48-receipt ticket",
        },
        "our_write_surface": [str(TICKET), str(CMITP / "scratch" / "ticket58-canary")],
        "collision": False,
        "decision": "CANARY_ENABLE_ISOLATED_WITH_REVERT; NO_PROMOTION_NO_SUBJECT_REBIND_NO_ENFORCE",
        "deferral_note": "若 Owner 提供卡42有效窗收據或卡48收據宣告 subject 重綁，本票 canary 立即一鍵回全 Go 並停止擴大，順延啟用不順延本票交付。",
    }
    (PRE / "WINDOW-CHECK.json").write_text(
        json.dumps(window, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(json.dumps({
        "truth_files": len(files),
        "truth_missing": missing,
        "derived_found": found_derived,
        "card48_newest": newest,
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
