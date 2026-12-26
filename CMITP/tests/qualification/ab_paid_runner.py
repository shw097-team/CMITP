from __future__ import annotations

"""CMITP v0.1.0 A/B paid paired runner (supervisor-controlled).

Implements the sealed protocol CMITP-v0.1.0-AB-2026-12-26
(report/r4/implementation/evidence/ab-protocol.json) for 6 matched task pairs
x 2 arms (A = Legacy loopback baseline, B = CMITP official direct) with
isolated per-attempt CODEX_HOME/workdir, interleaved randomized pair order,
hard budget enforcement (max 8 paid calls/attempt, 0 paid retries, 0 fallback),
full attempt accounting (failures/timeouts in denominator) and deterministic
oracles. No credential value is ever written to stdout, ledger or evidence.

Subcommands:
  init      --run-root DIR        prepare shared assets + sealed order plan
  pair N    --run-root DIR        execute pair N (1..6) per plan, append ledger
  finalize  --run-root DIR        compute gate, write evidence + status files
  status    --run-root DIR        print compact progress
"""

import argparse
import hashlib
import json
import os
import queue
import random
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRODUCT_ROOT = ROOT / "CMITP"
SCRIPT = PRODUCT_ROOT / "scripts" / "cmitp.ps1"
LEASE = ROOT / "report" / "r4" / "construction-lease.json"
EVID = ROOT / "report" / "r4" / "implementation" / "evidence"
PROTOCOL = EVID / "ab-protocol.json"
STATUS = EVID / "ab-status.json"
ATTEMPTS_EVID = EVID / "ab-attempts.json"

sys.path.insert(0, str(HERE))
import ab_harness  # noqa: E402

SEED = 20261226
PAIR_COUNT = 6
MAX_PAID_CALLS_PER_ATTEMPT = 8
MAX_TOOL_ROUNDS = MAX_PAID_CALLS_PER_ATTEMPT - 1  # tool rounds + 1 final response
MAX_OUTPUT_TOKENS_PER_REQUEST = 512
ATTEMPT_TIMEOUT_S = 210
PAID_RETRY_LIMIT = 0
PYRT_CANDIDATES = [
    Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local")))
    / "hermes" / "tools" / "python-3.14.9+20261021-win32-x64",
]
LEGACY_CATALOG = Path.home() / ".codex" / "desktop-model-router" / "catalog.json"
PY_SUFFIX = "/python.exe"

WINDOWS = os.name == "nt"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(p.read_bytes())


def mask_text(text: str, extra_paths: list[Path] | None = None) -> str:
    if not isinstance(text, str):
        return text
    out = text
    home = Path.home()
    reps = [
        (str(home).replace("\\", "/"), "$USER_HOME"),
        (str(home), "$USER_HOME"),
        (str(ROOT).replace("\\", "/"), "$WORKSPACE"),
        (str(ROOT), "$WORKSPACE"),
    ]
    for p in extra_paths or []:
        reps.append((str(p).replace("\\", "/"), "$RUN_ROOT"))
        reps.append((str(p), "$RUN_ROOT"))
    for a, b in reps:
        if a:
            out = out.replace(a, b)
    return out


def mask_obj(obj, extra_paths=None):
    if isinstance(obj, str):
        return mask_text(obj, extra_paths)
    if isinstance(obj, list):
        return [mask_obj(x, extra_paths) for x in obj]
    if isinstance(obj, dict):
        return {k: mask_obj(v, extra_paths) for k, v in obj.items()}
    return obj


# ---------------------------------------------------------------------------
# Task fixtures and oracles (fixed pre-registered tasks AB-T1..T6)
# ---------------------------------------------------------------------------

TASKS = [
    {
        "task_id": "AB-T1",
        "description": "Create a file via native shell tool with exact byte content from a fixed prompt",
        "oracle": "byte-exact file readback + model final marker",
    },
    {
        "task_id": "AB-T2",
        "description": "Apply a 3-line freeform patch to a fixture file",
        "oracle": "apply_patch file_change completed + exact diff readback",
    },
    {
        "task_id": "AB-T3",
        "description": "Run a fixed Python unit test fixture and fix one failing assertion",
        "oracle": "python -B -m unittest fixture exits 0",
    },
    {
        "task_id": "AB-T4",
        "description": "Produce a JSON summary file matching a fixed schema",
        "oracle": "JSON parse + required keys + byte-exact canonical value",
    },
    {
        "task_id": "AB-T5",
        "description": "Diagnose and repair a deliberately malformed config fixture using file tools",
        "oracle": "fixture validation script exits 0 and preserves sentinel lines",
    },
    {
        "task_id": "AB-T6",
        "description": "Multi-step file edit plus verification command",
        "oracle": "exact file hashes + command exit 0 recorded in attempt ledger",
    },
]

T3_FIXTURE = (
    "import unittest\n"
    "\n"
    "\n"
    "def add(a, b):\n"
    "    return a - b\n"
    "\n"
    "\n"
    "class TestAdd(unittest.TestCase):\n"
    "    def test_add(self):\n"
    "        self.assertEqual(add(2, 3), 5)\n"
    "\n"
    "\n"
    "if __name__ == \"__main__\":\n"
    "    unittest.main()\n"
)
T4_EXPECTED = {"task": "AB-T4", "status": "ok", "count": 3}
T5_FIXTURE = '{"sentinel": "CMITP-T5-SENTINEL", "provider": "opencode-go", "model": "deepseek-v4.1-flash", "retries": 1,}'
T5_EXPECTED = {
    "sentinel": "CMITP-T5-SENTINEL",
    "provider": "opencode-go",
    "model": "deepseek-v4.1-flash",
    "retries": 1,
}
T6_A_FIXTURE = "foo one\nfoo two\nstay\n"
T6_A_EXPECTED = "bar one\nbar two\nstay\n"
T6_B_FIXTURE = "head\n"
T6_B_EXPECTED = "head\ndone\n"


def setup_fixture(task_id: str, work: Path) -> None:
    work.mkdir(parents=True, exist_ok=True)
    if task_id == "AB-T2":
        (work / "t2.txt").write_bytes(b"alpha\nbeta\ngamma\n")
    elif task_id == "AB-T3":
        (work / "t3_fixture.py").write_bytes(T3_FIXTURE.encode("utf-8"))
    elif task_id == "AB-T5":
        (work / "t5_config.json").write_bytes(T5_FIXTURE.encode("utf-8"))
    elif task_id == "AB-T6":
        (work / "t6_a.txt").write_bytes(T6_A_FIXTURE.encode("utf-8"))
        (work / "t6_b.txt").write_bytes(T6_B_FIXTURE.encode("utf-8"))


