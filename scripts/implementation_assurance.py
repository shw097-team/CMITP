from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
PLUGIN_CACHE = Path.home() / ".codex" / "plugins" / "cache" / "aes-fullstack-v112-20261226"
AES = PLUGIN_CACHE / "aes" / "1.1.2" / "scripts" / "aes_cli.py"
CKRS = PLUGIN_CACHE / "ckrs" / "0.9.0" / "scripts" / "ckrs.py"
PA = PLUGIN_CACHE / "pa-ases-blueprint-compiler" / "0.6.1" / "scripts" / "pa_ases_cli.py"
OUT = ROOT / "report" / "r4" / "implementation" / "evidence" / "assurance-readback.json"
HOME_STR = str(Path.home())
HOME_POSIX = Path.home().as_posix()


ROOT_STR = str(ROOT)
ROOT_POSIX = ROOT.as_posix()


def mask_text(text: str) -> str:
    out = text.replace(HOME_STR, "$USER_HOME").replace(HOME_POSIX, "$USER_HOME")
    out = out.replace(ROOT_STR, "$WORKSPACE").replace(ROOT_POSIX, "$WORKSPACE")
    return out


def mask_obj(obj):
    if isinstance(obj, str):
        return mask_text(obj)
    if isinstance(obj, list):
        return [mask_obj(x) for x in obj]
    if isinstance(obj, dict):
        return {k: mask_obj(v) for k, v in obj.items()}
    return obj


def run(argv: list[str], timeout: int = 120) -> dict:
    proc = subprocess.run(
        [sys.executable, "-B", *argv],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        shell=False,
    )
    text = proc.stdout.strip()
    parsed = None
    try:
        parsed = json.loads(text)
    except Exception:
        parsed = None
    return {
        "argv": [mask_text(Path(argv[0]).name), *[mask_text(str(x)) for x in argv[1:]]],
        "exit_code": proc.returncode,
        "ok": (proc.returncode == 0) and (bool(parsed.get("ok")) if isinstance(parsed, dict) and "ok" in parsed else proc.returncode == 0),
        "stdout_sha256": hashlib.sha256(proc.stdout.encode("utf-8")).hexdigest(),
        "stderr_present": bool(proc.stderr.strip()),
        "json_keys": sorted(parsed.keys()) if isinstance(parsed, dict) else None,
        "summary": mask_obj(parsed) if isinstance(parsed, dict) and len(text) < 4000 else None,
    }


def main() -> int:
    out_ledger = ROOT / "report" / "r4" / "implementation" / "evidence" / "r4-ledger-validation-recheck.json"
    out_report = ROOT / "report" / "r4" / "implementation" / "evidence" / "r4-report-audit-recheck.json"
    results: list[dict] = []
    results.append(run([str(AES), "version"]))
    results.append(run([str(AES), "doctor", "--root", str(AES.parent.parent / "runtime"), "--ckrs-root", str(CKRS.parent.parent)]))
    results.append(run([str(PA), "bundle-info", "--bundle", str(ROOT / "report" / "r4" / "bundle")]))
    results.append(run([str(CKRS), "manifest-verify", "--manifest", str(ROOT / "run" / "delivery-manifest.json"), "--run-dir", str(ROOT / "run")]))
    results.append(run([str(CKRS), "manifest-verify", "--manifest", str(ROOT / "direct-revision" / "delivery-manifest.json"), "--run-dir", str(ROOT / "direct-revision")]))
    results.append(run([str(CKRS), "report-audit", "--report", str(ROOT / "report" / "r4" / "research-report.md"), "--brief-file", str(ROOT / "run" / "brief.json"), "--source-root", str(ROOT / "run" / "lanes"), "--strict-coverage", "--out", str(out_report)]))
    results.append(run([str(ROOT / "scripts" / "validate_r4_ledgers.py"), "--out", str(out_ledger)]))
    # Read-only R3 history diff check via git: R3 active bytes under run/, direct-revision/, AMBP/history, archive must be unchanged.
    git = subprocess.run(
        ["git", "diff", "--name-only", "HEAD", "--", "run", "direct-revision", "AMBP/history", "archive", "source"],
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60, shell=False,
    )
    changed_history = [x for x in git.stdout.splitlines() if x.strip()]
    results.append({
        "argv": ["git", "diff", "--name-only", "HEAD", "--", "run", "direct-revision", "AMBP/history", "archive", "source"],
        "exit_code": git.returncode,
        "ok": git.returncode == 0 and not changed_history,
        "changed_immutable_or_source_paths": changed_history,
        "note": "source/ is read-only per AGENTS.md; R3 history/archive/source must remain byte-unchanged.",
    })
    ok = all(r.get("ok") for r in results)
    evidence = {
        "schema_version": 1,
        "kind": "CMITPImplementationLocalAssuranceReadback",
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "toolchain": {"AES": "1.1.2", "CKRS": "0.9.0", "PA_Blueprint_Compiler": "0.6.1", "PA_FDE_Stack": "0.5.1"},
        "claim_scope": "LOCAL_STRUCTURAL_ASSURANCE_ONLY; TEST_ENV_ONLY; not formal J5 or external host attestation; not product RELEASED",
        "ok": ok,
        "checks": results,
        "limitations": [
            "AES/PA/CKRS local toolchain verification is structural and does not constitute a cryptographic Owner signature or external formal J5 attestation.",
            "Product release gate remains conjunctive and is recorded separately in release-gate.json.",
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(OUT), "ok": ok, "checks": [{"argv": r["argv"][:2], "ok": r["ok"], "exit": r["exit_code"]} for r in results]}, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
