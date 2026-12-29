#!/usr/bin/env python3
"""Hermes cron (no_agent) tick for Owner standing host-binding authorization.

Empty stdout = no delivery (queued/waiting). Non-empty stdout = one report event.
Never prints secret values. Triggers the detached apply worker only when the
deterministic gate reports a quiet-window READY state. State updates run under a
single-writer file lock.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import standing_host_gate as gate  # noqa: E402


def log_line(text: str) -> None:
    d = gate.local_state_dir()
    d.mkdir(parents=True, exist_ok=True)
    with (d / "tick.log").open("a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + " " + text + "\n")


def spawn_apply(host: str) -> bool:
    d = gate.local_state_dir()
    d.mkdir(parents=True, exist_ok=True)
    log_path = d / f"apply-{host}.out.log"
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    flags = 0
    for name in ("DETACHED_PROCESS", "CREATE_NEW_PROCESS_GROUP", "CREATE_NO_WINDOW"):
        flags |= getattr(subprocess, name, 0)
    try:
        breakaway = getattr(subprocess, "CREATE_BREAKAWAY_FROM_JOB", 0x01000000)
        try:
            with log_path.open("ab") as logf:
                p = subprocess.Popen(
                    [sys.executable, str(BASE / "standing_host_apply.py"), "--host", host],
                    cwd=str(BASE), env=env, stdin=subprocess.DEVNULL, stdout=logf, stderr=subprocess.STDOUT,
                    close_fds=True, creationflags=flags | breakaway,
                )
        except OSError:
            with log_path.open("ab") as logf:
                p = subprocess.Popen(
                    [sys.executable, str(BASE / "standing_host_apply.py"), "--host", host],
                    cwd=str(BASE), env=env, stdin=subprocess.DEVNULL, stdout=logf, stderr=subprocess.STDOUT,
                    close_fds=True, creationflags=flags,
                )
        log_line(f"spawned apply host={host} pid={p.pid}")
        return True
    except Exception as exc:
        log_line(f"spawn apply failed host={host} error={type(exc).__name__}: {exc}")
        return False


def tick_locked() -> list[str]:
    g = gate.compute_gate()
    state = gate.load_state()
    reported = state.setdefault("reported", {})
    events: list[str] = []

    pending = state.pop("pending_report", None)
    if pending:
        events.append(str(pending))

    if g["gate"] == "POLICY_INVALID" and not reported.get("policy_invalid"):
        reported["policy_invalid"] = True
        events.append("CMITP 常設授權停止：standing-authorization.json 缺失或無效，fail-closed，未執行任何宿主寫入，待 Owner。")
    elif g["gate"] == "LOCK_MISMATCH" and not reported.get("lock_mismatch"):
        reported["lock_mismatch"] = True
        events.append(
            "CMITP 常設授權停止：偵測到 lock digest 與已接受結案版不一致（內容變更），已自動回報 Owner。"
            f" accepted={g['accepted_lock_sha256']} current={g['lock_sha256']}；未執行任何宿主寫入。"
        )
    elif g["gate"] == "PROVIDER_CHANGED" and not reported.get("provider_changed"):
        reported["provider_changed"] = True
        events.append(
            "CMITP 常設授權停止：預設 provider 與已接受版不一致或宿主設定不可讀，已自動回報 Owner。"
            f" details={json.dumps(g['provider_issues'], ensure_ascii=False)}；未執行任何宿主寫入。"
        )
    elif g["gate"] == "BOTH_CONVERGED":
        if not reported.get("closure"):
            reported["closure"] = True
            hosts = state.get("hosts", {})
            events.append(
                "CMITP 真宿主綁定收斂完成：Hermes 與 Desktop 皆已套用已接受 lock 且 doctor 全綠；R-04/R-05 可關閉。"
                f" lock_sha256={g['lock_sha256']} hermes={json.dumps(hosts.get('hermes', {}), ensure_ascii=False)} desktop={json.dumps(hosts.get('desktop', {}), ensure_ascii=False)}"
            )
    elif g["gate"] in ("READY_HERMES", "READY_DESKTOP"):
        host = "hermes" if g["gate"] == "READY_HERMES" else "desktop"
        if state.get("applying") == host and g.get("applying") is None:
            state["applying"] = None
            state.pop("applying_since", None)
        if state.get("applying") != host:
            state["applying"] = host
            state["applying_since"] = time.time()
            if spawn_apply(host):
                if not reported.get(f"triggered_{host}"):
                    reported[f"triggered_{host}"] = True
                    events.append(
                        f"CMITP 常設授權：安靜窗口成立，已自動啟動 {host} 真宿主綁定（detached apply）。lock 相符（{g['lock_sha256'][:16]}…）、hermes_quiet={g['hermes_quiet']}、desktop_quiet={g['desktop_quiet']}；Owner 稍後收結果報告。"
                    )
            else:
                state["applying"] = None
                state.pop("applying_since", None)
                if not reported.get(f"spawn_failed_{host}"):
                    reported[f"spawn_failed_{host}"] = True
                    events.append(f"CMITP 常設授權：安靜窗口成立但 {host} apply 啟動失敗，已留待下次 tick 重試。")
    elif g["gate"] in ("HOLD_HERMES_APPLY_FAILED", "HOLD_DESKTOP_APPLY_FAILED"):
        host = "hermes" if "HERMES" in g["gate"] else "desktop"
        key = f"blocked_{host}"
        if not reported.get(key):
            reported[key] = True
            events.append(
                f"CMITP 常設授權：{host} 宿主綁定套用/驗證失敗，已停止後續步驟待 Owner。"
                f" detail={json.dumps(state.get('blocked', {}).get(host), ensure_ascii=False)}"
            )
    elif g["gate"] == "EXPIRY_DUE":
        if not reported.get("expiry"):
            reported["expiry"] = True
            events.append(
                "CMITP 常設授權到期呈報（R-04/R-05，3 天到期）：仍未等到安靜窗口，兩宿主尚未收斂。"
                f" 事件：Hermes quiet={g['hermes_quiet']}（active_entries={g['hermes_quiet_detail']['active_session_entries']}, newest_age_sec={g['hermes_quiet_detail']['newest_activity_age_sec']}），"
                f"Desktop quiet={g['desktop_quiet']}（codex_process_count={g['desktop_quiet_detail']['codex_process_count']}, loop_tail_count={g['desktop_quiet_detail']['loop_tail_process_count']}）；"
                f"expiry_at={g['expiry_at']} expiry_error={g.get('expiry_error')}。"
                " 選項：(A) 維持排隊續等安靜窗口；(B) 由 Owner 指定可施工窗口；(C) 調整/撤銷本常設授權。"
            )
    gate.write_state(state)
    return events


def main() -> int:
    with gate.state_lock():
        events = tick_locked()
    if events:
        sys.stdout.write("\n".join(events) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
