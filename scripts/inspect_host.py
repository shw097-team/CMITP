from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tomllib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SAFE_SCALARS = {
    "name",
    "base_url",
    "env_key",
    "wire_api",
    "requires_openai_auth",
}
SAFE_PROFILE_KEYS = {
    "model",
    "model_provider",
    "model_catalog_json",
    "model_reasoning_effort",
    "approval_policy",
    "sandbox_mode",
    "personality",
    "service_tier",
}


def mask_personal_paths(obj: Any, home_values: set[str]) -> Any:
    """Return a public projection with the local account/home path removed."""
    if isinstance(obj, str):
        out = obj
        for home in sorted(home_values, key=len, reverse=True):
            for variant in {home, home.replace("\\", "/")}:
                if variant:
                    out = re.sub(re.escape(variant), "$USER_HOME", out, flags=re.I)
        return out
    if isinstance(obj, list):
        return [mask_personal_paths(x, home_values) for x in obj]
    if isinstance(obj, dict):
        return {k: mask_personal_paths(v, home_values) for k, v in obj.items()}
    return obj


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sanitize(text: str) -> str:
    text = re.sub(r"(?i)bearer\s+[A-Za-z0-9._-]+", "Bearer <REDACTED>", text)
    text = re.sub(r"\boc_[A-Za-z0-9_-]+\b", "<REDACTED>", text)
    text = re.sub(r"\b(?:gh[pousr]_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+)\b", "<REDACTED>", text)
    return text


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_version(command: list[str], timeout: int = 20) -> dict[str, Any]:
    try:
        proc = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
            shell=False,
        )
        out = sanitize((proc.stdout or proc.stderr).strip())
        return {
            "ok": proc.returncode == 0,
            "exit": proc.returncode,
            "version_text": out.splitlines()[0][:240] if out else "",
        }
    except Exception as exc:  # noqa: BLE001 - inventory must record unavailable tools
        return {"ok": False, "error": type(exc).__name__}


def probe_executable(path: str) -> dict[str, Any]:
    suffix = Path(path).suffix.lower()
    if suffix == ".ps1":
        return {
            "path": path,
            "skipped": True,
            "reason": "PowerShell script execution policy may block direct --version; .exe/.cmd probes used instead",
        }
    command = [path, "--version"]
    if suffix in {".cmd", ".bat"}:
        command = ["cmd.exe", "/d", "/c", path, "--version"]
    result = run_version(command)
    return {"path": path, **result}


def find_executable(names: list[str]) -> list[str]:
    found: list[str] = []
    for name in names:
        p = shutil.which(name)
        if p and p not in found:
            found.append(p)
    return found


def safe_value(value: Any) -> Any:
    if isinstance(value, (str, bool, int, float)) or value is None:
        return value
    if isinstance(value, list) and all(isinstance(x, (str, bool, int, float)) for x in value):
        return value
    return {"type": type(value).__name__}


def summarize_provider(provider_id: str, table: Any) -> dict[str, Any]:
    if not isinstance(table, dict):
        return {"id": provider_id, "type": type(table).__name__}
    out: dict[str, Any] = {"id": provider_id}
    for k in sorted(table):
        if k in SAFE_SCALARS:
            out[k] = safe_value(table[k])
        elif k in {"http_headers", "env_http_headers"} and isinstance(table[k], dict):
            out[k + "_names"] = sorted(str(x) for x in table[k].keys())
        elif k == "query_params" and isinstance(table[k], dict):
            out[k + "_names"] = sorted(str(x) for x in table[k].keys())
    return out