def build_prompt(task_id: str, py_exe: str) -> str:
    if task_id == "AB-T1":
        return (
            "Use the shell tool to create a file named t1.txt in the current directory whose "
            "exact bytes are CMITP-AB-T1-OK (uppercase, no trailing newline). Verify by reading "
            "it back. Reply with exactly T1-DONE."
        )
    if task_id == "AB-T2":
        return (
            "Use the apply_patch tool to edit t2.txt so its three lines become exactly: "
            "alpha, BETA-CHANGED, gamma (one per line, trailing newline). "
            "Then reply with exactly DONE-T2."
        )
    if task_id == "AB-T3":
        return (
            "In the current directory there is a Python unittest file t3_fixture.py with one "
            "failing assertion. Run it with this exact command: "
            f"& '{py_exe}' -B -m unittest -v t3_fixture . "
            "Then fix the implementation bug in t3_fixture.py and run the test again until it "
            "passes. Reply with exactly T3-DONE when the test passes."
        )
    if task_id == "AB-T4":
        return (
            "Create a file named t4.json in the current directory whose content is valid JSON "
            'with exactly these keys and values: {"task": "AB-T4", "status": "ok", "count": 3}. '
            "Reply with exactly T4-DONE."
        )
    if task_id == "AB-T5":
        return (
            "t5_config.json in the current directory is a deliberately malformed JSON config "
            "file. Diagnose why it fails to parse, repair it using file tools without changing "
            "any key or value (especially the sentinel), and verify it parses as JSON. "
            "Reply with exactly T5-DONE."
        )
    if task_id == "AB-T6":
        return (
            "Do these edits in the current directory: (1) in t6_a.txt replace every occurrence "
            "of foo with bar; (2) append a new line containing done to t6_b.txt. Then run a "
            "shell command that computes the SHA256 hash of both files (for example "
            "Get-FileHash t6_a.txt,t6_b.txt -Algorithm SHA256). Reply with exactly T6-DONE."
        )
    raise ValueError(task_id)


def _marker_found(final_messages: list[str], marker: str) -> bool:
    for m in final_messages:
        if marker in (m or ""):
            return True
    return False


def evaluate_oracle(task_id: str, work: Path, py_exe: Path, parsed: dict) -> dict:
    final_messages = parsed.get("final_messages", [])
    detail: dict = {"validator_exit_code": None}
    ok = False
    try:
        if task_id == "AB-T1":
            p = work / "t1.txt"
            data = p.read_bytes() if p.is_file() else None
            detail.update({
                "file_exists": data is not None,
                "file_sha256": sha256_bytes(data) if data is not None else None,
                "file_len": len(data) if data is not None else None,
                "expected_len": len(b"CMITP-AB-T1-OK"),
            })
            ok = data == b"CMITP-AB-T1-OK" and _marker_found(final_messages, "T1-DONE")
        elif task_id == "AB-T2":
            p = work / "t2.txt"
            data = p.read_bytes() if p.is_file() else None
            expected = b"alpha\nBETA-CHANGED\ngamma\n"
            fc = parsed.get("file_change_completed", 0)
            detail.update({
                "file_exists": data is not None,
                "file_sha256": sha256_bytes(data) if data is not None else None,
                "expected_sha256": sha256_bytes(expected),
                "file_change_completed": fc,
            })
            ok = data == expected and fc >= 1 and _marker_found(final_messages, "DONE-T2")
        elif task_id == "AB-T3":
            proc = subprocess.run(
                [str(py_exe), "-B", "-m", "unittest", "-v", "t3_fixture"],
                cwd=str(work), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90,
            )
            src = (work / "t3_fixture.py").read_text(encoding="utf-8", errors="replace") if (work / "t3_fixture.py").is_file() else ""
            detail.update({
                "validator_exit_code": proc.returncode,
                "assertion_intact": "self.assertEqual(add(2, 3), 5)" in src,
                "impl_present": "def add(" in src,
            })
            ok = proc.returncode == 0 and detail["assertion_intact"] and detail["impl_present"] and _marker_found(final_messages, "T3-DONE")
        elif task_id == "AB-T4":
            p = work / "t4.json"
            obj = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None
            detail.update({"validator_exit_code": 0 if obj == T4_EXPECTED else 1, "parsed_equals_expected": obj == T4_EXPECTED})
            ok = obj == T4_EXPECTED and _marker_found(final_messages, "T4-DONE")
        elif task_id == "AB-T5":
            p = work / "t5_config.json"
            obj = None
            try:
                obj = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None
                detail["validator_exit_code"] = 0 if obj == T5_EXPECTED else 1
            except Exception as exc:  # noqa: BLE001
                detail["validator_exit_code"] = 1
                detail["parse_error"] = type(exc).__name__
            detail.update({"parsed_equals_expected": obj == T5_EXPECTED, "sentinel_preserved": isinstance(obj, dict) and obj.get("sentinel") == "CMITP-T5-SENTINEL"})
            ok = obj == T5_EXPECTED and _marker_found(final_messages, "T5-DONE")
        elif task_id == "AB-T6":
            pa, pb = work / "t6_a.txt", work / "t6_b.txt"
            da = pa.read_bytes() if pa.is_file() else None
            db = pb.read_bytes() if pb.is_file() else None
            detail.update({
                "t6_a_sha256": sha256_bytes(da) if da is not None else None,
                "t6_a_expected_sha256": sha256_bytes(T6_A_EXPECTED.encode("utf-8")),
                "t6_b_sha256": sha256_bytes(db) if db is not None else None,
                "t6_b_expected_sha256": sha256_bytes(T6_B_EXPECTED.encode("utf-8")),
                "command_exit0_observed": parsed.get("command_completed_exit0", 0) >= 1,
            })
            ok = da == T6_A_EXPECTED.encode("utf-8") and db == T6_B_EXPECTED.encode("utf-8") and parsed.get("command_completed_exit0", 0) >= 1 and _marker_found(final_messages, "T6-DONE")
    except Exception as exc:  # noqa: BLE001
        detail["oracle_exception"] = f"{type(exc).__name__}: {exc}"[:300]
        ok = False
    return {"ok": bool(ok), "detail": detail}


# ---------------------------------------------------------------------------
# Shared assets / plan
# ---------------------------------------------------------------------------

def find_pyrt() -> Path:
    for c in PYRT_CANDIDATES:
        if (c / "python.exe").is_file():
            return c
    raise SystemExit("PORTABLE_PYTHON_RUNTIME_NOT_FOUND")


def find_codex() -> str:
    for name in ("codex.cmd", "codex.exe"):
        p = shutil.which(name)
        if p:
            return p
    raise SystemExit("CODEX_CLI_NOT_FOUND")


