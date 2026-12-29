#!/usr/bin/env python3
"""票58 T06-T08: active-routing low-risk canary + bounded true-provider trial.

- Uses the frozen PREREGISTRATION.json.
- Runs 4 real tasks in isolated CODEX_HOME via CMITP launcher:
    research (vercel-token-pass), review (vercel-token-pass),
    construction (opencode-go), repair (opencode-go).
- One decision per session at session start (routing_policy), journal appended.
- Quota snapshot before/after (Go usage + Vercel credits) reconciled.
- Trial accounting is separate from routing/discriminator journal.
- If any revert trigger fires -> writes REVERT-STATE.json ALL_GO and stops.
Never prints or persists credential values.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
TICKET = HERE.parent
CMITP_ROOT = TICKET.parents[3]  # CMITP_Workspace
PRODUCT = CMITP_ROOT / "CMITP"
SCRIPT = PRODUCT / "scripts" / "cmitp.ps1"
LEASE = CMITP_ROOT / "report" / "r4" / "construction-lease.json"
EVID = HERE / "evidence"
WORK = CMITP_ROOT / "scratch" / "ticket58-canary"
KEYSTORE = Path(r"C:\Projects\Agent_Workspace\API KEY\cmitp-keys.env")

sys.path.insert(0, str(HERE))
import routing_policy as rp  # noqa: E402
import cap_guard  # noqa: E402

FIXTURE = """model = "opencode-go/deepseek-v4.1-flash"
model_provider = "desktop_router"
model_catalog_json = "C:\\\\legacy\\\\catalog.json"
model_reasoning_effort = "high"
service_tier = "default"
approval_policy = "never"
sandbox_mode = "workspace-write"

[windows]
sandbox = "unelevated"

