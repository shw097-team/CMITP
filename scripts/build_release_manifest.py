from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "RELEASE-MANIFEST.json"
INCLUDE_ROOTS = ["AMBP", "CMITP", "report", "direct-revision", "run", "source", "scripts", "tools"]
INCLUDE_FILES = ["README.md", "AGENTS.md", ".gitattributes", ".gitignore"]
EXCLUDE_PARTS = {".git", "__pycache__", ".qmd-cache", ".pytest_cache"}
EXCLUDE_PREFIXES = ("archive",)


def active_files() -> list[Path]:
    found: dict[str, Path] = {}
    for rel in INCLUDE_FILES:
        p = ROOT / rel
        if p.is_file():
            found[p.relative_to(ROOT).as_posix()] = p
    for rel in INCLUDE_ROOTS:
        base = ROOT / rel
        if not base.is_dir():
            continue
        for p in base.rglob("*"):
            if not p.is_file() or any(part in EXCLUDE_PARTS for part in p.parts):
                continue
            relp = p.relative_to(ROOT).as_posix()
            if any(relp == x or relp.startswith(x + "/") for x in EXCLUDE_PREFIXES):
                continue
            if relp == "RELEASE-MANIFEST.json":
                continue
            found[relp] = p
    return [found[k] for k in sorted(found)]


def build() -> dict:
    admission_path = ROOT / "AMBP" / "ADMISSION.json"
    admission = json.loads(admission_path.read_text(encoding="utf-8"))
    entries = []
    total = 0
    for p in active_files():
        b = p.read_bytes()
        total += len(b)
        entries.append({
            "path": p.relative_to(ROOT).as_posix(),
            "bytes": len(b),
            "sha256": hashlib.sha256(b).hexdigest(),
        })
    manifest = {
        "schema_version": 1,
        "kind": "CMITPRepositoryReleaseManifest",
        "release_label": "CMITP-v0.1.0-AMBP-R4-" + admission["status"],
        "admission_status": admission["status"],
        "execution_scope_state": admission["execution_scope_state"],
        "product_release_state": admission.get("product_release_state", "NOT_RELEASED"),
        "generated_at": "2026-12-26",
        "scope": {
            "included_roots": INCLUDE_ROOTS,
            "included_root_files": INCLUDE_FILES,
            "excluded": ["archive/**", ".git/**", "__pycache__/**", ".qmd-cache/**",
                         "RELEASE-MANIFEST.json", "PLAN.md", "TASKS.md", "VERIFY.md",
                         "CLOSEOUT.md", "HANDOFF.md"],
            "note": "Technical admitted deliverables/evidence plus README/AGENTS. Governance status files and archived history are excluded so a final status-only commit does not invalidate this manifest.",
        },
        "file_count": len(entries),
        "total_bytes": total,
        "files": entries,
        "ok": True,
    }
    return manifest


def verify() -> int:
    if not OUT.is_file():
        print(json.dumps({"ok": False, "error": "MISSING_MANIFEST"}, ensure_ascii=False))
        return 1
    manifest = json.loads(OUT.read_text(encoding="utf-8"))
    declared = {e["path"]: e for e in manifest.get("files", [])}
    current = {p.relative_to(ROOT).as_posix(): p for p in active_files()}
    missing = sorted(set(declared) - set(current))
    unlisted = sorted(set(current) - set(declared))
    hash_mismatch = []
    bytes_mismatch = []
    for rel in sorted(set(declared) & set(current)):
        b = current[rel].read_bytes()
        if hashlib.sha256(b).hexdigest() != declared[rel].get("sha256"):
            hash_mismatch.append(rel)
        if len(b) != declared[rel].get("bytes"):
            bytes_mismatch.append(rel)
    ok = not (missing or unlisted or hash_mismatch or bytes_mismatch)
    print(json.dumps({
        "ok": ok,
        "manifest_sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
        "declared_files": len(declared),
        "current_files": len(current),
        "missing": missing,
        "unlisted": unlisted,
        "hash_mismatch": hash_mismatch,
        "bytes_mismatch": bytes_mismatch,
    }, ensure_ascii=False, indent=2))
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["build", "verify"], nargs="?", default="build")
    args = ap.parse_args()
    if args.mode == "verify":
        return verify()
    manifest = build()
    OUT.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "ok": True,
        "manifest": str(OUT.relative_to(ROOT)),
        "file_count": manifest["file_count"],
        "total_bytes": manifest["total_bytes"],
        "manifest_sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
