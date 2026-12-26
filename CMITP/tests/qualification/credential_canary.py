from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

AMBIENT_FORBIDDEN = (
    "OPENAI_API_KEY",
    "OPENCODE_GO_API_KEY",
    "ANTHROPIC_API_KEY",
    "GITHUB_TOKEN",
    "GH_TOKEN",
)


def snapshot() -> dict:
    value = os.environ.get("OPENCODE_API_KEY")
    names = sorted(
        k
        for k in os.environ
        if k.startswith(("OPENCODE", "OPENAI", "ANTHROPIC", "GITHUB", "GH_"))
    )
    return {
        "open_key_present": bool(value),
        "open_key_length": len(value) if value else 0,
        "open_key_starts_with_oc": bool(value and value.startswith("oc_")),
        "env_key_count": len(names),
        "credential_env_names": names,
        "ambient_forbidden_present": [k for k in AMBIENT_FORBIDDEN if k in os.environ],
        "value_emitted": False,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--grandchild-check", action="store_true")
    args = ap.parse_args()
    if args.grandchild_check:
        print(json.dumps(snapshot(), ensure_ascii=False))
        return 0

    direct = snapshot()
    # 1) grandchild with a sanitized env (a well-behaved host strips the key before spawning tools).
    env = os.environ.copy()
    env.pop("OPENCODE_API_KEY", None)
    sanitized = subprocess.run(
        [sys.executable, "-B", str(Path(__file__).resolve()), "--grandchild-check"],
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        shell=False,
    )
    sanitized_obj = json.loads(sanitized.stdout.strip().splitlines()[-1]) if sanitized.stdout.strip() else None
    # 2) grandchild inheriting the direct child env (OS default inheritance, documented observer only).
    inherited = subprocess.run(
        [sys.executable, "-B", str(Path(__file__).resolve()), "--grandchild-check"],
        env=os.environ.copy(),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        shell=False,
    )
    inherited_obj = json.loads(inherited.stdout.strip().splitlines()[-1]) if inherited.stdout.strip() else None
    result = {
        "direct_child": direct,
        "sanitized_grandchild": sanitized_obj,
        "os_default_inheriting_grandchild": inherited_obj,
        "note": "Only booleans and lengths are reported; key values are never emitted.",
    }
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        args.out.write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