[model_providers.desktop_router]
name = "Desktop Model Router"
base_url = "http://127.0.0.1:10102/v1"
requires_openai_auth = true
wire_api = "responses"
"""

PS = shutil.which("powershell.exe") or "powershell.exe"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_store(path: Path) -> dict[str, str]:
    vals: dict[str, str] = {}
    if not path.is_file():
        return vals
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        t = line.strip()
        if not t or t.startswith("#") or "=" not in t:
            continue
        k, v = t.split("=", 1)
        vals[k.strip()] = v.strip().strip('"').strip("'")
    return vals


def quota_snapshot(store: dict[str, str]) -> dict:
    out: dict = {"captured_at_utc": utc_now(), "go": None, "vercel": None, "errors": []}
    go_key = os.environ.get("OPENCODE_API_KEY", "") or store.get("OPENCODE_API_KEY", "")
    if go_key:
        try:
            req = urllib.request.Request(
                "https://opencode.ai/inference/go/v1/usage",
                headers={"Authorization": "Bearer " + go_key, "Accept": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.loads(r.read().decode("utf-8"))
            usage = data.get("usage") or {}
            wins = {}
            for wn in ("rolling", "weekly", "monthly"):
                w = usage.get(wn) or {}
                wins[wn] = {
                    "percent": w.get("percent"),
                    "status": w.get("status"),
                    "resetsAt": w.get("resetsAt"),
                }
            out["go"] = {"windows": wins, "value_recorded": False}
        except Exception as e:  # noqa: BLE001
            out["errors"].append("go_quota:" + type(e).__name__ + ":" + str(e)[:120])
    else:
        out["errors"].append("go_quota:NO_KEY_IN_MEMORY")

    mon_key = store.get("VERCEL_GATEWAY_MONITOR_KEY", "")
    if mon_key:
        try:
            req = urllib.request.Request(
                "https://ai-gateway.vercel.sh/v1/credits",
                headers={"Authorization": "Bearer " + mon_key, "Accept": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.loads(r.read().decode("utf-8"))
            tp = data.get("token_pass") or {}
            win = tp.get("window") or {}
            out["vercel"] = {
                "granted": tp.get("granted"),
                "remaining": tp.get("remaining"),
                "total_used": tp.get("total_used"),
                "resets_at": tp.get("resets_at"),
                "window_limit": win.get("limit"),
                "window_used": win.get("used"),
                "window_resets_at": win.get("resets_at"),
                "value_recorded": False,
            }
        except Exception as e:  # noqa: BLE001
            out["errors"].append("vercel_quota:" + type(e).__name__ + ":" + str(e)[:120])
    else:
        out["errors"].append("vercel_quota:NO_MONITOR_KEY")
    return out


def run_proc(args: list[str], env: dict[str, str], cwd: Path, outf: Path, errf: Path, timeout: int) -> dict:
    outf.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()
    with outf.open("wb") as fo, errf.open("wb") as fe:
        p = subprocess.Popen(args, cwd=str(cwd), env=env, stdin=subprocess.DEVNULL, stdout=fo, stderr=fe)
        timed_out = False
        while p.poll() is None:
            if time.monotonic() - t0 > timeout:
                timed_out = True
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
                break
            time.sleep(0.25)
        try:
            rc = p.wait(timeout=15)
        except Exception:
            rc = -9
    return {"rc": rc, "timed_out": timed_out, "elapsed_s": round(time.monotonic() - t0, 1)}


def parse_rollout(path: Path) -> dict:
    meta = {}
    usages = []
    texts = []
    tool_calls = []
    errors = []
    if not path.is_file():
        return {"present": False}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        t = obj.get("type")
        if t == "session_meta":
            meta = obj.get("payload") or {}
        elif t == "response_item":
            p = obj.get("payload") or {}
            if p.get("type") == "function_call":
                tool_calls.append(p.get("name"))
            elif p.get("type") == "message":
                for c in p.get("content") or []:
                    if c.get("type") == "output_text":
                        texts.append(c.get("text") or "")
        elif t == "event_msg":
            p = obj.get("payload") or {}
            if p.get("type") == "token_count":
                info = p.get("info") or {}
                if info.get("last_token_usage"):
                    usages.append(info["last_token_usage"])
        if obj.get("error"):
            errors.append(str(obj.get("error"))[:200])
    return {
        "present": True,
        "session_meta": meta,
        "request_count": len(usages),
        "last_usage": usages[-1] if usages else None,
        "final_text": (texts[-1] if texts else "").strip(),
        "tool_calls": tool_calls,
        "errors": errors,
        "provider": meta.get("model_provider"),
    }


def newest_rollout(home: Path, before: set[str]) -> Path | None:
    files = list((home / "sessions").rglob("*.jsonl")) if (home / "sessions").exists() else []
    new = [f for f in files if str(f) not in before]
    if not new:
        new = files
    new.sort(key=lambda p: p.stat().st_mtime)
    return new[-1] if new else None


TASKS = [
    {
        "task_id": "T58-CANARY-V1",
        "session_id": "t58-V1-research",
        "class": "research",
        "expected_provider": "vercel-token-pass",
        "prompt": (
            "You are on a research lane. Read inputs/research-brief.txt in the current directory. "
            "Write outputs/research-summary.txt with exactly three lines, one per key item found in the brief. "
            "Then reply exactly: RESEARCH-DONE"
        ),
        "check": {"file": "outputs/research-summary.txt", "must_contain": ["K1", "K2", "K3"], "final": "RESEARCH-DONE"},
    },
    {
        "task_id": "T58-CANARY-V2",
        "session_id": "t58-V2-review",
        "class": "review",
        "expected_provider": "vercel-token-pass",
        "prompt": (
            "You are on a review lane. Read inputs/claim.json and inputs/target.txt in the current directory. "
            "If target.txt contains the claim value, write outputs/review-verdict.txt with lines VERDICT=PASS and ISSUES=0; "
            "otherwise write VERDICT=FAIL and ISSUES=1. Then reply exactly: REVIEW-DONE"
        ),
        "check": {"file": "outputs/review-verdict.txt", "must_contain": ["VERDICT=PASS", "ISSUES=0"], "final": "REVIEW-DONE"},
    },
    {
        "task_id": "T58-CANARY-G1",
        "session_id": "t58-G1-construction",
        "class": "construction",
        "expected_provider": "opencode-go",
        "prompt": (
            "You are on a construction lane. Create outputs/built.txt in the current directory containing exactly BUILT-OK "
            "and no other characters. Then reply exactly: BUILD-DONE"
        ),
        "check": {"file": "outputs/built.txt", "exact": "BUILT-OK", "final": "BUILD-DONE"},
    },
    {
        "task_id": "T58-CANARY-G2",
        "session_id": "t58-G2-repair",
        "class": "repair",
        "expected_provider": "opencode-go",
        "prompt": (
            "You are on a repair lane. The file outputs/broken.txt in the current directory contains WRONG. "
            "Repair it so it contains exactly FIXED-OK and no other characters. Then reply exactly: REPAIR-DONE"
        ),
        "check": {"file": "outputs/broken.txt", "exact": "FIXED-OK", "final": "REPAIR-DONE"},
    },
]


def prep_agent_dir(agent: Path, task: dict) -> None:
    (agent / "inputs").mkdir(parents=True, exist_ok=True)
    (agent / "outputs").mkdir(parents=True, exist_ok=True)
    tid = task["task_id"]
    if tid == "T58-CANARY-V1":
        (agent / "inputs" / "research-brief.txt").write_text(
            "Research brief (frozen canary input)\nK1: canary lane isolation\nK2: quota reconciliation\nK3: one-click revert\n",
            encoding="utf-8",
        )
    elif tid == "T58-CANARY-V2":
        (agent / "inputs" / "claim.json").write_text(json.dumps({"claim": "CANARY-CLAIM-7", "case": "t58"}), encoding="utf-8")
        (agent / "inputs" / "target.txt").write_text("target file value = CANARY-CLAIM-7\n", encoding="utf-8")
    elif tid == "T58-CANARY-G2":
        (agent / "outputs" / "broken.txt").write_text("WRONG", encoding="utf-8")


def verify_task(agent: Path, task: dict, parsed: dict) -> dict:
    chk = task["check"]
    f = agent / chk["file"]
    reasons = []
    content = f.read_text(encoding="utf-8", errors="replace") if f.is_file() else None
    if content is None:
        reasons.append("OUTPUT_FILE_MISSING")
    else:
        if "exact" in chk and content.strip() != chk["exact"]:
            reasons.append(f"EXACT_MISMATCH:{content.strip()[:40]}")
        for token in chk.get("must_contain", []):
            if token not in content:
                reasons.append(f"MISSING:{token}")
    if (parsed.get("final_text") or "").strip() != chk.get("final"):
        reasons.append(f"FINAL_TEXT_MISMATCH:{(parsed.get('final_text') or '')[:40]}")
    return {"passed": not reasons, "reasons": reasons, "output_present": f.is_file()}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-revert-reset", action="store_true")
    args = ap.parse_args()
    EVID.mkdir(parents=True, exist_ok=True)
    prereg = json.loads((HERE / "PREREGISTRATION.json").read_text(encoding="utf-8"))
    caps = prereg["caps"]
    triggers = prereg["revert_triggers"]

    # enablement record (isolated canary only; window check attached)
    window = json.loads((TICKET / "preflight" / "WINDOW-CHECK.json").read_text(encoding="utf-8"))
    enablement = {
        "schema_version": 1,
        "kind": "TICKET58_CANARY_ENABLEMENT",
        "enabled_at_utc": utc_now(),
        "mode": "ISOLATED_CANARY_ONLY",
        "preregistration_sha256": sha256_file(HERE / "PREREGISTRATION.json"),
        "window_check_decision": window.get("decision"),
        "no_promotion": True,
        "no_subject_rebind": True,
        "no_enforce": True,
        "no_live_host_config_change": True,
        "claim_ceiling": "TEST_ENV_ONLY",
    }
    (EVID / "enablement.json").write_text(json.dumps(enablement, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # reset revert state to NORMAL for canary run (write, not delete)
    (HERE / "REVERT-STATE.json").write_text(
        json.dumps({"schema_version": 1, "kind": "CANARY_REVERT_STATE", "mode": "CANARY_ENABLED", "set_at_utc": utc_now()},
                   ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    store = read_store(KEYSTORE)
    secrets = [store.get("AI_GATEWAY_API_KEY", ""), store.get("VERCEL_GATEWAY_MONITOR_KEY", "")]
    if not store.get("AI_GATEWAY_API_KEY"):
        raise SystemExit("AI_GATEWAY_API_KEY missing in keystore")

    quota_before = quota_snapshot(store)
    (EVID / "quota-before.json").write_text(json.dumps(quota_before, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # isolated workspace: unique new directory per run (never deletes prior files)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    work = WORK / f"run-{run_id}"
    work.mkdir(parents=True, exist_ok=False)
    base_home = work / "home"
    base_state = work / "state"
    base_home.mkdir(parents=True)
    (base_home / "config.toml").write_bytes(FIXTURE.replace("\n", "\r\n").encode("utf-8"))

    codex = shutil.which("codex.cmd") or shutil.which("codex.exe") or shutil.which("codex")
    if not codex:
        alt = Path(os.environ.get("APPDATA", "")) / "npm" / "codex.cmd"
        if alt.is_file():
            codex = str(alt)
    if not codex:
        raise SystemExit("codex executable not found")

    base_env = os.environ.copy()
    for k in list(base_env):
        ku = k.upper()
        if (ku.startswith("CODEX_") and k != "CODEX_HOME") or ku.startswith("HERMES_") or k in {
            "OPENAI_API_KEY", "OPENCODE_API_KEY", "OPENCODE_GO_API_KEY", "AI_GATEWAY_API_KEY",
            "VERCEL_GATEWAY_MONITOR_KEY", "CMITP_KEYSTORE_FILE",
        }:
            base_env.pop(k, None)
    base_env["DO_NOT_TRACK"] = "1"
    base_env.update({
        "CMITP_PRODUCT_ROOT": str(PRODUCT),
        "CMITP_STATE_ROOT": str(base_state),
        "CMITP_QUIESCE_ACK": "1",
        "CODEX_HOME": str(base_home),
        "CMITP_KEYSTORE_FILE": str(KEYSTORE),
    })
    go_key = os.environ.get("OPENCODE_API_KEY", "")
    if go_key:
        base_env["OPENCODE_API_KEY"] = go_key

    logs = work / "logs"
    inst = run_proc([PS, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT), "install", "--host", "desktop", "--lease", str(LEASE), "--json"],
                    base_env, CMITP_ROOT, logs / "install.out.json", logs / "install.err.txt", 240)
    install_out = (logs / "install.out.json").read_text(encoding="utf-8", errors="replace").lstrip("\ufeff") if (logs / "install.out.json").is_file() else ""
    try:
        install_json = json.loads(install_out)
    except Exception:
        install_json = None
    install_receipt = {"rc": inst["rc"], "ok": bool((install_json or {}).get("ok")), "elapsed_s": inst["elapsed_s"]}
    if not install_receipt["ok"]:
        (EVID / "install-error.txt").write_text(install_out[:4000], encoding="utf-8")

    journal_path = EVID / "routing-journal.jsonl"
    if journal_path.exists():
        journal_path.write_text("", encoding="utf-8")

    task_receipts = []
    misroute = 0
    rework = 0
    revert_triggered = False
    revert_reasons: list[str] = []
    total_calls = 0
    vercel_calls = 0
    go_calls = 0
    elapsed_by_provider: dict[str, list[float]] = {"vercel-token-pass": [], "opencode-go": []}

    for i, task in enumerate(TASKS, 1):
        guard = cap_guard.check_before_task(total_calls, caps["max_paid_calls_total"])
        if not guard["allowed"]:
            revert_reasons.append("TRIAL_CAP_REACHED_BEFORE_DISPATCH")
            break
        agent = work / f"agent-{i}"
        prep_agent_dir(agent, task)
        decision = rp.decide_at_session_start(task["session_id"], task["prompt"], TICKET)
        provider = decision["provider"]
        expected = task["expected_provider"]
        if provider != expected:
            misroute += 1
            revert_reasons.append(f"MISROUTE:{task['task_id']}:expected={expected}:got={provider}")

        eff = base_env.copy()
        eff["CODEX_HOME"] = str(base_home)
        before = {str(f) for f in (base_home / "sessions").rglob("*.jsonl")} if (base_home / "sessions").exists() else set()
        if provider == "vercel-token-pass":
            child = [codex, "exec", "--profile", "vercel-token-pass", "--json", "--skip-git-repo-check",
                     "-C", str(agent), "--sandbox", "danger-full-access", task["prompt"]]
            launch_args = ["launch", "--host", "desktop", "--provider", "vercel-token-pass", "--json", "--", *child]
        else:
            child = [codex, "exec", "--json", "--skip-git-repo-check",
                     "-C", str(agent), "--sandbox", "danger-full-access", task["prompt"]]
            launch_args = ["launch", "--host", "desktop", "--provider", "opencode-go", "--json", "--", *child]

        outf = logs / f"{task['task_id']}.out.json"
        errf = logs / f"{task['task_id']}.err.txt"
        r = run_proc([PS, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT), *launch_args],
                     eff, CMITP_ROOT, outf, errf, 300)
        raw_out = outf.read_text(encoding="utf-8", errors="replace").lstrip("\ufeff") if outf.is_file() else ""
        try:
            env_json = json.loads(raw_out)
        except Exception:
            env_json = None
        rollout = newest_rollout(base_home, before)
        parsed = parse_rollout(rollout) if rollout else {"present": False}
        check = verify_task(agent, task, parsed)
        if not check["passed"]:
            rework += 1
            revert_reasons.append(f"REWORK:{task['task_id']}:{';'.join(check['reasons'])}")

        rc = r["rc"]
        calls = int(parsed.get("request_count") or 0)
        total_calls += calls
        if provider == "vercel-token-pass":
            vercel_calls += calls
            elapsed_by_provider[provider].append(r["elapsed_s"])
        else:
            go_calls += calls
            elapsed_by_provider[provider].append(r["elapsed_s"])

        err_blob = json.dumps(parsed.get("errors") or []) + raw_out[:2000]
        if re.search(r"\b(429|403)\b", err_blob) or parsed.get("errors"):
            revert_reasons.append(f"PROVIDER_ERROR:{task['task_id']}")
        if rc != 0 or parsed.get("provider") != provider:
            revert_reasons.append(f"RC_OR_PROVIDER_MISMATCH:{task['task_id']}:rc={rc}:provider={parsed.get('provider')}:want={provider}")

        rec = {
            "schema_version": 1,
            "kind": "TICKET58_CANARY_TASK_RECEIPT",
            "task_id": task["task_id"],
            "session_id": task["session_id"],
            "task_class": task["class"],
            "expected_provider": expected,
            "routed_provider": provider,
            "routing_reason": decision["reason"],
            "routing_lane": decision["lane"],
            "routing_confidence": decision["confidence"],
            "content_signal_shadow": decision["content_signal_shadow"],
            "launch_rc": rc,
            "timed_out": r["timed_out"],
            "elapsed_s": r["elapsed_s"],
            "envelope_ok": bool((env_json or {}).get("ok")) if env_json is not None else None,
            "provider_observed": parsed.get("provider"),
            "request_count": calls,
            "last_usage": parsed.get("last_usage"),
            "final_text": (parsed.get("final_text") or "")[:120],
            "verification": check,
            "passed": bool(check["passed"] and rc == 0 and parsed.get("provider") == provider),
            "claim_ceiling": "TEST_ENV_ONLY",
        }
        task_receipts.append(rec)
        (EVID / f"{task['task_id']}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        if total_calls >= caps["max_paid_calls_total"]:
            revert_reasons.append("TRIAL_CAP_REACHED")
            break

    quota_after = quota_snapshot(store)
    (EVID / "quota-after.json").write_text(json.dumps(quota_after, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # --- quota reconciliation ---
    recon_notes = []
    quota_ok = True
    vb, va = quota_before.get("vercel"), quota_after.get("vercel")
    if vb and va:
        try:
            d_used = float(va.get("total_used") or 0) - float(vb.get("total_used") or 0)
            d_rem = float(vb.get("remaining") or 0) - float(va.get("remaining") or 0)
            quota_ok = quota_ok and (d_used >= 0) and (d_rem >= 0)
            recon_notes.append(f"vercel total_used delta={d_used}; remaining delta={d_rem}")
        except Exception as e:  # noqa: BLE001
            quota_ok = False
            recon_notes.append("vercel delta error: " + str(e))
    else:
        quota_ok = False
        recon_notes.append("vercel snapshot missing")
    gb, ga = quota_before.get("go"), quota_after.get("go")
    if gb and ga:
        for wn in ("rolling", "weekly", "monthly"):
            pb = (gb.get("windows") or {}).get(wn, {}).get("percent")
            pa = (ga.get("windows") or {}).get(wn, {}).get("percent")
            recon_notes.append(f"go {wn}%: {pb} -> {pa}")
            try:
                if pb is not None and pa is not None and float(pa) + 1e-9 < float(pb):
                    quota_ok = False
            except Exception:
                pass
    else:
        quota_ok = False
        recon_notes.append("go snapshot missing")
    if not quota_ok:
        revert_reasons.append("QUOTA_SNAPSHOT_MISMATCH")

    latency_ok = True
    latency_notes = []
    if elapsed_by_provider["opencode-go"]:
        go_med = sorted(elapsed_by_provider["opencode-go"])[len(elapsed_by_provider["opencode-go"]) // 2]
        v_max = max(elapsed_by_provider["vercel-token-pass"]) if elapsed_by_provider["vercel-token-pass"] else 0
        if go_med > 0 and v_max > go_med * triggers["latency_regression_ratio_gte"]:
            latency_ok = False
            revert_reasons.append(f"LATENCY_REGRESSION:vercel_max={v_max}:go_med={go_med}")
        latency_notes.append(f"go_median_elapsed_s={go_med}; vercel_max_elapsed_s={v_max}")
    else:
        latency_notes.append("no go baseline")

    if any(r["passed"] is False for r in task_receipts):
        revert_reasons.append("TASK_FAILED")

    if revert_reasons:
        revert_triggered = True
        state = HERE / "REVERT-STATE.json"
        state.write_text(json.dumps({
            "schema_version": 1, "kind": "CANARY_REVERT_STATE", "mode": "ALL_GO",
            "set_at_utc": utc_now(), "trigger": ";".join(sorted(set(revert_reasons))),
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    eval_obj = {
        "schema_version": 1,
        "kind": "TICKET58_CANARY_EVALUATION",
        "generated_at_utc": utc_now(),
        "tasks_planned": len(TASKS),
        "tasks_run": len(task_receipts),
        "tasks_passed": sum(1 for r in task_receipts if r["passed"]),
        "misroute_count": misroute,
        "rework_count": rework,
        "revert_triggered": revert_triggered,
        "revert_reasons": sorted(set(revert_reasons)),
        "quota_reconciled": quota_ok,
        "quota_notes": recon_notes,
        "latency_ok": latency_ok,
        "latency_notes": latency_notes,
        "conclusion": "REVERTED_ALL_GO" if revert_triggered else "CANARY_PASS_REPORT_ONLY_NO_AUTO_EXPANSION",
        "expansion": "NONE_REPORT_ONLY",
        "claim_ceiling": "TEST_ENV_ONLY",
    }
    (EVID / "evaluation.json").write_text(json.dumps(eval_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    trial = {
        "schema_version": 1,
        "kind": "TICKET58_TRUE_PROVIDER_TRIAL_ACCOUNTING",
        "generated_at_utc": utc_now(),
        "separate_from_routing_discriminator": True,
        "already_paid_quota_only": True,
        "new_purchase": False,
        "new_credentials_touched": False,
        "caps": caps,
        "counts": {
            "tasks": len(task_receipts),
            "vercel_tasks": sum(1 for r in task_receipts if r["routed_provider"] == "vercel-token-pass"),
            "go_tasks": sum(1 for r in task_receipts if r["routed_provider"] == "opencode-go"),
            "paid_calls_total": total_calls,
            "vercel_calls": vercel_calls,
            "go_calls": go_calls,
        },
        "within_caps": total_calls <= caps["max_paid_calls_total"],
        "quota_before_file": "quota-before.json",
        "quota_after_file": "quota-after.json",
        "quota_reconciled": quota_ok,
        "revert_triggered": revert_triggered,
        "claim_ceiling": "TEST_ENV_ONLY",
    }
    (EVID / "trial-accounting.json").write_text(json.dumps(trial, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({"install_ok": install_receipt["ok"], "tasks_run": len(task_receipts),
                      "passed": eval_obj["tasks_passed"], "misroute": misroute, "rework": rework,
                      "revert": revert_triggered, "quota_ok": quota_ok,
                      "calls": total_calls}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
