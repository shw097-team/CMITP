from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
R4 = ROOT / "report" / "r4"
DEFAULT_PA_ROOT = (
    Path.home()
    / ".codex"
    / "plugins"
    / "cache"
    / "aes-fullstack-v112-20261226"
    / "pa-ases-blueprint-compiler"
    / "0.6.1"
)
PA_ROOT = Path(os.environ.get("PA_ASES_BLUEPRINT_ROOT") or DEFAULT_PA_ROOT)
PA_SRC = PA_ROOT / "src"
PA_CLI = PA_ROOT / "scripts" / "pa_ases_cli.py"

if not (PA_SRC / "pa_ases").is_dir():
    raise SystemExit(f"missing PA Blueprint Compiler source: {PA_SRC}")
if not PA_CLI.is_file():
    raise SystemExit(f"missing PA Blueprint Compiler CLI: {PA_CLI}")

sys.path.insert(0, str(PA_SRC))
from pa_ases.bundle import build_bundle, validate_bundle  # noqa: E402
from pa_ases.compiler import discover  # noqa: E402


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def preflight_compile(sources_path: Path) -> dict:
    with tempfile.TemporaryDirectory(prefix="cmitp-r4-pa-compile-") as temp_dir:
        out_dir = Path(temp_dir) / "bundle"
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                str(PA_CLI),
                "compile",
                "--sources",
                str(sources_path),
                "--out",
                str(out_dir),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
            shell=False,
        )
        parsed = None
        try:
            parsed = json.loads(proc.stdout)
        except Exception:
            parsed = None
        if isinstance(parsed, dict) and isinstance(parsed.get("bundle"), dict):
            bundle = parsed["bundle"]
        elif isinstance(parsed, dict):
            bundle = parsed
        else:
            bundle = {}
        return {
            "command": "python -B <PA-ASES-0.6.1>/scripts/pa_ases_cli.py compile --sources report/r4/sources.json --out <temp>",
            "exit_code": proc.returncode,
            "ok": proc.returncode == 0 and parsed is not None,
            "bundle_digest": bundle.get("bundle_digest"),
            "revision": bundle.get("revision"),
            "scope_state": bundle.get("scope_state"),
            "file_count": len(bundle.get("files") or []),
            "stderr_tail": (proc.stderr or "").strip()[-600:] or None,
        }


def main() -> int:
    sources_path = R4 / "sources.json"
    sources = json.loads(sources_path.read_text(encoding="utf-8"))
    discovery = discover(sources)
    preflight = preflight_compile(sources_path)
    if not preflight["ok"]:
        print(json.dumps({"ok": False, "preflight": preflight}, ensure_ascii=False, indent=2))
        return 3

    scope_state = "HOLD" if discovery["missing"] else "OPEN"
    if scope_state != "OPEN":
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": "DISCOVERY_HAS_MISSING_ITEMS",
                    "missing": discovery["missing"],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 3

    pack_sources = {
        "pack01": R4 / "blueprint" / "01-intent-outcomes.md",
        "pack02": R4 / "blueprint" / "02-domain-requirements.md",
        "pack03": R4 / "blueprint" / "03-architecture-contracts.md",
        "pack04": R4 / "blueprint" / "04-implementation-verification.md",
    }
    packs = {role: path.read_text(encoding="utf-8") for role, path in pack_sources.items()}
    bundle_dir = R4 / "bundle"
    resolved_r4 = R4.resolve()
    resolved_bundle = bundle_dir.resolve()
    if resolved_bundle.parent != resolved_r4 or resolved_bundle.name != "bundle":
        raise SystemExit("refusing unsafe bundle output path")
    if resolved_bundle.exists():
        shutil.rmtree(resolved_bundle)

    bundle = build_bundle(
        bundle_dir,
        mission_id=sources["mission_id"],
        revision=sources["revision"],
        base_ref=sources["base_ref"],
        target_ref=sources["target_ref"],
        acceptance_ref=sources["acceptance_ref"],
        scope_ref=sources["scope_ref"],
        packs=packs,
        dag_rows=sources["dag"],
        source_refs=[{"turn": i["turn"], "role": i["role"]} for i in discovery["items"]],
        extra_files=[
            (
                "discovery.json",
                "discovery",
                json.dumps(discovery, ensure_ascii=False, indent=2) + "\n",
            )
        ],
        scope_state=scope_state,
    )
    validated = validate_bundle(bundle_dir)

    verification_dir = R4 / "verification"
    verification_dir.mkdir(parents=True, exist_ok=True)
    receipt = {
        "schema_version": 1,
        "kind": "CMITPR4BundleBuildReceipt",
        "captured_at": utc_now(),
        "claim_scope": "LOCAL_STRUCTURAL_COMPILE_AND_DIGEST_ONLY; no product release or host attestation",
        "tool": {
            "name": "PA-ASES Blueprint Compiler",
            "version": "0.6.1",
            "plugin_manifest_sha256": sha256_file(PA_ROOT / "plugin.json"),
            "canonical_builder": "pa_ases.compiler.discover + pa_ases.bundle.build_bundle/validate_bundle",
            "rationale": "CLI compile preflight validates sources; final bundle hashes the richer canonical four-PACK Markdown already present in blueprint/.",
        },
        "compile_preflight": preflight,
        "source_file": {
            "path": "report/r4/sources.json",
            "bytes": sources_path.stat().st_size,
            "sha256": sha256_file(sources_path),
        },
        "pack_sources": [
            {
                "role": role,
                "path": path.relative_to(ROOT).as_posix(),
                "bytes": path.stat().st_size,
                "sha256": sha256_file(path),
            }
            for role, path in pack_sources.items()
        ],
        "bundle": {
            "path": "report/r4/bundle/bundle.json",
            "bytes": (bundle_dir / "bundle.json").stat().st_size,
            "sha256": sha256_file(bundle_dir / "bundle.json"),
            "revision": validated["revision"],
            "scope_state": validated["scope_state"],
            "bundle_digest": validated["bundle_digest"],
            "content_digest": validated["content_digest"],
            "file_count": len(validated["files"]),
            "files": validated["files"],
        },
        "discovery": {
            "turn_count": len(discovery["items"]),
            "missing_count": len(discovery["missing"]),
            "conflict_count": len(discovery["conflicts"]),
            "rejected_count": len(discovery["rejected"]),
            "blocked": discovery["blocked"],
        },
        "limitations": [
            "Local structural compilation only; not a product release or formal host qualification.",
            "Bundle scope_state OPEN is construction admission only; product release remains NOT_RELEASED.",
        ],
    }
    receipt_path = verification_dir / "bundle-build-receipt.json"
    receipt_path.write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "ok": True,
                "bundle_digest": validated["bundle_digest"],
                "content_digest": validated["content_digest"],
                "revision": validated["revision"],
                "scope_state": validated["scope_state"],
                "file_count": len(validated["files"]),
                "receipt": receipt_path.relative_to(ROOT).as_posix(),
                "receipt_sha256": sha256_file(receipt_path),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