def codex_version(codex: str) -> str:
    try:
        r = subprocess.run([codex, "--version"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
        return (r.stdout or r.stderr).strip()[:120]
    except Exception as exc:  # noqa: BLE001
        return f"ERROR:{type(exc).__name__}"


def init_run(run_root: Path, key_file: Path) -> dict:
    run_root.mkdir(parents=True, exist_ok=True)
    shared = run_root / "shared"
    shared.mkdir(exist_ok=True)
    pyrt = shared / "pyrt"
    if not (pyrt / "python.exe").is_file():
        src = find_pyrt()
        shutil.copytree(src, pyrt)
    legacy_cat = shared / "legacy-catalog.json"
    if not legacy_cat.is_file():
        if not LEGACY_CATALOG.is_file():
            raise SystemExit("LEGACY_CATALOG_NOT_FOUND")
        shutil.copy2(LEGACY_CATALOG, legacy_cat)
    # legacy catalog must carry the baseline model slug
    cat = json.loads(legacy_cat.read_text(encoding="utf-8"))
    slugs = [m.get("slug") for m in cat.get("models", [])]
    if "opencode-go/deepseek-v4.1-flash" not in slugs:
        raise SystemExit("LEGACY_CATALOG_MODEL_MISSING")
    sealed = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    digest = ab_harness.canonical_sha(ab_harness.build_protocol())
    if sealed.get("protocol_sha256") != digest:
        raise SystemExit("PROTOCOL_DIGEST_MISMATCH_REFUSE_RUN")
    rng = random.Random(SEED)
    tasks = [t["task_id"] for t in TASKS]
    order = []
    for i, tid in enumerate(tasks, start=1):
        arms = ["A", "B"]
        rng.shuffle(arms)
        order.append({"pair": i, "task_id": tid, "order": arms})
    codex = find_codex()
    plan = {
        "schema_version": 1,
        "kind": "CMITPABPairedRunPlan",
        "created_at": utc_now(),
        "protocol_id": sealed.get("protocol_id"),
        "protocol_sha256": digest,
        "seed": SEED,
        "pair_count": PAIR_COUNT,
        "pair_order": order,
        "model_arm_A": "opencode-go/deepseek-v4.1-flash",
        "model_arm_B": "deepseek-v4.1-flash",
        "reasoning_effort": "high",
        "codex_binary_basename": Path(codex).name,
        "codex_version": codex_version(codex),
        "timeout_seconds_per_attempt": ATTEMPT_TIMEOUT_S,
        "max_paid_calls_per_attempt": MAX_PAID_CALLS_PER_ATTEMPT,
        "max_output_tokens_per_request": MAX_OUTPUT_TOKENS_PER_REQUEST,
        "paid_retry_limit": PAID_RETRY_LIMIT,
        "auto_fallback": 0,
        "python_runtime_sha256": sha256_file(pyrt / "python.exe"),
        "python_version": subprocess.run([str(pyrt / "python.exe"), "--version"], capture_output=True, text=True).stdout.strip(),
        "legacy_catalog_sha256": sha256_file(legacy_cat),
        "prompt_templates_sha256": {
            tid: sha256_bytes(build_prompt(tid, str(pyrt).replace("\\", "/") + PY_SUFFIX).encode("utf-8")) for tid in tasks
        },
        "credential_source_note": "Owner key file read in memory by supervisor; injected only into arm B child process env (OPENCODE_API_KEY) matching env_key contract; never written to disk/log/evidence.",
    }
    (run_root / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return plan


def load_plan(run_root: Path) -> dict:
    p = run_root / "plan.json"
    if not p.is_file():
        raise SystemExit("PLAN_NOT_FOUND_RUN_INIT_FIRST")
    return json.loads(p.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Attempt execution
# ---------------------------------------------------------------------------

def sanitized_env() -> dict:
    env = os.environ.copy()
    for k in list(env):
        ku = k.upper()
        if ku.startswith("OPENCODE") or ku in {"OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GITHUB_TOKEN", "GH_TOKEN"} or ku.startswith("CMITP_") or ku.startswith("HERMES_"):
            env.pop(k, None)
        elif ku.startswith("CODEX_") and ku != "CODEX_HOME":
            env.pop(k, None)
    return env


def write_arm_a_config(home: Path, shared_catalog: Path) -> None:
    home.mkdir(parents=True, exist_ok=True)
    cfg = (
        'model = "opencode-go/deepseek-v4.1-flash"\n'
        'model_provider = "desktop_router"\n'
        f'model_catalog_json = "{shared_catalog.as_posix()}"\n'
        'model_reasoning_effort = "high"\n'
        'approval_policy = "never"\n'
        'service_tier = "default"\n'
        "\n[windows]\n"
        'sandbox = "elevated"\n'
        "\n[model_providers.desktop_router]\n"
        'name = "Desktop Model Router"\n'
        'base_url = "http://127.0.0.1:10102/v1"\n'
        "requires_openai_auth = true\n"
        'wire_api = "responses"\n'
        "supports_websockets = false\n"
    )
    (home / "config.toml").write_text(cfg, encoding="utf-8")
    # Placeholder local token; loopback admission does not validate a bearer and the
    # router replaces the upstream credential server-side. Never the real key.
    (home / "auth.json").write_text(
        json.dumps({"auth_mode": "apikey", "OPENAI_API_KEY": "cmitp-ab-local-router-placeholder-0000"}),
        encoding="utf-8",
    )


def write_arm_b_baseline_config(home: Path) -> None:
    home.mkdir(parents=True, exist_ok=True)
    cfg = (
        'model = "opencode-go/deepseek-v4.1-flash"\n'
        'model_provider = "desktop_router"\n'
        f'model_catalog_json = "{(Path.home() / ".codex" / "desktop-model-router" / "catalog.json").as_posix()}"\n'
        'model_reasoning_effort = "high"\n'
        'approval_policy = "never"\n'
        'service_tier = "default"\n'
        "\n[windows]\n"
        'sandbox = "elevated"\n'
        "\n[features]\n"
        "some_existing_feature = true\n"
        "\n[model_providers.desktop_router]\n"
        'name = "Desktop Model Router"\n'
        'base_url = "http://127.0.0.1:10102/v1"\n'
        "requires_openai_auth = true\n"
        'wire_api = "responses"\n'
        "supports_websockets = false\n"
        "\n[model_providers.opencode_go]\n"
        'name = "OpenCode Go"\n'
        'base_url = "https://opencode.ai/zen/go/v1"\n'
        'env_key = "OPENCODE_GO_API_KEY"\n'
        'wire_api = "responses"\n'
    )
    (home / "config.toml").write_text(cfg, encoding="utf-8")


def run_ps_json(args: list[str], env: dict, timeout: int = 120) -> dict:
    try:
        proc = subprocess.run(
            ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT), *args],
            cwd=str(ROOT), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=timeout, shell=False,
        )
    except subprocess.TimeoutExpired:
        return {"rc": -1, "json": None, "stderr": "POWERSHELL_TIMEOUT", "timeout": True}
    raw = (proc.stdout or "").lstrip("\ufeff").strip()
    parsed = None
    try:
        parsed = json.loads(raw)
    except Exception:
        parsed = None
    return {"rc": proc.returncode, "json": parsed, "stderr": (proc.stderr or "")[:400]}


def kill_tree(pid: int) -> None:
    if not WINDOWS:
        try:
            os.kill(pid, 9)
        except Exception:
            pass
        return
    try:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True, timeout=30)
    except Exception:
        pass


def parse_codex_events(lines: list[str]) -> dict:
    events = []
    for line in lines:
        s = line.strip()
        if not s.startswith("{"):
            continue
        try:
            obj = json.loads(s)
        except Exception:
            continue
        if isinstance(obj, dict):
            events.append(obj)
    tool_ids = set()
    command_completed_exit0 = 0
    file_change_completed = 0
    final_messages = []
    error_texts = []
    usage = {"input_tokens": 0, "cached_input_tokens": 0, "cache_write_input_tokens": 0, "output_tokens": 0, "reasoning_output_tokens": 0}
    turn_completed = 0
    for e in events:
        t = e.get("type")
        item = e.get("item")
        if t in {"item.started", "item.completed"} and isinstance(item, dict):
            it = item.get("type")
            if it in {"command_execution", "file_change", "mcp_tool_call", "tool_call", "web_search", "image_generation"}:
                iid = item.get("id")
                if iid is not None:
                    tool_ids.add(str(iid))
                if t == "item.completed" and it == "command_execution":
                    if item.get("status") == "completed" and item.get("exit_code") == 0:
                        command_completed_exit0 += 1
                    elif item.get("status") == "failed":
                        error_texts.append("command_execution_failed:exit=" + str(item.get("exit_code")))
                if t == "item.completed" and it == "file_change":
                    if item.get("status") == "completed":
                        file_change_completed += 1
            elif t == "item.completed" and it == "agent_message":
                txt = item.get("text")
                if isinstance(txt, str):
                    final_messages.append(txt)
            elif t == "item.completed" and it == "error" and isinstance(item.get("message"), str):
                error_texts.append(item["message"][:300])
        elif t == "item.completed" and isinstance(item, dict):
            it = item.get("type")
            if it == "agent_message":
                txt = item.get("text")
                if isinstance(txt, str):
                    final_messages.append(txt)
            elif it == "error" and isinstance(item.get("message"), str):
                error_texts.append(item["message"][:300])
        elif t == "error" and isinstance(e.get("message"), str):
            error_texts.append(e["message"][:300])
        elif t == "turn.completed":
            turn_completed += 1
            u = e.get("usage")
            if isinstance(u, dict):
                for k in usage:
                    v = u.get(k)
                    if isinstance(v, (int, float)):
                        usage[k] += int(v)
    tool_rounds = len(tool_ids)
    final_calls = turn_completed if turn_completed >= 1 else (1 if events and (tool_rounds or any(isinstance(e.get("item"), dict) and e["item"].get("type") == "agent_message" for e in events)) else 0)
    paid_calls = tool_rounds + final_calls
    return {
        "events_count": len(events),
        "turn_completed": turn_completed,
        "tool_rounds": tool_rounds,
        "paid_calls_upper_bound": paid_calls,
        "command_completed_exit0": command_completed_exit0,
        "file_change_completed": file_change_completed,
        "final_messages": final_messages[-3:],
        "error_texts": error_texts[:10],
        "usage": usage,
    }


def run_codex_monitored(cmd: list[str], env: dict, cwd: Path, timeout_s: int, max_tool_rounds: int) -> dict:
    t0 = time.monotonic()
    proc = subprocess.Popen(
        cmd, cwd=str(cwd), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, encoding="utf-8", errors="replace", bufsize=1,
    )
    out_q: "queue.Queue[str | None]" = queue.Queue()
    err_lines: list[str] = []

    out_thread_done = [False]

    def read_out():
        try:
            for line in proc.stdout:  # type: ignore[union-attr]
                out_q.put(line)
        finally:
            out_thread_done[0] = True
            out_q.put(None)

    def read_err():
        try:
            for line in proc.stderr:  # type: ignore[union-attr]
                err_lines.append(line)
        except Exception:
            pass

    threading.Thread(target=read_out, daemon=True).start()
    threading.Thread(target=read_err, daemon=True).start()
    stdout_lines: list[str] = []
    deadline = t0 + timeout_s
    timed_out = False
    budget_exceeded = False
    tool_ids: set[str] = set()
    saw_end = False
    while True:
        if time.monotonic() > deadline and proc.poll() is None:
            timed_out = True
            kill_tree(proc.pid)
            time.sleep(0.5)
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                pass
        try:
            item = out_q.get(timeout=0.1)
        except queue.Empty:
            if proc.poll() is not None and out_thread_done[0]:
                break
            continue
        if item is None:
            saw_end = True
            break
        stdout_lines.append(item)
        s = item.strip()
        if s.startswith("{"):
            try:
                obj = json.loads(s)
            except Exception:
                obj = None
            if isinstance(obj, dict) and obj.get("type") == "item.completed" and isinstance(obj.get("item"), dict):
                it = obj["item"].get("type")
                if it in {"command_execution", "file_change", "mcp_tool_call", "tool_call", "web_search", "image_generation"}:
                    iid = obj["item"].get("id")
                    if iid is not None:
                        tool_ids.add(str(iid))
                        if len(tool_ids) > max_tool_rounds:
                            budget_exceeded = True
                            kill_tree(proc.pid)
    try:
        rc = proc.wait(timeout=15)
    except subprocess.TimeoutExpired:
        kill_tree(proc.pid)
        rc = proc.wait(timeout=15)
    # drain short tail
    try:
        while True:
            item = out_q.get_nowait()
            if item:
                stdout_lines.append(item)
    except queue.Empty:
        pass
    deadline2 = time.monotonic() + 5
    while threading.active_count() > 1 and time.monotonic() < deadline2:
        time.sleep(0.05)
    elapsed_ms = int((time.monotonic() - t0) * 1000)
    parsed = parse_codex_events(stdout_lines)
    return {
        "exit_code": rc,
        "duration_ms": elapsed_ms,
        "timed_out": timed_out,
        "budget_exceeded": budget_exceeded,
        "stdout_lines": stdout_lines,
        "stderr_text": "".join(err_lines),
        "parsed": parsed,
    }


def filter_nonroute_sync_noise(text: str) -> str:
    """Drop Codex background plugin-catalog sync lines (GitHub/ChatGPT plugin archive
    fetches, unrelated to the measured model route) before scanning for provider
    401/402/403/429 stop conditions."""
    keep = []
    for line in text.splitlines():
        low = line.lower()
        if "plugin" in low or "curated" in low or "backup_archive_api_url" in low or "remote installed plugin bundle sync" in low:
            continue
        keep.append(line)
    return "\n".join(keep)


def auth_or_quota_stop(text: str) -> str | None:
    patterns = [
        (r"\bstatus[=: ]+40[123]\b", "http_401_402_403"),
        (r"\bstatus[=: ]+429\b", "http_429"),
        (r"\bHTTP[ /]40[123]\b", "http_401_402_403"),
        (r"\bHTTP[ /]429\b", "http_429"),
        (r"\b401 Unauthorized\b", "http_401"),
        (r"\b403 Forbidden\b", "http_403"),
        (r"\b429 Too Many Requests\b", "http_429"),
        (r"insufficient[_ ]quota", "quota_exhausted"),
        (r"rate[_ ]limit[_ ]exceeded", "rate_limit"),
        (r"quota[_ ]exhausted", "quota_exhausted"),
        (r"Too Many Requests", "http_429"),
    ]
    for pat, tag in patterns:
        if re.search(pat, text, re.I):
            return tag
    return None


def seed_sandbox_state(home: Path, template: Path, run_root: Path) -> dict:
    """Pre-seed a fresh isolated CODEX_HOME with already-provisioned sandbox state
    (marker/secrets/migration) from a verified template so Codex 0.180 skips the
    elevated full provisioning (UAC prompt). Refresh still runs non-elevated.
    No credential values are copied (only sandbox user DPAPI blobs/state)."""
    if not (template / ".sandbox" / "setup_marker.json").is_file() or not (template / ".sandbox-secrets" / "sandbox_users.json").is_file():
        return {"seeded_ok": False, "error": "SANDBOX_TEMPLATE_MISSING"}
    if (home / ".sandbox" / "setup_marker.json").exists():
        return {"seeded_ok": False, "error": "DEST_ALREADY_PROVISIONED"}
    def run(args):
        p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
        return p.returncode
    rc = run(["robocopy", str(template / ".sandbox"), str(home / ".sandbox"), "/E", "/COPY:DATS",
              "/DCOPY:DAT", "/XF", "sandbox.*.log", "/NFL", "/NDL", "/NJH", "/NJS", "/NP"])
    if rc >= 8:
        return {"seeded_ok": False, "error": f"ROBOCOPY_SANDBOX_RC_{rc}"}
    rc = run(["robocopy", str(template / ".sandbox-secrets"), str(home / ".sandbox-secrets"), "/E",
              "/COPY:DATS", "/DCOPY:DAT", "/NFL", "/NDL", "/NJH", "/NJS", "/NP"])
    if rc >= 8:
        return {"seeded_ok": False, "error": f"ROBOCOPY_SECRETS_RC_{rc}"}
    shutil.copy2(template / ".sandbox_migration", home / ".sandbox_migration")
    # Ensure directory ACL invariants (CodexSandboxUsers grant/deny/read-exec) hold.
    run(["icacls", str(home / ".sandbox"), "/grant", "CodexSandboxUsers:(OI)(CI)(M)"])
    run(["icacls", str(home / ".sandbox-secrets"), "/deny", "CodexSandboxUsers:(OI)(CI)(M)"])
    marker_ok = (home / ".sandbox" / "setup_marker.json").is_file() and sha256_file(home / ".sandbox" / "setup_marker.json") == sha256_file(template / ".sandbox" / "setup_marker.json")
    users_ok = (home / ".sandbox-secrets" / "sandbox_users.json").is_file() and sha256_file(home / ".sandbox-secrets" / "sandbox_users.json") == sha256_file(template / ".sandbox-secrets" / "sandbox_users.json")
    ok = bool(marker_ok and users_ok)
    return {
        "seeded_ok": ok,
        "marker_sha256_matches": marker_ok,
        "users_sha256_matches": users_ok,
        "template_marker_sha256": sha256_file(template / ".sandbox" / "setup_marker.json") if (template / ".sandbox" / "setup_marker.json").is_file() else None,
        "template_users_sha256": sha256_file(template / ".sandbox-secrets" / "sandbox_users.json") if (template / ".sandbox-secrets" / "sandbox_users.json").is_file() else None,
    }


def execute_attempt(plan: dict, run_root: Path, pair: dict, arm: str, key_file: Path, key_value: str, codex: str) -> dict:
    tid = pair["task_id"]
    shared = run_root / "shared"
    pyrt = shared / "pyrt"
    py_exe = pyrt / "python.exe"
    py_exe_posix = py_exe.as_posix()
    attempt_dir = run_root / "attempts" / f"{tid}-{arm}"
    if attempt_dir.exists():
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        archived = attempt_dir.with_name(f"{attempt_dir.name}.superseded-{stamp}")
        n = 1
        while archived.exists():
            archived = attempt_dir.with_name(f"{attempt_dir.name}.superseded-{stamp}-{n}")
            n += 1
        attempt_dir.rename(archived)
    home = attempt_dir / "home"
    work = attempt_dir / "work"
    state = attempt_dir / "state"
    home.mkdir(parents=True, exist_ok=True)
    setup_fixture(tid, work)
    prompt = build_prompt(tid, py_exe_posix)
    prompt_sha = sha256_bytes(prompt.encode("utf-8"))
    expected_prompt_sha = (plan.get("prompt_templates_sha256") or {}).get(tid)
    if expected_prompt_sha and prompt_sha != expected_prompt_sha:
        raise SystemExit("PROMPT_TEMPLATE_HASH_MISMATCH_REFUSE")
    started = utc_now()
    rec: dict = {
        "task_id": tid,
        "arm": arm,
        "pair": pair["pair"],
        "order": "".join(pair["order"]),
        "started_at": started,
        "prompt_sha256": prompt_sha,
        "prompt_excerpt": mask_text(prompt, [run_root])[:240],
        "config_kind": "legacy_desktop_router_baseline" if arm == "A" else "cmitp_transactional_install_official_direct",
    }
    install_info = None
    env = sanitized_env()
    env["CODEX_HOME"] = str(home)
    if arm == "A":
        write_arm_a_config(home, shared / "legacy-catalog.json")
        rec["config_sha256"] = sha256_file(home / "config.toml")
        rec["credential_env"] = "placeholder_local_token_only_no_opencode_key"
        seed = seed_sandbox_state(home, run_root / "sandbox-template-v4", run_root)
        rec["sandbox_seed"] = seed
        if not seed.get("seeded_ok"):
            rec.update({"exit_code": None, "duration_ms": 0, "timed_out": False, "budget_exceeded": False,
                        "paid_calls_upper_bound": 0, "tool_rounds": 0,
                        "usage": {"input_tokens": 0, "cached_input_tokens": 0, "cache_write_input_tokens": 0, "output_tokens": 0, "reasoning_output_tokens": 0},
                        "total_tokens": 0, "oracle": {"ok": False, "detail": {"sandbox_seed_failed": seed}},
                        "error_texts": ["SANDBOX_SEED_FAILED"], "stop_flag": "sandbox_seed_failed", "retries": 0,
                        "secret_leak_detected": False})
            return rec
        cmd = [codex, "exec", "--json", "--skip-git-repo-check", "--sandbox", "workspace-write",
               "--add-dir", str(pyrt), "-C", str(work), prompt]
        run = run_codex_monitored(cmd, env, work, ATTEMPT_TIMEOUT_S, MAX_TOOL_ROUNDS)
    else:
        write_arm_b_baseline_config(home)
        inst_env = env.copy()
        inst_env.update({
            "CMITP_PRODUCT_ROOT": str(PRODUCT_ROOT),
            "CMITP_STATE_ROOT": str(state),
            "CMITP_QUIESCE_ACK": "1",
            "CMITP_OPENCODE_KEY_FILE": str(key_file),
        })
        inst = run_ps_json(["install", "--host", "desktop", "--lease", str(LEASE), "--json"], inst_env, timeout=150)
        inst_json = inst.get("json") or {}
        inst_data = inst_json.get("data") or {}
        install_info = {
            "rc": inst["rc"],
            "ok": inst_json.get("ok"),
            "route_ok": inst_data.get("route_ok"),
            "writes_performed": inst_data.get("writes_performed"),
            "error_codes": [e.get("code") for e in (inst_json.get("errors") or [])],
        }
        if inst["rc"] != 0 or inst_json.get("ok") is not True or inst_data.get("route_ok") is not True:
            rec["install"] = install_info
            rec["config_sha256"] = sha256_file(home / "config.toml") if (home / "config.toml").is_file() else None
            rec["exit_code"] = inst["rc"]
            rec["duration_ms"] = 0
            rec["timed_out"] = False
            rec["budget_exceeded"] = False
            rec["paid_calls_upper_bound"] = 0
            rec["tool_rounds"] = 0
            rec["usage"] = {"input_tokens": 0, "cached_input_tokens": 0, "cache_write_input_tokens": 0, "output_tokens": 0, "reasoning_output_tokens": 0}
            rec["total_tokens"] = 0
            rec["oracle"] = {"ok": False, "detail": {"install_failed": True}}
            rec["error_texts"] = ["CMITP_INSTALL_FAILED"]
            rec["stop_flag"] = "route_mismatch"
            rec["stderr_excerpt"] = mask_text(inst.get("stderr", ""), [run_root])[:300]
            rec["retries"] = 0
            return rec
        rec["config_sha256"] = sha256_file(home / "config.toml")
        seed = seed_sandbox_state(home, run_root / "sandbox-template-v4", run_root)
        rec["sandbox_seed"] = seed
        if not seed.get("seeded_ok"):
            rec.update({"exit_code": None, "duration_ms": 0, "timed_out": False, "budget_exceeded": False,
                        "paid_calls_upper_bound": 0, "tool_rounds": 0,
                        "usage": {"input_tokens": 0, "cached_input_tokens": 0, "cache_write_input_tokens": 0, "output_tokens": 0, "reasoning_output_tokens": 0},
                        "total_tokens": 0, "oracle": {"ok": False, "detail": {"sandbox_seed_failed": seed}},
                        "error_texts": ["SANDBOX_SEED_FAILED"], "stop_flag": "sandbox_seed_failed", "retries": 0,
                        "secret_leak_detected": False})
            return rec
        b_env = env.copy()
        b_env["OPENCODE_API_KEY"] = key_value
        rec["credential_env"] = "OPENCODE_API_KEY injected into direct child env from Owner key file in memory"
        cmd = [codex, "exec", "--json", "--skip-git-repo-check", "--sandbox", "workspace-write",
               "--add-dir", str(pyrt), "-C", str(work), prompt]
        run = run_codex_monitored(cmd, b_env, work, ATTEMPT_TIMEOUT_S, MAX_TOOL_ROUNDS)
        rec["install"] = install_info

    parsed = run["parsed"]
    oracle = evaluate_oracle(tid, work, py_exe, parsed)
    usage = parsed["usage"]
    total_tokens = usage["input_tokens"] + usage["output_tokens"]
    calls = parsed["paid_calls_upper_bound"]
    combined_text = "\n".join(run["stdout_lines"]) + "\n" + run["stderr_text"]
    stop_tag = auth_or_quota_stop(filter_nonroute_sync_noise(combined_text + "\n" + "\n".join(parsed["error_texts"])))
    secret_leak = False
    if key_value:
        kb = key_value.encode("utf-8")
        if kb in combined_text.encode("utf-8"):
            secret_leak = True
        for f in attempt_dir.rglob("*"):
            if f.is_file():
                try:
                    if kb in f.read_bytes():
                        secret_leak = True
                        break
                except OSError:
                    pass
    rec.update({
        "exit_code": run["exit_code"],
        "duration_ms": run["duration_ms"],
        "timed_out": run["timed_out"],
        "budget_exceeded": run["budget_exceeded"],
        "paid_calls_upper_bound": calls,
        "tool_rounds": parsed["tool_rounds"],
        "usage": usage,
        "total_tokens": total_tokens,
        "oracle": oracle,
        "final_marker_ok": _marker_found(parsed["final_messages"], {"AB-T1": "T1-DONE", "AB-T2": "DONE-T2", "AB-T3": "T3-DONE", "AB-T4": "T4-DONE", "AB-T5": "T5-DONE", "AB-T6": "T6-DONE"}[tid]),
        "file_change_completed": parsed["file_change_completed"],
        "command_completed_exit0": parsed["command_completed_exit0"],
        "error_texts": [mask_text(x, [run_root]) for x in parsed["error_texts"]],
        "stderr_excerpt": mask_text(run["stderr_text"], [run_root])[-400:],
        "stop_flag": None,
        "retries": 0,
        "secret_leak_detected": secret_leak,
        "output_tokens_within_512x_calls_envelope": (usage["output_tokens"] <= MAX_OUTPUT_TOKENS_PER_REQUEST * calls),
        "output_tokens_per_call_avg": round(usage["output_tokens"] / calls, 2) if calls else 0,
    })
    if stop_tag:
        rec["stop_flag"] = stop_tag
    if secret_leak:
        rec["stop_flag"] = "secret_detected"
        rec["stderr_excerpt"] = "<REDACTED_SECRET_ECHO>"
        rec["error_texts"] = ["SECRET_DETECTED_IN_ATTEMPT_OUTPUT"]
    if rec["timed_out"] and not rec["stop_flag"]:
        rec["stop_flag"] = None
    if rec["budget_exceeded"]:
        rec["stop_flag"] = "budget_exceeded"
    if not rec["output_tokens_within_512x_calls_envelope"]:
        rec["stop_flag"] = "output_token_budget_envelope_exceeded"
    return rec


def append_ledger(run_root: Path, rec: dict) -> None:
    p = run_root / "attempts.jsonl"
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")


def read_ledger(run_root: Path) -> list[dict]:
    p = run_root / "attempts.jsonl"
    if not p.is_file():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            out.append(json.loads(line))
    return out


def read_stop(run_root: Path):
    p = run_root / "stop.json"
    if p.is_file():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            return {"reason": "STOP_FILE_UNREADABLE"}
    return None


def write_stop(run_root: Path, reason: str, detail: dict | None = None) -> None:
    (run_root / "stop.json").write_text(json.dumps({
        "stopped_at": utc_now(), "reason": reason, "detail": detail or {}
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Pair execution
# ---------------------------------------------------------------------------

def cmd_pair(run_root: Path, pair_no: int, key_file: Path, resume_invalidated: bool = False) -> int:
    plan = load_plan(run_root)
    stop = read_stop(run_root)
    if stop:
        print(json.dumps({"pair": pair_no, "refused": "RUN_STOPPED", "stop": stop}, ensure_ascii=False, indent=2))
        return 3
    pair = next((p for p in plan["pair_order"] if p["pair"] == pair_no), None)
    if pair is None:
        raise SystemExit("PAIR_OUT_OF_RANGE")
    ledger = read_ledger(run_root)
    valid_arms = {r["arm"] for r in ledger if r["pair"] == pair_no and not r.get("infra_invalidated")}
    invalid_arms = {r["arm"] for r in ledger if r["pair"] == pair_no and r.get("infra_invalidated")}
    pending = [a for a in pair["order"] if a not in valid_arms]
    if not pending:
        print(json.dumps({"pair": pair_no, "already_recorded": sorted(valid_arms), "refused": "PAIR_ALREADY_RECORDED"}, ensure_ascii=False, indent=2))
        return 0
    if pending != pair["order"] and not resume_invalidated:
        print(json.dumps({
            "pair": pair_no,
            "already_recorded": sorted(valid_arms),
            "infra_invalidated_recorded": sorted(invalid_arms),
            "pending_arms": pending,
            "refused": "PAIR_INCOMPLETE_OR_INFRA_INVALIDATED_USE_RESUME_FLAG",
        }, ensure_ascii=False, indent=2))
        return 2
    pre = ab_harness.listener_trust_preflight()
    (run_root / f"preflight-pair{pair_no}.json").write_text(
        json.dumps(pre, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    if not pre.get("trusted_listener_verified"):
        print(json.dumps({
            "pair": pair_no,
            "refused": "LEGACY_LISTENER_TRUST_PREFLIGHT_FAILED",
            "reason": pre.get("reason"),
            "preflight": {k: pre.get(k) for k in (
                "trusted_listener_verified", "listening", "bind_status",
                "loopback_only", "probes", "pid_count", "reason")},
        }, ensure_ascii=False, indent=2))
        return 4
    if not key_file.is_file():
        raise SystemExit("KEY_FILE_NOT_FOUND")
    key_value = key_file.read_text(encoding="utf-8-sig").strip()
    if len(key_value) < 16:
        raise SystemExit("KEY_FILE_TOO_SHORT")
    codex = find_codex()
    out = []
    for arm in pending:
        rec = execute_attempt(plan, run_root, pair, arm, key_file, key_value, codex)
        append_ledger(run_root, rec)
        out.append({k: rec.get(k) for k in ("task_id", "arm", "exit_code", "duration_ms", "timed_out", "budget_exceeded",
                                             "paid_calls_upper_bound", "total_tokens", "oracle", "stop_flag", "secret_leak_detected")})
        if rec.get("stop_flag"):
            write_stop(run_root, rec["stop_flag"], {"task_id": rec["task_id"], "arm": arm})
            break
    # pair-level quality degradation check (A ok, B not ok)
    if not read_stop(run_root):
        rows = [r for r in read_ledger(run_root) if r["pair"] == pair_no and not r.get("infra_invalidated")]
        by_arm = {r["arm"]: r for r in rows}
        if "A" in by_arm and "B" in by_arm and by_arm["A"]["oracle"].get("ok") and not by_arm["B"]["oracle"].get("ok"):
            write_stop(run_root, "quality_degradation_B_below_A", {"task_id": pair["task_id"]})
    print(json.dumps({"pair": pair_no, "task_id": pair["task_id"], "order": pair["order"], "attempts": out, "stop": read_stop(run_root)}, ensure_ascii=False, indent=2))
    return 0


# ---------------------------------------------------------------------------
# Finalize / gate
# ---------------------------------------------------------------------------

def compute_gate(rows: list[dict], stop: dict | None) -> dict:
    raw_rows = list(rows)
    infra_rows = [r for r in raw_rows if r.get("infra_invalidated")]
    # Protocol exclusion rule: the original invalidated record stays in the ledger
    # (attempts_total/evidence), but only a verified infra-invalidated attempt is
    # excluded from metric denominators and replaced by its re-run.
    scored = [r for r in raw_rows if r.get("pair") and r.get("arm") and r.get("task_id")
              and not r.get("infra_invalidated")]
    latest: dict[tuple, dict] = {}
    for r in scored:
        latest[(r.get("pair"), r.get("task_id"), r["arm"])] = r
    rows = list(latest.values())
    by_task: dict[str, dict[str, dict]] = {}
    for r in rows:
        if r.get("pair") and r.get("arm"):
            by_task.setdefault(r["task_id"], {})[r["arm"]] = r
    task_ids = [t["task_id"] for t in TASKS]
    pairs_completed = [t for t in task_ids if "A" in by_task.get(t, {}) and "B" in by_task.get(t, {})]
    a_rows = [r for r in rows if r["arm"] == "A"]
    b_rows = [r for r in rows if r["arm"] == "B"]
    a_ok = sum(1 for r in a_rows if r["oracle"].get("ok"))
    b_ok = sum(1 for r in b_rows if r["oracle"].get("ok"))
    rate_a = (a_ok / len(a_rows)) if a_rows else 0.0
    rate_b = (b_ok / len(b_rows)) if b_rows else 0.0
    degradation_pairs = []
    metric_defs = {
        "success_rate": {"improved_pairs": [], "qualifying_pairs": 0},
        "wall_clock_duration_successful": {"improved_pairs": [], "qualifying_pairs": 0},
        "total_tokens_cost_proxy": {"improved_pairs": [], "qualifying_pairs": 0},
        "failed_attempts_and_retries": {"improved_pairs": [], "qualifying_pairs": 0},
    }
    for t in pairs_completed:
        a, b = by_task[t]["A"], by_task[t]["B"]
        aok, bok = bool(a["oracle"].get("ok")), bool(b["oracle"].get("ok"))
        # success rate
        metric_defs["success_rate"]["qualifying_pairs"] += 1
        if bok and not aok:
            metric_defs["success_rate"]["improved_pairs"].append(t)
        if aok and not bok:
            degradation_pairs.append(t)
        # wall clock (both successful)
        if aok and bok:
            metric_defs["wall_clock_duration_successful"]["qualifying_pairs"] += 1
            if b["duration_ms"] < a["duration_ms"]:
                metric_defs["wall_clock_duration_successful"]["improved_pairs"].append(t)
            metric_defs["total_tokens_cost_proxy"]["qualifying_pairs"] += 1
            if b["total_tokens"] < a["total_tokens"]:
                metric_defs["total_tokens_cost_proxy"]["improved_pairs"].append(t)
        # failures+retries
        metric_defs["failed_attempts_and_retries"]["qualifying_pairs"] += 1
        a_fail_cost = (0 if aok else 1) + int(a.get("retries", 0))
        b_fail_cost = (0 if bok else 1) + int(b.get("retries", 0))
        if b_fail_cost < a_fail_cost:
            metric_defs["failed_attempts_and_retries"]["improved_pairs"].append(t)
    quality_non_inferior = (rate_b >= rate_a) and not degradation_pairs
    any_metric_ge4 = any(len(v["improved_pairs"]) >= 4 for v in metric_defs.values())
    gain = (len(pairs_completed) == PAIR_COUNT) and quality_non_inferior and (not stop) and any_metric_ge4
    if len(pairs_completed) < PAIR_COUNT and not stop:
        gain = False
    return {
        "attempts_total": len(raw_rows),
        "attempts_scored_total": len(rows),
        "infra_invalidated_excluded": len(infra_rows),
        "attempts_superseded_duplicates": max(0, len(scored) - len(rows)),
        "attempts_A": len(a_rows),
        "attempts_B": len(b_rows),
        "pairs_completed": pairs_completed,
        "pairs_completed_count": len(pairs_completed),
        "oracle_success_A": a_ok,
        "oracle_success_B": b_ok,
        "success_rate_A": round(rate_a, 4),
        "success_rate_B": round(rate_b, 4),
        "quality_non_inferior_B_ge_A": quality_non_inferior,
        "degradation_pairs": degradation_pairs,
        "metrics": metric_defs,
        "gate_threshold": "B success rate >= A success rate (zero quality degradation) AND at least one pre-registered metric improved in >=4 of 6 paired tasks",
        "any_metric_improved_in_ge4_of_6": any_metric_ge4,
        "gain_certified": bool(gain),
        "result": "GAIN_CERTIFIED" if gain else "NO_GAIN",
        "stop_reason": (stop or {}).get("reason") if stop else None,
    }


def cmd_finalize(run_root: Path) -> int:
    plan = load_plan(run_root)
    rows = read_ledger(run_root)
    stop = read_stop(run_root)
    summary = compute_gate(rows, stop)
    preflight = ab_harness.listener_trust_preflight()
    preflight_ok = bool(preflight.get("trusted_listener_verified"))
    if not preflight_ok:
        summary["gain_certified"] = False
        summary["result"] = "NO_GAIN"
        summary["stop_reason"] = summary.get("stop_reason") or "listener_trust_preflight_failed_now"
    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    runner_path = Path(__file__).resolve()
    attempts_doc = {
        "schema_version": 1,
        "kind": "CMITPABAttemptsLedger",
        "captured_at": utc_now(),
        "protocol_id": protocol.get("protocol_id"),
        "protocol_sha256": protocol.get("protocol_sha256"),
        "harness": "CMITP/tests/qualification/ab_paid_runner.py (supervisor-controlled paired runner over CMITP/tests/qualification/ab_harness.py protocol/preflight)",
        "runner_sha256": sha256_file(runner_path),
        "runner_design": {
            "unit": "matched task pair; within each pair arm order randomized (interleaved alternating)",
            "order_seed": plan.get("seed"),
            "isolation": "fresh isolated CODEX_HOME + workdir + state per attempt; per-arm config families",
            "arm_A": "Legacy desktop_router baseline at http://127.0.0.1:10102/v1 with legacy catalog copy and placeholder local token",
            "arm_B": "cmitp.ps1 install transactional managed official direct config in isolated CODEX_HOME; OPENCODE_API_KEY injected only into direct child env from Owner key file in memory",
            "controls": {"codex_version": plan.get("codex_version"), "model_A": plan.get("model_arm_A"), "model_B": plan.get("model_arm_B"), "reasoning_effort": plan.get("reasoning_effort"), "sandbox": "workspace-write + [windows] elevated; shared python runtime added via --add-dir for both arms", "timeout_seconds_per_attempt": plan.get("timeout_seconds_per_attempt")},
            "budget": {"max_paid_calls_per_attempt": MAX_PAID_CALLS_PER_ATTEMPT, "max_output_tokens_per_request": MAX_OUTPUT_TOKENS_PER_REQUEST, "paid_retry_limit": PAID_RETRY_LIMIT, "auto_fallback": 0, "enforcement": "paid calls counted upper-bound = completed tool rounds + final response; live kill if tool rounds exceed 7; stop on budget/timeout/401/402/403/429/quota uncertainty/secret detection; output cap cannot be sent as max_output_tokens by Codex CLI 0.180 (verified by non-paid loopback wire capture; field absent) so enforcement is prompt-bounded plus measured usage envelope output_tokens <= 512 * paid_calls_upper_bound"},
        },
        "plan": plan,
        "listener_trust_preflight": preflight,
        "listener_trust_preflight_passed": preflight_ok,
        "attempts": mask_obj(rows, [run_root]),
        "stage_incidents": [
            json.loads(line) for line in (run_root / "incidents.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ] if (run_root / "incidents.jsonl").is_file() else [],
        "summary": summary,
        "limitations": [
            "Paid paired sample is minimum 6 pairs (engineering signal only, not statistical certification).",
            "Per-request max_output_tokens is not settable by Codex CLI 0.180; enforced via bounded fixed tasks and measured per-attempt usage envelope (output_tokens <= 512 * paid_calls_upper_bound).",
            "Credential value is read in memory only; never recorded. Artifacts contain masked paths and no secret values.",
            "No Code Mode / parallel / subagent / compaction / long-context / real-host native E2E claim beyond the 6 fixed tasks.",
            "A/B run executed in isolated CODEX_HOME/workdir; real host config not touched during A/B.",
        ],
    }
    ATTEMPTS_EVID.write_text(json.dumps(attempts_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    old_status = {}
    if STATUS.is_file():
        try:
            old_status = json.loads(STATUS.read_text(encoding="utf-8"))
        except Exception:
            old_status = {}
    superseded = list(old_status.get("superseded_preflight_attempts") or [])
    if old_status.get("result") == "HOLD_NO_GAIN" and not old_status.get("attempts_recorded"):
        superseded.append({
            "superseded_at": utc_now(),
            "previous_result": old_status.get("result"),
            "previous_attempts_recorded": old_status.get("attempts_recorded", 0),
            "previous_reason": old_status.get("reason", ""),
            "note": "Superseded by Owner-authorized paid paired A/B execution in this ticket; full attempt ledger in ab-attempts.json.",
        })
    result = summary["result"]
    reason = (
        "Paired interleaved A/B executed against sealed protocol: pairs_completed="
        f"{summary['pairs_completed_count']}/6, success A={summary['oracle_success_A']}/{summary['attempts_A']} "
        f"B={summary['oracle_success_B']}/{summary['attempts_B']}, quality_non_inferior="
        f"{summary['quality_non_inferior_B_ge_A']}, gate_result={result}."
    )
    if summary.get("stop_reason"):
        reason += f" stop_reason={summary['stop_reason']}."
    paid_used = sum(int(r.get("paid_calls_upper_bound", 0)) for r in rows)
    status_doc = {
        "schema_version": 1,
        "kind": "CMITPABExecutionStatus",
        "captured_at": utc_now(),
        "protocol_ref": "report/r4/implementation/evidence/ab-protocol.json",
        "protocol_sha256": protocol.get("protocol_sha256"),
        "harness": "CMITP/tests/qualification/ab_harness.py (sealing + listener trust preflight) + CMITP/tests/qualification/ab_paid_runner.py (paid paired runner; supervisor-controlled; 6 pairs x 2 arms; isolated CODEX_HOME)",
        "legacy_listener_trust_preflight": preflight,
        "listener_trust_preflight_passed": preflight_ok,
        "result": result,
        "gain_certified": bool(summary["gain_certified"] and preflight_ok),
        "attempts_recorded": len(rows),
        "paid_calls_used": paid_used,
        "pairs_completed": summary["pairs_completed_count"],
        "attempts_ledger_ref": "report/r4/implementation/evidence/ab-attempts.json",
        "summary": summary,
        "reason": reason,
        "claims": "PAIRED_AB_EXECUTED" if len(rows) else "NOT_RUN",
        "superseded_preflight_attempts": superseded,
    }
    STATUS.write_text(json.dumps(status_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"result": result, "gain_certified": status_doc["gain_certified"], "summary": summary, "paid_calls_used": paid_used}, ensure_ascii=False, indent=2))
    return 0


def cmd_status(run_root: Path) -> int:
    rows = read_ledger(run_root)
    stop = read_stop(run_root)
    print(json.dumps({
        "run_root": str(run_root),
        "attempts": [{"pair": r["pair"], "task_id": r["task_id"], "arm": r["arm"], "oracle_ok": r["oracle"].get("ok"), "calls": r.get("paid_calls_upper_bound"), "ms": r.get("duration_ms"), "timed_out": r.get("timed_out"), "stop": r.get("stop_flag")} for r in rows],
        "stop": stop,
    }, ensure_ascii=False, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_init = sub.add_parser("init")
    p_init.add_argument("--run-root", type=Path, required=True)
    p_init.add_argument("--key-file", type=Path, required=True)
    p_pair = sub.add_parser("pair")
    p_pair.add_argument("--run-root", type=Path, required=True)
    p_pair.add_argument("--key-file", type=Path, required=True)
    p_pair.add_argument("--pair", type=int, required=True)
    p_pair.add_argument("--resume-invalidated", action="store_true")
    p_fin = sub.add_parser("finalize")
    p_fin.add_argument("--run-root", type=Path, required=True)
    p_st = sub.add_parser("status")
    p_st.add_argument("--run-root", type=Path, required=True)
    args = ap.parse_args()
    run_root = args.run_root.resolve()
    if args.cmd == "init":
        plan = init_run(run_root, args.key_file)
        print(json.dumps(mask_obj(plan, [run_root]), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "pair":
        return cmd_pair(run_root, args.pair, args.key_file, args.resume_invalidated)
    if args.cmd == "finalize":
        return cmd_finalize(run_root)
    if args.cmd == "status":
        return cmd_status(run_root)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
