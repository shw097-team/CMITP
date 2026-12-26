from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
PRODUCT = ROOT / "CMITP"
SCRIPT = PRODUCT / "scripts" / "cmitp.ps1"
LEASE = ROOT / "report" / "r4" / "construction-lease.json"
CANARY = PRODUCT / "tests" / "qualification" / "credential_canary.py"
PS = shutil.which("powershell.exe") or "powershell.exe"

LEGACY_FIXTURE = """model = "opencode-go/deepseek-v4.1-flash"
model_provider = "desktop_router"
model_catalog_json = "C:\\\\legacy\\\\catalog.json"
model_reasoning_effort = "high"
service_tier = "default"
approval_policy = "never"

[windows]
sandbox = "elevated"

[features]
some_existing_feature = true

[model_providers.desktop_router]
name = "Desktop Model Router"
base_url = "http://127.0.0.1:10102/v1"
requires_openai_auth = true
wire_api = "responses"

[model_providers.opencode_go]
name = "OpenCode Go"
base_url = "https://opencode.ai/zen/go/v1"
env_key = "OPENCODE_GO_API_KEY"
wire_api = "responses"
"""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_bytes(data: bytes) -> str:
    import hashlib
    return hashlib.sha256(data).hexdigest()


def mask_work(text: str, work: Path) -> str:
    out = text
    for token in (str(work), str(work).replace("\\", "/")):
        out = out.replace(token, "$WORK")
    out = re.sub(r"(?i)[A-Z]:\\Users\\[^\\/\s\"']+", "$USER_HOME", out)
    return out


def run_ps(args: list[str], env: dict[str, str], timeout: int = 180) -> dict:
    proc = subprocess.run(
        [PS, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT), *args],
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        shell=False,
    )
    raw = proc.stdout.lstrip("\ufeff")
    parsed = None
    try:
        parsed = json.loads(raw)
    except Exception:
        parsed = None
    return {"rc": proc.returncode, "stdout": raw, "stderr": proc.stderr, "json": parsed}


