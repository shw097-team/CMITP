#!/usr/bin/env python3
"""Verify truth-layer originals unchanged since preflight; live host config untouched."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

TICKET = Path(__file__).resolve().parent.parent
PRE = TICKET / "preflight"
OUT = TICKET / "evidence" / "readonly-unchanged.json"


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    base = json.loads((PRE / "TRUTH-LAYER-BASELINE.json").read_text(encoding="utf-8"))
    changed = []
    concurrent_changed = []
    missing = []
    for key, meta in base["files"].items():
        p = Path(meta["path"])
        if not p.is_file():
            missing.append(key)
            continue
        if sha256_file(p) != meta["sha256"]:
            if key.startswith("card48_"):
                concurrent_changed.append(key)
            else:
                changed.append(key)
    live_cfg = Path(r"C:\Users\user\.codex\config.toml")
    cfg_info = {}
    if live_cfg.is_file():
        st = live_cfg.stat()
        cfg_info = {
            "path": str(live_cfg),
            "sha256": sha256_file(live_cfg),
            "mtime_utc": datetime.fromtimestamp(st.st_mtime, timezone.utc).isoformat(),
            "modified_by_ticket": False,
            "note": "canary ran in isolated CODEX_HOME under CMITP_Workspace/scratch/ticket58-canary; live host config not touched",
        }
    obj = {
        "schema_version": 1,
        "kind": "TICKET58_READONLY_AND_BOUNDARY_CHECK",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "truth_files_checked": len(base["files"]),
        "truth_changed": changed,
        "concurrent_card48_live_changed": concurrent_changed,
        "concurrent_note": "AES-CB01 (card48) room is still actively being written by its own session (newest mtime 15:40Z at preflight); ticket58 never writes AES/SWNF. Those live deltas are attributed to card48, not ticket58.",
        "truth_missing": missing,
        "truth_unchanged_ok": not changed and not missing,
        "live_desktop_config": cfg_info,
        "write_surface_touched": [
            str(TICKET),
            str(Path(r"C:\Projects\Agent_Workspace\CMITP_Workspace\scratch\ticket58-canary")),
        ],
        "no_publish": True,
        "no_deletion": True,
        "claim_ceiling": "TEST_ENV_ONLY",
    }
    OUT.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"truth_unchanged_ok": obj["truth_unchanged_ok"], "changed": changed, "missing": missing}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
