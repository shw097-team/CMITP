from __future__ import annotations

import argparse
import hashlib
import json
import os
import socket
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
PRODUCT = ROOT / "CMITP"
PS = "powershell.exe"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def canonical_sha(obj: object) -> str:
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def build_protocol() -> dict:
    return {
        "schema_version": 1,
        "kind": "CMITPSealedABProtocol",
        "protocol_id": "CMITP-v0.1.0-AB-2026-12-26",
        "sealed_at": "2026-12-26",
        "authority_ref": "report/r4/construction-lease.json",
        "owner_release_state": "NOT_RELEASED",
        "hypothesis": "Official OpenCode Go Responses direct profile (B, CMITP managed config) reduces integration friction / tool-loop overhead versus Legacy Loopback baseline A without quality degradation.",
        "arms": {
            "A_legacy_baseline": {
                "route": "existing Legacy desktop_router / OpenCodeX loopback baseline",
                "precondition": "Legacy listener trust preflight must pass before ANY arm A invocation: PID, executable path, sha256, OS user, process command line, bind address 127.0.0.1:10102, auth boundary; otherwise A/B MUST HOLD.",
                "isolation": "per-arm isolated CODEX_HOME + session + cache directory; Legacy listener shared only after trust preflight and with per-arm session separation",
            },
            "B_official_direct_cmitp": {
                "route": "official direct https://opencode.ai/inference/go/openai/v1/responses -> deepseek-v4.1-flash",
                "config": "CMITP v0.1.0 transactionally installed profile/catalog in isolated CODEX_HOME",
                "isolation": "per-arm isolated CODEX_HOME + session + cache directory",
            },
        },
        "controls_fixed": [
            "task prompt and repository commit", "oracle definitions and commands",
            "codex binary version and sandbox/approval policy", "time/resource limits",
            "model deepseek-v4.1-flash and effort setting", "host class",
        ],
        "concrete_tasks": [
            {"task_id": "AB-T1", "description": "Create a file via native shell tool with exact byte content from a fixed prompt", "oracle": "byte-exact file readback + model final marker"},
            {"task_id": "AB-T2", "description": "Apply a 3-line freeform patch to a fixture file", "oracle": "apply_patch file_change completed + exact diff readback"},
            {"task_id": "AB-T3", "description": "Run a fixed Python unit test fixture and fix one failing assertion", "oracle": "python -B -m unittest fixture exits 0"},
            {"task_id": "AB-T4", "description": "Produce a JSON summary file matching a fixed schema", "oracle": "JSON parse + required keys + byte-exact canonical value"},
            {"task_id": "AB-T5", "description": "Diagnose and repair a deliberately malformed config fixture using file tools", "oracle": "fixture validation script exits 0 and preserves sentinel lines"},
            {"task_id": "AB-T6", "description": "Multi-step file edit plus verification command", "oracle": "exact file hashes + command exit 0 recorded in attempt ledger"},
        ],
        "execution_runner": {
            "status": "GATED_NOT_EXECUTED_IN_THIS_SESSION",
            "reason": "Legacy baseline A listener trust/auth boundary not verified; no paid paired run permitted. The harness implements protocol sealing and fail-closed preflight; paid paired execution remains gated behind preflight PASS and Owner budget.",
            "attempts_ledger": "must record every attempt, failure, retry, duration, token usage and cost proxy; zero attempts recorded because preflight failed closed",
            "codex_version_reference": "codex-cli 0.180.0 (observed in host binding inventory)",
        },
        "design": {
            "type": "paired interleaved randomized order",
            "unit": "matched task pair (same task run once per arm in alternating order)",
            "minimum_pairs": 6,
            "power_rationale": "With 6 matched pairs (12 attempts per arm) the exact sign/McNemar test at alpha=0.10 has limited power; this is a minimum engineering signal only, not a statistical certification. Any observed gain must be reproduced before a RELEASED claim.",
            "primary_endpoints": [
                "task success rate against pre-registered oracle",
                "wall-clock duration per successful task",
                "total billed tokens / cost proxy per task",
                "number of failed attempts and retries",
            ],
            "quality_non_inferiority": {
                "metric": "success rate against identical oracle",
                "margin": "arm B success rate >= arm A success rate (zero absolute degradation tolerated on the minimum 6-pair sample)",
            },
            "gain_threshold": "At least one pre-registered endpoint shows reproducible improvement across >= 4 of 6 paired tasks with zero quality degradation; otherwise result is CANDIDATE/NO_GAIN.",
            "budget": {
                "max_paid_calls_per_attempt": 8,
                "max_paid_output_tokens_per_request": 512,
                "paid_retry_limit": 0,
                "owner_intervention_in_routine": 0,
            },
            "stop_rules": [
                "401/402/403/429 or quota uncertainty -> immediate stop, no retry amplification, no fallback",
                "Legacy listener trust preflight missing/failed -> A/B HOLD",
                "quality degradation on any oracle -> stop and mark NO_GAIN",
                "secret/PII detected in evidence -> stop, do not publish",
            ],
            "exclusion_rules": [
                "No attempt may be excluded after the fact; all failures, retries and timeouts count in the denominator.",
                "Only attempts invalidated by an independently verified infrastructure fault outside the arm may be re-run, and the original is still recorded.",
            ],
            "anti_post_hoc": "Thresholds, tasks, oracles, budget and stop rules are sealed in this protocol JSON before any run; post-hoc changes invalidate the experiment.",
        },
        "status": "SEALED_BEFORE_RUN",
    }


