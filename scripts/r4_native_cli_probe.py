from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
MODEL = "deepseek-v4.1-flash"
ENDPOINT = "https://opencode.ai/inference/go/openai/v1"
CONFIG_TEXT = f"""model = "{MODEL}"
model_provider = "opencode-go"
model_reasoning_effort = "low"
approval_policy = "never"
sandbox_mode = "read-only"

[model_providers.opencode-go]
name = "OpenCode Go Official Direct"
base_url = "{ENDPOINT}"
env_key = "OPENCODE_API_KEY"
wire_api = "responses"
"""


def sanitize(text: str, secret: str) -> str:
    if secret:
        text = text.replace(secret, "<REDACTED>")
    text = re.sub(r"(?i)bearer\s+[A-Za-z0-9._-]+", "Bearer <REDACTED>", text)
    text = re.sub(r"\boc_[A-Za-z0-9_-]+\b", "<REDACTED>", text)
    text = re.sub(r"\b(?:gh[pousr]_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+)\b", "<REDACTED>", text)
    return text


def codex_command(args: list[str]) -> list[str]:
    exe = shutil.which("codex.cmd") or shutil.which("codex") or shutil.which("codex.exe")
    if not exe:
        raise FileNotFoundError("codex executable not found")
    if Path(exe).suffix.lower() in {".cmd", ".bat"}:
        return ["cmd.exe", "/d", "/c", exe, *args]
    return [exe, *args]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key-file", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--prompt", default="Reply with exactly OK and nothing else.")
    ap.add_argument(
        "--sandbox",
        choices=("read-only", "workspace-write"),
        default="read-only",
    )
    args = ap.parse_args()

    key = Path(args.key_file).read_text(encoding="utf-8-sig").strip()
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    started = datetime.now(timezone.utc).isoformat()
    t0 = time.monotonic()
    with tempfile.TemporaryDirectory(
        prefix="cmitp-r4-native-cli-", ignore_cleanup_errors=True
    ) as tmp:
        home = Path(tmp) / "codex-home"
        work = Path(tmp) / "work"
        home.mkdir(parents=True, exist_ok=True)
        work.mkdir(parents=True, exist_ok=True)
        (home / "config.toml").write_text(CONFIG_TEXT, encoding="utf-8")
        env = os.environ.copy()
        for k in ("OPENAI_API_KEY", "OPENCODE_GO_API_KEY", "CODEX_HOME"):
            env.pop(k, None)
        env["CODEX_HOME"] = str(home)
        env["OPENCODE_API_KEY"] = key
        cmd = codex_command(
            [
                "exec",
                "--json",
                "--skip-git-repo-check",
                "--sandbox",
                args.sandbox,
                "-C",
                str(work),
                args.prompt,
            ]
        )
        stdout_path = Path(tmp) / "stdout.txt"
        stderr_path = Path(tmp) / "stderr.txt"
        timeout = False
        with stdout_path.open("wb") as fout, stderr_path.open("wb") as ferr:
            proc = subprocess.Popen(
                cmd,
                cwd=str(work),
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=fout,
                stderr=ferr,
                shell=False,
            )
            try:
                exit_code = proc.wait(timeout=75)
            except subprocess.TimeoutExpired:
                timeout = True
                subprocess.run(
                    ["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=15,
                    shell=False,
                )
                try:
                    exit_code = proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    exit_code = 124
        stdout = sanitize(stdout_path.read_text(encoding="utf-8", errors="replace"), key)
        stderr = sanitize(stderr_path.read_text(encoding="utf-8", errors="replace"), key)
        elapsed_ms = int((time.monotonic() - t0) * 1000)

    events = []
    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        events.append(obj)
    event_types = [e.get("type") for e in events if isinstance(e, dict)]
    text_fragments = []
    for e in events:
        if not isinstance(e, dict):
            continue
        # Codex JSON event schemas vary; collect only safe scalar error/message summaries.
        for key_name in ("message", "text", "error"):
            val = e.get(key_name)
            if isinstance(val, str) and len(val) <= 500:
                text_fragments.append(val)
        item = e.get("item")
        if isinstance(item, dict):
            for key_name in ("type", "text", "status"):
                val = item.get(key_name)
                if isinstance(val, str) and len(val) <= 500:
                    text_fragments.append(val)
    evidence = {
        "schema_version": 1,
        "kind": "CMITPR4NativeCLIIsolatedProbe",
        "probed_at": started,
        "authorization_ref": "user:2026-12-26-r4-ambp-authorization",
        "isolation": {
            "temp_codex_home": True,
            "temp_workdir": True,
            "real_host_config_modified": False,
            "credential_content_recorded": False,
            "open_key_removed_from_host_env_then_injected_to_child_only": True,
        },
        "endpoint": ENDPOINT,
        "model": MODEL,
        "config_contract": {
            "model_provider": "opencode-go",
            "provider_name": "OpenCode Go Official Direct",
            "base_url": ENDPOINT,
            "env_key": "OPENCODE_API_KEY",
            "wire_api": "responses",
        },
        "prompt_sha256": hashlib.sha256(args.prompt.encode("utf-8")).hexdigest(),
        "sandbox_mode": args.sandbox,
        "exit_code": exit_code,
        "elapsed_ms": elapsed_ms,
        "timeout": timeout,
        "stdout_sha256": hashlib.sha256(stdout.encode("utf-8")).hexdigest(),
        "stderr_sha256": hashlib.sha256(stderr.encode("utf-8")).hexdigest(),
        "json_event_count": len(events),
        "json_event_types": event_types[:80],
        "safe_text_fragments": text_fragments[:40],
        "stderr_tail": stderr[-1200:] if stderr else "",
        "claims": "ISOLATED_NATIVE_CLI_PROBE_ONLY; not Desktop Store app or Hermes native E2E",
        "limitations": [
            "This runs the installed Codex CLI with an isolated temporary CODEX_HOME; it does not mutate real user config or prove the Desktop Store app or Hermes host.",
            "Credential values are never written to this evidence or command argv; only SHA-256 digests and sanitized output summaries are stored.",
        ],
    }
    out_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "out": str(out_path),
                "exit_code": exit_code,
                "timeout": timeout,
                "json_event_count": len(events),
                "event_types": sorted(set(event_types))[:30],
                "safe_text_fragments": text_fragments[:10],
                "stderr_tail": stderr[-800:] if stderr else "",
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if exit_code == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
