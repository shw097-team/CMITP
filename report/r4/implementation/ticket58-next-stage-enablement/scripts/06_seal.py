#!/usr/bin/env python3
"""Ticket58 seal: manifest, deterministic zip, readback, restore drill."""
from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from datetime import datetime, timezone
from pathlib import Path

TICKET = Path(__file__).resolve().parent.parent
SEAL = TICKET / "seal"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(p.read_bytes())


def main() -> int:
    SEAL.mkdir(parents=True, exist_ok=True)
    files: dict[str, str] = {}
    for p in sorted(TICKET.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(TICKET).as_posix()
        if rel.startswith("seal/") or "__pycache__" in rel or rel.endswith(".pyc"):
            continue
        files[rel] = sha256_file(p)
    content_digest = sha256_bytes(
        json.dumps(files, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    )
    manifest = {
        "schema_version": 1,
        "kind": "TICKET58_SEAL_MANIFEST",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "ticket": "ticket58-next-stage-enablement",
        "claim_ceiling": "TEST_ENV_ONLY",
        "excludes": ["seal/**", "__pycache__/**", "*.pyc"],
        "file_count": len(files),
        "content_digest": content_digest,
        "files": files,
    }
    manifest_path = SEAL / "SEAL-MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    zip_path = SEAL / "TICKET58-SEAL.zip"
    fixed_ts = (2026, 12, 29, 0, 0, 0)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo("SEAL-MANIFEST.json", date_time=fixed_ts), manifest_path.read_bytes())
        for rel in sorted(files):
            zi = zipfile.ZipInfo(rel, date_time=fixed_ts)
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, (TICKET / rel).read_bytes())

    # readback
    rb_files = {}
    ok = True
    with zipfile.ZipFile(zip_path, "r") as z:
        names = sorted(z.namelist())
        for name in names:
            data = z.read(name)
            rb_files[name] = sha256_bytes(data)
            if name == "SEAL-MANIFEST.json":
                continue
            if files.get(name) != rb_files[name]:
                ok = False
    expected_names = set(files) | {"SEAL-MANIFEST.json"}
    if set(rb_files) != expected_names:
        ok = False
    readback = {
        "schema_version": 1,
        "kind": "TICKET58_SEAL_READBACK",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "zip": str(zip_path),
        "zip_sha256": sha256_file(zip_path),
        "zip_entries": len(rb_files),
        "manifest_file_count": len(files),
        "manifest_content_digest": content_digest,
        "all_entries_match_manifest": ok,
        "ok": ok,
        "claim_ceiling": "TEST_ENV_ONLY",
    }
    (SEAL / "READBACK.json").write_text(json.dumps(readback, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # restore drill
    restored = SEAL / "restore-drill" / "restored"
    if restored.exists():
        shutil.rmtree(restored)
    restored.mkdir(parents=True)
    with zipfile.ZipFile(zip_path, "r") as z:
        z.extractall(restored)
    mismatches = []
    for rel, digest in files.items():
        rp = restored / rel
        if not rp.is_file() or sha256_file(rp) != digest:
            mismatches.append(rel)
    drill = {
        "schema_version": 1,
        "kind": "TICKET58_RESTORE_DRILL",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "restored_to": str(restored),
        "files_expected": len(files),
        "files_restored": len(list(restored.rglob("*"))),
        "mismatches": mismatches,
        "ok": not mismatches,
        "claim_ceiling": "TEST_ENV_ONLY",
    }
    (SEAL / "RESTORE-DRILL.json").write_text(json.dumps(drill, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"files": len(files), "content_digest": content_digest, "zip_sha256": readback["zip_sha256"],
                      "readback_ok": ok, "restore_ok": drill["ok"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