def _tcp_probe(host: str, port: int, timeout: float = 1.5) -> dict:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return {"result": "CONNECTED"}
    except socket.timeout:
        return {"result": "TIMEOUT"}
    except ConnectionRefusedError:
        return {"result": "REFUSED"}
    except OSError as exc:
        return {"result": "ERROR", "error_type": type(exc).__name__, "winerror": getattr(exc, "winerror", None)}


def _ps_json(script: str, timeout: int = 25):
    try:
        proc = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", script],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, shell=False,
        )
        raw = proc.stdout.strip()
        if not raw:
            return None, (proc.stderr.strip()[:300] or "EMPTY_OUTPUT")
        try:
            return json.loads(raw), None
        except Exception:
            return None, "NON_JSON_OUTPUT:" + raw[:200]
    except Exception as exc:  # noqa: BLE001
        return None, type(exc).__name__


def listener_trust_preflight() -> dict:
    """Read-only, fail-closed Legacy listener trust probe. Never sends credentials or HTTP requests.

    Probes 127.0.0.1, ::1 and localhost separately and classifies CONNECTED/TIMEOUT/REFUSED/ERROR.
    A TIMEOUT in a sandboxed process is NOT treated as 'not listening'; OS-level listener rows are
    queried unfiltered by address (-LocalPort 10102 only) and PID identity is verified when visible.
    """
    port = 10102
    probes = {h: _tcp_probe(h, port) for h in ("127.0.0.1", "::1", "localhost")}
    ps_conn_script = (
        "$rows = Get-NetTCPConnection -LocalPort 10102 -ErrorAction SilentlyContinue | "
        "Select-Object LocalAddress,LocalPort,State,OwningProcess; "
        "if ($rows) { @($rows) | ConvertTo-Json -Depth 3 -Compress } else { '[]' }"
    )
    conn_raw, conn_err = _ps_json(ps_conn_script)
    rows = []
    if isinstance(conn_raw, dict):
        rows = [conn_raw]
    elif isinstance(conn_raw, list):
        rows = conn_raw
    listeners = []
    for r in rows:
        if not isinstance(r, dict):
            continue
        st = r.get("State")
        is_listen = (st == 2) or (isinstance(st, str) and st.lower() in {"listen", "listening"})
        if is_listen and int(r.get("LocalPort", 0)) == port:
            listeners.append({
                "local_address": r.get("LocalAddress"),
                "local_port": r.get("LocalPort"),
                "state": "LISTEN",
                "owning_pid": r.get("OwningProcess"),
            })
    bind_addresses = sorted({f"{x['local_address']}:{x['local_port']}" for x in listeners})
    listener_addresses = sorted({str(x["local_address"]) for x in listeners})
    loopback_only = bool(listener_addresses) and all(a in {"127.0.0.1", "::1"} for a in listener_addresses)
    pids = sorted({int(x["owning_pid"]) for x in listeners if isinstance(x.get("owning_pid"), int)})
    connected_endpoints = [h for h, v in probes.items() if v.get("result") == "CONNECTED"]

    home_str = str(Path.home())
    def mask(s: str) -> str:
        return (s or "").replace(home_str, "$USER_HOME").replace(home_str.replace("\\", "/"), "$USER_HOME")

    current_user = os.environ.get("USERNAME") or os.environ.get("USER") or ""
    identity: list[dict] = []
    for pid in pids:
        ps_proc = (
            f"$p = Get-CimInstance Win32_Process -Filter 'ProcessId={pid}' -ErrorAction SilentlyContinue; "
            "if ($p) { $o = Invoke-CimMethod -InputObject $p -MethodName GetOwner; "
            "[pscustomobject]@{ pid=$p.ProcessId; name=$p.Name; executable=$p.ExecutablePath; commandline=$p.CommandLine; "
            "start=$p.CreationDate; user=$o.User; domain=$o.Domain } | ConvertTo-Json -Depth 3 -Compress }"
        )
        obj, err = _ps_json(ps_proc)
        if not isinstance(obj, dict):
            identity.append({"pid": pid, "resolved": False, "error": err})
            continue
        exe = obj.get("executable") or ""
        cmd = obj.get("commandline") or ""
        exe_hash = None
        if exe and Path(exe).is_file():
            exe_hash = hashlib.sha256(Path(exe).read_bytes()).hexdigest()
        import re as _re
        referenced_scripts = []
        for m in _re.finditer(r"[A-Za-z]:[\\/][^\s\"']+\.(?:ts|js|mjs|cjs)", cmd):
            candidate = m.group(0)
            cp = Path(candidate)
            if cp.is_file():
                referenced_scripts.append({
                    "path_masked": mask(candidate),
                    "sha256": hashlib.sha256(cp.read_bytes()).hexdigest(),
                    "bytes": cp.stat().st_size,
                })
        user = obj.get("user") or ""
        identity.append({
            "pid": pid,
            "resolved": True,
            "name": obj.get("name"),
            "executable_path_masked": mask(exe),
            "executable_sha256": exe_hash,
            "commandline_masked": mask(cmd)[:600],
            "referenced_scripts": referenced_scripts,
            "start": obj.get("start"),
            "os_user": "<redacted>",
            "os_user_present": bool(user),
            "os_user_matches_current_user": bool(user and current_user and user.lower() == current_user.lower()),
            "domain_present": bool(obj.get("domain")),
        })

    # Auth boundary metadata (no secret values read or emitted; no credential sent).
    config_path = Path(os.environ.get("CODEX_HOME") or (Path.home() / ".codex")) / "config.toml"
    provider = {"config_present": config_path.is_file(), "desktop_router_base_url_matches": False, "requires_openai_auth_true": False, "wire_api_responses": False}
    if config_path.is_file():
        try:
            cfg_text = config_path.read_text(encoding="utf-8", errors="replace")
            import re as _re
            sec = _re.search(r"(?ms)^\[model_providers\.desktop_router\]\s*$.*?(?=^\[|\Z)", cfg_text)
            if sec:
                block = sec.group(0)
                provider["desktop_router_base_url_matches"] = bool(_re.search(r'(?m)^\s*base_url\s*=\s*"http://127\.0\.0\.1:10102/v1"', block))
                provider["requires_openai_auth_true"] = bool(_re.search(r'(?m)^\s*requires_openai_auth\s*=\s*true', block))
                provider["wire_api_responses"] = bool(_re.search(r'(?m)^\s*wire_api\s*=\s*"responses"', block))
        except Exception:
            provider["config_read_error"] = True
    router_dir = Path.home() / ".codex" / "desktop-model-router"
    admin_token_present = (router_dir / "admin-api-token").is_file()
    router_script_present = (router_dir / "router.ts").is_file()
    auth_boundary = {
        "client_provider_contract": provider,
        "router_admin_token_file_present": admin_token_present,
        "router_script_present": router_script_present,
        "credential_sent": False,
        "http_request_sent": False,
        "credential_exchange_probe": "NOT_SENT_BY_DESIGN (preflight is read-only identity/bind metadata verification)",
        "metadata_ok": bool(provider["config_present"] and provider["desktop_router_base_url_matches"] and provider["requires_openai_auth_true"] and provider["wire_api_responses"] and admin_token_present and router_script_present),
    }

    listening = bool(listeners) or bool(connected_endpoints)
    if listeners:
        bind_status = "LISTENING_CONFIRMED_BY_OS"
    elif connected_endpoints:
        bind_status = "CONNECTED_BUT_OS_ROWS_UNAVAILABLE"
    else:
        bind_status = "INCONCLUSIVE_IN_PROBE_ENVIRONMENT"
    identity_ok = bool(identity) and any(
        i.get("resolved") and i.get("executable_sha256") and i.get("referenced_scripts") and i.get("os_user_matches_current_user")
        and ("opencodex" in (i.get("executable_path_masked") or "").lower() or "desktop-model-router" in (i.get("commandline_masked") or "").lower())
        for i in identity
    )
    trusted = bool(listening and loopback_only and identity_ok and auth_boundary["metadata_ok"])
    if trusted:
        reason = "listener identity, loopback bind, executable/script hashes, Owner user and auth-boundary metadata verified"
    elif bind_status == "INCONCLUSIVE_IN_PROBE_ENVIRONMENT":
        reason = "probe inconclusive in this process environment (all endpoints TIMEOUT/REFUSED/ERROR and OS rows unavailable; likely sandbox-blocked loopback). TIMEOUT is NOT treated as not listening; fail-closed HOLD"
    else:
        missing = []
        if not loopback_only: missing.append("loopback_only_bind")
        if not identity_ok: missing.append("process_identity_or_user_or_hashes")
        if not auth_boundary["metadata_ok"]: missing.append("auth_boundary_metadata")
        reason = "listener visible but trust verification incomplete: " + ",".join(missing or ["unknown"])
    return {
        "listener_port": port,
        "probes": probes,
        "probe_endpoints": ["127.0.0.1", "::1", "localhost"],
        "timeout_is_not_not_listening": True,
        "connected_endpoints": connected_endpoints,
        "listener_address": "127.0.0.1:10102" if "127.0.0.1" in listener_addresses else (bind_addresses[0] if bind_addresses else "127.0.0.1:10102"),
        "bind_addresses": bind_addresses,
        "bind_status": bind_status,
        "listening": listening,
        "loopback_only": loopback_only,
        "pid_count": len(pids),
        "process_identity_readback": identity,
        "auth_boundary": auth_boundary,
        "auth_sent": False,
        "tcp_error_type": (probes["127.0.0.1"].get("error_type") if probes["127.0.0.1"].get("result") in {"TIMEOUT", "ERROR"} else None),
        "trusted_listener_verified": trusted,
        "reason": reason,
        "probe_environment_note": "Run preflight outside a sandboxed shell for authoritative loopback visibility; sandboxed loopback may return TIMEOUT even while the listener is alive.",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["seal", "preflight"])
    ap.add_argument("--force", action="store_true", help="allow re-sealing before any run (still pre-run)")
    ap.add_argument("--protocol-out", type=Path, default=ROOT / "report" / "r4" / "implementation" / "evidence" / "ab-protocol.json")
    ap.add_argument("--status-out", type=Path, default=ROOT / "report" / "r4" / "implementation" / "evidence" / "ab-status.json")
    args = ap.parse_args()
    protocol = build_protocol()
    digest = canonical_sha(protocol)
    protocol["protocol_sha256"] = digest
    if args.mode == "seal":
        if args.protocol_out.is_file() and not args.force:
            existing = json.loads(args.protocol_out.read_text(encoding="utf-8"))
            if existing.get("protocol_sha256") != digest:
                print(json.dumps({"ok": False, "error": "PROTOCOL_ALREADY_SEALED_REFUSE_OVERWRITE_USE_FORCE_ONLY_BEFORE_RUN"}, ensure_ascii=False, indent=2))
                return 3
        args.protocol_out.parent.mkdir(parents=True, exist_ok=True)
        args.protocol_out.write_text(json.dumps(protocol, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"out": str(args.protocol_out), "protocol_sha256": digest, "status": "SEALED_BEFORE_RUN"}, ensure_ascii=False, indent=2))
        return 0

    pre = listener_trust_preflight()
    superseded = []
    if args.status_out.is_file():
        try:
            old = json.loads(args.status_out.read_text(encoding="utf-8"))
            superseded.append({
                "superseded_at": utc_now(),
                "previous_result": old.get("result"),
                "previous_preflight": old.get("legacy_listener_trust_preflight"),
                "misjudgement_root_cause": "Old preflight ran inside a sandboxed shell where loopback TCP connect returns TIMEOUT; it probed only 127.0.0.1 and filtered Get-NetTCPConnection by -LocalAddress, then misclassified TIMEOUT/empty rows as 'listener not listening'. Actual listener was alive on 127.0.0.1:10102 (PID 15380 bun.exe desktop-model-router/router.ts); escalated probe returned CONNECTED on 127.0.0.1 and localhost and ::1 TIMEOUT (not bound).",
            })
        except Exception:
            superseded.append({"superseded_at": utc_now(), "previous_result": "UNREADABLE_PRIOR_STATUS"})
    listener_pass = bool(pre.get("trusted_listener_verified"))
    if listener_pass:
        reason = "A/B remains HOLD_NO_GAIN: Legacy listener trust preflight PASSED after probe correction, but no paid paired A/B run was executed in this session (Owner stop-scale scope; 0 attempts, no gain certified)."
        next_required = [
            "isolated per-arm CODEX_HOME/session/cache provisioning verified",
            "Owner-approved execution authorization and paid call budget for both arms under construction-lease bounds",
        ]
    else:
        reason = "A/B HOLD before run: Legacy baseline A listener trust/auth boundary not fully verified (" + pre["reason"] + "). No A/B attempts were executed and no gain is claimed."
        next_required = [
            "verify Legacy baseline listener PID/path/hash/user/commandline/bind address/auth boundary with authoritative (non-sandboxed) probe",
            "isolated per-arm CODEX_HOME/session/cache provisioning verified",
            "Owner-approved paid call budget for both arms under construction-lease bounds",
        ]
    status = {
        "schema_version": 1,
        "kind": "CMITPABExecutionStatus",
        "captured_at": utc_now(),
        "protocol_ref": "report/r4/implementation/evidence/ab-protocol.json",
        "protocol_sha256": digest,
        "harness": "CMITP/tests/qualification/ab_harness.py — protocol sealing + multi-endpoint (127.0.0.1/::1/localhost) Legacy listener-trust/auth preflight with OS listener rows and PID identity verification; paid paired execution is gated off",
        "legacy_listener_trust_preflight": pre,
        "listener_trust_preflight_passed": listener_pass,
        "result": "HOLD_NO_GAIN",
        "gain_certified": False,
        "attempts_recorded": 0,
        "paid_calls_used": 0,
        "reason": reason,
        "next_required_for_run": next_required,
        "superseded_preflight_attempts": superseded,
        "claims": "NOT_RUN_NO_GAIN",
    }
    args.status_out.parent.mkdir(parents=True, exist_ok=True)
    args.status_out.write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(args.status_out), "result": status["result"], "listener_trust_preflight_passed": listener_pass, "listening": pre["listening"], "bind_status": pre["bind_status"], "probes": pre["probes"], "pid_count": pre["pid_count"], "trusted": pre["trusted_listener_verified"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
