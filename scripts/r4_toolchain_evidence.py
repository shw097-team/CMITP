from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CACHE = Path.home() / ".codex" / "plugins" / "cache" / "aes-fullstack-v112-20261226"
PATHS = {
    "aes": CACHE / "aes" / "1.1.2",
    "ckrs": CACHE / "ckrs" / "0.9.0",
    "blueprint": CACHE / "pa-ases-blueprint-compiler" / "0.6.1",
    "fde": CACHE / "pa-ases-fde-stack" / "0.5.1",
}


def sanitize_obj(obj: object) -> object:
    """Mask the local account home in a public evidence projection."""
    if isinstance(obj, str):
        out = obj
        home = Path.home()
        for variant in sorted({str(home), str(home).replace("\\", "/")}, key=len, reverse=True):
            out = re.sub(re.escape(variant), lambda _: "$USER_HOME", out, flags=re.I)
        return out
    if isinstance(obj, list):
        return [sanitize_obj(x) for x in obj]
    if isinstance(obj, dict):
        return {k: sanitize_obj(v) for k, v in obj.items()}
    return obj


def run(args: list[str]) -> dict:
    proc = subprocess.run(
        [sys.executable, "-B", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
        shell=False,
    )
    text = proc.stdout.strip()
    parsed = None
    try:
        parsed = json.loads(text)
    except Exception:
        pass
    return sanitize_obj({
        "argv": [str(Path(args[0]).name), *args[1:]],
        "exit": proc.returncode,
        "json": parsed,
        "text": text if parsed is None else None,
        "stderr": proc.stderr.strip()[:1000] or None,
    })


def plugin_meta(name: str, path: Path) -> dict:
    manifest = path / "plugin.json"
    data = json.loads(manifest.read_text(encoding="utf-8"))
    return sanitize_obj({
        "name": name,
        "root": str(path),
        "version": data.get("version"),
        "manifest_sha256": __import__("hashlib").sha256(manifest.read_bytes()).hexdigest(),
    })


def platform_tool(name: str, executable: str, args: list[str]) -> dict:
    path = shutil.which(executable)
    if not path:
        return {"name": name, "present": False, "ok": False, "version_text": None}
    try:
        proc = subprocess.run(
            [path, *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
            shell=False,
        )
        line = (proc.stdout or proc.stderr or "").strip().splitlines()
        text = sanitize_obj(line[0][:200]) if line else ""
        return {
            "name": name,
            "present": True,
            "ok": proc.returncode == 0,
            "exit": proc.returncode,
            "version_text": text,
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "name": name,
            "present": True,
            "ok": False,
            "version_text": None,
            "error": type(exc).__name__,
        }


def main() -> int:
    commands = {
        "aes_version": run([str(PATHS["aes"] / "scripts" / "aes_cli.py"), "version"]),
        "aes_doctor": run(
            [
                str(PATHS["aes"] / "scripts" / "aes_cli.py"),
                "doctor",
                "--root",
                str(PATHS["aes"] / "runtime"),
                "--ckrs-root",
                str(PATHS["ckrs"]),
            ]
        ),
        "ckrs_version": run([str(PATHS["ckrs"] / "scripts" / "ckrs.py"), "version"]),
        "blueprint_version": run(
            [str(PATHS["blueprint"] / "scripts" / "pa_ases_cli.py"), "--version"]
        ),
        "fde_version": run(
            [str(PATHS["fde"] / "scripts" / "pa_ases_cli.py"), "--version"]
        ),
    }
    out = {
        "schema_version": 1,
        "kind": "CMITPR4ToolchainReadback",
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "plugins": {
            "aes": plugin_meta("aes", PATHS["aes"]),
            "ckrs": plugin_meta("ckrs", PATHS["ckrs"]),
            "blueprint": plugin_meta("blueprint", PATHS["blueprint"]),
            "fde": plugin_meta("fde", PATHS["fde"]),
        },
        "commands": commands,
        "platform_tools": [
            platform_tool("git", "git", ["--version"]),
            platform_tool("gh", "gh", ["--version"]),
            platform_tool("pwsh", "pwsh", ["--version"]),
            platform_tool("python", sys.executable, ["--version"]),
        ],
        "cli_banner_note": "pa_ases_cli.py --version prints the shared package banner pa-ases 0.1.0; plugin.json version + manifest_sha256 bind the actual 0.6.1 / 0.5.1 toolchain packages.",
        "limitations": [
            "Local structural readback only; no formal host attestation or product release claim.",
        ],
        "public_projection": {
            "home_path_token": "$USER_HOME",
            "raw_credential_content_recorded": False,
        },
    }
    out_path = ROOT / "report" / "r4" / "evidence" / "toolchain-readback.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "out": str(out_path.relative_to(ROOT)),
                "plugins": {k: v["version"] for k, v in out["plugins"].items()},
                "aes_doctor_ok": (commands["aes_doctor"]["json"] or {}).get("ok"),
                "exits": {k: v["exit"] for k, v in commands.items()},
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if all(v["exit"] == 0 for v in commands.values()) else 2


if __name__ == "__main__":
    raise SystemExit(main())
