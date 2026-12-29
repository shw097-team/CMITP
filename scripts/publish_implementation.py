from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
REPO_URL = os.environ.get("CMITP_PUBLISH_REPO_URL", "https://github.com/shw097-team/CMITP.git")


def sanitize_json(obj, token: str):
    raw = json.dumps(obj, ensure_ascii=False)
    if token:
        raw = raw.replace(token, "<REDACTED>")
    return json.loads(raw)


def sanitize(text: str, token: str) -> str:
    out = text
    if token:
        out = out.replace(token, "<REDACTED>")
    return out[:4000]


def run_git(args: list[str], env: dict[str, str], cwd: Path, timeout: int = 180) -> dict:
    proc = subprocess.run(
        ["git", *args], cwd=str(cwd), env=env, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=timeout, shell=False,
    )
    return {"exit_code": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--github-cred-file", type=Path, required=True)
    ap.add_argument("--report-out", type=Path, required=True)
    ap.add_argument("--skip-push", action="store_true", help="verify-only readback for an already pushed HEAD")
    args = ap.parse_args()
    token = args.github_cred_file.read_text(encoding="utf-8-sig").strip()
    env = os.environ.copy()
    env["CMITP_GIT_TOKEN"] = token
    env["GIT_TERMINAL_PROMPT"] = "0"
    # Credential helper reads the token from the child-process env; the value never enters argv or files.
    helper = '!f() { echo username=x-access-token; echo "password=$CMITP_GIT_TOKEN"; }; f'
    git_auth = ["-c", "credential.helper=", "-c", f"credential.helper={helper}"]

    status = run_git(["status", "--porcelain"], env, ROOT)
    clean = status["exit_code"] == 0 and not status["stdout"].strip()
    local_head = run_git(["rev-parse", "HEAD"], env, ROOT)["stdout"].strip()
    branch = run_git(["rev-parse", "--abbrev-ref", "HEAD"], env, ROOT)["stdout"].strip()
    readback: dict = {
        "schema_version": 1,
        "kind": "CMITPImplementationPublicationReadback",
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "claim_scope": "OWNER_AUTHORIZED_PUBLICATION_READBACK; credential value never recorded; public clone verification",
        "repository": REPO_URL,
        "branch": branch,
        "local_head_before": local_head,
        "working_tree_clean_before": clean,
    }
    push_exit = 0
    push_err = ""
    if not args.skip_push and not clean:
        readback["push"] = {"exit_code": None, "ok": False, "skipped": True, "error": "WORKING_TREE_DIRTY_BEFORE_PUSH"}
        readback["ok"] = False
        args.report_out.parent.mkdir(parents=True, exist_ok=True)
        args.report_out.write_text(json.dumps(sanitize_json(readback, token), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"out": str(args.report_out), "ok": False, "error": "WORKING_TREE_DIRTY_BEFORE_PUSH"}))
        return 1
    if not args.skip_push:
        push = run_git([*git_auth, "push", "origin", branch], env, ROOT, timeout=240)
        push_exit = push["exit_code"]
        push_err = sanitize(push["stderr"], token)
        readback["push"] = {"exit_code": push_exit, "ok": push_exit == 0, "stderr_sanitized": push_err}

    ls_remote = run_git(["ls-remote", "origin", f"refs/heads/{branch}"], env, ROOT, timeout=120)
    remote_head = (ls_remote["stdout"].split()[0] if ls_remote["exit_code"] == 0 and ls_remote["stdout"].strip() else None)
    readback["remote_head_after_push"] = remote_head
    readback["local_equals_remote"] = bool(remote_head and remote_head == local_head)

    tmp = Path(tempfile.mkdtemp(prefix="cmitp-pub-clone-"))
    clone_dir = tmp / "CMITP"
    try:
        clone = run_git([*git_auth, "clone", "--depth", "1", "--branch", branch, REPO_URL, str(clone_dir)], env, tmp, timeout=240)
        clone_ok = clone["exit_code"] == 0 and clone_dir.is_dir()
        readback["fresh_clone"] = {"ok": clone_ok, "stderr_sanitized": sanitize(clone["stderr"], token)}
        if clone_ok:
            clone_head = run_git(["rev-parse", "HEAD"], env, clone_dir)["stdout"].strip()
            readback["fresh_clone"]["head"] = clone_head
            readback["fresh_clone"]["head_matches_local"] = clone_head == local_head
            clone_status = run_git(["status", "--porcelain"], env, clone_dir)
            readback["fresh_clone"]["clean"] = clone_status["exit_code"] == 0 and not clone_status["stdout"].strip()
            # Rebuild lock in clone and verify reproducible (no diff).
            lock_build = subprocess.run(
                [sys.executable, "-B", str(clone_dir / "scripts" / "build_cmitp_lock.py")],
                cwd=str(clone_dir), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60, shell=False,
            )
            lock_diff = run_git(["diff", "--exit-code", "--", "CMITP/cmitp.lock.json"], env, clone_dir)
            readback["fresh_clone"]["lock_reproduces"] = lock_build.returncode == 0 and lock_diff["exit_code"] == 0
            # Verify manifest in clone.
            manifest = subprocess.run(
                [sys.executable, "-B", str(clone_dir / "scripts" / "build_release_manifest.py"), "verify"],
                cwd=str(clone_dir), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120, shell=False,
            )
            manifest_ok = manifest.returncode == 0
            manifest_summary = None
            try:
                manifest_summary = json.loads(manifest.stdout)
            except Exception:
                manifest_summary = {"raw_len": len(manifest.stdout)}
            readback["fresh_clone"]["manifest_verify"] = {
                "ok": manifest_ok,
                "summary": manifest_summary,
                "note": "Verification executed the clone's own scripts/build_release_manifest.py with cwd=clone_dir (VT-01 fix).",
            }
            # Run full CLI qualification inside the fresh clone.
            out_file = tmp / "clone-cli-qualification.json"
            test_rc = None
            test_timeout_error = None
            try:
                test_proc = subprocess.run(
                    [sys.executable, "-B", str(clone_dir / "CMITP" / "tests" / "qualification" / "test_cmitp_cli.py"), "--out", str(out_file)],
                    cwd=str(clone_dir), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600, shell=False,
                )
                test_rc = test_proc.returncode
            except subprocess.TimeoutExpired:
                test_timeout_error = "CLONE_CLI_QUALIFICATION_TIMEOUT_600S"
            test_summary = None
            if out_file.is_file():
                tj = json.loads(out_file.read_text(encoding="utf-8"))
                test_summary = {"ok": tj.get("ok"), "passed": tj.get("passed"), "failed": tj.get("failed"), "case_count": tj.get("case_count")}
            readback["fresh_clone"]["cli_qualification_in_clone"] = {"exit_code": test_rc, "timeout_error": test_timeout_error, "summary": test_summary}
            readback["fresh_clone"]["ok"] = bool(
                clone_head == local_head
                and readback["fresh_clone"]["clean"]
                and readback["fresh_clone"]["lock_reproduces"]
                and manifest_ok
                and test_rc == 0
                and test_summary and test_summary.get("ok") is True and test_summary.get("passed") == test_summary.get("case_count") and test_summary.get("failed") == 0
            )
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    readback["ok"] = bool(
        readback.get("working_tree_clean_before") is True
        and readback.get("fresh_clone", {}).get("ok") is True
        and readback.get("local_equals_remote") is True
        and (readback.get("push", {}).get("ok") is True if not args.skip_push else True)
    )
    args.report_out.parent.mkdir(parents=True, exist_ok=True)
    args.report_out.write_text(json.dumps(readback, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "out": str(args.report_out),
        "ok": readback["ok"],
        "local_head": local_head,
        "remote_head": remote_head,
        "push_exit": push_exit,
        "fresh_clone": readback.get("fresh_clone"),
    }, ensure_ascii=False, indent=2))
    return 0 if readback["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
