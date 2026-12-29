#!/usr/bin/env python3
"""Detached standing host-binding apply worker (Owner authorization 2026-12-29).

Only runs on an explicit deterministic gate READY state and re-checks the gate before
each mutation.  Key values stay in child-process environment only; never printed/logged.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import standing_host_gate as gate  # noqa: E402


def save_state(state) -> None:
    """Merge this worker's changes into the latest state under the shared lock so a
    concurrent tick update (reported flags, applying marker) is never clobbered."""
    with gate.state_lock():
        disk = gate.load_state()
        for h, rec in (state.get("hosts") or {}).items():
            disk.setdefault("hosts", {})[h] = rec
        for h, rec in (state.get("blocked") or {}).items():
            disk.setdefault("blocked", {})[h] = rec
        if state.get("applying") is None:
            disk["applying"] = None
            disk.pop("applying_since", None)
        else:
            disk["applying"] = state.get("applying")
        if state.get("pending_report"):
            disk["pending_report"] = state["pending_report"]
        gate.write_state(disk)


def log(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + " " + text + "\n")


def strip_secret_env(env: dict) -> dict:
    out = env.copy()
    for k in list(out):
        ku = k.upper()
        if ku in {
            "OPENAI_API_KEY", "OPENCODE_API_KEY", "OPENCODE_GO_API_KEY",
            "AI_GATEWAY_API_KEY", "VERCEL_GATEWAY_MONITOR_KEY",
        } or ku.startswith("HERMES_"):
            out.pop(k, None)
    return out


def base_env(paths) -> dict:
    env = strip_secret_env(os.environ)
    env.pop("CODEX_HOME", None)
    env.pop("CMITP_QUIESCE_ACK", None)
    env["CMITP_PRODUCT_ROOT"] = str(gate.REPO / "CMITP")
    env["CMITP_OPENCODE_KEY_FILE"] = paths["opencode_key_file"]
    env["CMITP_KEYSTORE_FILE"] = paths["keystore_file"]
    if paths.get("hermes_home"):
        env["HERMES_HOME"] = str(paths["hermes_home"])
    return env


def run_ps(paths, args: list[str], env: dict, timeout: int = 180) -> tuple[int, dict | None, str]:
    cmitp = paths.get("cmitp_script") or str(gate.REPO / "CMITP" / "scripts" / "cmitp.ps1")
    cmd = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", cmitp, *args]
    try:
        p = subprocess.run(cmd, cwd=str(gate.REPO), env=env, stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        raw = (p.stdout or "").lstrip("\ufeff")
        try:
            j = json.loads(raw)
        except Exception:
            j = None
        return p.returncode, j, (p.stderr or "")[:500]
    except subprocess.TimeoutExpired:
        return 124, None, "timeout"
    except Exception as exc:
        return 125, None, f"{type(exc).__name__}: {exc}"


def error_codes(envj) -> list[str]:
    if not isinstance(envj, dict):
        return []
    return [str(e.get("code")) for e in (envj.get("errors") or []) if isinstance(e, dict)]


def newest_watchdog_run_after(paths, t0: float) -> Path | None:
    wd = Path(paths.get("watchdog_dir") or str(Path(paths.get("hermes_home", "")).parents[2] / "CMITP" / "watchdog"))
    # watchdog_dir preferred; fallback derive from LOCALAPPDATA\CMITP\watchdog
    if not wd.is_dir():
        base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        wd = Path(base) / "CMITP" / "watchdog"
    if not wd.is_dir():
        return None
    best = None
    for d in wd.glob("run-*"):
        try:
            if d.is_dir() and d.stat().st_mtime >= t0 - 5 and (d / "WATCHDOG-READY.marker").is_file():
                if best is None or d.stat().st_mtime > best.stat().st_mtime:
                    best = d
        except Exception:
            continue
    return best


def apply_hermes(paths) -> None:
    d = gate.local_state_dir()
    log_path = d / "apply-hermes.log"
    state = gate.load_state()
    g = gate.compute_gate(ignore_applying=True)
    if g["gate"] != "READY_HERMES":
        log(log_path, f"recheck not READY_HERMES (gate={g['gate']}); clearing applying")
        state["applying"] = None
        state.pop("applying_since", None)
        save_state(state)
        return
    env = base_env(paths)
    watchdog = paths.get("watchdog_script")
    if not watchdog or not Path(watchdog).is_file():
        state.setdefault("blocked", {})["hermes"] = {"reason": "WATCHDOG_SCRIPT_MISSING", "checked_at": time.time()}
        state["applying"] = None
        state["pending_report"] = "CMITP 常設授權：Hermes 看門員腳本缺失，無法自我重啟；已停止並待 Owner。"
        save_state(state)
        return
    env["CMITP_KEYSTORE_FILE"] = paths["keystore_file"]
    env["CMITP_OPENCODE_KEY_FILE"] = paths["opencode_key_file"]
    t0 = time.time()
    log(log_path, "starting watchdog self-restart with -SkipPostStage5")
    try:
        p = subprocess.Popen(
            ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden",
             "-File", watchdog, "-Mode", "real", "-SkipPostStage5"],
            cwd=str(gate.REPO), env=env, stdin=subprocess.DEVNULL,
            stdout=open(log_path, "ab"), stderr=subprocess.STDOUT, close_fds=True,
            creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0) | getattr(subprocess, "DETACHED_PROCESS", 0),
        )
        log(log_path, f"watchdog pid={p.pid}")
    except Exception as exc:
        state.setdefault("blocked", {})["hermes"] = {"reason": "WATCHDOG_START_FAILED", "error": str(exc), "checked_at": time.time()}
        state["applying"] = None
        state["pending_report"] = "CMITP 常設授權：Hermes 看門員啟動失敗，已停止並待 Owner。"
        save_state(state)
        return
    run_dir = None
    for _ in range(40):
        run_dir = newest_watchdog_run_after(paths, t0)
        if run_dir:
            break
        time.sleep(0.5)
    if not run_dir:
        state.setdefault("blocked", {})["hermes"] = {"reason": "WATCHDOG_MARKER_MISSING", "checked_at": time.time()}
        state["applying"] = None
        state["pending_report"] = "CMITP 常設授權：Hermes 看門員未產生 ready marker，未觸發自我重啟；已停止並待 Owner。"
        save_state(state)
        return
    log(log_path, f"watchdog run_dir={run_dir.name}")
    # Trigger the established self-exit task to let watchdog proceed.
    se = subprocess.run(["schtasks", "/run", "/tn", "CMITP-Hermes-SelfExit"], capture_output=True, text=True, timeout=60)
    log(log_path, f"SelfExit task rc={se.returncode}")
    # Wait for watchdog closure/status on disk (bounded).
    deadline = time.time() + 480
    status = None
    while time.time() < deadline:
        st_path = run_dir / "WATCHDOG-STATUS.json"
        if st_path.is_file():
            try:
                status = json.loads(st_path.read_text(encoding="utf-8"))
                if status.get("result") not in (None, "IN_PROGRESS"):
                    break
            except Exception:
                pass
        if (run_dir / "WATCHDOG-CLOSURE.json").is_file():
            break
        time.sleep(2)
    log(log_path, f"watchdog status={json.dumps(status, ensure_ascii=False)[:600] if status else None}")
    # Post-restart doctor + real task verification.
    env2 = base_env(paths)
    drc, dj, _ = run_ps(paths, ["doctor", "--host", "hermes", "--json"], env2, timeout=120)
    doctor_ok = drc == 0 and isinstance(dj, dict) and dj.get("ok") is True
    real_ok, real_rc, real_note = verify_real_task(paths, "hermes")
    log(log_path, f"post-restart doctor_rc={drc} doctor_ok={doctor_ok} real_task_ok={real_ok} real_rc={real_rc} {real_note}")
    hosts = state.setdefault("hosts", {})
    hosts["hermes"] = {
        "host": "hermes",
        "converged": bool(doctor_ok and real_ok),
        "doctor_ok": bool(doctor_ok),
        "real_task_ok": bool(real_ok),
        "doctor_rc": drc,
        "doctor_error_codes": error_codes(dj),
        "real_task_rc": real_rc,
        "lock_sha256": gate.sha256_file(gate.REPO / "CMITP" / "cmitp.lock.json"),
        "watchdog_run_dir": run_dir.name,
        "watchdog_result": (status or {}).get("result"),
        "applied_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "evidence_state": "doctor=" + ("PASS" if doctor_ok else "FAIL") + "; real_task=" + ("PASS" if real_ok else "FAIL"),
    }
    state["applying"] = None
    state.pop("applying_since", None)
    if hosts["hermes"]["converged"]:
        state.setdefault("pending_report_list", []).append(
            f"CMITP 常設授權進度：Hermes 真宿主已套用已接受 lock 並通過看門員自我重啟、doctor 與真任務驗證（run={run_dir.name}）；下一步等待 Desktop 安靜窗口。"
        )
    else:
        state.setdefault("blocked", {})["hermes"] = {"reason": "POST_RESTART_VERIFICATION_FAILED", "doctor_ok": doctor_ok, "real_task_ok": real_ok}
        state.setdefault("pending_report_list", []).append(
            f"CMITP 常設授權：Hermes 自我重啟後驗證失敗（doctor_ok={doctor_ok}, real_task_ok={real_ok}），已停止後續 Desktop 步驟待 Owner（run={run_dir.name}）。"
        )
    # collapse pending_report_list into pending_report consumed once by tick (join)
    plist = state.pop("pending_report_list", [])
    if plist:
        prev = state.get("pending_report")
        state["pending_report"] = "\n".join(([prev] if prev else []) + plist)
    save_state(state)


def codex_exec_path() -> str | None:
    c = shutil.which("codex")
    if c:
        return c
    npm = Path(os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")) / "npm" / "codex.cmd"
    return str(npm) if npm.is_file() else None


def verify_real_task(paths, host: str) -> tuple[bool, int, str]:
    """Run a minimal real Codex task through the target host CODEX_HOME using the Go key
    from the owner key file injected into child env only. Never logs key or raw stdout."""
    codex = codex_exec_path()
    if not codex:
        return False, 127, "codex_cli_not_found"
    key_file = Path(paths["opencode_key_file"])
    try:
        key_val = key_file.read_text(encoding="utf-8-sig").strip()
    except Exception as exc:
        return False, 126, f"key_file_read_failed:{type(exc).__name__}"
    codex_home = paths["hermes_codex_home"] if host == "hermes" else str(Path(paths.get("desktop_config", "")).parent)
    env = strip_secret_env(os.environ)
    env.pop("CMITP_QUIESCE_ACK", None)
    env["CODEX_HOME"] = codex_home
    env["OPENCODE_API_KEY"] = key_val
    args = [codex, "exec", "--json", "--skip-git-repo-check", "-C", str(gate.REPO), "Reply with HERMES_BINDING_OK only."]
    try:
        p = subprocess.run(args, cwd=str(gate.REPO), env=env, stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
        marker = "HERMES_BINDING_OK" in (p.stdout or "")
        return bool(p.returncode == 0 and marker), p.returncode, f"marker={marker}"
    except subprocess.TimeoutExpired:
        return False, 124, "real_task_timeout"
    except Exception as exc:
        return False, 125, f"real_task_error:{type(exc).__name__}"


def apply_desktop(paths) -> None:
    d = gate.local_state_dir()
    log_path = d / "apply-desktop.log"
    state = gate.load_state()
    g = gate.compute_gate(ignore_applying=True)
    if g["gate"] != "READY_DESKTOP":
        log(log_path, f"recheck not READY_DESKTOP (gate={g['gate']}); clearing applying")
        state["applying"] = None
        save_state(state)
        return
    env = base_env(paths)
    lease = paths.get("lease_file") or str(gate.REPO / "report" / "r4" / "construction-lease.json")
    log(log_path, "starting desktop transactional install")
    irc, ij, _ = run_ps(paths, ["install", "--host", "desktop", "--lease", lease, "--json"], env, timeout=240)
    install_ok = irc == 0 and isinstance(ij, dict) and ij.get("ok") is True
    log(log_path, f"install rc={irc} ok={install_ok} errors={error_codes(ij)}")
    doctor_ok = False
    drc = None
    dj = None
    rollback_info = None
    if install_ok:
        drc, dj, _ = run_ps(paths, ["doctor", "--host", "desktop", "--json"], env, timeout=120)
        doctor_ok = drc == 0 and isinstance(dj, dict) and dj.get("ok") is True
        log(log_path, f"doctor rc={drc} ok={doctor_ok} errors={error_codes(dj)}")
    if (not install_ok) or (not doctor_ok):
        # Failure path: automatic rollback to LKG.
        rrc, rj, _ = run_ps(paths, ["rollback", "--host", "desktop", "--to-lkg", "--json"], env, timeout=240)
        rollback_info = {"rc": rrc, "ok": bool(rrc == 0 and isinstance(rj, dict) and rj.get("ok") is True), "errors": error_codes(rj)}
        log(log_path, f"rollback rc={rrc} ok={rollback_info['ok']} errors={rollback_info['errors']}")
    hosts = state.setdefault("hosts", {})
    hosts["desktop"] = {
        "host": "desktop",
        "converged": bool(install_ok and doctor_ok),
        "doctor_ok": bool(doctor_ok),
        "doctor_rc": drc,
        "doctor_error_codes": error_codes(dj),
        "install_rc": irc,
        "install_ok": bool(install_ok),
        "install_error_codes": error_codes(ij),
        "rollback": rollback_info,
        "lock_sha256": gate.sha256_file(gate.REPO / "CMITP" / "cmitp.lock.json"),
        "applied_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    state["applying"] = None
    state.pop("applying_since", None)
    if hosts["desktop"]["converged"]:
        state["pending_report"] = (
            f"CMITP 常設授權進度：Desktop 交易式 install 成功且 doctor 全綠；Hermes 與 Desktop 均已收斂，R-04/R-05 可關閉（未改 claim ceiling）。"
        )
    else:
        state.setdefault("blocked", {})["desktop"] = {"reason": "INSTALL_OR_DOCTOR_FAILED", "install_ok": install_ok, "doctor_ok": doctor_ok, "rollback": rollback_info}
        state["pending_report"] = (
            f"CMITP 常設授權：Desktop 交易式 install/doctor 失敗，已自動 rollback（rollback={json.dumps(rollback_info, ensure_ascii=False)}）；停止待 Owner。"
        )
    save_state(state)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", choices=["hermes", "desktop"], required=True)
    args = ap.parse_args()
    paths = gate.load_paths()
    if not paths:
        d = gate.local_state_dir(); d.mkdir(parents=True, exist_ok=True)
        (d / "apply-error.log").write_text("local-paths.json missing/unreadable; fail closed\n", encoding="utf-8")
        state = gate.load_state()
        state["applying"] = None
        state["pending_report"] = "CMITP 常設授權：本機 local-paths 配置缺失，fail-closed，未執行宿主寫入。"
        save_state(state)
        return 1
    try:
        if args.host == "hermes":
            apply_hermes(paths)
        else:
            apply_desktop(paths)
    except Exception as exc:
        d = gate.local_state_dir()
        log(d / f"apply-{args.host}.log", f"FATAL {type(exc).__name__}: {exc}")
        state = gate.load_state()
        state.setdefault("blocked", {})[args.host] = {"reason": "APPLY_FATAL", "error": f"{type(exc).__name__}: {exc}"}
        state["applying"] = None
        state["pending_report"] = f"CMITP 常設授權：{args.host} apply 例外停止（{type(exc).__name__}）；待 Owner。"
        save_state(state)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