def summarize_config(path: Path) -> dict[str, Any]:
    result: dict[str, Any] = {
        "path": str(path),
        "present": path.is_file(),
    }
    if not path.is_file():
        return result
    raw = path.read_bytes()
    result.update({"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()})
    try:
        config = tomllib.loads(raw.decode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        result["parse_ok"] = False
        result["parse_error"] = type(exc).__name__
        return result
    result["parse_ok"] = True
    result["top_level_key_names"] = sorted(str(k) for k in config.keys())
    selected: dict[str, Any] = {}
    for key in (
        "model",
        "model_provider",
        "model_catalog_json",
        "model_reasoning_effort",
        "profile",
        "approval_policy",
        "sandbox_mode",
        "preferred_auth_method",
        "service_tier",
    ):
        if key in config:
            selected[key] = safe_value(config[key])
    result["selected_root_fields"] = selected
    providers = config.get("model_providers")
    if isinstance(providers, dict):
        result["provider_ids"] = sorted(str(k) for k in providers.keys())
        result["providers"] = [summarize_provider(k, v) for k, v in sorted(providers.items())]
    else:
        result["provider_ids"] = []
        result["providers"] = []
    profiles = config.get("profiles")
    if isinstance(profiles, dict):
        result["profile_ids"] = sorted(str(k) for k in profiles.keys())
        summarized_profiles: dict[str, Any] = {}
        for pid, value in sorted(profiles.items()):
            if not isinstance(value, dict):
                summarized_profiles[pid] = {"type": type(value).__name__}
                continue
            summarized_profiles[pid] = {
                k: safe_value(v) for k, v in sorted(value.items()) if k in SAFE_PROFILE_KEYS
            }
        result["profiles"] = summarized_profiles
    else:
        result["profile_ids"] = []
        result["profiles"] = {}
    selected_profile = selected.get("profile")
    if isinstance(selected_profile, str) and isinstance(profiles, dict):
        active = profiles.get(selected_profile)
        result["selected_profile_fields"] = (
            {k: safe_value(v) for k, v in sorted(active.items()) if k in SAFE_PROFILE_KEYS}
            if isinstance(active, dict)
            else None
        )
    return result


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--out",
        type=Path,
        help="write the masked public projection to this path instead of stdout",
    )
    args = ap.parse_args()

    raw_user = os.environ.get("USERNAME") or os.environ.get("USER") or ""
    home = Path.home()
    codex_home = Path(os.environ.get("CODEX_HOME") or (Path.home() / ".codex"))
    config = summarize_config(codex_home / "config.toml")
    auth_path = codex_home / "auth.json"
    codex_paths = find_executable(["codex", "codex.cmd", "codex.exe", "codex.ps1"])
    hermes_paths = find_executable(["hermes", "hermes.exe", "hermes.cmd"])
    out = {
        "schema_version": 1,
        "kind": "CMITPHostReadOnlyInventory",
        "captured_at": utc_now(),
        "claim_scope": "READ_ONLY_STATIC_HOST_INVENTORY; no live mutation and no effective runtime attestation",
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "python": platform.python_version(),
            "os_user_present": bool(raw_user),
            "os_user": "<redacted>" if raw_user else "",
        },
        "environment_presence": {
            "OPENCODE_API_KEY": bool(os.environ.get("OPENCODE_API_KEY")),
            "CODEX_HOME": bool(os.environ.get("CODEX_HOME")),
            "effective_codex_home": str(codex_home),
        },
        "executables": {
            "codex_paths": codex_paths,
            "hermes_paths": hermes_paths,
        },
        "versions": {
            "codex": [probe_executable(p) for p in codex_paths],
            "hermes": [probe_executable(p) for p in hermes_paths],
        },
        "codex_config": config,
        "auth_file_metadata": {
            "path": str(auth_path),
            "present": auth_path.is_file(),
            "bytes": auth_path.stat().st_size if auth_path.is_file() else None,
            "content_read": False,
        },
        "limitations": [
            "Static config + CLI version only; does not prove Desktop Store app inheritance or Hermes activation.",
            "Secret values and credential file content are never read or recorded by this inventory.",
            "Effective route must be verified by a native task receipt, not inferred from static TOML alone.",
        ],
        "public_projection": {
            "host_identity_redacted": True,
            "home_path_token": "$USER_HOME",
            "raw_host_inventory_committed": False,
        },
    }
    out = mask_personal_paths(out, {str(home)})
    rendered = json.dumps(out, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
        print(
            json.dumps(
                {
                    "out": str(args.out),
                    "host_identity_redacted": True,
                    "open_key_present": bool(os.environ.get("OPENCODE_API_KEY")),
                    "codex_executable_count": len(codex_paths),
                    "hermes_executable_count": len(hermes_paths),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