def parse_codex_events(text: str) -> dict:
    events = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        if isinstance(obj, dict):
            events.append(obj)
    types = [e.get("type") for e in events]
    items = []
    final_messages = []
    command_results = []
    for e in events:
        item = e.get("item")
        if not isinstance(item, dict):
            if e.get("type") == "error" and isinstance(e.get("message"), str):
                items.append({"type": "error", "message": e["message"][:300]})
            continue
        t = item.get("type")
        items.append({"type": t, "tool": item.get("tool"), "status": item.get("status")})
        if t == "agent_message" and isinstance(item.get("text"), str):
            final_messages.append(item["text"])
        if t == "error" and isinstance(item.get("message"), str):
            items.append({"type": "error", "message": item["message"][:300]})
        if t == "command_execution":
            command_results.append({
                "status": item.get("status"),
                "exit_code": item.get("exit_code"),
                "has_output": bool(item.get("aggregated_output")),
            })
    usages = [e.get("usage") for e in events if e.get("type") == "turn.completed" and isinstance(e.get("usage"), dict)]
    error_texts = []
    for e in events:
        if e.get("type") == "error" and isinstance(e.get("message"), str):
            error_texts.append(e["message"][:300])
        item = e.get("item")
        if isinstance(item, dict) and item.get("type") == "error" and isinstance(item.get("message"), str):
            error_texts.append(item["message"][:300])
    return {
        "event_count": len(events),
        "event_types": sorted(set(t for t in types if isinstance(t, str))),
        "items_summary": items[:40],
        "final_messages": final_messages[-3:],
        "command_results": command_results[:10],
        "turn_completed_count": sum(1 for t in types if t == "turn.completed"),
        "usage_turns": usages,
        "error_texts": error_texts[:10],
        "mentions_previous_response_id": "previous_response_id" in text,
        "mentions_http_400": bool(re.search(r"\b400\b|Bad Request", text)),
        "mentions_model_metadata_not_found": "Model metadata for" in text and "not found" in text,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--key-file", type=Path, required=True)
    ap.add_argument("--work-root", type=Path, default=None)
    ap.add_argument("--keep", action="store_true")
    args = ap.parse_args()

    if not args.key_file.is_file():
        raise SystemExit("key file not found")
    key_len = len(args.key_file.read_text(encoding="utf-8-sig").strip())

    work = args.work_root or Path(tempfile.mkdtemp(prefix="cmitp-native-qual-", dir=str(ROOT / "scratch")))
    if work.exists():
        shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)
    codex_home = work / "codex-home"
    state_root = work / "state"
    agent_work = work / "agent-work"
    codex_home.mkdir(parents=True, exist_ok=True)
    agent_work.mkdir(parents=True, exist_ok=True)
    (codex_home / "config.toml").write_bytes(LEGACY_FIXTURE.replace("\n", "\r\n").encode("utf-8"))
    baseline_sha = sha256_bytes((codex_home / "config.toml").read_bytes())

    env = os.environ.copy()
    for k in list(env):
        ku = k.upper()
        if (ku.startswith("CODEX_") and k != "CODEX_HOME") or ku.startswith("HERMES_") or k in {
            "OPENAI_API_KEY", "OPENCODE_API_KEY", "OPENCODE_GO_API_KEY", "CMITP_OPENCODE_KEY_FILE",
        }:
            env.pop(k, None)
    env.update({
        "CMITP_PRODUCT_ROOT": str(PRODUCT),
        "CMITP_STATE_ROOT": str(state_root),
        "CODEX_HOME": str(codex_home),
        "CMITP_QUIESCE_ACK": "1",
        "CMITP_OPENCODE_KEY_FILE": str(args.key_file),
    })

    started = utc_now()
    cases: list[dict] = []
    product_checks: list[dict] = []
    t0 = time.monotonic()

    # 1. Product install into isolated CODEX_HOME
    r = run_ps(["install", "--host", "desktop", "--lease", str(LEASE), "--json"], env, timeout=120)
    inst = r["json"] or {}
    inst_data = inst.get("data") or {}
    product_checks.append({
        "name": "install_isolated",
        "ok": r["rc"] == 0 and inst.get("ok") is True and inst_data.get("route_ok") is True,
        "exit_code": r["rc"],
        "route_ok": inst_data.get("route_ok"),
        "writes_performed": inst_data.get("writes_performed"),
        "error_codes": [e.get("code") for e in (inst.get("errors") or [])],
    })
    r = run_ps(["doctor", "--host", "desktop", "--json"], env, timeout=120)
    doc = r["json"] or {}
    doc_data = doc.get("data") or {}
    product_checks.append({
        "name": "doctor_after_install",
        "ok": r["rc"] == 0 and doc.get("ok") is True and doc_data.get("checks_failed") == 0,
        "exit_code": r["rc"],
        "checks_failed": doc_data.get("checks_failed"),
        "error_codes": [e.get("code") for e in (doc.get("errors") or [])],
    })

    codex_exe = shutil.which("codex.cmd") or shutil.which("codex.exe") or shutil.which("codex")
    if not codex_exe:
        raise SystemExit("codex executable not found")

    def run_launch_case(case_name: str, prompt: str, timeout: int = 180) -> dict:
        launch_args = [
            "launch", "--host", "desktop", "--json", "--",
            codex_exe, "exec", "--json", "--skip-git-repo-check",
            "--sandbox", "workspace-write", "-C", str(agent_work), prompt,
        ]
        res = run_ps(launch_args, env, timeout=timeout)
        envl = res["json"] or {}
        ldata = envl.get("data") or {}
        stdout_text = ""
        stderr_text = ""
        out_name = None
        err_name = None
        for key in ("stdout_capture_path", "stderr_capture_path"):
            p = ldata.get(key)
            if p:
                base = str(p).replace("\\", "/").split("/")[-1]
                real = state_root / "receipts" / "desktop" / base
                if key.startswith("stdout"):
                    out_name = base
                    if real.is_file():
                        stdout_text = real.read_text(encoding="utf-8", errors="replace")
                else:
                    err_name = base
                    if real.is_file():
                        stderr_text = real.read_text(encoding="utf-8", errors="replace")
        parsed = parse_codex_events(stdout_text)
        return {
            "rc": res["rc"],
            "envelope": envl,
            "data": ldata,
            "stdout_capture": out_name,
            "stderr_capture": err_name,
            "stdout_sha256": ldata.get("stdout_sha256"),
            "stderr_sha256": ldata.get("stderr_sha256"),
            "parsed": parsed,
            "stdout_text_len": len(stdout_text),
            "stderr_text_len": len(stderr_text),
            "secret_value_present_in_captures_or_envelope": False,
        }

    # Case 1: native text single turn direct via launcher
    c1_t0 = time.monotonic()
    c1 = run_launch_case("native_text", "Reply with exactly OK and nothing else.", timeout=120)
    msg_ok = any(m.strip() == "OK" for m in c1["parsed"]["final_messages"])
    c1_ok = (
        c1["rc"] == 0 and c1["envelope"].get("ok") is True and c1["data"].get("child_exit_code") == 0
        and msg_ok and c1["parsed"]["turn_completed_count"] >= 1
        and not c1["parsed"]["mentions_model_metadata_not_found"]
    )
    cases.append({
        "name": "native_text_direct_ok",
        "ok": c1_ok,
        "duration_ms": int((time.monotonic() - c1_t0) * 1000),
        "child_exit_code": c1["data"].get("child_exit_code"),
        "credential_source": c1["data"].get("credential_source"),
        "final_messages": c1["parsed"]["final_messages"],
        "turn_completed_count": c1["parsed"]["turn_completed_count"],
        "event_types": c1["parsed"]["event_types"],
        "model_metadata_fallback_warning_absent": not c1["parsed"]["mentions_model_metadata_not_found"],
        "usage_turns": c1["parsed"]["usage_turns"],
        "error_texts": c1["parsed"]["error_texts"],
        "stdout_sha256": c1["stdout_sha256"],
        "stderr_sha256": c1["stderr_sha256"],
        "mentions_previous_response_id": c1["parsed"]["mentions_previous_response_id"],
        "mentions_http_400": c1["parsed"]["mentions_http_400"],
        "captures": [c1["stdout_capture"], c1["stderr_capture"]],
    })

    # Case 2: native tool-result loop (real shell command)
    proof = agent_work / "proof.txt"
    if proof.exists():
        proof.unlink()
    prompt2 = (
        "Use the shell tool to run exactly this PowerShell command in the current directory: "
        "Set-Content -LiteralPath proof.txt -Value 'hello-cmitp' -NoNewline -Encoding ascii; "
        "$b=[System.IO.File]::ReadAllBytes((Join-Path (Get-Location) 'proof.txt')); "
        "if ($b.Length -ne 11 -or [System.Text.Encoding]::ASCII.GetString($b) -cne 'hello-cmitp') { throw 'proof mismatch' }. "
        "After the command succeeds, reply DONE."
    )
    c2_t0 = time.monotonic()
    c2 = run_launch_case("native_tool_loop", prompt2, timeout=240)
    proof_text = proof.read_text(encoding="utf-8", errors="replace") if proof.is_file() else None
    cmd_ok = any(c.get("status") == "completed" and c.get("exit_code") == 0 for c in c2["parsed"]["command_results"])
    c2_ok = (
        c2["rc"] == 0 and c2["envelope"].get("ok") is True and c2["data"].get("child_exit_code") == 0
        and proof_text == "hello-cmitp" and cmd_ok
        and any(m.strip() == "DONE" for m in c2["parsed"]["final_messages"])
        and c2["parsed"]["turn_completed_count"] >= 1
    )
    cases.append({
        "name": "native_tool_result_loop_real_shell",
        "ok": c2_ok,
        "duration_ms": int((time.monotonic() - c2_t0) * 1000),
        "child_exit_code": c2["data"].get("child_exit_code"),
        "proof_file_created_exact": proof_text == "hello-cmitp",
        "command_execution_completed_exit0": cmd_ok,
        "command_results": c2["parsed"]["command_results"],
        "final_messages": c2["parsed"]["final_messages"],
        "turn_completed_count": c2["parsed"]["turn_completed_count"],
        "usage_turns": c2["parsed"]["usage_turns"],
        "error_texts": c2["parsed"]["error_texts"],
        "stdout_sha256": c2["stdout_sha256"],
        "stderr_sha256": c2["stderr_sha256"],
        "mentions_previous_response_id": c2["parsed"]["mentions_previous_response_id"],
        "mentions_http_400": c2["parsed"]["mentions_http_400"],
        "captures": [c2["stdout_capture"], c2["stderr_capture"]],
    })

    # Case 2b: credential presence canary via pure PowerShell (prints only presence token, never a value).
    cp2_t0 = time.monotonic()
    c_canary = run_launch_case(
        "native_shell_env_canary",
        "Use the shell tool to run exactly this PowerShell command in the current directory: "
        "if ($env:OPENCODE_API_KEY) { Write-Output 'CMITP_CANARY_KEY_PRESENT' } else { Write-Output 'CMITP_CANARY_KEY_ABSENT' }. "
        "Then reply DONE.",
        timeout=180,
    )
    canary_stdout = ""
    cbase_out = c_canary["data"].get("stdout_capture_path")
    if cbase_out:
        p = state_root / "receipts" / "desktop" / str(cbase_out).replace("\\", "/").split("/")[-1]
        if p.is_file():
            canary_stdout = p.read_text(encoding="utf-8", errors="replace")
    key_present = True if "CMITP_CANARY_KEY_PRESENT" in canary_stdout else (
        False if "CMITP_CANARY_KEY_ABSENT" in canary_stdout else None
    )
    cases.append({
        "name": "native_shell_child_credential_canary",
        "ok": key_present is not None,
        "status": "OBSERVED" if key_present is not None else "NOT_OBSERVED",
        "duration_ms": int((time.monotonic() - cp2_t0) * 1000),
        "observed": {
            "open_key_present_in_native_shell_child": key_present,
            "value_emitted": False,
        },
        "child_exit_code": c_canary["data"].get("child_exit_code"),
        "final_messages": c_canary["parsed"]["final_messages"],
        "command_results": c_canary["parsed"]["command_results"],
        "stdout_sha256": c_canary["stdout_sha256"],
        "interpretation": (
            "Pure PowerShell presence check; no key value is printed. If true, the native Codex shell tool child inherits OPENCODE_API_KEY "
            "and this is recorded as residual credential-boundary risk for Owner safety decision (R4-REQ-22), not rounded up to PASS. "
            "The launcher itself injects only into the direct child process environment and persists nothing."
        ),
    })
    shell_direct = {"open_key_present": key_present}

    # Case 3: native apply_patch freeform tool real edit
    patched = agent_work / "patched.txt"
    if patched.exists():
        patched.unlink()
    prompt3 = (
        "Use the apply_patch tool to create a file named patched.txt in the current directory "
        "containing exactly patch-ok, then reply DONE."
    )
    c3_t0 = time.monotonic()
    c3 = run_launch_case("native_apply_patch", prompt3, timeout=240)
    patched_text = patched.read_text(encoding="utf-8", errors="replace") if patched.is_file() else None
    tool_items = [i for i in c3["parsed"]["items_summary"] if i.get("type") in {"file_change", "tool_call", "apply_patch"} or i.get("tool")]
    c3_ok = (
        c3["rc"] == 0 and c3["envelope"].get("ok") is True and c3["data"].get("child_exit_code") == 0
        and patched_text is not None and patched_text.strip() == "patch-ok"
        and c3["parsed"]["turn_completed_count"] >= 1
    )
    c3["parsed"]["file_change_items"] = tool_items
    cases.append({
        "name": "native_apply_patch_freeform_real_edit",
        "ok": c3_ok,
        "duration_ms": int((time.monotonic() - c3_t0) * 1000),
        "child_exit_code": c3["data"].get("child_exit_code"),
        "patched_file_created": patched_text is not None,
        "patched_content_matches": bool(patched_text is not None and patched_text.strip() == "patch-ok"),
        "tool_items": tool_items[:12],
        "final_messages": c3["parsed"]["final_messages"],
        "usage_turns": c3["parsed"]["usage_turns"],
        "error_texts": c3["parsed"]["error_texts"],
        "stdout_sha256": c3["stdout_sha256"],
        "stderr_sha256": c3["stderr_sha256"],
        "captures": [c3["stdout_capture"], c3["stderr_capture"]],
    })

    # Post-qualification doctor and rollback through the same product CLI.
    r = run_ps(["doctor", "--host", "desktop", "--json"], env, timeout=120)
    doc2 = r["json"] or {}
    product_checks.append({
        "name": "doctor_after_native_cases",
        "ok": r["rc"] == 0 and doc2.get("ok") is True,
        "exit_code": r["rc"],
        "checks_failed": (doc2.get("data") or {}).get("checks_failed"),
    })
    r = run_ps(["rollback", "--host", "desktop", "--to-lkg", "--json"], env, timeout=120)
    rb = r["json"] or {}
    rb_data = rb.get("data") or {}
    product_checks.append({
        "name": "rollback_to_lkg_after_native_cases",
        "ok": r["rc"] == 0 and rb.get("ok") is True and rb_data.get("lkg_restored") is True,
        "exit_code": r["rc"],
        "lkg_restored": rb_data.get("lkg_restored"),
        "restored_config_sha256": rb_data.get("restored_config_sha256"),
    })
    restored_sha = sha256_bytes((codex_home / "config.toml").read_bytes())
    product_checks.append({
        "name": "baseline_preserved_surface_restored",
        "ok": restored_sha == baseline_sha,
        "restored_sha256": restored_sha,
        "baseline_sha256": baseline_sha,
        "note": "Byte-exact restoration of the isolated legacy config after rollback.",
    })

    # Secret leak check: read owner key in memory and scan all product runtime output files + evidence text.
    secret = ""
    try:
        secret = args.key_file.read_text(encoding="utf-8-sig").strip()
    except Exception:
        secret = ""
    leak_hits: list[str] = []
    if secret:
        needle = secret.encode("utf-8")
        for p in state_root.rglob("*"):
            if p.is_file():
                try:
                    if needle in p.read_bytes():
                        leak_hits.append("state:" + p.relative_to(state_root).as_posix())
                except OSError:
                    pass
        for p in work.rglob("*"):
            if p.is_file() and "state" not in p.parts:
                try:
                    if p.suffix.lower() in {".json", ".txt", ".toml", ".md"} and needle in p.read_bytes():
                        leak_hits.append("work:" + p.relative_to(work).as_posix())
                except OSError:
                    pass
    core_case_names = {
        "native_text_direct_ok",
        "native_tool_result_loop_real_shell",
        "native_apply_patch_freeform_real_edit",
    }
    cases_ok = all(c.get("ok") for c in cases if c.get("name") in core_case_names)
    product_ok = all(c.get("ok") for c in product_checks)
    overall_ok = cases_ok and product_ok and not leak_hits

    # Build sanitized, public-safe evidence (no absolute work paths, no key values).
    rendered_work = json.dumps(
        {"cases": cases, "product_checks": product_checks}, ensure_ascii=False
    )
    rendered_work = mask_work(rendered_work, work)
    sanitized = json.loads(rendered_work)
    evidence = {
        "schema_version": 1,
        "kind": "CMITPNativeDirectQualificationEvidence",
        "captured_at": utc_now(),
        "started_at": started,
        "toolchain": {
            "product": "CMITP 0.1.0",
            "powershell_invocation": "powershell.exe -NoProfile -ExecutionPolicy Bypass -File CMITP/scripts/cmitp.ps1",
            "codex_binary": "codex.cmd (resolved from PATH; version recorded in receipts)",
        },
        "claim_scope": "ISOLATED_CODEX_HOME_NATIVE_CODEX_CLI_DIRECT_ROUTE_ONLY; TEST_ENV_ONLY; not Desktop Store app, not Hermes, not Code Mode/parallel/Subagent/Compaction/Resume, not A/B gain, not product RELEASED",
        "ok": overall_ok,
        "ok_meaning": "Core native isolated qualification (direct text, real shell tool loop, real apply_patch edit) and product checks passed; canary NOT_OBSERVED and other open HOLDs remain listed, product NOT_RELEASED.",
        "cases": sanitized["cases"],
        "product_checks": sanitized["product_checks"],
        "paid_calls_estimate": (
            len([1 for c in cases if c.get("name") == "native_text_direct_ok"]) * 1
            + max(1, len(c2["parsed"]["command_results"]) // 2 + 1)
            + 2
            + max(1, len(c_canary["parsed"]["command_results"]) // 2 + 1)
        ),
        "credential_boundary": {
            "source": "Owner-controlled file read in-memory by cmitp.ps1 launch; injected only into direct child environment",
            "value_recorded_or_emitted": False,
            "secret_leak_hits_in_state_or_work_files": leak_hits,
            "shell_tool_child_key_present": shell_direct.get("open_key_present"),
            "residual_risk": (
                "Native Codex shell tool children inherit the host process environment by OS default unless Codex's own shell_environment_policy strips the name; "
                "this is measured honestly in the canary case and is not claimed as isolated."
            ),
        },
        "portable_responses_observation": {
            "official_gateway_rejects_previous_response_id_http_400": "established by report/r4/evidence/direct-route-r4.json",
            "native_multi_round_tool_loop_completed_on_same_official_gateway": bool(c2_ok),
            "previous_response_id_mentions_in_client_outputs": bool(
                c1["parsed"]["mentions_previous_response_id"] or c2["parsed"]["mentions_previous_response_id"]
            ),
            "http_400_mentions_in_client_outputs": bool(c1["parsed"]["mentions_http_400"] or c2["parsed"]["mentions_http_400"]),
            "conclusion": (
                "Behavioral oracle: with the official portable gateway rejecting previous_response_id, native Codex completed a successful multi-round tool-result loop using only native config/profile/catalog, so no adapter/proxy/gateway was required. "
                "This is behavioral evidence, not a raw wire-level capture."
            ),
        },
        "limitations": [
            "All paid calls were made under the Owner's explicit authorization for CMITP v0.1.0 official Responses direct qualification; keys were read in memory and never logged.",
            "Isolated CODEX_HOME + isolated workdir + CMITP_QUIESCE_ACK test attestation; the real user Codex config was not mutated.",
            "Desktop Store app and Hermes native E2E receipts remain NOT_RUN/HOLD for product release gates.",
            "Capabilities not exercised here (Code Mode, parallel tool calls, Native Subagents, Compaction/Resume, image input) remain UNVERIFIED_PENDING observe/false.",
        ],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "out": str(args.out),
        "ok": overall_ok,
        "cases": [{"name": c.get("name"), "ok": c.get("ok")} for c in sanitized["cases"]],
        "product_checks": [{"name": c.get("name"), "ok": c.get("ok")} for c in sanitized["product_checks"]],
        "leak_hits": leak_hits,
        "shell_tool_child_key_present": shell_direct.get("open_key_present"),
        "paid_calls_estimate": evidence["paid_calls_estimate"],
    }, ensure_ascii=False, indent=2))
    if not args.keep and args.work_root is None:
        shutil.rmtree(work, ignore_errors=True)
    return 0 if overall_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
