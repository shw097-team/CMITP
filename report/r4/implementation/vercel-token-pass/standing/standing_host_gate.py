#!/usr/bin/env python3
"""Deterministic quiet-window gate for Owner-authorized standing host binding (R-04/R-05).

Reads standing-authorization.json (accepted lock digest + expiry), local-paths.json
(machine paths outside the repo), and local standing/state.json.  Never reads or logs key
values.  Pure read-only checks; emits a JSON gate result. All unknown/unreadable inputs
fail closed (queued, never quiet/ready).
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
import re
import subprocess
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent
TICKET = BASE.parent
REPO = BASE.parents[4]
AUTH_PATH = TICKET / "standing-authorization.json"
HERMES_IDLE_THRESHOLD_SEC = 600
DEFAULT_PROVIDER = "opencode-go"
APPLY_STALE_SEC = 1800


def local_state_dir() -> Path:
    base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
    return Path(base) / "CMITP" / "standing"


def local_paths_path() -> Path:
    return local_state_dir() / "local-paths.json"


@contextlib.contextmanager
def state_lock(timeout_sec: float = 10.0):
    """Single-writer lock for local standing state (Windows msvcrt; no-op fallback)."""
    d = local_state_dir()
    d.mkdir(parents=True, exist_ok=True)
    lock_path = d / "state.lock"
    fd = os.open(str(lock_path), os.O_CREAT | os.O_RDWR)
    acquired = False
    try:
        try:
            import msvcrt
            deadline = time.time() + timeout_sec
            while time.time() < deadline:
                try:
                    msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                    acquired = True
                    break
                except OSError:
                    time.sleep(0.1)
        except ImportError:
            acquired = True
        yield
    finally:
        try:
            if acquired:
                import msvcrt
                try:
                    os.lseek(fd, 0, os.SEEK_SET)
                    msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
                except OSError:
                    pass
        finally:
            os.close(fd)


def load_json(path: Path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default


def load_paths():
    return load_json(local_paths_path(), {}) or {}


def load_state():
    state = load_json(local_state_dir() / "state.json", {}) or {}
    if not isinstance(state, dict):
        state = {}
    state.setdefault("hosts", {})
    state.setdefault("reported", {})
    state.setdefault("blocked", {})
    return state


def write_state(state) -> None:
    """Caller must hold state_lock()."""
    d = local_state_dir()
    d.mkdir(parents=True, exist_ok=True)
    p = d / "state.json"
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, p)


def sha256_file(path: Path) -> str | None:
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except Exception:
        return None


_ROOT_PROVIDER_RE = re.compile(r"^\s*model_provider\s*=\s*[\"']?([^\"'\s#]+)", re.M)


def root_model_provider(config_path: Path):
    """Return (value|None, error|None). Only the top-level section is inspected."""
    try:
        text = Path(config_path).read_text(encoding="utf-8", errors="replace")
    except Exception as exc:
        return None, f"CONFIG_UNREADABLE:{type(exc).__name__}"
    top = []
    for line in text.splitlines():
        st = line.strip()
        if st.startswith("#") or not st:
            top.append(line)
            continue
        if st.startswith("["):
            break
        top.append(line)
    m = _ROOT_PROVIDER_RE.search("\n".join(top))
    if not m:
        return None, "ROOT_PROVIDER_MISSING"
    return m.group(1), None


def hermes_quiet(paths) -> tuple[bool, dict]:
    hh = Path(paths.get("hermes_home", ""))
    active_path = hh / "runtime" / "active_sessions.json"
    entries_ok = False
    entries = []
    try:
        doc = json.loads(active_path.read_text(encoding="utf-8"))
        if isinstance(doc, dict) and isinstance(doc.get("entries"), list):
            entries = doc["entries"]
            entries_ok = True
    except Exception:
        entries_ok = False
    candidates = [
        hh / "state.db",
        hh / "state.db-wal",
        hh / "runtime" / "active_sessions.json",
        hh / "logs" / "agent.log",
        hh / ".hermes_history",
    ]
    newest = None
    newest_name = None
    for p in candidates:
        try:
            m = p.stat().st_mtime
        except Exception:
            continue
        if newest is None or m > newest:
            newest = m
            newest_name = p.name
    age = None if newest is None else max(0.0, time.time() - newest)
    idle = bool(entries_ok and len(entries) == 0 and age is not None and age >= HERMES_IDLE_THRESHOLD_SEC)
    detail = {
        "active_sessions_readable": entries_ok,
        "active_session_entries": len(entries) if entries_ok else None,
        "newest_activity_file": newest_name,
        "newest_activity_age_sec": None if age is None else round(age, 1),
        "threshold_sec": HERMES_IDLE_THRESHOLD_SEC,
        "hermes_home_exists": hh.is_dir(),
        "fail_closed": "unreadable active_sessions or no activity files => not quiet",
    }
    return idle, detail


def _ps_lines(ps_script: str) -> tuple[list[str] | None, str | None]:
    try:
        r = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", ps_script],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30, shell=False,
        )
        if r.returncode != 0:
            return None, f"PS_RC_{r.returncode}"
        return (r.stdout or "").splitlines(), None
    except Exception as exc:
        return None, f"PS_ERROR:{type(exc).__name__}"


def codex_processes() -> tuple[int | None, list[str], str | None]:
    ps = (
        "$ErrorActionPreference='Stop'; "
        "$p=@(Get-Process -Name codex -ErrorAction SilentlyContinue); "
        "Write-Output ('COUNT=' + $p.Count); "
        "foreach($x in $p){ Write-Output ('PID=' + $x.Id) }"
    )
    lines, err = _ps_lines(ps)
    if lines is None:
        return None, [], err
    count = None
    pids = []
    for line in lines:
        if line.startswith("COUNT="):
            try:
                count = int(line.split("=", 1)[1].strip())
            except Exception:
                count = None
        elif line.startswith("PID="):
            pids.append(line.split("=", 1)[1].strip())
    if count is None:
        return None, [], "PS_COUNT_UNPARSED"
    return count, pids, None


def loop_tail_processes() -> tuple[int | None, list[dict], str | None]:
    ps = r'''
$ErrorActionPreference='Stop'
$p=@(Get-CimInstance Win32_Process | Where-Object {
  $_.Name -notmatch '^(powershell|pwsh|WmiPrvSE)\.exe$' -and
  $_.CommandLine -and
  ($_.CommandLine -match 'Agent_Workspace') -and
  ($_.CommandLine -match '(?i)loop')
})
Write-Output ('COUNT=' + $p.Count)
foreach($x in $p){ Write-Output ('PROC=' + $x.ProcessId + '|' + $x.Name) }
'''
    lines, err = _ps_lines(ps)
    if lines is None:
        return None, [], err
    count = None
    procs = []
    for line in lines:
        if line.startswith("COUNT="):
            try:
                count = int(line.split("=", 1)[1].strip())
            except Exception:
                count = None
        elif line.startswith("PROC="):
            raw = line.split("=", 1)[1]
            pid, _, name = raw.partition("|")
            procs.append({"pid": pid, "name": name})
    if count is None:
        return None, [], "PS_LOOP_COUNT_UNPARSED"
    return count, procs, None


def desktop_quiet() -> tuple[bool, dict]:
    count, pids, err = codex_processes()
    lcount, lprocs, lerr = loop_tail_processes()
    quiet = bool(count == 0 and lcount == 0 and err is None and lerr is None)
    return quiet, {
        "codex_process_count": count,
        "pids": pids,
        "codex_probe_error": err,
        "loop_tail_process_count": lcount,
        "loop_tail_processes": lprocs,
        "loop_probe_error": lerr,
        "rule": "zero codex.exe target-host processes AND zero workspace LOOP-tail processes; unknown/probe error => not quiet (fail closed); strict zero because accepted cmitp quiesce refuses any codex.exe",
    }


def expiry_info(auth) -> tuple[bool, str | None, str | None]:
    exp = (auth.get("expiry") or {}).get("deadline_at")
    if not exp:
        return True, exp, "EXPIRY_DEADLINE_MISSING_FAIL_CLOSED"
    try:
        from datetime import datetime, timezone
        s = str(exp).replace("Z", "+00:00")
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return datetime.now(timezone.utc) >= dt.astimezone(timezone.utc), exp, None
    except Exception:
        return True, exp, "EXPIRY_DEADLINE_INVALID_FAIL_CLOSED"


def compute_gate(ignore_applying: bool = False) -> dict:
    auth = load_json(AUTH_PATH, None)
    auth_ok = isinstance(auth, dict)
    if not auth_ok:
        auth = {}
    paths = load_paths()
    state = load_state()
    now = time.time()
    lock_path = REPO / "CMITP" / "cmitp.lock.json"
    lock_sha = sha256_file(lock_path)
    accepted_sha = auth.get("accepted_lock_sha256")
    lock_ok = bool(accepted_sha and lock_sha == accepted_sha)
    accepted_provider = auth.get("accepted_default_provider", DEFAULT_PROVIDER)

    provider_issues = []
    providers = {}
    host_configs = {
        "hermes": (Path(paths["hermes_codex_home"]) / "config.toml") if paths.get("hermes_codex_home") else None,
        "desktop": Path(paths["desktop_config"]) if paths.get("desktop_config") else None,
    }
    for host, cp in host_configs.items():
        if cp is None:
            provider_issues.append({"host": host, "issue": "LOCAL_PATH_NOT_CONFIGURED"})
            continue
        rp, rerr = root_model_provider(cp)
        providers[host] = rp
        if rerr:
            provider_issues.append({"host": host, "issue": rerr})
        elif rp != accepted_provider:
            provider_issues.append({"host": host, "issue": "ROOT_PROVIDER_MISMATCH", "root_model_provider": rp, "expected": accepted_provider})

    hermes_state = state.get("hosts", {}).get("hermes", {}) or {}
    desktop_state = state.get("hosts", {}).get("desktop", {}) or {}
    hermes_converged = bool(
        hermes_state.get("converged") is True
        and hermes_state.get("lock_sha256") == accepted_sha
        and hermes_state.get("doctor_ok") is True
        and hermes_state.get("real_task_ok") is True
    )
    desktop_converged = bool(
        desktop_state.get("converged") is True
        and desktop_state.get("lock_sha256") == accepted_sha
        and desktop_state.get("doctor_ok") is True
    )
    both_converged = hermes_converged and desktop_converged
    hq, hdetail = hermes_quiet(paths)
    dq, ddetail = desktop_quiet()
    expired, expiry_at, expiry_error = expiry_info(auth)
    applying = state.get("applying")
    applying_since = state.get("applying_since") or 0
    if applying and (not applying_since or (now - float(applying_since)) > APPLY_STALE_SEC):
        applying = None
    if ignore_applying:
        applying = None
    blocked = state.get("blocked") or {}

    if not auth_ok:
        gate = "POLICY_INVALID"
    elif not lock_ok:
        gate = "LOCK_MISMATCH"
    elif provider_issues:
        gate = "PROVIDER_CHANGED"
    elif both_converged:
        gate = "BOTH_CONVERGED"
    elif blocked.get("hermes"):
        gate = "HOLD_HERMES_APPLY_FAILED"
    elif not hermes_converged:
        if applying == "hermes":
            gate = "APPLYING"
        elif hq:
            gate = "READY_HERMES"
        else:
            gate = "WAIT"
    elif blocked.get("desktop"):
        gate = "HOLD_DESKTOP_APPLY_FAILED"
    elif not desktop_converged:
        if applying == "desktop":
            gate = "APPLYING"
        elif dq:
            gate = "READY_DESKTOP"
        else:
            gate = "WAIT"
    else:
        gate = "WAIT"
    if expired and not both_converged and not applying and gate in ("WAIT", "READY_HERMES", "READY_DESKTOP"):
        gate = "EXPIRY_DUE"
    return {
        "schema_version": 1,
        "kind": "CMITPStandingHostBindingGate",
        "evaluated_at_epoch": round(now, 3),
        "gate": gate,
        "lock_sha256": lock_sha,
        "accepted_lock_sha256": accepted_sha,
        "lock_match": lock_ok,
        "product_default_provider_verified_via_lock_digest": lock_ok,
        "accepted_default_provider": accepted_provider,
        "host_root_default_providers": providers,
        "provider_issues": provider_issues,
        "hermes_quiet": hq,
        "hermes_quiet_detail": hdetail,
        "desktop_quiet": dq,
        "desktop_quiet_detail": ddetail,
        "hermes_converged": hermes_converged,
        "desktop_converged": desktop_converged,
        "both_converged": both_converged,
        "applying": applying,
        "blocked": blocked,
        "expired": expired,
        "expiry_at": expiry_at,
        "expiry_error": expiry_error,
        "authorization_id": auth.get("authorization_id"),
    }


def main() -> int:
    print(json.dumps(compute_gate(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
