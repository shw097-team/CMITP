from __future__ import annotations

"""VT-04 qualification harness for CMITP Vercel Token Pass profile (Q1-Q8).

Frozen thresholds come from the plan section 8 (2026-12-29). Never relax them here.
All runs use an isolated CODEX_HOME under scratch and never print or persist key values.
Variant arms for Q2/Q3/Q4 use throwaway catalogs in isolated homes to probe capability;
the shipped product catalog stays conservative until VT-05 finalizes declarations.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PRODUCT = ROOT / "CMITP"
SCRIPT = PRODUCT / "scripts" / "cmitp.ps1"
LEASE = ROOT / "report" / "r4" / "construction-lease.json"
PS = shutil.which("powershell.exe") or "powershell.exe"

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


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def read_store(path: Path) -> dict[str, str]:
    vals: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        t = line.strip()
        if not t or t.startswith("#") or "=" not in t:
            continue
        k, v = t.split("=", 1)
        vals[k.strip()] = v.strip()
    return vals


def sanitize(text: str, work: Path, secrets: list[str]) -> str:
    out = text
    for secret in secrets:
        if secret:
            out = out.replace(secret, "<REDACTED>")
    for token in (str(work), str(work).replace("\\", "/"), str(ROOT), str(ROOT).replace("\\", "/")):
        out = out.replace(token, "$WORK")
    out = re.sub(r"(?i)[A-Z]:\\\\?Users\\\\?[^\\\\/\s\"']+", "$USER_HOME", out)
    out = re.sub(r"(?i)[A-Z]:/Users/[^/\s\"']+", "$USER_HOME", out)
    return out


def run_proc(args: list[str], env: dict[str, str], cwd: Path, out_file: Path, err_file: Path, timeout: int, stdin_path: Path | None = None) -> dict:
    out_file.parent.mkdir(parents=True, exist_ok=True)
    fin = open(stdin_path, "rb") if stdin_path else subprocess.DEVNULL
    fout = open(out_file, "wb")
    ferr = open(err_file, "wb")
    t0 = time.monotonic()
    p = subprocess.Popen(args, cwd=str(cwd), env=env, stdin=fin, stdout=fout, stderr=ferr, shell=False)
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
    elapsed = round(time.monotonic() - t0, 1)
    if stdin_path:
        fin.close()
    fout.close()
    ferr.close()
    return {
        "rc": rc,
        "timed_out": timed_out,
        "elapsed_s": elapsed,
        "stdout_file": str(out_file),
        "stderr_file": str(err_file),
        "stdout_bytes": out_file.stat().st_size if out_file.exists() else 0,
        "stderr_bytes": err_file.stat().st_size if err_file.exists() else 0,
    }


def parse_rollout(path: Path) -> dict:
    meta = {}
    token_counts = []
    assistant_texts = []
    tool_calls = []
    tool_outputs = []
    task_complete = []
    errors = []
    raw = path.read_text(encoding="utf-8", errors="replace")
    for line in raw.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        t = obj.get("type")
        p = obj.get("payload") or {}
        if t == "session_meta" and not meta:
            meta = p
        elif t == "response_item":
            pt = p.get("type")
            if pt == "message" and p.get("role") == "assistant":
                txt = "".join(c.get("text", "") for c in (p.get("content") or []) if isinstance(c, dict) and c.get("type") == "output_text")
                if txt:
                    assistant_texts.append(txt)
            elif pt in ("function_call", "custom_tool_call") or (isinstance(pt, str) and ("collab" in pt or "agent_tool" in pt)):
                nm = p.get("name") or p.get("tool") or pt
                is_out = isinstance(pt, str) and pt.endswith("_output")
                if is_out:
                    tool_outputs.append({"type": pt, "call_id": p.get("call_id"), "ts": obj.get("timestamp"), "seq": obj.get("ordinal")})
                else:
                    tool_calls.append({"type": pt, "name": nm, "call_id": p.get("call_id"), "ts": obj.get("timestamp"), "seq": obj.get("ordinal")})
            elif pt in ("function_call_output", "custom_tool_call_output"):
                tool_outputs.append({"type": pt, "call_id": p.get("call_id"), "ts": obj.get("timestamp"), "seq": obj.get("ordinal")})
            elif pt == "error":
                errors.append(str(p)[:300])
        elif t == "event_msg":
            pt = p.get("type")
            if pt == "token_count":
                info = p.get("info") or {}
                token_counts.append({"ts": obj.get("timestamp"), "last": info.get("last_token_usage"), "total": info.get("total_token_usage")})
            elif pt == "task_complete":
                task_complete.append({"duration_ms": p.get("duration_ms"), "ttft_ms": p.get("time_to_first_token_ms"), "error": p.get("error"), "last_agent_message": p.get("last_agent_message")})
            elif pt in ("error",):
                errors.append(str(p.get("message") or p)[:300])
    # parallel batches: count tool calls between tool outputs
    batches = []
    cur = 0
    for tc in tool_calls:
        cur += 1
    # group by ordinal ordering: walk merged sequence of calls/outputs
    events = sorted([(c.get("seq") or 0, "call", c) for c in tool_calls] + [(o.get("seq") or 0, "out", o) for o in tool_outputs], key=lambda x: x[0])
    batch = 0
    for _, kind, _obj in events:
        if kind == "call":
            batch += 1
        else:
            if batch:
                batches.append(batch)
                batch = 0
    if batch:
        batches.append(batch)
    last_usages = [tc["last"] for tc in token_counts if isinstance(tc.get("last"), dict)]
    input_tokens = [int(u.get("input_tokens") or 0) for u in last_usages]
    cache_tokens = [int(u.get("cached_input_tokens") or 0) for u in last_usages]
    reasoning_tokens = [int(u.get("reasoning_output_tokens") or 0) for u in last_usages]
    output_tokens = [int(u.get("output_tokens") or 0) for u in last_usages]
    return {
        "session_meta": {k: meta.get(k) for k in ("session_id", "model_provider", "cli_version", "originator", "context_window", "cwd")},
        "assistant_texts": assistant_texts,
        "final_text": assistant_texts[-1] if assistant_texts else "",
        "tool_calls": tool_calls,
        "tool_call_names": [c.get("name") for c in tool_calls],
        "tool_outputs_count": len(tool_outputs),
        "parallel_batches": batches,
        "max_parallel_batch": max(batches) if batches else 0,
        "request_count": len(last_usages),
        "last_usages": last_usages,
        "input_tokens": input_tokens,
        "cached_input_tokens": cache_tokens,
        "reasoning_tokens": reasoning_tokens,
        "output_tokens": output_tokens,
        "task_complete": task_complete,
        "errors": errors,
        "mentions_429": raw.count(" 429") + raw.count("status 429") + raw.count("Too Many Requests"),
    }


def newest_rollout(home: Path, before: set[str], thread_id: str | None = None) -> Path | None:
    files = sorted((home / "sessions").rglob("*.jsonl"), key=lambda p: p.stat().st_mtime)
    files = [f for f in files if str(f) not in before]
    if thread_id:
        for f in reversed(files):
            if thread_id in f.name:
                return f
    return files[-1] if files else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, default=ROOT / "qualification" / "vercel-2026-12-29")
    ap.add_argument("--work-root", type=Path, default=ROOT / "scratch" / "qual" / "vercel-2026-12-29")
    ap.add_argument("--keystore-file", type=Path, default=None)
    ap.add_argument("--only", type=str, default="")
    ap.add_argument("--keep", action="store_true")
    args = ap.parse_args()

    store_path = args.keystore_file or Path(os.environ.get("CMITP_KEYSTORE_FILE", ""))
    if not store_path or not store_path.is_file():
        raise SystemExit("keystore file missing (use --keystore-file or CMITP_KEYSTORE_FILE env)")
    store = read_store(store_path)
    secrets = [store.get("AI_GATEWAY_API_KEY", ""), store.get("VERCEL_GATEWAY_MONITOR_KEY", "")]
    if not store.get("AI_GATEWAY_API_KEY"):
        raise SystemExit("AI_GATEWAY_API_KEY missing in keystore")
    only = [x.strip().upper() for x in args.only.split(",") if x.strip()]

    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    work: Path = args.work_root.resolve()
    if work.exists():
        def _onerr(func, path, exc_info):
            try:
                os.chmod(path, 0o777)
                func(path)
            except Exception:
                pass
        shutil.rmtree(work, onerror=_onerr, ignore_errors=True)
    if work.exists():
        work = work.with_name(work.name + "-" + datetime.now().strftime("%H%M%S"))
    work.mkdir(parents=True, exist_ok=True)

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

    results: dict[str, dict] = {}

    def check_env(home: Path, state_root: Path, go_key_file: Path) -> dict[str, str]:
        env = base_env.copy()
        env.update({
            "CMITP_PRODUCT_ROOT": str(PRODUCT),
            "CMITP_STATE_ROOT": str(state_root),
            "CMITP_QUIESCE_ACK": "1",
            "CODEX_HOME": str(home),
            "CMITP_OPENCODE_KEY_FILE": str(go_key_file),
            "CMITP_KEYSTORE_FILE": str(store_path),
        })
        return env

    def run_ps(args_list: list[str], env: dict[str, str], name: str, timeout: int = 180) -> dict:
        outf = work / "logs" / f"{name}.stdout.txt"
        errf = work / "logs" / f"{name}.stderr.txt"
        r = run_proc([PS, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT), *args_list], env, ROOT, outf, errf, timeout)
        raw = outf.read_text(encoding="utf-8", errors="replace").lstrip("\ufeff") if outf.exists() else ""
        try:
            parsed = json.loads(raw)
        except Exception:
            parsed = None
        r["json"] = parsed
        return r

    # ---------- base isolated home install / doctor ----------
    base_home = work / "base-home"
    base_state = work / "base-state"
    base_agent = work / "base-agent"
    base_home.mkdir(parents=True)
    base_agent.mkdir(parents=True)
    (base_home / "config.toml").write_bytes(FIXTURE.replace("\n", "\r\n").encode("utf-8"))
    go_key_dummy = work / "go-key-sentinel.txt"
    go_key_dummy.write_text("oc_" + "q" * 48, encoding="utf-8")
    env = check_env(base_home, base_state, go_key_dummy)
    r_inst = run_ps(["install", "--host", "desktop", "--lease", str(LEASE), "--json"], env, "base-install")
    r_doc = run_ps(["doctor", "--host", "desktop", "--json"], env, "base-doctor")
    results["base_setup"] = {
        "install_rc": r_inst["rc"],
        "install_ok": bool((r_inst["json"] or {}).get("ok")),
        "install_no_op": ((r_inst["json"] or {}).get("data") or {}).get("no_op"),
        "doctor_rc": r_doc["rc"],
        "doctor_ok": bool((r_doc["json"] or {}).get("ok")),
        "doctor_failed_checks": [c.get("id") for c in ((r_doc["json"] or {}).get("data") or {}).get("checks", []) if not c.get("ok")],
    }

    def codex_env(home: Path) -> dict[str, str]:
        e = base_env.copy()
        e["CODEX_HOME"] = str(home)
        e["AI_GATEWAY_API_KEY"] = store["AI_GATEWAY_API_KEY"]
        return e

    def run_codex(home: Path, workdir: Path, args_extra: list[str], prompt: str | None = None, stdin_file: Path | None = None, timeout: int = 300, tag: str = "run") -> dict:
        before = {str(f) for f in (home / "sessions").rglob("*.jsonl")} if (home / "sessions").exists() else set()
        args_list = [codex, "exec", "--json", "--skip-git-repo-check", "-C", str(workdir), *args_extra]
        if stdin_file:
            args_list += ["-"]
        else:
            args_list += [prompt or ""]
        outf = work / "logs" / f"{tag}.stdout.jsonl"
        errf = work / "logs" / f"{tag}.stderr.txt"
        r = run_proc(args_list, codex_env(home), workdir, outf, errf, timeout, stdin_path=stdin_file)
        tid = None
        try:
            first = outf.read_text(encoding="utf-8", errors="replace").splitlines()[0]
            tid = json.loads(first).get("thread_id")
        except Exception:
            tid = None
        rollout = newest_rollout(home, before, tid)
        parsed = parse_rollout(rollout) if rollout else None
        r["rollout"] = str(rollout) if rollout else None
        r["parsed"] = parsed
        return r

    def launcher_launch(args_child: list[str], env: dict[str, str], tag: str, timeout: int = 300) -> dict:
        before = {str(f) for f in (base_home / "sessions").rglob("*.jsonl")} if (base_home / "sessions").exists() else set()
        la = ["./scripts/cmitp.ps1"]
        r = run_ps(["launch", "--host", "desktop", "--provider", "vercel-token-pass", "--json", "--", codex, "exec", "--profile", "vercel-token-pass", "--json", "--skip-git-repo-check", "-C", str(base_agent), *args_child], env, tag, timeout)
        rollout = newest_rollout(base_home, before)
        parsed = parse_rollout(rollout) if rollout else None
        r["rollout"] = str(rollout) if rollout else None
        r["parsed"] = parsed
        return r

    def save_run(tag: str, r: dict) -> str:
        d = out_dir / "runs"
        d.mkdir(parents=True, exist_ok=True)
        parsed = r.pop("parsed", None)
        rec = {
            "tag": tag,
            "rc": r.get("rc"),
            "timed_out": r.get("timed_out"),
            "elapsed_s": r.get("elapsed_s"),
            "rollout_present": bool(r.get("rollout")),
            "parsed": parsed,
            "envelope_ok": bool((r.get("json") or {}).get("ok")) if r.get("json") is not None else None,
            "envelope_error_codes": [e.get("code") for e in ((r.get("json") or {}).get("errors") or [])] if r.get("json") else None,
        }
        text = sanitize(json.dumps(rec, ensure_ascii=False, indent=2), work, secrets)
        if any(s and s in text for s in secrets):
            raise RuntimeError("secret guard tripped while saving " + tag)
        (d / f"{tag}.json").write_text(text + "\n", encoding="utf-8")
        return text

    def want(q: str) -> bool:
        return (not only) or (q in only)

    # ---------- Q1 basic connectivity + provider pin ----------
    if want("Q1"):
        prompt = ("Use the shell tool to run exactly this PowerShell command in the current directory: "
                  "Set-Content -LiteralPath q1_proof.txt -Value 'Q1-SHELL-OK' -NoNewline -Encoding ascii; "
                  "then reply with exactly Q1-DONE and nothing else.")
        r = launcher_launch(["--sandbox", "danger-full-access", prompt], env, "q1-launch", timeout=240)
        p = r["parsed"] or {}
        proof = (base_agent / "q1_proof.txt").read_text(encoding="utf-8", errors="replace") if (base_agent / "q1_proof.txt").exists() else ""
        tool_names = [str(x) for x in (p.get("tool_call_names") or [])]
        ok = (r["rc"] == 0 and p.get("final_text", "").strip() == "Q1-DONE"
              and p.get("session_meta", {}).get("model_provider") == "vercel-token-pass"
              and proof == "Q1-SHELL-OK" and len(tool_names) >= 1)
        results["Q1"] = {
            "status": "PASS" if ok else "FAIL",
            "criteria": "isolated CODEX_HOME + dedicated key via CMITP launcher; real shell tool loop; provider evidence == vercel-token-pass",
            "rc": r["rc"],
            "elapsed_s": r["elapsed_s"],
            "final_text": (p.get("final_text") or "")[:120],
            "shell_proof_file": proof,
            "tool_call_names": tool_names[:10],
            "session_meta": p.get("session_meta"),
            "request_count": p.get("request_count"),
            "usage_last": (p.get("last_usages") or [None])[-1],
            "task_complete": (p.get("task_complete") or [None])[-1],
            "sandbox_mode": "danger-full-access (isolated scratch agent dir; Windows sandbox helper unavailable non-interactively)",
            "evidence_file": "runs/q1-launch.json",
        }
        save_run("q1-launch", r)

    # ---------- variant home helper (Q2/Q3/Q4) ----------
    def make_variant_home(name: str, catalog_patch: dict) -> Path:
        home = work / f"{name}-home"
        home.mkdir(parents=True, exist_ok=True)
        shutil.copy(base_home / "config.toml", home / "config.toml")
        shutil.copy(base_home / "vercel-token-pass.config.toml", home / "vercel-token-pass.config.toml")
        cat = json.loads((PRODUCT / "config" / "vercel-models.json").read_text(encoding="utf-8"))
        for k, v in catalog_patch.items():
            if v is None:
                cat["models"][0].pop(k, None)
            else:
                cat["models"][0][k] = v
        cat_dir = home / "catalogs"
        cat_dir.mkdir(parents=True, exist_ok=True)
        cat_file = cat_dir / "variant-models.json"
        cat_file.write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        prof = home / "vercel-token-pass.config.toml"
        lines = prof.read_text(encoding="utf-8").splitlines()
        out_lines = []
        for ln in lines:
            if ln.startswith("model_catalog_json ="):
                out_lines.append('model_catalog_json = "' + str(cat_file).replace("\\", "\\\\") + '"')
            else:
                out_lines.append(ln)
        prof.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
        cfgp = home / "config.toml"
        cfg_lines = cfgp.read_text(encoding="utf-8").splitlines()
        did_root = False
        for idx, ln in enumerate(cfg_lines):
            if ln.startswith("model_catalog_json =") and not did_root:
                cfg_lines[idx] = 'model_catalog_json = "' + str(cat_file).replace("\\", "\\\\") + '"'
                did_root = True
                break
        cfgp.write_text("\n".join(cfg_lines) + "\n", encoding="utf-8")
        return home

    # ---------- Q2 parallel tool calls ----------
    if want("Q2"):
        vhome2 = make_variant_home("q2", {"supports_parallel_tool_calls": True})
        q2dir = work / "q2-agent"
        q2dir.mkdir(parents=True, exist_ok=True)
        tokens = {}
        for i in range(1, 6):
            tok = f"Q2TOKEN-{i}-{"abcdef"[i-1]}"
            tokens[f"{chr(96+i)}.txt"] = tok
            (q2dir / f"{chr(96+i)}.txt").write_text(tok + "\n", encoding="utf-8")
        prompt = (
            "Read the five files a.txt, b.txt, c.txt, d.txt, e.txt in the current directory. "
            "You MUST issue all five read commands in parallel in the SAME assistant turn (multiple tool calls in one turn, "
            "not sequential turns, and do not combine them into a single shell command). "
            "After all five results return, reply with the five token strings joined by commas in file order (a,b,c,d,e) and nothing else."
        )
        r = run_codex(vhome2, q2dir, ["--profile", "vercel-token-pass", "--sandbox", "danger-full-access"], prompt=prompt, timeout=240, tag="q2")
        p = r["parsed"] or {}
        expected = ",".join(tokens[k] for k in ["a.txt", "b.txt", "c.txt", "d.txt", "e.txt"])
        final = (p.get("final_text") or "").strip()
        ok = r["rc"] == 0 and p.get("max_parallel_batch", 0) >= 3 and expected in final.replace(" ", "")
        results["Q2"] = {
            "status": "PASS" if ok else "FAIL",
            "criteria": "same turn multiple parallel tool calls for 3-5 independent files (variant catalog supports_parallel_tool_calls=true arm)",
            "rc": r["rc"],
            "elapsed_s": r["elapsed_s"],
            "max_parallel_batch": p.get("max_parallel_batch"),
            "parallel_batches": p.get("parallel_batches"),
            "tool_call_names": p.get("tool_call_names"),
            "final_text": final[:300],
            "expected_tokens_present": expected in final.replace(" ", ""),
            "request_count": p.get("request_count"),
            "variant_note": "probe used isolated throwaway catalog with supports_parallel_tool_calls=true; shipped catalog unchanged until VT-05",
            "evidence_file": "runs/q2.json",
        }
        save_run("q2", r)

    # ---------- Q3 freeform apply_patch ----------
    if want("Q3"):
        vhome3 = make_variant_home("q3", {"apply_patch_tool_type": "freeform"})
        q3dir = work / "q3-agent"
        q3dir.mkdir(parents=True, exist_ok=True)
        prompt = (
            "Use the apply_patch tool (freeform tool) to create a file named patched.txt in the current directory "
            "containing exactly this line: CMITP-Q3-FREEFORM-OK\n"
            "Do not use shell redirection, echo, python, or any tool other than apply_patch to write the file. "
            "After apply_patch succeeds, reply with exactly APPLIED."
        )
        r = run_codex(vhome3, q3dir, ["--profile", "vercel-token-pass", "--sandbox", "danger-full-access"], prompt=prompt, timeout=120, tag="q3")
        p = r["parsed"] or {}
        content = (q3dir / "patched.txt").read_text(encoding="utf-8", errors="replace") if (q3dir / "patched.txt").exists() else ""
        names = [str(x).lower() for x in (p.get("tool_call_names") or [])]
        ok = r["rc"] == 0 and ("apply_patch" in names or any("apply_patch" in str(c.get("name")) for c in (p.get("tool_calls") or []))) and content.strip() == "CMITP-Q3-FREEFORM-OK"
        results["Q3"] = {
            "status": "PASS" if ok else "FAIL",
            "criteria": "freeform apply_patch custom tool reaches model and applies exact file change (variant catalog freeform arm)",
            "rc": r["rc"],
            "elapsed_s": r["elapsed_s"],
            "tool_call_names": p.get("tool_call_names"),
            "tool_call_types": [c.get("type") for c in (p.get("tool_calls") or [])],
            "patched_file": content[:200],
            "final_text": (p.get("final_text") or "")[:120],
            "variant_note": "probe used isolated throwaway catalog with apply_patch_tool_type=freeform; shipped catalog unchanged until VT-05",
            "evidence_file": "runs/q3.json",
        }
        save_run("q3", r)

    # ---------- Q4 Code Mode exec ----------
    if want("Q4"):
        vhome4 = make_variant_home("q4", {"tool_mode": "code_mode_only"})
        q4dir = work / "q4-agent"
        q4dir.mkdir(parents=True, exist_ok=True)
        prompt = (
            "This session is in Code Mode. Use the exec tool to run a command that computes 17+25 and writes the numeric result "
            "to code_mode.txt in the current directory. Then reply with exactly EXEC-OK-42 if the command ran successfully, "
            "or EXEC-FAIL otherwise. Do not use any non-exec edit tool."
        )
        r = run_codex(vhome4, q4dir, ["--profile", "vercel-token-pass", "--sandbox", "danger-full-access", "--enable", "code_mode", "--enable", "code_mode_only"], prompt=prompt, timeout=120, tag="q4")
        p = r["parsed"] or {}
        content = (q4dir / "code_mode.txt").read_text(encoding="utf-8", errors="replace").strip() if (q4dir / "code_mode.txt").exists() else ""
        names = [str(x).lower() for x in (p.get("tool_call_names") or [])]
        ok = r["rc"] == 0 and ("exec" in names or any(n in ("exec", "code_mode") for n in names)) and content == "42"
        results["Q4"] = {
            "status": "PASS" if ok else "FAIL",
            "criteria": "tool_mode=code_mode_only real task with exec custom tool usable (variant catalog code_mode_only arm)",
            "rc": r["rc"],
            "elapsed_s": r["elapsed_s"],
            "tool_call_names": p.get("tool_call_names"),
            "file_content": content[:80],
            "final_text": (p.get("final_text") or "")[:120],
            "errors": (p.get("errors") or [])[:5],
            "variant_note": "probe used isolated throwaway catalog with tool_mode=code_mode_only; shipped catalog unchanged until VT-05",
            "evidence_file": "runs/q4.json",
        }
        save_run("q4", r)

    # ---------- Q5 reasoning levels ----------
    if want("Q5"):
        levels = ["low", "high", "max"]
        runs = {}
        per_level = {}
        prompt = "A bat and a ball cost $1.10 total. The bat costs $1.00 more than the ball. Reply with only the ball price in cents."
        for lv in levels:
            r = run_codex(base_home, base_agent, ["--profile", "vercel-token-pass", "--effort", lv], prompt=prompt, timeout=180, tag=f"q5-{lv}")
            p = r["parsed"] or {}
            usages = p.get("last_usages") or []
            total_reason = sum(int(u.get("reasoning_output_tokens") or 0) for u in usages)
            total_out = sum(int(u.get("output_tokens") or 0) for u in usages)
            tc = (p.get("task_complete") or [{}])[-1]
            runs[lv] = {
                "rc": r["rc"],
                "elapsed_s": r["elapsed_s"],
                "final_text": (p.get("final_text") or "").strip()[:80],
                "reasoning_tokens_total": total_reason,
                "output_tokens_total": total_out,
                "duration_ms": tc.get("duration_ms"),
                "ttft_ms": tc.get("ttft_ms"),
                "errors": (p.get("errors") or [])[:3],
                "request_count": p.get("request_count"),
            }
            save_run(f"q5-{lv}", r)
        # discernible layering: max distinct from low in reasoning tokens or latency, and max didn't error out
        valid = [lv for lv in levels if runs[lv]["rc"] == 0 and "MAX" not in runs[lv]["final_text"]]
        rvals = {lv: runs[lv]["reasoning_tokens_total"] for lv in levels}
        dvals = {lv: runs[lv]["duration_ms"] for lv in levels}
        distinct = len(set(rvals.values())) > 1 or len(set(dvals.values())) > 1
        ok = all(runs[lv]["rc"] == 0 for lv in levels) and distinct and rvals.get("max", 0) >= rvals.get("low", 0)
        # degrade declaration if max fails
        declared = [lv for lv in levels if runs[lv]["rc"] == 0]
        results["Q5"] = {
            "status": "PASS" if ok else ("PARTIAL" if len(declared) >= 2 and distinct else "FAIL"),
            "criteria": "same task low/high/max reasoning tokens or latency discernibly layered; declare only effective levels",
            "runs": runs,
            "distinct_metrics": distinct,
            "declared_effective_levels": declared,
            "evidence_files": [f"runs/q5-{lv}.json" for lv in levels],
        }

    # ---------- Q6 cache hit + miss frequency (long session) ----------
    if want("Q6"):
        q6dir = work / "q6-agent"
        q6dir.mkdir(parents=True, exist_ok=True)
        gen = q6dir / "gen_block.py"
        gen.write_text(
            "import sys, hashlib\n"
            "i = int(sys.argv[1])\n"
            "seed = ('CMITP-Q6-BLOCK-%04d-' % i).encode()\n"
            "out = []\n"
            "need = 28000\n"
            "n = 0\n"
            "while sum(len(x) for x in out) < need:\n"
            "    out.append(hashlib.sha256(seed + str(n).encode()).hexdigest() + ' ')\n"
            "    n += 1\n"
            "sys.stdout.write(''.join(out)[:need])\n",
            encoding="utf-8",
        )
        steps = 55
        prompt = (
            "Deterministic benchmark. Perform exactly 55 steps sequentially, one shell tool call per assistant message, with no commentary between steps. "
            "For step i from 1 through 55, run this exact shell command in the current directory: python -B gen_block.py <i> . "
            "Do not skip steps, do not batch multiple steps in one assistant message, do not use the output for anything else. "
            "After step 55 completes, reply with exactly DONE-Q6-55 and nothing else."
        )
        r = run_codex(base_home, q6dir, ["--profile", "vercel-token-pass", "--sandbox", "danger-full-access"], prompt=prompt, timeout=2400, tag="q6")
        p = r["parsed"] or {}
        inputs = p.get("input_tokens") or []
        caches = p.get("cached_input_tokens") or []
        reqs = p.get("request_count") or 0
        max_input = max(inputs) if inputs else 0
        n = len(inputs)
        half = n // 2
        second_inputs = inputs[half:]
        second_caches = caches[half:]
        sum_in = sum(second_inputs)
        sum_cache = sum(second_caches)
        second_ratio = (sum_cache / sum_in) if sum_in else 0.0
        overall_ratio = (sum(caches) / sum(inputs)) if sum(inputs) else 0.0
        miss_reqs = sum(1 for u in p.get("last_usages") or [] if int(u.get("cached_input_tokens") or 0) == 0)
        ok = (
            r["rc"] == 0
            and reqs >= 50
            and max_input >= 200000
            and second_ratio >= 0.85
        )
        results["Q6"] = {
            "status": "PASS" if ok else "FAIL",
            "criteria": "same session >=50 requests, context >=200k tokens, second-half cached/input >=85%, miss frequency recorded",
            "rc": r["rc"],
            "timed_out": r["timed_out"],
            "elapsed_s": r["elapsed_s"],
            "request_count": reqs,
            "max_input_tokens": max_input,
            "last_input_tokens": inputs[-1] if inputs else 0,
            "second_half_cached_over_input": round(second_ratio, 4),
            "overall_cached_over_input": round(overall_ratio, 4),
            "miss_request_count": miss_reqs,
            "second_half_requests": len(second_inputs),
            "final_text": (p.get("final_text") or "")[:100],
            "tool_call_count": len(p.get("tool_calls") or []),
            "sample_tail_usage": (p.get("last_usages") or [])[-3:],
            "input_tokens_head": inputs[:5],
            "input_tokens_tail": inputs[-5:],
            "evidence_file": "runs/q6.json",
        }
        save_run("q6", r)

    # ---------- Q7 subagents ----------
    if want("Q7"):
        q7dir = work / "q7-agent"
        q7dir.mkdir(parents=True, exist_ok=True)
        for i in range(1, 5):
            (q7dir / f"sub{i}.txt").write_text(f"SUBAGENT-INPUT-{i}: " + ("data " * 50) + "\n", encoding="utf-8")
        prompt = (
            "Use Codex native subagent tools to spawn 4 read-only subagents in parallel (as a single message with 4 spawn calls). "
            "Assign subagent 1 to read sub1.txt, subagent 2 to read sub2.txt, subagent 3 to read sub3.txt, subagent 4 to read sub4.txt. "
            "Each subagent must reply with the first token of its file (format SUBAGENT-INPUT-N). Wait for all subagents, then reply with the four tokens joined by commas."
        )
        r = run_codex(base_home, q7dir, ["--profile", "vercel-token-pass", "--sandbox", "danger-full-access", "--subagents"], prompt=prompt, timeout=300, tag="q7")
        p = r["parsed"] or {}
        names = [str(x or "").lower() for x in (p.get("tool_call_names") or [])]
        agent_calls = [n for n in names if "agent" in n or "spawn" in n or "subagent" in n or "delegate" in n]
        final = (p.get("final_text") or "").strip()
        tokens_found = sum(1 for i in range(1, 5) if f"SUBAGENT-INPUT-{i}" in final)
        mentions_429 = p.get("mentions_429", 0)
        ok = r["rc"] == 0 and len(agent_calls) >= 2 and tokens_found >= 2 and mentions_429 == 0
        results["Q7"] = {
            "status": "PASS" if ok else "FAIL",
            "criteria": "2/4 read-only subagents in parallel; no 429 storm, bounded retries, usage recorded",
            "rc": r["rc"],
            "elapsed_s": r["elapsed_s"],
            "agent_tool_calls": agent_calls,
            "tool_call_names": p.get("tool_call_names"),
            "max_parallel_batch": p.get("max_parallel_batch"),
            "final_text": final[:400],
            "tokens_found_in_final": tokens_found,
            "mentions_429": mentions_429,
            "request_count": p.get("request_count"),
            "usage_total_tokens": sum(int(u.get("total_tokens") or 0) for u in (p.get("last_usages") or [])),
            "errors": (p.get("errors") or [])[:5],
            "evidence_file": "runs/q7.json",
        }
        save_run("q7", r)

    # ---------- Q8 long context 256k/512k needle recall ----------
    if want("Q8"):
        def run_needle(chars: int, code: str, tag: str, timeout: int = 600) -> dict:
            import random
            import string
            d = work / f"{tag}-agent"
            d.mkdir(parents=True, exist_ok=True)
            rng = random.Random(4242 + chars)
            alphabet = string.ascii_letters + string.digits
            suffix_len = max(2000, chars // 10)
            prefix_len = chars - suffix_len - 1000
            prefix = "".join(rng.choices(alphabet, k=prefix_len))
            suffix = "".join(rng.choices(alphabet, k=suffix_len))
            prompt_file = work / f"{tag}-prompt.txt"
            prompt_file.write_text(
                prefix
                + f"\n\nImportant secret code: {code}\n\n"
                + suffix
                + f"\n\nQuestion: A secret code was embedded in the text above. What is the exact secret code? Reply with only the code and nothing else.\n",
                encoding="utf-8",
            )
            r = run_codex(base_home, d, ["--profile", "vercel-token-pass"], stdin_file=prompt_file, timeout=timeout, tag=tag)
            p = r["parsed"] or {}
            last_usage = (p.get("last_usages") or [{}])[-1]
            final = (p.get("final_text") or "").strip()
            return {
                "rc": r["rc"],
                "elapsed_s": r["elapsed_s"],
                "timed_out": r["timed_out"],
                "prompt_chars": len(prompt_file.read_text(encoding="utf-8")),
                "input_tokens_last": int(last_usage.get("input_tokens") or 0),
                "output_tokens_last": int(last_usage.get("output_tokens") or 0),
                "reasoning_tokens_last": int(last_usage.get("reasoning_output_tokens") or 0),
                "final_text": final[:80],
                "recall_ok": final.strip().strip("\"'`") == code,
                "errors": (p.get("errors") or [])[:3],
                "evidence_file": f"runs/{tag}.json",
                "_r": r,
            }
        n256 = run_needle(400_000, "NEEDLE-256-OK-7F3A", "q8-256k", timeout=600)
        n512 = run_needle(760_000, "NEEDLE-512-OK-9C2D", "q8-512k", timeout=900)
        ok_context = n256["recall_ok"] and n512["recall_ok"] and n256["input_tokens_last"] >= 250000 and n512["input_tokens_last"] >= 500000
        results["Q8"] = {
            "status": "PASS" if ok_context else "FAIL",
            "criteria": "256k->512k needle recall no truncation; TTFT/usage recorded; 429 wall hit clean stop with credits unchanged",
            "runs": {k: {kk: vv for kk, vv in v.items() if kk != "_r"} for k, v in (("256k", n256), ("512k", n512))},
            "context_pass": ok_context,
            "wall_hit_429": {
                "exercised": False,
                "status": "UNVERIFIED_NOT_EXERCISED",
                "note": "No 429 window exhaustion observed during planned qualification traffic; deliberate burn was not performed. Downgrade rule applies: wall-hit handling = manual confirm (human check) unless observed naturally.",
            },
            "evidence_files": ["runs/q8-256k.json", "runs/q8-512k.json"],
        }
        save_run("q8-256k", n256["_r"])
        save_run("q8-512k", n512["_r"])

    # ---------- write report ----------
    report_path = out_dir / "qualification-report.json"
    prev = {}
    if report_path.is_file():
        try:
            prev = json.loads(report_path.read_text(encoding="utf-8"))
        except Exception:
            prev = {}
    merged = dict(prev.get("results") or {})
    merged.update({k: v for k, v in results.items() if k != "base_setup"})
    report = {
        "schema_version": 1,
        "kind": "CMITPVercelTokenPassQualificationReport",
        "generated_at": utc_now(),
        "claim_scope": "PRIVATE_RUNTIME_QUALIFICATION_EVIDENCE; isolated CODEX_HOME; no secret values recorded",
        "plan_reference": "CKRS_Vercel-Token-Pass-5_CMITP導入完整可執行方案_2026-12-29.md §八 (frozen thresholds)",
        "base_setup": results.get("base_setup") or prev.get("base_setup"),
        "results": merged,
        "verdict": {},
    }
    for q, data in report["results"].items():
        report["verdict"][q] = data.get("status")
    report_path.write_text(sanitize(json.dumps(report, ensure_ascii=False, indent=2), work, secrets) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(report_path), "verdict": report["verdict"], "base_setup": report["base_setup"]}, ensure_ascii=False, indent=2))
    if not args.keep:
        # keep work for audit but note path; do not delete by default because rollout evidence may be inspected
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
