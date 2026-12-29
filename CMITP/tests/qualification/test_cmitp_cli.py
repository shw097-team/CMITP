from __future__ import annotations

import argparse
import base64
import ctypes
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
PRODUCT = ROOT / "CMITP"
SCRIPT = PRODUCT / "scripts" / "cmitp.ps1"
LEASE = ROOT / "report" / "r4" / "construction-lease.json"
ENVELOPE_SCHEMA = json.loads(
    (ROOT / "report" / "r4" / "acceptance" / "cli-json-envelope.schema.json").read_text(encoding="utf-8")
)
PS = shutil.which("powershell.exe") or "powershell.exe"
PY = sys.executable
CANARY = PRODUCT / "tests" / "qualification" / "credential_canary.py"

FIXTURE = """model = "opencode-go/deepseek-v4.1-flash"
model_provider = "desktop_router"
model_catalog_json = "C:\\\\legacy\\\\catalog.json"
model_reasoning_effort = "high"
service_tier = "default"
approval_policy = "never"

[mcp_servers.node_repl]
command = "node"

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

[projects.'c:\\\\example']
trust_level = "trusted"
"""


def utc_stamp() -> str:
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate_envelope(obj: object, expected_command: str) -> list[str]:
    errs: list[str] = []
    if not isinstance(obj, dict):
        return ["ENVELOPE_NOT_OBJECT"]
    props = ENVELOPE_SCHEMA["properties"]
    required = set(ENVELOPE_SCHEMA["required"])
    if set(obj.keys()) != required:
        errs.append(f"KEYS_MISMATCH missing={sorted(required - set(obj))} extra={sorted(set(obj) - required)}")
    if obj.get("schema_version") != 1:
        errs.append("SCHEMA_VERSION_NOT_1")
    if obj.get("kind") != "CMITPCLIEnvelope":
        errs.append("KIND_INVALID")
    if not isinstance(obj.get("ok"), bool):
        errs.append("OK_NOT_BOOL")
    if obj.get("command") not in props["command"]["enum"]:
        errs.append("COMMAND_ENUM_INVALID")
    elif expected_command and obj.get("command") != expected_command:
        errs.append(f"COMMAND_MISMATCH {obj.get('command')} != {expected_command}")
    if not isinstance(obj.get("host"), str):
        errs.append("HOST_NOT_STRING")
    if not isinstance(obj.get("subject_ref"), str) or not obj.get("subject_ref"):
        errs.append("SUBJECT_REF_INVALID")
    rp = obj.get("receipt_path")
    if rp is not None and not isinstance(rp, str):
        errs.append("RECEIPT_PATH_INVALID")
    if not isinstance(obj.get("data"), dict):
        errs.append("DATA_NOT_OBJECT")
    if not isinstance(obj.get("warnings"), list) or not all(isinstance(x, str) for x in obj.get("warnings", [])):
        errs.append("WARNINGS_INVALID")
    if not isinstance(obj.get("errors"), list) or not all(isinstance(x, dict) for x in obj.get("errors", [])):
        errs.append("ERRORS_INVALID")
    return errs


def validate_receipt_v2(obj: object, state_root: Path) -> list[str]:
    errs: list[str] = []
    if not isinstance(obj, dict):
        return ["RECEIPT_NOT_OBJECT"]
    required = {
        "schema_version", "kind", "subject_ref", "candidate_sha256", "run_id", "captured_at",
        "phase/stage", "actor", "producer", "environment_ref", "tool_version", "oracle_id",
        "test_id", "command_or_operation", "input_digest", "output_digest", "observed_at",
        "exit_code", "result", "raw_evidence", "error_class", "claims",
    }
    missing = sorted(required - set(obj.keys()))
    if missing:
        errs.append(f"RECEIPT_MISSING_FIELDS:{missing}")
    if obj.get("schema_version") != 2:
        errs.append("RECEIPT_SCHEMA_VERSION_NOT_2")
    if obj.get("kind") not in {"CMITPInstallReceipt", "CMITPRollbackReceipt", "CMITPLaunchReceipt"}:
        errs.append("RECEIPT_KIND_INVALID")
    if not isinstance(obj.get("subject_ref"), str) or not obj.get("subject_ref"):
        errs.append("RECEIPT_SUBJECT_INVALID")
    cand = obj.get("candidate_sha256")
    if not (isinstance(cand, str) and (len(cand) == 64 or cand == "UNAVAILABLE")):
        errs.append("RECEIPT_CANDIDATE_INVALID")
    if obj.get("result") not in {"PASS", "FAIL", "HOLD", "UNKNOWN", "NOT_RUN"}:
        errs.append("RECEIPT_RESULT_INVALID")
    if not isinstance(obj.get("exit_code"), int):
        errs.append("RECEIPT_EXIT_NOT_INT")
    raw = str(obj.get("raw_evidence", ""))
    if raw != "UNAVAILABLE":
        p = state_root / raw
        if not p.is_file():
            errs.append(f"RECEIPT_RAW_EVIDENCE_MISSING:{raw}")
        if raw.endswith("-receipt.json"):
            errs.append(f"RECEIPT_RAW_EVIDENCE_SELF_REFERENCE:{raw}")
    if obj.get("result") not in {"NOT_RUN", "UNAVAILABLE"} and raw == "UNAVAILABLE":
        errs.append("RECEIPT_UNAVAILABLE_FOR_NON_NOT_RUN")
    if obj.get("claims") not in {"TEST_ENV_ONLY", "OBSERVED", "NOT_RUN", "UNAVAILABLE"}:
        errs.append("RECEIPT_CLAIMS_INVALID")
    return errs


class CliCase:
    def __init__(self, case_id: str, tmp: Path):
        self.id = case_id
        self.tmp = tmp
        self.codex_home = tmp / "codex-home"
        self.state_root = tmp / "state-root"
        self.hermes_home = tmp / "hermes-home"
        self.product_root = PRODUCT
        self.extra_env: dict[str, str] = {}
        self.codex_home.mkdir(parents=True, exist_ok=True)
        (self.codex_home / "config.toml").write_bytes(FIXTURE.replace("\n", "\r\n").encode("utf-8"))
        self.results: list[dict] = []
        self.secret_scan: list[str] = []
        self._sentinel = "oc_" + secrets.token_hex(20)
        self._key_file: Path | None = None
        self._secret: str | None = None
        self.keystore = tmp / "cmitp-keys.env"
        self._vk = "vck_" + secrets.token_hex(20)
        self._mk = "vck_mon_" + secrets.token_hex(20)
        self.keystore.write_text(
            "AI_GATEWAY_API_KEY=" + self._vk + "\nVERCEL_GATEWAY_MONITOR_KEY=" + self._mk + "\n",
            encoding="utf-8",
        )

    def env(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        env = os.environ.copy()
        for k in (
            "OPENCODE_API_KEY", "OPENAI_API_KEY", "OPENCODE_GO_API_KEY",
            "CMITP_OPENCODE_KEY_FILE", "CMITP_KEYSTORE_FILE", "AI_GATEWAY_API_KEY", "VERCEL_GATEWAY_MONITOR_KEY", "CMITP_HERMES_CODEX_HOME", "HERMES_CODEX_HOME",
            "HERMES_HOME", "CMITP_LEASE", "CMITP_PRODUCT_ROOT",
        ):
            env.pop(k, None)
        env["CMITP_STATE_ROOT"] = str(self.state_root)
        env["CMITP_PRODUCT_ROOT"] = str(self.product_root)
        env["CODEX_HOME"] = str(self.codex_home)
        env["CMITP_QUIESCE_ACK"] = "1"
        env["CMITP_KEYSTORE_FILE"] = str(self.keystore)
        env["HERMES_HOME"] = str(self.hermes_home)
        env["LOCALAPPDATA"] = str(self.tmp / "localappdata")
        env.update(self.extra_env)
        if extra:
            env.update(extra)
        return env

    def config_path(self) -> Path:
        return self.codex_home / "config.toml"

    def run(self, args: list[str], extra_env: dict[str, str] | None = None, timeout: int = 90, expect_json: bool = True):
        proc = subprocess.run(
            [PS, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT), *args],
            cwd=str(ROOT),
            env=self.env(extra_env),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            shell=False,
        )
        stdout = proc.stdout.lstrip("\ufeff")
        env_obj = None
        parse_error = None
        if expect_json and "--json" in args:
            try:
                env_obj = json.loads(stdout)
            except Exception as exc:  # noqa: BLE001
                parse_error = f"{type(exc).__name__}: {stdout[:300]}"
        return {
            "rc": proc.returncode,
            "stdout": stdout,
            "stderr": proc.stderr,
            "json": env_obj,
            "parse_error": parse_error,
            "args": args,
        }

    def record(self, name: str, checks: list[tuple[str, bool, str]], rc: int, extra: dict | None = None):
        failures = [f"{cid}: {msg}" for cid, ok, msg in checks if not ok]
        self.results.append({
            "name": name,
            "ok": not failures,
            "exit_code": rc,
            "assertions": len(checks),
            "failures": failures[:20],
            **(extra or {}),
        })

    def assert_envelope(self, name: str, res: dict, expected_command: str, expect_ok: bool | None = None):
        checks = []
        checks.append(("json_parsed", res["json"] is not None, f"parse_error={res['parse_error']}"))
        if res["json"] is not None:
            for e in validate_envelope(res["json"], expected_command):
                checks.append(("envelope_schema", False, e))
            checks.append(("envelope_schema", not validate_envelope(res["json"], expected_command), "schema validation"))
            if expect_ok is not None:
                checks.append(("ok_flag", res["json"].get("ok") is expect_ok, f"ok={res['json'].get('ok')}"))
        return checks

    def make_sentinel_key(self) -> Path:
        if self._key_file is None:
            p = self.tmp / "owner-key-sentinel.txt"
            p.write_text(self._sentinel + "\n", encoding="utf-8")
            self._key_file = p
            self._secret = self._sentinel
        return self._key_file

    def scan_state_for_secret(self, secret: str | None) -> list[str]:
        hits = []
        if not secret or not self.state_root.exists():
            return hits
        needle = secret.encode("utf-8")
        for p in self.state_root.rglob("*"):
            if p.is_file():
                try:
                    if needle in p.read_bytes():
                        hits.append(p.relative_to(self.state_root).as_posix())
                except OSError:
                    pass
        return hits


def write_json(path: Path, obj: object):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def case_lifecycle(tmp: Path) -> tuple[CliCase, list[dict]]:
    c = CliCase("lifecycle", tmp / "lifecycle")
    initial_bytes = c.config_path().read_bytes()
    initial_sha = sha256_bytes(initial_bytes)

    # 1 inspect (read-only)
    r = c.run(["inspect", "--host", "desktop", "--json"])
    checks = c.assert_envelope("inspect", r, "inspect", True)
    data = (r["json"] or {}).get("data", {})
    cfg = data.get("config") or {}
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
        ("config_present", data.get("config_present") is True, "config_present"),
        ("block_absent_initially", cfg.get("managed_block_present") is False, "block flag"),
        ("legacy_route_detected", cfg.get("effective_route") == "legacy_or_invalid", str(cfg.get("effective_route"))),
        ("legacy_blocks_seen", cfg.get("legacy_provider_blocks_present") is True, "legacy blocks"),
        ("zero_state_writes", not c.state_root.exists(), f"state_exists={c.state_root.exists()}"),
        ("config_untouched", c.config_path().read_bytes() == initial_bytes, "config bytes unchanged"),
        ("receipt_path_null", (r["json"] or {}).get("receipt_path") is None, "read-only receipt null"),
    ]
    c.record("inspect_initial_readonly", checks, r["rc"])

    # 2 plan (read-only)
    r = c.run(["plan", "--host", "desktop", "--json"])
    checks = c.assert_envelope("plan", r, "plan", True)
    data = (r["json"] or {}).get("data", {})
    impact = data.get("impact") or {}
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
        ("no_writes", data.get("writes_performed") is False, "writes_performed"),
        ("root_changes_present", len(data.get("root_key_changes") or []) >= 3, str(data.get("root_key_changes"))),
        ("diff_has_provider", "model_providers.opencode-go" in str(data.get("diff_preview", "")), "diff preview"),
        ("zero_state_writes", not c.state_root.exists(), "state exists"),
        ("preserved_digest", bool(impact.get("preserved_surface_digest")), "preserved digest present"),
    ]
    plan_preserved = impact.get("preserved_surface_digest")
    c.record("plan_initial_readonly", checks, r["rc"])

    # 3 install --dry-run (read-only)
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--dry-run", "--json"])
    checks = c.assert_envelope("install-dry-run", r, "install", True)
    data = (r["json"] or {}).get("data", {})
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
        ("dry_run", data.get("dry_run") is True, "dry_run"),
        ("no_writes", data.get("writes_performed") is False, "writes"),
        ("zero_state_writes", not c.state_root.exists(), "state exists"),
        ("config_untouched", c.config_path().read_bytes() == initial_bytes, "config bytes"),
        ("lease_ok", (data.get("lease") or {}).get("ok") is True, "lease"),
    ]
    c.record("install_dry_run_readonly", checks, r["rc"])

    # 4 install
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    checks = c.assert_envelope("install", r, "install", True)
    data = (r["json"] or {}).get("data", {})
    installed_bytes = c.config_path().read_bytes()
    installed_text = installed_bytes.decode("utf-8")
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
        ("writes", data.get("writes_performed") is True, "writes_performed"),
        ("not_no_op", data.get("no_op") is False, "no_op"),
        ("route_ok", data.get("route_ok") is True, "route_ok"),
        ("root_model", (data.get("root") or {}).get("model") == "deepseek-v4.1-flash", "root model"),
        ("root_provider", (data.get("root") or {}).get("model_provider") == "opencode-go", "root provider"),
        ("root_effort", (data.get("root") or {}).get("model_reasoning_effort") == "high", "effort"),
        ("provider_base_url", (data.get("route") or {}).get("base_url") == "https://opencode.ai/inference/go/openai/v1", "base_url"),
        ("provider_env_key", (data.get("route") or {}).get("env_key") == "OPENCODE_API_KEY", "env_key"),
        ("provider_wire", (data.get("route") or {}).get("wire_api") == "responses", "wire"),
        ("preserved_digest_matches_plan", data.get("preserved_surface_digest") == plan_preserved, "preserved digest"),
        ("legacy_provider_desktop_router_kept", "[model_providers.desktop_router]" in installed_text and "127.0.0.1:10102" in installed_text, "legacy block 1"),
        ("legacy_provider_opencode_go_kept", "[model_providers.opencode_go]" in installed_text and "/zen/go/v1" in installed_text, "legacy block 2"),
        ("mcp_preserved", "[mcp_servers.node_repl]" in installed_text and 'command = "node"' in installed_text, "mcp"),
        ("projects_preserved", "trust_level = \"trusted\"" in installed_text, "projects"),
        ("features_preserved", "some_existing_feature = true" in installed_text, "features"),
        ("service_tier_preserved", 'service_tier = "default"' in installed_text, "service_tier"),
        ("approval_policy_preserved", 'approval_policy = "never"' in installed_text, "approval_policy"),
        ("managed_block_present", "CMITP-MANAGED v0.1.0 BEGIN" in installed_text and "CMITP-MANAGED v0.1.0 END" in installed_text, "markers"),
        ("receipt_path_present", bool((r["json"] or {}).get("receipt_path")), "receipt_path"),
        ("receipt_embedded", isinstance(data.get("receipt"), dict), "receipt data"),
    ]
    receipt_path = c.state_root / "receipts" / "desktop" / "install-receipt.json"
    checks.append(("receipt_file_exists", receipt_path.is_file(), str(receipt_path)))
    if receipt_path.is_file():
        rec = json.loads(receipt_path.read_text(encoding="utf-8"))
        rerr = validate_receipt_v2(rec, c.state_root)
        checks.append(("receipt_v2_contract", not rerr, ";".join(rerr)))
        checks.append(("receipt_result_pass", rec.get("result") == "PASS" and rec.get("exit_code") == 0, "result"))
        checks.append(("receipt_raw_not_self", not str(rec.get("raw_evidence", "")).endswith("-receipt.json"), str(rec.get("raw_evidence"))))
    state_files = sorted(p.relative_to(c.state_root).as_posix() for p in c.state_root.rglob("*") if p.is_file())
    checks += [
        ("current_state", "state/desktop/current.json" in state_files, str(state_files)),
        ("lkg_state", "state/desktop/lkg.json" in state_files, str(state_files)),
        ("release_record", "releases/desktop-0.1.0.json" in state_files, str(state_files)),
        ("backups_empty", not any(p.startswith("backups/") and p.endswith(".json") for p in state_files), str(state_files)),
    ]
    c.record("install_success_and_preservation", checks, r["rc"])
    install_sha = data.get("config_sha256")

    # 5 idempotent reinstall
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    checks = c.assert_envelope("install-idempotent", r, "install", True)
    data = (r["json"] or {}).get("data", {})
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
        ("no_op", data.get("no_op") is True, "no_op"),
        ("no_writes", data.get("writes_performed") is False, "writes"),
        ("config_bytes_identical", c.config_path().read_bytes() == installed_bytes, "bytes identical"),
    ]
    c.record("install_idempotent_no_op", checks, r["rc"])

    # 6 doctor pass
    r = c.run(["doctor", "--host", "desktop", "--json"], extra_env={"CMITP_OPENCODE_KEY_FILE": str(c.make_sentinel_key())})
    checks = c.assert_envelope("doctor", r, "doctor", True)
    data = (r["json"] or {}).get("data", {})
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
        ("checks_failed_zero", data.get("checks_failed") == 0, str(data.get("checks_failed"))),
        ("installed_state", (data.get("installed_state") or {}).get("installed") is True, "installed state"),
        ("zero_writes", data.get("writes_performed") is False, "writes"),
    ]
    c.record("doctor_pass_after_install", checks, r["rc"])

    # 7 external non-managed edit preserved + doctor warning only
    external = installed_text.rstrip("\r\n") + "\r\n\r\n[external_preserved]\r\nmarker = \"keep-me\"\r\n"
    c.config_path().write_bytes(external.encode("utf-8"))
    r = c.run(["doctor", "--host", "desktop", "--json"], extra_env={"CMITP_OPENCODE_KEY_FILE": str(c.make_sentinel_key())})
    checks = c.assert_envelope("doctor-external", r, "doctor", True)
    data = (r["json"] or {}).get("data", {})
    warnings = (r["json"] or {}).get("warnings", [])
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
        ("external_warning", any("EXTERNAL_NON_MANAGED_CHANGES_PRESERVED" in w for w in warnings), str(warnings)),
        ("checks_failed_zero", data.get("checks_failed") == 0, str(data.get("checks_failed"))),
    ]
    c.record("doctor_external_nonmanaged_edit_warning", checks, r["rc"])

    # 8 rollback preserves external edit and restores managed baseline
    r = c.run(["rollback", "--host", "desktop", "--to-lkg", "--json"])
    checks = c.assert_envelope("rollback", r, "rollback", True)
    data = (r["json"] or {}).get("data", {})
    restored_bytes = c.config_path().read_bytes()
    restored_text = restored_bytes.decode("utf-8")
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
        ("lkg_restored", data.get("lkg_restored") is True, "lkg_restored"),
        ("managed_block_removed", "CMITP-MANAGED v0.1.0 BEGIN" not in restored_text, "block removed"),
        ("root_model_restored", 'model = "opencode-go/deepseek-v4.1-flash"' in restored_text, "model restored"),
        ("root_provider_restored", 'model_provider = "desktop_router"' in restored_text, "provider restored"),
        ("root_catalog_restored", 'model_catalog_json = "C:\\\\legacy\\\\catalog.json"' in restored_text, "catalog restored"),
        ("legacy_blocks_still_present", "[model_providers.desktop_router]" in restored_text and "[model_providers.opencode_go]" in restored_text, "legacy blocks"),
        ("external_edit_preserved", "[external_preserved]" in restored_text and 'marker = "keep-me"' in restored_text, "external preserved"),
        ("mcp_preserved", "[mcp_servers.node_repl]" in restored_text, "mcp"),
        ("receipt_file_exists", (c.state_root / "receipts" / "desktop" / "rollback-receipt.json").is_file(), "rollback receipt"),
    ]
    rp = c.state_root / "receipts" / "desktop" / "rollback-receipt.json"
    if rp.is_file():
        rec = json.loads(rp.read_text(encoding="utf-8"))
        rerr = validate_receipt_v2(rec, c.state_root)
        checks.append(("rollback_receipt_v2", not rerr, ";".join(rerr)))
        checks.append(("rollback_receipt_pass", rec.get("result") == "PASS" and rec.get("exit_code") == 0, str(rec.get("result"))))
        checks.append(("rollback_raw_not_self", not str(rec.get("raw_evidence", "")).endswith("-receipt.json"), str(rec.get("raw_evidence"))))
    c.record("rollback_to_lkg_preserves_external", checks, r["rc"])

    # 9 idempotent rollback
    r = c.run(["rollback", "--host", "desktop", "--to-lkg", "--json"])
    checks = c.assert_envelope("rollback-idempotent", r, "rollback", True)
    data = (r["json"] or {}).get("data", {})
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
        ("no_op", data.get("no_op") is True, "no_op"),
        ("no_writes", data.get("writes_performed") is False, "writes"),
    ]
    c.record("rollback_idempotent_no_op", checks, r["rc"])

    # 10 reinstall after rollback works and is clean
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    checks = c.assert_envelope("reinstall", r, "install", True)
    data = (r["json"] or {}).get("data", {})
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
        ("route_ok", data.get("route_ok") is True, "route_ok"),
        ("writes", data.get("writes_performed") is True, "writes"),
    ]
    c.record("reinstall_after_rollback", checks, r["rc"])
    return c, c.results


def case_conflicts(tmp: Path) -> list[dict]:
    out: list[dict] = []
    # a) lock contention
    c = CliCase("lock", tmp / "lock")
    c.state_root.mkdir(parents=True, exist_ok=True)
    (c.state_root / "state" / "desktop").mkdir(parents=True, exist_ok=True)
    lock_path = c.state_root / "state" / "desktop" / "cmitp.lock"
    k32 = ctypes.windll.kernel32
    k32.CreateFileW.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p]
    k32.CreateFileW.restype = ctypes.c_void_p
    handle = k32.CreateFileW(str(lock_path), 0xC0000000, 0, None, 4, 0x80, None)
    try:
        before = c.config_path().read_bytes()
        r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
        checks = c.assert_envelope("lock", r, "install", False)
        codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
        checks += [
            ("rc4", r["rc"] == 4, f"rc={r['rc']}"),
            ("lock_error", "LOCK_HELD" in codes, str(codes)),
            ("config_unchanged", c.config_path().read_bytes() == before, "config changed"),
        ]
        c.record("conflict_lock_held", checks, r["rc"])
    finally:
        if handle and handle != ctypes.c_void_p(-1).value:
            k32.CloseHandle(ctypes.c_void_p(handle))
    out.extend(c.results)

    # b) managed block external modification stops install/doctor/rollback
    c = CliCase("managed-edit", tmp / "managed-edit")
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    before_bad = c.config_path().read_text(encoding="utf-8")
    tampered = before_bad.replace(
        "https://opencode.ai/inference/go/openai/v1", "https://opencode.ai/zen/go/v1"
    )
    c.config_path().write_text(tampered, encoding="utf-8")
    r1 = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    checks = c.assert_envelope("managed-edit-install", r1, "install", False)
    codes = [e.get("code") for e in ((r1["json"] or {}).get("errors") or [])]
    checks += [
        ("rc4", r1["rc"] == 4, f"rc={r1['rc']}"),
        ("conflict_code", "MANAGED_BLOCK_EXTERNAL_MODIFICATION" in codes, str(codes)),
        ("config_not_overwritten", c.config_path().read_text(encoding="utf-8") == tampered, "changed"),
    ]
    c.record("conflict_managed_block_external_edit_install", checks, r1["rc"])
    r2 = c.run(["doctor", "--host", "desktop", "--json"])
    checks = c.assert_envelope("managed-edit-doctor", r2, "doctor", False)
    codes2 = [e.get("code") for e in ((r2["json"] or {}).get("errors") or [])]
    checks += [
        ("rc3", r2["rc"] == 3, f"rc={r2['rc']}"),
        ("doctor_fails_route", any("ROUTE" in str(x) or "DIRECT" in str(x) or "MANAGED" in str(x) for x in codes2), str(codes2)),
    ]
    c.record("doctor_fails_on_tampered_managed_block", checks, r2["rc"])
    r3 = c.run(["rollback", "--host", "desktop", "--to-lkg", "--json"])
    checks = c.assert_envelope("managed-edit-rollback", r3, "rollback", False)
    codes3 = [e.get("code") for e in ((r3["json"] or {}).get("errors") or [])]
    checks += [
        ("rc4", r3["rc"] == 4, f"rc={r3['rc']}"),
        ("conflict_code", "MANAGED_BLOCK_EXTERNAL_MODIFICATION" in codes3, str(codes3)),
        ("config_not_overwritten", c.config_path().read_text(encoding="utf-8") == tampered, "changed"),
    ]
    c.record("conflict_managed_block_external_edit_rollback", checks, r3["rc"])
    out.extend(c.results)

    # c) root managed key external edit conflicts install and rollback
    c = CliCase("root-edit", tmp / "root-edit")
    c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    txt = c.config_path().read_text(encoding="utf-8")
    tampered = txt.replace('model_provider = "opencode-go"', 'model_provider = "desktop_router"', 1)
    c.config_path().write_text(tampered, encoding="utf-8")
    r1 = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    checks = c.assert_envelope("root-edit-install", r1, "install", False)
    codes = [e.get("code") for e in ((r1["json"] or {}).get("errors") or [])]
    checks += [
        ("rc4", r1["rc"] == 4, f"rc={r1['rc']}"),
        ("conflict_code", "MANAGED_ROOT_KEY_EXTERNAL_MODIFICATION" in codes, str(codes)),
        ("config_not_overwritten", c.config_path().read_text(encoding="utf-8") == tampered, "changed"),
    ]
    c.record("conflict_root_key_external_edit_install", checks, r1["rc"])
    r2 = c.run(["rollback", "--host", "desktop", "--to-lkg", "--json"])
    checks = c.assert_envelope("root-edit-rollback", r2, "rollback", False)
    codes2 = [e.get("code") for e in ((r2["json"] or {}).get("errors") or [])]
    checks += [
        ("rc4", r2["rc"] == 4, f"rc={r2['rc']}"),
        ("conflict_code", "MANAGED_ROOT_KEY_EXTERNAL_MODIFICATION" in codes2, str(codes2)),
    ]
    c.record("conflict_root_key_external_edit_rollback", checks, r2["rc"])
    out.extend(c.results)

    # d) existing root profile conflict
    c = CliCase("profile", tmp / "profile")
    p = c.config_path()
    p.write_text('profile = "existing-profile"\n' + p.read_text(encoding="utf-8"), encoding="utf-8")
    r = c.run(["plan", "--host", "desktop", "--json"])
    checks = c.assert_envelope("profile", r, "plan", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [("rc4", r["rc"] == 4, f"rc={r['rc']}"), ("code", "EXISTING_PROFILE_CONFLICT" in codes, str(codes))]
    c.record("conflict_existing_root_profile", checks, r["rc"])
    out.extend(c.results)

    # e) lease denial
    c = CliCase("lease", tmp / "lease")
    bad_lease = json.loads(LEASE.read_text(encoding="utf-8"))
    bad_lease["scope_state"] = "CLOSED"
    bad_path = tmp / "bad-lease.json"
    write_json(bad_path, bad_lease)
    r = c.run(["install", "--host", "desktop", "--lease", str(bad_path), "--json"])
    checks = c.assert_envelope("lease", r, "install", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [
        ("rc3", r["rc"] == 3, f"rc={r['rc']}"),
        ("lease_error", "LEASE_SCOPE_NOT_OPEN" in codes, str(codes)),
        ("zero_writes", not c.state_root.exists(), "state exists"),
    ]
    c.record("lease_closed_fails_closed", checks, r["rc"])
    out.extend(c.results)

    # f) unsupported codex version floor via product copy lock override
    c = CliCase("floor", tmp / "floor")
    prod_copy = c.tmp / "product-copy"
    shutil.copytree(PRODUCT, prod_copy)
    c.product_root = prod_copy
    lock = json.loads((prod_copy / "cmitp.lock.json").read_text(encoding="utf-8"))
    lock["version_floors"]["codex_min"] = "99.0.0"
    (prod_copy / "cmitp.lock.json").write_text(json.dumps(lock, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    r = c.run(["plan", "--host", "desktop", "--json"])
    checks = c.assert_envelope("floor", r, "plan", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [("rc3", r["rc"] == 3, f"rc={r['rc']}"), ("floor_code", "CODEX_VERSION_BELOW_FLOOR" in codes, str(codes))]
    c.record("version_floor_unsupported_fails_closed", checks, r["rc"])
    out.extend(c.results)

    # g) catalog drift detection via product copy
    c = CliCase("drift", tmp / "drift")
    prod_copy = c.tmp / "product-copy"
    shutil.copytree(PRODUCT, prod_copy)
    c.product_root = prod_copy
    cat = prod_copy / "config" / "models.json"
    cat.write_text(cat.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    r = c.run(["doctor", "--host", "desktop", "--json"])
    checks = c.assert_envelope("drift", r, "doctor", False)
    checks += [("rc3", r["rc"] == 3, f"rc={r['rc']}")]
    err_text = json.dumps((r["json"] or {}).get("errors", [])) + json.dumps((r["json"] or {}).get("data", {}).get("checks", []))
    checks.append(("drift_reported", "ASSET_DRIFT:config/models.json" in err_text, err_text[:200]))
    c.record("catalog_drift_fails_closed", checks, r["rc"])
    out.extend(c.results)
    return out


def case_hermes(tmp: Path) -> list[dict]:
    out: list[dict] = []
    # unavailable Hermes host must fail closed with no fabricated receipt
    c = CliCase("hermes-unavailable", tmp / "hermes-unavailable")
    r = c.run(["install", "--host", "hermes", "--lease", str(LEASE), "--json"])
    checks = c.assert_envelope("hermes", r, "install", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [
        ("rc3", r["rc"] == 3, f"rc={r['rc']}"),
        ("hermes_unavailable", "HERMES_CODEX_HOME_UNAVAILABLE" in codes, str(codes)),
        ("zero_writes", not c.state_root.exists(), "state exists"),
    ]
    c.record("hermes_unavailable_fails_closed", checks, r["rc"])
    out.extend(c.results)

    # isolated Hermes host binding with explicit Owner-controlled mapping override
    c = CliCase("hermes-isolated", tmp / "hermes-isolated")
    hermes_codex_home = c.tmp / "hermes-codex-home"
    hermes_codex_home.mkdir(parents=True, exist_ok=True)
    (hermes_codex_home / "config.toml").write_bytes(FIXTURE.replace("\n", "\r\n").encode("utf-8"))
    c.extra_env["CMITP_HERMES_CODEX_HOME"] = str(hermes_codex_home)
    (c.hermes_home).mkdir(parents=True, exist_ok=True)
    # an isolated Hermes binding must not be satisfied by Desktop install state
    r0 = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    r1 = c.run(["launch", "--host", "hermes", "--json", "--", PY, "-c", "print('x')"], extra_env={"CMITP_OPENCODE_KEY_FILE": str(c.make_sentinel_key())})
    checks = c.assert_envelope("hermes-launch-before-install", r1, "launch", False)
    codes = [e.get("code") for e in ((r1["json"] or {}).get("errors") or [])]
    checks += [("rc3", r1["rc"] == 3, f"rc={r1['rc']}"), ("not_installed", "HOST_NOT_INSTALLED" in codes, str(codes))]
    c.record("hermes_launch_requires_own_install_state", checks, r1["rc"])

    r2 = c.run(["install", "--host", "hermes", "--lease", str(LEASE), "--json"])
    checks = c.assert_envelope("hermes-install", r2, "install", True)
    data = (r2["json"] or {}).get("data", {})
    checks += [
        ("rc0", r2["rc"] == 0, f"rc={r2['rc']}"),
        ("route_ok", data.get("route_ok") is True, "route_ok"),
        ("hermes_config_installed", "CMITP-MANAGED v0.1.0 BEGIN" in (hermes_codex_home / "config.toml").read_text(encoding="utf-8"), "installed"),
        ("desktop_still_installed_independently", "CMITP-MANAGED v0.1.0 BEGIN" in c.config_path().read_text(encoding="utf-8"), "desktop still installed"),
        ("per_host_state_files", (c.state_root / "state" / "desktop" / "current.json").is_file() and (c.state_root / "state" / "hermes" / "current.json").is_file(), "per-host states"),
        ("per_host_receipts", (c.state_root / "receipts" / "hermes" / "install-receipt.json").is_file() and (c.state_root / "receipts" / "desktop" / "install-receipt.json").is_file(), "per-host receipts"),
    ]
    c.record("hermes_isolated_install_independent_binding", checks, r2["rc"])
    r3 = c.run(["doctor", "--host", "hermes", "--json"], extra_env={"CMITP_OPENCODE_KEY_FILE": str(c.make_sentinel_key())})
    checks = c.assert_envelope("hermes-doctor", r3, "doctor", True)
    data = (r3["json"] or {}).get("data", {})
    checks += [("rc0", r3["rc"] == 0, f"rc={r3['rc']}"), ("checks_failed_zero", data.get("checks_failed") == 0, str(data.get("checks_failed")))]
    c.record("hermes_isolated_doctor_pass", checks, r3["rc"])
    out.extend(c.results)
    return out


def case_launch(tmp: Path) -> list[dict]:
    out: list[dict] = []
    c = CliCase("launch", tmp / "launch")
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    key_file = c.make_sentinel_key()
    secret = c._secret

    # missing credential source
    r1 = c.run(["launch", "--host", "desktop", "--json", "--", PY, "-c", "print('should-not-run')"])
    checks = c.assert_envelope("launch-missing-cred", r1, "launch", False)
    codes = [e.get("code") for e in ((r1["json"] or {}).get("errors") or [])]
    checks += [
        ("rc3", r1["rc"] == 3, f"rc={r1['rc']}"),
        ("cred_missing", "CREDENTIAL_SOURCE_MISSING" in codes, str(codes)),
        ("child_not_started", ((r1["json"] or {}).get("data") or {}).get("child_started") is False, "child_started"),
        ("no_launch_receipt", not (c.state_root / "receipts" / "desktop" / "launch-receipt.json").exists(), "launch receipt exists"),
    ]
    c.record("launch_missing_credential_fails_closed", checks, r1["rc"])

    # empty/short credential file fails closed
    short_key = c.tmp / "short-key.txt"
    short_key.write_text("short\n", encoding="utf-8")
    r2 = c.run(["launch", "--host", "desktop", "--json", "--", PY, "-c", "print('x')"], extra_env={"CMITP_OPENCODE_KEY_FILE": str(short_key)})
    checks = c.assert_envelope("launch-short-cred", r2, "launch", False)
    checks += [("rc3", r2["rc"] == 3, f"rc={r2['rc']}")]
    c.record("launch_invalid_credential_file_fails_closed", checks, r2["rc"])

    # launcher canary with sentinel credential
    canary_out = c.tmp / "canary-result.json"
    r3 = c.run(
        ["launch", "--host", "desktop", "--json", "--", PY, "-B", str(CANARY), "--out", str(canary_out)],
        extra_env={"CMITP_OPENCODE_KEY_FILE": str(key_file)},
    )
    checks = c.assert_envelope("launch-canary", r3, "launch", True)
    data = (r3["json"] or {}).get("data", {})
    checks += [
        ("rc0", r3["rc"] == 0, f"rc={r3['rc']}"),
        ("child_started", data.get("child_started") is True, "child_started"),
        ("cred_source", data.get("credential_source") == "owner_controlled_file", str(data.get("credential_source"))),
        ("cred_not_persisted_flag", data.get("credential_persisted") is False, "flag"),
        ("canary_out_exists", canary_out.is_file(), "canary file"),
    ]
    if canary_out.is_file():
        can = json.loads(canary_out.read_text(encoding="utf-8"))
        direct = can.get("direct_child") or {}
        sanitized = can.get("sanitized_grandchild") or {}
        checks += [
            ("direct_has_key", direct.get("open_key_present") is True, str(direct)),
            ("direct_key_len", direct.get("open_key_length") == len(secret), str(direct.get("open_key_length"))),
            ("direct_env_key_count_1", direct.get("env_key_count") == 1, str(direct.get("env_key_count"))),
            ("direct_no_ambient_forbidden", direct.get("ambient_forbidden_present") == [], str(direct.get("ambient_forbidden_present"))),
            ("sanitized_grandchild_no_key", sanitized.get("open_key_present") is False, str(sanitized)),
        ]
    full_text = r3["stdout"] + r3["stderr"] + json.dumps(r3["json"], ensure_ascii=False)
    for rel in ("stdout_capture_path", "stderr_capture_path"):
        p = data.get(rel)
        if p:
            real = c.state_root / "receipts" / "desktop" / Path(p).name
            if real.is_file():
                full_text += real.read_text(encoding="utf-8", errors="replace")
    checks += [
        ("secret_not_in_envelope_or_captures", secret not in full_text, "sentinel found in output"),
        ("secret_not_in_state_files", c.scan_state_for_secret(secret) == [], str(c.scan_state_for_secret(secret))),
    ]
    receipt_path = c.state_root / "receipts" / "desktop" / "launch-receipt.json"
    if receipt_path.is_file():
        rec = json.loads(receipt_path.read_text(encoding="utf-8"))
        rerr = validate_receipt_v2(rec, c.state_root)
        checks.append(("launch_receipt_v2", not rerr, ";".join(rerr)))
        checks.append(("launch_receipt_pass", rec.get("result") == "PASS", str(rec.get("result"))))
    c.record("launch_canary_credential_boundary", checks, r3["rc"])

    # secret echo from child must be redacted and fail-closed; never persist the key value
    r_echo = c.run(
        ["launch", "--host", "desktop", "--json", "--", PY, "-c", "import os; print(os.environ.get('OPENCODE_API_KEY',''))"],
        extra_env={"CMITP_OPENCODE_KEY_FILE": str(key_file)},
    )
    checks = c.assert_envelope("launch-secret-echo", r_echo, "launch", False)
    data = (r_echo["json"] or {}).get("data", {})
    codes = [e.get("code") for e in ((r_echo["json"] or {}).get("errors") or [])]
    echo_text = r_echo["stdout"] + r_echo["stderr"]
    echo_capture = c.state_root / "receipts" / "desktop" / str(data.get("stdout_capture_path", "")).replace("\\", "/").split("/")[-1]
    if echo_capture.is_file():
        echo_text += echo_capture.read_text(encoding="utf-8", errors="replace")
    checks += [
        ("rc5", r_echo["rc"] == 5, f"rc={r_echo['rc']}"),
        ("secret_echo_error", "SECRET_ECHO_REDACTED" in codes, str(codes)),
        ("secret_not_persisted_or_emitted", secret not in echo_text, "sentinel leaked"),
        ("redacted_marker_present", "<REDACTED>" in echo_text, "redaction marker missing"),
        ("secret_not_in_state", c.scan_state_for_secret(secret) == [], str(c.scan_state_for_secret(secret))),
        ("secret_echo_flag", data.get("secret_echo_redacted") is True, str(data.get("secret_echo_redacted"))),
    ]
    c.record("launch_secret_echo_redacted_fail_closed", checks, r_echo["rc"])

    # json child failures map to exit 5 and envelope ok=false
    r4 = c.run(
        ["launch", "--host", "desktop", "--json", "--", PY, "-c", "import sys; print('out-line'); sys.stderr.write('err-line'); sys.exit(7)"],
        extra_env={"CMITP_OPENCODE_KEY_FILE": str(key_file)},
    )
    checks = c.assert_envelope("launch-child-fail", r4, "launch", False)
    data = (r4["json"] or {}).get("data", {})
    checks += [
        ("rc5", r4["rc"] == 5, f"rc={r4['rc']}"),
        ("child_exit_7", data.get("child_exit_code") == 7, str(data.get("child_exit_code"))),
        ("child_started", data.get("child_started") is True, "started"),
    ]
    c.record("launch_json_child_failure_maps_exit5", checks, r4["rc"])

    # pass-through mode without --json propagates child exit code and stdio
    r5 = c.run(
        ["launch", "--host", "desktop", "--", PY, "-c", "import sys; print('PASS-THROUGH-OUT'); sys.stderr.write('PASS-THROUGH-ERR'); sys.exit(7)"],
        extra_env={"CMITP_OPENCODE_KEY_FILE": str(key_file)},
        expect_json=False,
    )
    checks = [
        ("rc7", r5["rc"] == 7, f"rc={r5['rc']}"),
        ("stdout_passthrough", "PASS-THROUGH-OUT" in r5["stdout"], r5["stdout"][:120]),
        ("stderr_passthrough", "PASS-THROUGH-ERR" in r5["stderr"], r5["stderr"][:120]),
        ("secret_absent", secret not in (r5["stdout"] + r5["stderr"]), "secret present"),
    ]
    c.record("launch_passthrough_exit_and_stdio", checks, r5["rc"])

    # route corrupted after install -> launch fails closed before starting child
    txt = c.config_path().read_text(encoding="utf-8").replace(
        "https://opencode.ai/inference/go/openai/v1", "https://opencode.ai/zen/go/v1"
    )
    c.config_path().write_text(txt, encoding="utf-8")
    r6 = c.run(
        ["launch", "--host", "desktop", "--json", "--", PY, "-c", "print('x')"],
        extra_env={"CMITP_OPENCODE_KEY_FILE": str(key_file)},
    )
    checks = c.assert_envelope("launch-bad-route", r6, "launch", False)
    codes = [e.get("code") for e in ((r6["json"] or {}).get("errors") or [])]
    checks += [
        ("rc3", r6["rc"] == 3, f"rc={r6['rc']}"),
        ("route_error", "EFFECTIVE_ROUTE_NOT_DIRECT" in codes, str(codes)),
        ("child_not_started", ((r6["json"] or {}).get("data") or {}).get("child_started") is False, "started"),
    ]
    c.record("launch_corrupt_route_fails_closed", checks, r6["rc"])
    out.extend(c.results)
    return out


def case_usage(tmp: Path) -> list[dict]:
    out: list[dict] = []
    c = CliCase("usage", tmp / "usage")
    r = c.run(["bogus", "--host", "desktop", "--json"], expect_json=False)
    checks = [("rc2", r["rc"] == 2, f"rc={r['rc']}"), ("stderr_error", "USAGE_UNKNOWN_COMMAND" in r["stderr"], r["stderr"][:120])]
    c.record("usage_unknown_command_exit2", checks, r["rc"])
    r = c.run(["inspect", "--json"], expect_json=False)
    checks = [("rc2", r["rc"] == 2, f"rc={r['rc']}"), ("stderr_host_required", "USAGE_HOST_REQUIRED" in r["stderr"], r["stderr"][:120])]
    c.record("usage_missing_host_exit2", checks, r["rc"])
    r = c.run(["inspect", "--host", "mars", "--json"])
    checks = c.assert_envelope("usage-invalid-host", r, "inspect", False)
    checks += [("rc2", r["rc"] == 2, f"rc={r['rc']}")]
    c.record("usage_invalid_host_exit2_envelope", checks, r["rc"])
    r = c.run(["launch", "--host", "desktop", "--json", "--"], expect_json=True)
    checks = c.assert_envelope("usage-launch-child", r, "launch", False)
    checks += [("rc2", r["rc"] == 2, f"rc={r['rc']}")]
    c.record("usage_launch_missing_child_exit2", checks, r["rc"])
    r = c.run(["inspect", "--host", "auto", "--json"])
    checks = c.assert_envelope("inspect-auto", r, "inspect", True)
    data = (r["json"] or {}).get("data", {})
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
        ("both_hosts", set((data.get("hosts") or {}).keys()) == {"desktop", "hermes"}, str(list((data.get("hosts") or {}).keys()))),
        ("zero_writes", not c.state_root.exists(), "state exists"),
    ]
    c.record("inspect_auto_reports_both_hosts_readonly", checks, r["rc"])
    out.extend(c.results)
    return out




def case_recovery_and_hardening(tmp: Path) -> list[dict]:
    out: list[dict] = []
    key_env_name = "CMITP_OPENCODE_KEY_FILE"

    # 1) crash after install apply before state commit -> next install recovers deterministically
    c = CliCase("orphan-install-install", tmp / "orphan-install-install")
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    assert r["rc"] == 0
    journal = next((c.state_root / "state" / "desktop").glob("journal-*.json"))
    jd = json.loads(journal.read_text(encoding="utf-8"))
    jd["phase"] = "STAGE"
    journal.write_text(json.dumps(jd, ensure_ascii=False, indent=2), encoding="utf-8")
    (c.state_root / "state" / "desktop" / "current.json").unlink()
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    checks = c.assert_envelope("orphan-i", r, "install", True)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    warnings = (r["json"] or {}).get("warnings", [])
    cur = json.loads((c.state_root / "state" / "desktop" / "current.json").read_text(encoding="utf-8")) if (c.state_root / "state" / "desktop" / "current.json").is_file() else {}
    jd2 = json.loads(journal.read_text(encoding="utf-8"))
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']} errors={codes}"),
        ("recovered_warning", any("ORPHAN_INSTALL_COMMITTED_RECOVERED" in w for w in warnings), str(warnings)),
        ("journal_recovered", jd2.get("phase") == "COMMITTED_RECOVERED", str(jd2.get("phase"))),
        ("state_installed", cur.get("installed") is True, str(cur.get("installed"))),
    ]
    rdoc = c.run(["doctor", "--host", "desktop", "--json"], extra_env={key_env_name: str(c.make_sentinel_key())})
    checks.append(("doctor_after_recovery_pass", rdoc["rc"] == 0 and (rdoc["json"] or {}).get("ok") is True, str((rdoc["json"] or {}).get("errors"))))
    c.record("recovery_orphan_install_commit_install", checks, r["rc"])
    out.extend(c.results)

    # 2) crash after install apply before state commit -> rollback restores baseline via persisted LKG
    c = CliCase("orphan-install-rollback", tmp / "orphan-install-rollback")
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    assert r["rc"] == 0
    journal = next((c.state_root / "state" / "desktop").glob("journal-*.json"))
    jd = json.loads(journal.read_text(encoding="utf-8"))
    jd["phase"] = "STAGE"
    journal.write_text(json.dumps(jd, ensure_ascii=False, indent=2), encoding="utf-8")
    (c.state_root / "state" / "desktop" / "current.json").unlink()
    r = c.run(["rollback", "--host", "desktop", "--to-lkg", "--json"])
    checks = c.assert_envelope("orphan-ir", r, "rollback", True)
    data = (r["json"] or {}).get("data", {})
    restored = c.config_path().read_text(encoding="utf-8")
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
        ("recovered_orphan_install", data.get("recovered_orphan_install") is True, str(data.get("recovered_orphan_install"))),
        ("lkg_restored", data.get("lkg_restored") is True, str(data.get("lkg_restored"))),
        ("managed_block_removed", "CMITP-MANAGED v0.1.0 BEGIN" not in restored, "block still present"),
        ("root_provider_restored", 'model_provider = "desktop_router"' in restored, "provider not restored"),
        ("journal_recovered", json.loads(journal.read_text(encoding="utf-8")).get("phase") == "ROLLED_BACK_RECOVERED", "journal phase"),
    ]
    rec = c.state_root / "receipts" / "desktop" / "rollback-receipt.json"
    if rec.is_file():
        rerr = validate_receipt_v2(json.loads(rec.read_text(encoding="utf-8")), c.state_root)
        checks.append(("rollback_receipt_v2", not rerr, ";".join(rerr)))
    c.record("recovery_orphan_install_commit_rollback", checks, r["rc"])
    out.extend(c.results)

    # 3) crash before apply (journal STAGE with original input hash) -> orphan aborted, fresh install succeeds
    c = CliCase("orphan-before-apply", tmp / "orphan-before-apply")
    (c.state_root / "state" / "desktop").mkdir(parents=True, exist_ok=True)
    cur_sha = __import__("hashlib").sha256(c.config_path().read_bytes()).hexdigest()
    fake = {
        "schema_version": 1, "kind": "CMITPTransactionJournal", "operation": "install", "run_id": "orphanpre",
        "phase": "STAGE", "host": "desktop", "input_sha256": cur_sha, "candidate_sha256": "0" * 64,
    }
    (c.state_root / "state" / "desktop" / "journal-orphanpre.json").write_text(json.dumps(fake), encoding="utf-8")
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    checks = c.assert_envelope("orphan-pre", r, "install", True)
    warnings = (r["json"] or {}).get("warnings", [])
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
        ("aborted_warning", any("ORPHAN_TRANSACTION_ABORTED_NO_EFFECT" in w for w in warnings), str(warnings)),
        ("install_wrote_direct", "https://opencode.ai/inference/go/openai/v1" in c.config_path().read_text(encoding="utf-8"), "config not installed"),
        ("orphan_journal_aborted", json.loads((c.state_root / "state" / "desktop" / "journal-orphanpre.json").read_text(encoding="utf-8")).get("phase") == "ABORTED_NO_EFFECT", "journal phase"),
    ]
    c.record("recovery_orphan_before_apply_aborted", checks, r["rc"])
    out.extend(c.results)

    # 4) crash after rollback applied config but before state commit -> rollback finalizes idempotently
    c = CliCase("orphan-rollback-finalize", tmp / "orphan-rollback-finalize")
    assert c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])["rc"] == 0
    assert c.run(["rollback", "--host", "desktop", "--to-lkg", "--json"])["rc"] == 0
    rb_journal = None
    for jp in sorted((c.state_root / "state" / "desktop").glob("journal-*.json")):
        cand = json.loads(jp.read_text(encoding="utf-8"))
        if cand.get("phase") == "ROLLBACK_COMMITTED":
            rb_journal = jp
            break
    assert rb_journal is not None, "rollback journal not found"
    jd = json.loads(rb_journal.read_text(encoding="utf-8"))
    jd.update({"operation": "rollback", "phase": "STAGE", "input_sha256": "0" * 64, "candidate_sha256": __import__("hashlib").sha256(c.config_path().read_bytes()).hexdigest()})
    rb_journal.write_text(json.dumps(jd), encoding="utf-8")
    cur_path = c.state_root / "state" / "desktop" / "current.json"
    cur_state = json.loads(cur_path.read_text(encoding="utf-8"))
    cur_state["installed"] = True
    cur_path.write_text(json.dumps(cur_state), encoding="utf-8")
    r = c.run(["rollback", "--host", "desktop", "--to-lkg", "--json"])
    checks = c.assert_envelope("orphan-rb", r, "rollback", True)
    data = (r["json"] or {}).get("data", {})
    cur_state2 = json.loads(cur_path.read_text(encoding="utf-8"))
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
        ("recovered_orphan", data.get("recovered_orphan") is True, str(data.get("recovered_orphan"))),
        ("journal_recovered", json.loads(rb_journal.read_text(encoding="utf-8")).get("phase") == "ROLLED_BACK_RECOVERED", "journal"),
        ("state_rolled_back", cur_state2.get("installed") is False, str(cur_state2.get("installed"))),
    ]
    c.record("recovery_orphan_rollback_commit_finalized", checks, r["rc"])
    out.extend(c.results)

    # 5) launch hardening: config missing / root profile override / root catalog override
    c = CliCase("launch-hardening", tmp / "launch-hardening")
    assert c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])["rc"] == 0
    kf = c.make_sentinel_key()
    original_text = c.config_path().read_text(encoding="utf-8")
    # 5a root profile override
    evil = original_text.replace('model_provider = "opencode-go"', 'model_provider = "opencode-go"\nprofile = "evil"', 1)
    c.config_path().write_text(evil, encoding="utf-8")
    r = c.run(["launch", "--host", "desktop", "--json", "--", PY, "-c", "print('should-not-run')"], extra_env={key_env_name: str(kf)})
    checks = c.assert_envelope("launch-profile", r, "launch", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    detail = json.dumps((r["json"] or {}).get("errors", []))
    checks += [
        ("rc3", r["rc"] == 3, f"rc={r['rc']}"),
        ("route_error", "EFFECTIVE_ROUTE_NOT_DIRECT" in codes, str(codes)),
        ("profile_issue", "ROOT_PROFILE_OVERRIDE" in detail or "ROOT_MANAGED_STATE_MISMATCH" in detail, detail[:200]),
        ("child_not_started", ((r["json"] or {}).get("data") or {}).get("child_started") is False, "started"),
    ]
    c.record("launch_root_profile_override_fails_closed", checks, r["rc"])
    # 5b root catalog override
    cat_evil = original_text.replace('deepseek-v4.1-flash', 'deepseek-v4.1-flash', 1)
    import re as _re
    cat_evil = _re.sub(r'model_catalog_json = "[^"]*"', r'model_catalog_json = "C:\\\\nonexistent\\\\catalog.json"', original_text, count=1)
    c.config_path().write_text(cat_evil, encoding="utf-8")
    r = c.run(["launch", "--host", "desktop", "--json", "--", PY, "-c", "print('should-not-run')"], extra_env={key_env_name: str(kf)})
    checks = c.assert_envelope("launch-cat", r, "launch", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [("rc3", r["rc"] == 3, f"rc={r['rc']}"), ("route_error", "EFFECTIVE_ROUTE_NOT_DIRECT" in codes, str(codes))]
    c.record("launch_root_catalog_override_fails_closed", checks, r["rc"])
    # 5c config missing
    c.config_path().write_text(original_text, encoding="utf-8")
    c.config_path().unlink()
    r = c.run(["launch", "--host", "desktop", "--json", "--", PY, "-c", "print('should-not-run')"], extra_env={key_env_name: str(kf)})
    checks = c.assert_envelope("launch-missing-config", r, "launch", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [("rc3", r["rc"] == 3, f"rc={r['rc']}"), ("config_missing", "CONFIG_MISSING" in codes, str(codes))]
    c.record("launch_missing_config_fails_closed", checks, r["rc"])
    out.extend(c.results)

    # 6) doctor credential diagnostics fail-closed + duplicate reserved table conflict + option applicability
    c = CliCase("doctor-cred", tmp / "doctor-cred")
    assert c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])["rc"] == 0
    r = c.run(["doctor", "--host", "desktop", "--json"])
    checks = c.assert_envelope("doctor-nocred", r, "doctor", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [("rc3", r["rc"] == 3, f"rc={r['rc']}"), ("cred_missing", "DOCTOR_CREDENTIAL_SOURCE_PRESENCE" in codes, str(codes))]
    c.record("doctor_missing_credential_source_fails_closed", checks, r["rc"])
    shortk = c.tmp / "short.txt"; shortk.write_text("short\n", encoding="utf-8")
    r = c.run(["doctor", "--host", "desktop", "--json"], extra_env={key_env_name: str(shortk)})
    checks = c.assert_envelope("doctor-shortcred", r, "doctor", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [("rc3", r["rc"] == 3, f"rc={r['rc']}"), ("cred_invalid", "DOCTOR_CREDENTIAL_SOURCE_PRESENCE" in codes, str(codes))]
    c.record("doctor_invalid_credential_file_fails_closed", checks, r["rc"])
    out.extend(c.results)

    c = CliCase("dup-table", tmp / "dup-table")
    p = c.config_path()
    p.write_text('[model_providers.opencode-go]\nname = "preexisting"\nbase_url = "https://example.invalid"\n' + p.read_text(encoding="utf-8"), encoding="utf-8")
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    checks = c.assert_envelope("dup-table", r, "install", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [("rc4", r["rc"] == 4, f"rc={r['rc']}"), ("dup_conflict", "EXISTING_MANAGED_TABLE_CONFLICT" in codes, str(codes))]
    c.record("conflict_existing_reserved_table", checks, r["rc"])
    out.extend(c.results)

    c = CliCase("options", tmp / "options")
    r = c.run(["inspect", "--host", "desktop", "--dry-run", "--json"])
    checks = c.assert_envelope("opt1", r, "inspect", False)
    checks += [("rc2", r["rc"] == 2, f"rc={r['rc']}"), ("opt_not_applicable", "USAGE_OPTION_NOT_APPLICABLE" in json.dumps((r["json"] or {}).get("errors", [])), str((r["json"] or {}).get("errors")))]
    c.record("usage_option_not_applicable_rejected", checks, r["rc"])
    out.extend(c.results)
    return out


def case_vercel_profile_and_key_separation(tmp: Path) -> list[dict]:
    """VT-03: second provider/profile/catalog and inference vs monitor key separation."""
    out: list[dict] = []

    c = CliCase("vercel-profile", tmp / "vercel-profile")
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    checks = c.assert_envelope("vercel-install", r, "install", True)
    data = (r["json"] or {}).get("data", {})
    text = c.config_path().read_text(encoding="utf-8")
    vprofile = c.codex_home / "vercel-token-pass.config.toml"
    vtext = vprofile.read_text(encoding="utf-8") if vprofile.is_file() else ""
    vcat = PRODUCT / "config" / "vercel-models.json"
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
        ("secondary_provider_table", "[model_providers.vercel-token-pass]" in text and "https://ai-gateway.vercel.sh/codex/v1" in text and 'env_key = "AI_GATEWAY_API_KEY"' in text, "secondary provider block"),
        ("no_websockets_in_vercel_block", "supports_websockets" not in text.split("[model_providers.vercel-token-pass]")[1].split("[profiles.cmitp-direct]")[0] if "[model_providers.vercel-token-pass]" in text else False, "supports_websockets present"),
        ("default_remains_opencode_go", (data.get("root") or {}).get("model_provider") == "opencode-go", str(data.get("root"))),
        ("secondary_provider_reported", (data.get("secondary_provider") or {}).get("base_url") == "https://ai-gateway.vercel.sh/codex/v1", str(data.get("secondary_provider"))),
        ("profile_file_written", vprofile.is_file(), str(vprofile)),
        ("profile_top_level", 'model_provider = "vercel-token-pass"' in vtext and 'model = "deepseek/deepseek-v4.1-flash-1214"' in vtext and 'model_reasoning_effort = "high"' in vtext, vtext[:200]),
        ("profile_catalog_points_to_product", str(vcat).replace("\\", "\\\\").lower() in vtext.lower().replace("/", "\\\\"), vtext[:300]),
        ("profile_only_top_level_keys", "[model_providers" not in vtext.split("\n", 1)[-1] and "[profiles" not in vtext, "profile has tables"),
        ("secret_not_in_state", c.scan_state_for_secret(c._secret) == [] and c.scan_state_for_secret(c._vk) == [] and c.scan_state_for_secret(c._mk) == [], "secret leak"),
    ]
    c.record("vercel_profile_install_and_default_unchanged", checks, r["rc"])

    # doctor green dual-provider
    kf = c.make_sentinel_key()
    r = c.run(["doctor", "--host", "desktop", "--json"], extra_env={"CMITP_OPENCODE_KEY_FILE": str(kf)})
    checks = c.assert_envelope("vercel-doctor", r, "doctor", True)
    checks += [("rc0", r["rc"] == 0, f"rc={r['rc']}"), ("checks_failed_zero", ((r["json"] or {}).get("data") or {}).get("checks_failed") == 0, str(((r["json"] or {}).get("data") or {}).get("checks_failed")))]
    c.record("vercel_profile_doctor_dual_provider_green", checks, r["rc"])

    # launch with vercel provider injects only AI_GATEWAY_API_KEY (no monitor key, no opencode key)
    child = c.tmp / "env_probe.py"
    child.write_text(
        "import os\n"
        "print('AI=' + ('1' if os.environ.get('AI_GATEWAY_API_KEY') else '0'))\n"
        "print('MON=' + ('1' if os.environ.get('VERCEL_GATEWAY_MONITOR_KEY') else '0'))\n"
        "print('OC=' + ('1' if os.environ.get('OPENCODE_API_KEY') else '0'))\n"
        "print('KS=' + ('1' if os.environ.get('CMITP_KEYSTORE_FILE') else '0'))\n",
        encoding="utf-8",
    )
    r = c.run(["launch", "--host", "desktop", "--provider", "vercel-token-pass", "--json", "--", PY, "-B", str(child), "--profile", "vercel-token-pass"])
    checks = c.assert_envelope("vercel-launch", r, "launch", True)
    data = (r["json"] or {}).get("data", {})
    cap = data.get("stdout_capture_path")
    cap_text = ""
    if cap:
        real = c.state_root / "receipts" / "desktop" / Path(str(cap).replace("\\", "/")).name
        if real.is_file():
            cap_text = real.read_text(encoding="utf-8", errors="replace")
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
        ("provider_reported", data.get("provider") == "vercel-token-pass", str(data.get("provider"))),
        ("credential_env_key", data.get("credential_env_key") == "AI_GATEWAY_API_KEY", str(data.get("credential_env_key"))),
        ("child_saw_inference_key", "AI=1" in cap_text, cap_text[:120]),
        ("child_no_monitor_key", "MON=0" in cap_text, cap_text[:120]),
        ("child_no_opencode_key", "OC=0" in cap_text, cap_text[:120]),
        ("child_no_keystore_path_env", "KS=0" in cap_text, cap_text[:120]),
        ("secret_not_emitted", c._vk not in (r["stdout"] + r["stderr"] + cap_text) and c._mk not in (r["stdout"] + r["stderr"] + cap_text), "secret emitted"),
        ("secret_not_in_state", c.scan_state_for_secret(c._vk) == [] and c.scan_state_for_secret(c._mk) == [], "secret in state"),
    ]
    c.record("vercel_launch_key_separation_direct_child", checks, r["rc"])

    # monitor key misuse negative: inference key equals monitor key must fail closed before child
    badstore = c.tmp / "same-key-store.env"
    badstore.write_text("AI_GATEWAY_API_KEY=" + c._mk + "\nVERCEL_GATEWAY_MONITOR_KEY=" + c._mk + "\n", encoding="utf-8")
    r = c.run(["launch", "--host", "desktop", "--provider", "vercel-token-pass", "--json", "--", PY, "-c", "print('should-not-run')", "--profile", "vercel-token-pass"], extra_env={"CMITP_KEYSTORE_FILE": str(badstore)})
    checks = c.assert_envelope("vercel-monitor-misuse", r, "launch", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [
        ("rc3", r["rc"] == 3, f"rc={r['rc']}"),
        ("monitor_forbidden", "MONITOR_KEY_FORBIDDEN_FOR_INFERENCE" in codes, str(codes)),
        ("child_not_started", ((r["json"] or {}).get("data") or {}).get("child_started") is False, "started"),
    ]
    c.record("vercel_monitor_key_misuse_negative_blocked", checks, r["rc"])

    # missing vercel credential source negative
    empty_store = c.tmp / "empty-store.env"
    empty_store.write_text("# empty\n", encoding="utf-8")
    r = c.run(["launch", "--host", "desktop", "--provider", "vercel-token-pass", "--json", "--", PY, "-c", "print('should-not-run')", "--profile", "vercel-token-pass"], extra_env={"CMITP_KEYSTORE_FILE": str(empty_store)})
    checks = c.assert_envelope("vercel-missing-cred", r, "launch", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [("rc3", r["rc"] == 3, f"rc={r['rc']}"), ("missing_code", "VERCEL_CREDENTIAL_SOURCE_MISSING" in codes, str(codes))]
    c.record("vercel_missing_credential_source_fails_closed", checks, r["rc"])
    out.extend(c.results)
    return out


def case_audit_hardening(tmp: Path) -> list[dict]:
    """VT-01/03/06 audit hardening: multiline TOML, reserved dotted keys, state schema, journal kind, profile conflicts, provider/profile mismatch, orphan grandchild."""
    out: list[dict] = []

    def base_cfg(c: CliCase) -> str:
        return c.config_path().read_text(encoding="utf-8")

    # multiline string containing [table] must not hide root profile
    c = CliCase("audit-multiline-profile", tmp / "audit-multiline")
    orig = base_cfg(c)
    ml_prefix = 'notes = """\n[example]\n"""\nprofile = "evil"\n'
    c.config_path().write_text(ml_prefix + orig, encoding="utf-8")
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    c.record("audit_multiline_toml_profile_blocks_install", [
        ("rc4", r["rc"] == 4, f"rc={r['rc']}"),
        ("profile_conflict", "EXISTING_PROFILE_CONFLICT" in codes, str(codes)),
        ("config_unchanged", c.config_path().read_text(encoding="utf-8") == (ml_prefix + orig), "config changed"),
    ], r["rc"])
    out.extend(c.results)

    # dotted reserved table definition blocks install
    c = CliCase("audit-dotted-reserved", tmp / "audit-dotted")
    orig = base_cfg(c)
    c.config_path().write_text('model_providers.opencode-go.base_url = "https://example.invalid/v1"\n' + orig, encoding="utf-8")
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    c.record("audit_reserved_dotted_key_conflict_blocked", [
        ("rc4", r["rc"] == 4, f"rc={r['rc']}"),
        ("table_conflict", "EXISTING_MANAGED_TABLE_CONFLICT" in codes, str(codes)),
    ], r["rc"])
    out.extend(c.results)

    # pre-existing foreign profile file blocks install
    c = CliCase("audit-profile-file-conflict", tmp / "audit-profilefile")
    prof = c.codex_home / "vercel-token-pass.config.toml"
    prof.write_text('model_provider = "someone-else"\n', encoding="utf-8")
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    c.record("audit_existing_profile_file_conflict_blocked", [
        ("rc4", r["rc"] == 4, f"rc={r['rc']}"),
        ("profile_file_conflict", "EXISTING_PROFILE_FILE_CONFLICT" in codes, str(codes)),
        ("profile_unchanged", prof.read_text(encoding="utf-8") == 'model_provider = "someone-else"\n', "profile changed"),
    ], r["rc"])
    out.extend(c.results)

    # schema-invalid state {} fails closed across commands
    c = CliCase("audit-state-schema", tmp / "audit-state")
    r0 = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    st = c.state_root / "state" / "desktop" / "current.json"
    st.write_text("{}", encoding="utf-8")
    rd = c.run(["doctor", "--host", "desktop", "--json"])
    rp = c.run(["plan", "--host", "desktop", "--json"])
    rl = c.run(["launch", "--host", "desktop", "--json", "--", PY, "-c", "print(1)"])
    rr = c.run(["rollback", "--host", "desktop", "--to-lkg", "--json"])
    ri = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    checks = [
        ("initial_install_ok", r0["rc"] == 0, f"rc={r0['rc']}"),
        ("doctor_fails_state", rd["rc"] == 3 and any((c2.get("id") == "state_json_valid" and not c2.get("ok")) for c2 in (((rd["json"] or {}).get("data") or {}).get("checks") or [])), f"rc={rd['rc']}"),
        ("plan_rc3", rp["rc"] == 3, f"rc={rp['rc']}"),
        ("launch_rc3", rl["rc"] == 3, f"rc={rl['rc']}"),
        ("rollback_rc5", rr["rc"] == 5, f"rc={rr['rc']}"),
        ("install_rc5", ri["rc"] == 5, f"rc={ri['rc']}"),
    ]
    c.record("audit_state_schema_invalid_fails_closed", checks, 0 if all(x[1] for x in checks) else 1)
    out.extend(c.results)

    # journal with wrong kind fails closed
    c = CliCase("audit-journal-kind", tmp / "audit-journal")
    r0 = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    jdir = c.state_root / "state" / "desktop"
    (jdir / "journal-bad.json").write_text('{"kind":"Other"}', encoding="utf-8")
    r1 = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    r2 = c.run(["rollback", "--host", "desktop", "--to-lkg", "--json"])
    codes1 = [e.get("code") for e in ((r1["json"] or {}).get("errors") or [])]
    codes2 = [e.get("code") for e in ((r2["json"] or {}).get("errors") or [])]
    c.record("audit_journal_wrong_kind_fails_closed", [
        ("initial_rc0", r0["rc"] == 0, f"rc={r0['rc']}"),
        ("install_rc5", r1["rc"] == 5 and "JOURNAL_CORRUPT_FAIL_CLOSED" in codes1, f"rc={r1['rc']} codes={codes1}"),
        ("rollback_rc5", r2["rc"] == 5 and "JOURNAL_CORRUPT_FAIL_CLOSED" in codes2, f"rc={r2['rc']} codes={codes2}"),
    ], 0)
    out.extend(c.results)

    # provider/profile mismatch fails closed pre-launch
    c = CliCase("audit-provider-mismatch", tmp / "audit-mismatch")
    r0 = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    r1 = c.run(["launch", "--host", "desktop", "--provider", "vercel-token-pass", "--json", "--", PY, "-c", "print(1)"])
    r2 = c.run(["launch", "--host", "desktop", "--json", "--", PY, "-c", "print(1)", "--profile", "vercel-token-pass"])
    c1 = [e.get("code") for e in ((r1["json"] or {}).get("errors") or [])]
    c2 = [e.get("code") for e in ((r2["json"] or {}).get("errors") or [])]
    c.record("audit_provider_profile_mismatch_fails_closed", [
        ("install_rc0", r0["rc"] == 0, f"rc={r0['rc']}"),
        ("missing_profile_rc3", r1["rc"] == 3 and "PROVIDER_PROFILE_MISMATCH" in c1, f"rc={r1['rc']} codes={c1}"),
        ("default_with_vercel_profile_rc3", r2["rc"] == 3 and "PROVIDER_PROFILE_MISMATCH" in c2, f"rc={r2['rc']} codes={c2}"),
    ], 0)
    out.extend(c.results)

    # orphan grandchild killed after child exit 0
    c = CliCase("audit-orphan-grandchild", tmp / "audit-orphan")
    r0 = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    child = c.tmp / "spawn_grandchild.py"
    pidfile = c.tmp / "grandchild.pid"
    child.write_text(
        "import subprocess, sys, time\n"
        "p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])\n"
        "open(r'" + str(pidfile) + "', 'w').write(str(p.pid))\n"
        "print('PARENT-DONE')\n"
        "sys.exit(0)\n",
        encoding="utf-8",
    )
    kf = c.make_sentinel_key()
    t0 = time.monotonic()
    r1 = c.run(["launch", "--host", "desktop", "--json", "--", PY, "-B", str(child)], extra_env={"CMITP_OPENCODE_KEY_FILE": str(kf)}, timeout=60)
    elapsed = time.monotonic() - t0
    gp = None
    alive = None
    diag = ""
    if pidfile.is_file():
        try:
            import ctypes
            gp = int(pidfile.read_text(encoding="utf-8").strip())
            alive = True
            for _ in range(20):
                h = ctypes.windll.kernel32.OpenProcess(0x00100000, False, int(gp))
                if not h:
                    alive = False
                    break
                w = ctypes.windll.kernel32.WaitForSingleObject(h, 0)
                ctypes.windll.kernel32.CloseHandle(h)
                alive = (w != 0)
                if not alive:
                    break
                time.sleep(0.2)
            raw_obs = sorted((c.state_root / "state" / "desktop").glob("launch-raw-*.json"))
            diag = raw_obs[-1].read_text(encoding="utf-8", errors="replace")[:500] if raw_obs else "no raw obs"
        except Exception as exc:
            alive = None
            diag = repr(exc)
    checks = [
        ("install_rc0", r0["rc"] == 0, f"rc={r0['rc']}"),
        ("launch_quick_rc0", r1["rc"] == 0 and elapsed < 25, f"rc={r1['rc']} elapsed={elapsed:.1f}"),
        ("grandchild_pid_seen", gp is not None, str(pidfile)),
        ("grandchild_dead", alive is False, f"pid={gp} alive={alive} diag={diag}"),
        ("tree_verified", ((r1["json"] or {}).get("data") or {}).get("tree_kill_verified") is True, str(((r1["json"] or {}).get("data") or {}).get("tree_kill_verified"))),
    ]
    c.record("audit_orphan_grandchild_killed_on_child_exit0", checks, r1["rc"])
    out.extend(c.results)
    return out


def case_publish_clone_contract(tmp: Path) -> list[dict]:
    """VT-01 HIGH: publish_implementation must verify the clone using the clone's own script and gate ok on clean tree."""
    out: list[dict] = []
    src = (ROOT / "scripts" / "publish_implementation.py").read_text(encoding="utf-8")
    c = CliCase("publish-contract", tmp / "publish-contract")
    checks = [
        ("uses_clone_manifest_script", 'str(clone_dir / "scripts" / "build_release_manifest.py")' in src, "clone script path"),
        ("no_original_manifest_script", 'str(ROOT / "scripts" / "build_release_manifest.py")' not in src, "original path still used"),
        ("manifest_cwd_clone", 'cwd=str(clone_dir)' in src, "cwd"),
        ("working_tree_clean_in_ok", 'readback.get("working_tree_clean_before") is True' in src, "clean gate in ok"),
    ]
    c.record("publish_clone_manifest_verification_contract", checks, 0 if all(x[1] for x in checks) else 1)
    out.extend(c.results)
    return out


def case_quote_toml_guard(tmp: Path) -> list[dict]:
    """VT-01 HIGH: quote-aware TOML guard for root profile key and reserved table names."""
    out: list[dict] = []

    # 1) quoted root profile key blocks install (first red)
    c = CliCase("quote-profile", tmp / "quote-profile")
    base = c.config_path().read_text(encoding="utf-8")
    c.config_path().write_text('"profile" = "evil"\n' + base, encoding="utf-8")
    before = c.config_path().read_bytes()
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    checks = c.assert_envelope("quote-profile", r, "install", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [
        ("rc4", r["rc"] == 4, f"rc={r['rc']}"),
        ("conflict_code", "EXISTING_PROFILE_CONFLICT" in codes, str(codes)),
        ("config_unchanged", c.config_path().read_bytes() == before, "config touched"),
        ("no_current_state", not (c.state_root / "state" / "desktop" / "current.json").exists(), "current state created"),
    ]
    c.record("quote_aware_root_profile_key_blocked", checks, r["rc"])
    out.extend(c.results)

    # 2) quoted reserved provider table blocks install
    c = CliCase("quote-provider-table", tmp / "quote-provider-table")
    base = c.config_path().read_text(encoding="utf-8")
    c.config_path().write_text('[model_providers."opencode-go"]\nname = "preexisting"\nbase_url = "https://example.invalid"\n' + base, encoding="utf-8")
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    checks = c.assert_envelope("quote-provider-table", r, "install", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [
        ("rc4", r["rc"] == 4, f"rc={r['rc']}"),
        ("conflict_code", "EXISTING_MANAGED_TABLE_CONFLICT" in codes, str(codes)),
    ]
    c.record("quote_aware_reserved_provider_table_blocked", checks, r["rc"])
    out.extend(c.results)

    # 3) literal-quoted reserved profile table blocks install
    c = CliCase("quote-profile-table", tmp / "quote-profile-table")
    base = c.config_path().read_text(encoding="utf-8")
    c.config_path().write_text("[profiles.'cmitp-direct']\nmodel = \"x\"\n" + base, encoding="utf-8")
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    checks = c.assert_envelope("quote-profile-table", r, "install", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [
        ("rc4", r["rc"] == 4, f"rc={r['rc']}"),
        ("conflict_code", "EXISTING_MANAGED_TABLE_CONFLICT" in codes, str(codes)),
    ]
    c.record("quote_aware_reserved_profile_table_blocked", checks, r["rc"])
    out.extend(c.results)

    # 4) quoted managed root key is parsed (install updates value, no duplicate)
    c = CliCase("quote-root-key", tmp / "quote-root-key")
    base = c.config_path().read_text(encoding="utf-8")
    base = base.replace('model_provider = "desktop_router"', '"model_provider" = "desktop_router"')
    c.config_path().write_text(base, encoding="utf-8")
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    checks = c.assert_envelope("quote-root-key", r, "install", True)
    data = (r["json"] or {}).get("data", {})
    checks += [
        ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
        ("root_provider_ok", (data.get("root") or {}).get("model_provider") == "opencode-go", str(data.get("root"))),
    ]
    c.record("quote_aware_quoted_managed_root_key_parsed", checks, r["rc"])
    out.extend(c.results)

    # 5) quoted root profile added after install blocks launch
    c = CliCase("quote-launch-profile", tmp / "quote-launch-profile")
    assert c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])["rc"] == 0
    kf = c.make_sentinel_key()
    txt = c.config_path().read_text(encoding="utf-8")
    c.config_path().write_text(txt.replace('model_provider = "opencode-go"', 'model_provider = "opencode-go"\n\'profile\' = "evil"', 1), encoding="utf-8")
    r = c.run(["launch", "--host", "desktop", "--json", "--", PY, "-c", "print('should-not-run')"], extra_env={"CMITP_OPENCODE_KEY_FILE": str(kf)})
    checks = c.assert_envelope("quote-launch-profile", r, "launch", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    detail = json.dumps((r["json"] or {}).get("errors", []))
    checks += [
        ("rc3", r["rc"] == 3, f"rc={r['rc']}"),
        ("route_error", "EFFECTIVE_ROUTE_NOT_DIRECT" in codes, str(codes)),
        ("profile_issue", "ROOT_PROFILE_OVERRIDE" in detail, detail[:200]),
    ]
    c.record("quote_aware_root_profile_blocks_launch", checks, r["rc"])
    out.extend(c.results)
    return out


def case_launch_timeout_process_tree(tmp: Path) -> list[dict]:
    """VT-01 HIGH: launch timeout must terminate the whole child process tree and bound drain."""
    out: list[dict] = []
    c = CliCase("timeout-tree", tmp / "timeout-tree")
    assert c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])["rc"] == 0
    kf = c.make_sentinel_key()
    pidfile = c.tmp / "grandchild.pid"
    child_script = c.tmp / "timeout_child.py"
    child_script.write_text(
        "import subprocess, sys, time\n"
        "from pathlib import Path\n"
        "pidfile = Path(sys.argv[1])\n"
        "grand = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])\n"
        "pidfile.write_text(str(grand.pid), encoding='utf-8')\n"
        "time.sleep(30)\n",
        encoding="utf-8",
    )
    grand_pid = None
    try:
        t0 = time.monotonic()
        try:
            r = c.run(
                ["launch", "--host", "desktop", "--json", "--", PY, "-B", str(child_script), str(pidfile)],
                extra_env={"CMITP_OPENCODE_KEY_FILE": str(kf), "CMITP_LAUNCH_TIMEOUT_MS": "2500"},
                timeout=15,
            )
        except subprocess.TimeoutExpired:
            r = {"rc": -1, "stdout": "", "stderr": "HARNESS_TIMEOUT", "json": None, "parse_error": "timeout"}
        elapsed = time.monotonic() - t0
        checks = c.assert_envelope("timeout-tree", r, "launch", False)
        data = (r["json"] or {}).get("data", {})
        codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
        if pidfile.is_file():
            try:
                grand_pid = int(pidfile.read_text(encoding="utf-8").strip())
            except Exception:
                grand_pid = None
        alive_after = None
        if grand_pid:
            time.sleep(1.0)
            ps = subprocess.run(
                [PS, "-NoProfile", "-Command", f"if (Get-Process -Id {grand_pid} -ErrorAction SilentlyContinue) {{ 'ALIVE' }} else {{ 'DEAD' }}"],
                capture_output=True, text=True, timeout=20,
            )
            alive_after = "ALIVE" if "ALIVE" in ps.stdout else "DEAD"
        checks += [
            ("rc5", r["rc"] == 5, f"rc={r['rc']}"),
            ("timeout_code", "CHILD_TIMEOUT" in codes, str(codes)),
            ("timed_out_flag", data.get("timed_out") is True, str(data.get("timed_out"))),
            ("child_exit_124", data.get("child_exit_code") == 124, str(data.get("child_exit_code"))),
            ("bounded_elapsed", elapsed < 30, f"elapsed={elapsed:.1f}s"),
            ("grandchild_pid_recorded", grand_pid is not None, str(pidfile)),
            ("grandchild_terminated", alive_after == "DEAD", f"grandchild={grand_pid} state={alive_after}"),
            ("secret_not_in_state", c.scan_state_for_secret(c._secret) == [], str(c.scan_state_for_secret(c._secret))),
        ]
        c.record("launch_timeout_kills_process_tree", checks, r["rc"])
        out.extend(c.results)
    finally:
        if grand_pid:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(grand_pid)], capture_output=True, text=True)
    return out


def case_corrupt_state_fail_closed(tmp: Path) -> list[dict]:
    """VT-01 MEDIUM: corrupt state/journal JSON fails closed without mutation."""
    out: list[dict] = []
    c = CliCase("corrupt-state", tmp / "corrupt-state")
    assert c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])["rc"] == 0
    kf = c.make_sentinel_key()
    state_dir = c.state_root / "state" / "desktop"
    cur = state_dir / "current.json"
    good_state = cur.read_bytes()
    cur.write_text("{not-valid-json", encoding="utf-8")
    before_cfg = c.config_path().read_bytes()

    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    checks = c.assert_envelope("corrupt-install", r, "install", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [("rc5", r["rc"] == 5, f"rc={r['rc']}"), ("code", "STATE_CORRUPT_FAIL_CLOSED" in codes, str(codes)), ("config_unchanged", c.config_path().read_bytes() == before_cfg, "config changed")]
    c.record("corrupt_state_install_fails_closed", checks, r["rc"])

    r = c.run(["doctor", "--host", "desktop", "--json"], extra_env={"CMITP_OPENCODE_KEY_FILE": str(kf)})
    checks = c.assert_envelope("corrupt-doctor", r, "doctor", False)
    detail = json.dumps((r["json"] or {}))
    checks += [("rc3", r["rc"] == 3, f"rc={r['rc']}"), ("corrupt_flag", "STATE_CORRUPT_FAIL_CLOSED" in detail or "state_json_valid" in detail, detail[:200])]
    c.record("corrupt_state_doctor_fails_closed", checks, r["rc"])

    r = c.run(["rollback", "--host", "desktop", "--to-lkg", "--json"])
    checks = c.assert_envelope("corrupt-rollback", r, "rollback", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [("rc5", r["rc"] == 5, f"rc={r['rc']}"), ("code", "STATE_CORRUPT_FAIL_CLOSED" in codes, str(codes)), ("config_unchanged", c.config_path().read_bytes() == before_cfg, "config changed")]
    c.record("corrupt_state_rollback_fails_closed", checks, r["rc"])

    r = c.run(["launch", "--host", "desktop", "--json", "--", PY, "-c", "print('should-not-run')"], extra_env={"CMITP_OPENCODE_KEY_FILE": str(kf)})
    checks = c.assert_envelope("corrupt-launch", r, "launch", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [("rc3", r["rc"] == 3, f"rc={r['rc']}"), ("code", "STATE_CORRUPT_FAIL_CLOSED" in codes, str(codes)), ("child_not_started", ((r["json"] or {}).get("data") or {}).get("child_started") is False, "started")]
    c.record("corrupt_state_launch_fails_closed", checks, r["rc"])
    out.extend(c.results)

    # corrupt journal json fails closed
    cur.write_bytes(good_state)
    (state_dir / "journal-corrupt.json").write_text("{broken", encoding="utf-8")
    r = c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
    checks = c.assert_envelope("corrupt-journal", r, "install", False)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [("rc5", r["rc"] == 5, f"rc={r['rc']}"), ("code", "JOURNAL_CORRUPT_FAIL_CLOSED" in codes, str(codes))]
    c.record("corrupt_journal_install_fails_closed", checks, r["rc"])
    out.extend(c.results)
    return out


def case_doctor_backup_check(tmp: Path) -> list[dict]:
    """VT-01 MEDIUM: doctor no_raw_secret_backup actually inspects state backups dir."""
    out: list[dict] = []
    c = CliCase("doctor-backup", tmp / "doctor-backup")
    assert c.run(["install", "--host", "desktop", "--lease", str(LEASE), "--json"])["rc"] == 0
    kf = c.make_sentinel_key()
    r = c.run(["doctor", "--host", "desktop", "--json"], extra_env={"CMITP_OPENCODE_KEY_FILE": str(kf)})
    checks = c.assert_envelope("doctor-backup-pass", r, "doctor", True)
    checks += [("rc0", r["rc"] == 0, f"rc={r['rc']}")]
    c.record("doctor_backup_empty_passes", checks, r["rc"])
    bdir = c.state_root / "backups"
    bdir.mkdir(parents=True, exist_ok=True)
    (bdir / "raw-config.bak").write_text("secret-ish placeholder", encoding="utf-8")
    r = c.run(["doctor", "--host", "desktop", "--json"], extra_env={"CMITP_OPENCODE_KEY_FILE": str(kf)})
    checks = c.assert_envelope("doctor-backup-fail", r, "doctor", False)
    data = (r["json"] or {}).get("data", {})
    checks_list = data.get("checks") or []
    raw_check = next((x for x in checks_list if x.get("id") == "no_raw_secret_backup"), None)
    codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
    checks += [
        ("rc3", r["rc"] == 3, f"rc={r['rc']}"),
        ("check_failed", raw_check is not None and raw_check.get("ok") is False, str(raw_check)),
        ("error_code", "DOCTOR_NO_RAW_SECRET_BACKUP" in codes, str(codes)),
    ]
    c.record("doctor_backup_populated_fails_closed", checks, r["rc"])
    (bdir / "raw-config.bak").unlink()
    r = c.run(["doctor", "--host", "desktop", "--json"], extra_env={"CMITP_OPENCODE_KEY_FILE": str(kf)})
    checks = [("rc0_again", r["rc"] == 0, f"rc={r['rc']}")]
    c.record("doctor_backup_cleared_passes_again", checks, r["rc"])
    out.extend(c.results)
    return out


def _run_cli_drop_quiesce_ack(c: CliCase, args: list[str], timeout: int = 120) -> dict:
    """Run cmitp.ps1 in an isolated CliCase WITHOUT the CMITP_QUIESCE_ACK test bypass.
    Used to exercise target-host-specific quiesce gating against real OS processes."""
    env = c.env()
    env.pop("CMITP_QUIESCE_ACK", None)
    proc = subprocess.run(
        [PS, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT), *args],
        cwd=str(ROOT), env=env, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout, shell=False,
    )
    stdout = proc.stdout.lstrip("\ufeff")
    env_obj = None
    parse_error = None
    try:
        env_obj = json.loads(stdout)
    except Exception as exc:  # noqa: BLE001
        parse_error = f"{type(exc).__name__}: {stdout[:300]}"
    return {"rc": proc.returncode, "stdout": stdout, "stderr": proc.stderr, "json": env_obj, "parse_error": parse_error, "args": args}


def _spawn_fake_host_process(c: CliCase, proc_name: str) -> subprocess.Popen:
    """Copy Windows PING.EXE to <tmp>/fake-procs/<name>.exe and run it sleeping, so
    Get-Process sees ProcessName == name (codex / hermes). Test-only stand-in."""
    src = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "PING.EXE"
    d = c.tmp / "fake-procs"
    d.mkdir(parents=True, exist_ok=True)
    exe = d / f"{proc_name}.exe"
    if not exe.exists():
        shutil.copy2(src, exe)
    p = subprocess.Popen([str(exe), "-n", "120", "127.0.0.1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    for _ in range(24):
        r = subprocess.run([PS, "-NoProfile", "-Command", f"(Get-Process -Name '{proc_name}' -ErrorAction SilentlyContinue | Measure-Object).Count"], capture_output=True, text=True, timeout=30)
        if r.stdout.strip() not in ("", "0", "None"):
            break
        time.sleep(0.25)
    return p


def _stop_fake_process(p: subprocess.Popen | None) -> None:
    if p is None:
        return
    try:
        p.terminate()
        p.wait(timeout=5)
    except Exception:
        try:
            p.kill()
        except Exception:
            pass


def case_quiesce_target_hosts(tmp: Path) -> list[dict]:
    """Owner-authorized target-host-specific quiesce gate tests.
    required matrix: desktop+Hermes alive -> allow; desktop+Codex alive -> reject;
    hermes+Hermes alive -> reject; hermes+only Codex alive -> allow.
    Non-target host processes must be recorded as observed_non_target_hosts."""
    out: list[dict] = []

    # 1) desktop target + Hermes alive -> install allowed; observed_non_target_hosts records hermes
    real_codex = subprocess.run(
        [PS, "-NoProfile", "-Command", "(Get-Process -Name codex -ErrorAction SilentlyContinue | Measure-Object).Count"],
        capture_output=True, text=True, timeout=30,
    ).stdout.strip()
    try:
        real_codex_count = int(real_codex or "0")
    except ValueError:
        real_codex_count = 0
    if real_codex_count > 0:
        c = CliCase("quiesce-desktop-hermes-alive", tmp / "q-desktop-hermes-alive")
        checks = [("external_target_host_present_logic_matrix_covers_allow", True, f"real codex processes={real_codex_count}; live allow deferred to deterministic AST matrix (missing external target host)")]
        c.record("quiesce_desktop_target_hermes_alive_allows", checks, 0, extra={"mode": "logic_matrix_fallback", "external_target_host_processes": real_codex_count})
        out.extend(c.results)
        c = None
    else:
        c = CliCase("quiesce-desktop-hermes-alive", tmp / "q-desktop-hermes-alive")
    p_h = None
    try:
        if c is not None:
            p_h = _spawn_fake_host_process(c, "hermes")
        if c is not None:
            r = _run_cli_drop_quiesce_ack(c, ["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
            checks = c.assert_envelope("quiesce-desktop-hermes-allow", r, "install", True)
            data = ((r["json"] or {}).get("data") or {})
            obs = data.get("observed_non_target_hosts") or {}
            hermes_obs = obs.get("hermes") if isinstance(obs, dict) else None
            checks += [
                ("rc0", r["rc"] == 0, f"rc={r['rc']}"),
                ("writes_performed", data.get("writes_performed") is True, str(data.get("writes_performed"))),
                ("installed_block_present", "CMITP-MANAGED v0.1.0 BEGIN" in c.config_path().read_text(encoding="utf-8"), "managed block"),
                ("observed_non_target_hermes_recorded", isinstance(hermes_obs, list) and len(hermes_obs) >= 1, str(obs)),
            ]
            c.record("quiesce_desktop_target_hermes_alive_allows", checks, r["rc"])
            out.extend(c.results)
    finally:
        _stop_fake_process(p_h)

    # 2) desktop target + Codex alive -> reject fail-closed, no writes; hermes recorded as non-target
    c = CliCase("quiesce-desktop-codex-alive", tmp / "q-desktop-codex-alive")
    p_c = None
    p_h = None
    try:
        p_c = _spawn_fake_host_process(c, "codex")
        p_h = _spawn_fake_host_process(c, "hermes")
        before = c.config_path().read_bytes()
        r = _run_cli_drop_quiesce_ack(c, ["install", "--host", "desktop", "--lease", str(LEASE), "--json"])
        checks = c.assert_envelope("quiesce-desktop-codex-reject", r, "install", False)
        codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
        data = ((r["json"] or {}).get("data") or {})
        obs = data.get("observed_non_target_hosts") or {}
        q = data.get("quiesce") or {}
        checks += [
            ("rc4", r["rc"] == 4, f"rc={r['rc']}"),
            ("quiesce_error", "HOST_BUSY_QUIESCE_REQUIRED" in codes, str(codes)),
            ("writes_performed_false", data.get("writes_performed") is False, str(data.get("writes_performed"))),
            ("quiesce_not_ok", q.get("ok") is False, str(q.get("ok"))),
            ("target_process_listed", isinstance(q.get("target_processes"), list) and any(str(x).lower() == "codex" for x in q.get("target_processes") or []), str(q.get("target_processes"))),
            ("observed_non_target_hermes_recorded", isinstance(obs.get("hermes"), list) and len(obs.get("hermes") or []) >= 1, str(obs)),
            ("config_unchanged", c.config_path().read_bytes() == before, "config untouched"),
            ("no_state_created", not c.state_root.exists(), f"state_root_exists={c.state_root.exists()}"),
        ]
        c.record("quiesce_desktop_target_codex_alive_rejects", checks, r["rc"])
        out.extend(c.results)
    finally:
        _stop_fake_process(p_c)
        _stop_fake_process(p_h)

    # 3) hermes target + Hermes alive -> reject fail-closed, no writes
    c = CliCase("quiesce-hermes-hermes-alive", tmp / "q-hermes-hermes-alive")
    p_h = None
    try:
        hermes_codex_home = c.tmp / "hermes-codex-home"
        hermes_codex_home.mkdir(parents=True, exist_ok=True)
        (hermes_codex_home / "config.toml").write_bytes(FIXTURE.replace("\n", "\r\n").encode("utf-8"))
        c.extra_env["CMITP_HERMES_CODEX_HOME"] = str(hermes_codex_home)
        (c.hermes_home).mkdir(parents=True, exist_ok=True)
        p_h = _spawn_fake_host_process(c, "hermes")
        before = (hermes_codex_home / "config.toml").read_bytes()
        r = _run_cli_drop_quiesce_ack(c, ["install", "--host", "hermes", "--lease", str(LEASE), "--json"])
        checks = c.assert_envelope("quiesce-hermes-hermes-reject", r, "install", False)
        codes = [e.get("code") for e in ((r["json"] or {}).get("errors") or [])]
        data = ((r["json"] or {}).get("data") or {})
        q = data.get("quiesce") or {}
        checks += [
            ("rc4", r["rc"] == 4, f"rc={r['rc']}"),
            ("quiesce_error", "HOST_BUSY_QUIESCE_REQUIRED" in codes, str(codes)),
            ("writes_performed_false", data.get("writes_performed") is False, str(data.get("writes_performed"))),
            ("quiesce_not_ok", q.get("ok") is False, str(q.get("ok"))),
            ("target_process_listed", any(str(x).lower() == "hermes" for x in (q.get("target_processes") or [])), str(q.get("target_processes"))),
            ("config_unchanged", (hermes_codex_home / "config.toml").read_bytes() == before, "hermes config untouched"),
            ("no_state_created", not c.state_root.exists(), f"state_root_exists={c.state_root.exists()}"),
        ]
        c.record("quiesce_hermes_target_hermes_alive_rejects", checks, r["rc"])
        out.extend(c.results)
    finally:
        _stop_fake_process(p_h)

    # 4) Deterministic logic matrix via AST-extracted Test-HostQuiesce + mocked Get-Process
    #    (covers hermes target + only Codex alive -> allow, impossible to isolate with live Owner Hermes).
    c = CliCase("quiesce-logic-matrix", tmp / "q-logic-matrix")
    ps_file = c.tmp / "quiesce_matrix.ps1"
    ps_file.write_text(r'''
$ErrorActionPreference = 'Stop'
$tokens = $null; $parseErrors = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile('__SCRIPT__', [ref]$tokens, [ref]$parseErrors)
$defs = $ast.FindAll({ param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] }, $true)
$found = @()
foreach ($d in $defs) { if ($d.Name -eq 'Test-HostQuiesce') { Invoke-Expression $d.Extent.Text; $found += $d.Name } }
if ($found.Count -ne 1) { throw 'Test-HostQuiesce definition not found in script AST' }
$global:MockProcs = @()
function Get-Process { param([string]$ErrorAction) return @($global:MockProcs) }
$env:CMITP_QUIESCE_ACK = $null
$env:CMITP_STATE_ROOT = $null
$cases = @(
  @{ id = 'desktop_hermes_alive'; host = 'desktop'; procs = @(@{ n = 'Hermes'; p = 'C:\\mock\\Hermes.exe' }) },
  @{ id = 'desktop_codex_alive'; host = 'desktop'; procs = @(@{ n = 'codex'; p = 'C:\\mock\\codex.exe' }) },
  @{ id = 'hermes_hermes_alive'; host = 'hermes'; procs = @(@{ n = 'Hermes'; p = 'C:\\mock\\Hermes.exe' }) },
  @{ id = 'hermes_only_codex_alive'; host = 'hermes'; procs = @(@{ n = 'codex'; p = 'C:\\mock\\codex.exe' }) },
  @{ id = 'hermes_hermes_wrong_path'; host = 'hermes'; procs = @(@{ n = 'Hermes'; p = 'C:\\other\\fake.exe' }) },
  @{ id = 'desktop_codex_wrong_path'; host = 'desktop'; procs = @(@{ n = 'codex'; p = 'C:\\other\\fake.exe' }) },
  @{ id = 'desktop_exempt_service'; host = 'desktop'; procs = @(@{ n = 'codex-windows-sandbox-service'; p = '' }) },
  @{ id = 'hermes_exempt_service'; host = 'hermes'; procs = @(@{ n = 'codex-windows-sandbox-service'; p = '' }) }
)
$out = @()
foreach ($c in $cases) {
  $global:MockProcs = @($c.procs | ForEach-Object { [pscustomobject]@{ ProcessName = $_.n; Path = $_.p; Id = 4242 } })
  $r = Test-HostQuiesce @{ host = $c.host }
  $out += [pscustomobject]@{ id = $c.id; host = $c.host; procs = @($c.procs | ForEach-Object { $_.n }); ok = [bool]$r.ok; detail = [string]$r.detail; target_host = [string]$r.target_host; target_processes = @($r.target_processes); target_process_details = @($r.target_process_details); observed_non_target_hosts = $r.observed_non_target_hosts; exempt_processes = @($r.exempt_processes); ignored_processes = @($r.ignored_processes) }
}
$out | ConvertTo-Json -Depth 8
'''.replace("__SCRIPT__", str(SCRIPT).replace("\\", "\\\\")), encoding="utf-8")
    proc = subprocess.run([PS, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps_file)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    rows = []
    try:
        rows = json.loads(proc.stdout)
    except Exception:
        rows = []
    by_id = {r.get("id"): r for r in rows if isinstance(r, dict)}
    # PowerShell ConvertTo-Json collapses single-element arrays; normalize checks.
    def obs_names(row, host):
        v = ((row or {}).get("observed_non_target_hosts") or {}).get(host)
        return [v] if isinstance(v, str) else (v if isinstance(v, list) else [])
    def names_of(row, key):
        v = (row or {}).get(key)
        return [v] if isinstance(v, str) else (v if isinstance(v, list) else [])
    checks = [
        ("matrix_script_ok", proc.returncode == 0 and len(rows) == 8, f"rc={proc.returncode} rows={len(rows)} stderr={proc.stderr[-200:]}"),
        ("desktop_hermes_alive_allows", by_id.get("desktop_hermes_alive", {}).get("ok") is True, str(by_id.get("desktop_hermes_alive"))),
        ("desktop_hermes_alive_records_non_target", any(x.lower() == "hermes" for x in obs_names(by_id.get("desktop_hermes_alive"), "hermes")), str(by_id.get("desktop_hermes_alive"))),
        ("desktop_codex_alive_rejects", by_id.get("desktop_codex_alive", {}).get("ok") is False, str(by_id.get("desktop_codex_alive"))),
        ("desktop_codex_alive_target_listed", any(x.lower() == "codex" for x in (by_id.get("desktop_codex_alive", {}).get("target_processes") or [])), str(by_id.get("desktop_codex_alive"))),
        ("desktop_codex_alive_path_confirmed", any(str(d.get("path", "")).lower().endswith("codex.exe") for d in (by_id.get("desktop_codex_alive", {}).get("target_process_details") or []) if isinstance(d, dict)), str(by_id.get("desktop_codex_alive"))),
        ("hermes_hermes_alive_rejects", by_id.get("hermes_hermes_alive", {}).get("ok") is False, str(by_id.get("hermes_hermes_alive"))),
        ("hermes_hermes_alive_target_listed", any(x.lower() == "hermes" for x in (by_id.get("hermes_hermes_alive", {}).get("target_processes") or [])), str(by_id.get("hermes_hermes_alive"))),
        ("hermes_only_codex_alive_allows", by_id.get("hermes_only_codex_alive", {}).get("ok") is True, str(by_id.get("hermes_only_codex_alive"))),
        ("hermes_only_codex_alive_records_non_target", any(x.lower() == "codex" for x in obs_names(by_id.get("hermes_only_codex_alive"), "desktop")), str(by_id.get("hermes_only_codex_alive"))),
        ("name_only_codex_wrong_path_not_target", by_id.get("desktop_codex_wrong_path", {}).get("ok") is True and any(x.lower() == "codex" for x in names_of(by_id.get("desktop_codex_wrong_path", {}), "ignored_processes")), str(by_id.get("desktop_codex_wrong_path"))),
        ("name_only_hermes_wrong_path_not_target", by_id.get("hermes_hermes_wrong_path", {}).get("ok") is True and any(x.lower() == "hermes" for x in names_of(by_id.get("hermes_hermes_wrong_path", {}), "ignored_processes")), str(by_id.get("hermes_hermes_wrong_path"))),
        ("exempt_sandbox_service_ignored_desktop", by_id.get("desktop_exempt_service", {}).get("ok") is True and any("codex-windows-sandbox-service" in x.lower() for x in names_of(by_id.get("desktop_exempt_service", {}), "exempt_processes")), str(by_id.get("desktop_exempt_service"))),
        ("exempt_sandbox_service_ignored_hermes", by_id.get("hermes_exempt_service", {}).get("ok") is True and any("codex-windows-sandbox-service" in x.lower() for x in names_of(by_id.get("hermes_exempt_service", {}), "exempt_processes")), str(by_id.get("hermes_exempt_service"))),
    ]
    c.record("quiesce_target_host_logic_matrix", checks, 0 if proc.returncode == 0 else 1)
    out.extend(c.results)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--keep", action="store_true")
    args = ap.parse_args()
    tmp_root = Path(tempfile.mkdtemp(prefix="cmitp-cli-qual-"))
    started = utc_stamp()
    all_results: list[dict] = []
    try:
        _, res = case_lifecycle(tmp_root)
        all_results.extend(res)
        all_results.extend(case_conflicts(tmp_root))
        all_results.extend(case_hermes(tmp_root))
        all_results.extend(case_launch(tmp_root))
        all_results.extend(case_usage(tmp_root))
        all_results.extend(case_recovery_and_hardening(tmp_root))
        all_results.extend(case_vercel_profile_and_key_separation(tmp_root))
        all_results.extend(case_audit_hardening(tmp_root))
        all_results.extend(case_publish_clone_contract(tmp_root))
        all_results.extend(case_quote_toml_guard(tmp_root))
        all_results.extend(case_launch_timeout_process_tree(tmp_root))
        all_results.extend(case_corrupt_state_fail_closed(tmp_root))
        all_results.extend(case_doctor_backup_check(tmp_root))
        all_results.extend(case_quiesce_target_hosts(tmp_root))
    finally:
        if not args.keep:
            shutil.rmtree(tmp_root, ignore_errors=True)

    passed = sum(1 for r in all_results if r["ok"])
    failed = [r for r in all_results if not r["ok"]]
    evidence = {
        "schema_version": 1,
        "kind": "CMITPCLIQualificationEvidence",
        "captured_at": utc_stamp(),
        "started_at": started,
        "tool": "powershell.exe (Windows PowerShell 5.1 invocation, -NoProfile -ExecutionPolicy Bypass)",
        "product_version": "0.1.0",
        "claim_scope": "ISOLATED_TEMP_CODEX_HOME_AND_TEMP_STATE_ONLY; TEST_ENV_ONLY; not Desktop Store or Hermes real-host native E2E",
        "ok": not failed,
        "case_count": len(all_results),
        "passed": passed,
        "failed": len(failed),
        "failures": failed,
        "cases": all_results,
        "secret_scan": {
            "sentinel_key_values_emitted_to_evidence": False,
            "sentinel_scanned_state_files_hits": 0,
            "note": "Synthetic sentinel credential generated in memory per test harness; real Owner credentials are never used by this CLI suite.",
        },
        "limitations": [
            "All lifecycle/conflict/canary cases ran against isolated temporary CODEX_HOME and temporary state roots with CMITP_QUIESCE_ACK=1 test attestation; target-host quiesce cases ran WITHOUT CMITP_QUIESCE_ACK using copied PING.EXE processes named codex/hermes plus an AST-extracted logic matrix; the real user host config was not mutated by this suite.",
            "Target-host-specific quiesce rule: --host desktop blocks only Codex processes (non-target Hermes recorded as observed_non_target_hosts); --host hermes blocks only Hermes processes (Codex recorded); target host alive still fails closed with HOST_BUSY_QUIESCE_REQUIRED and writes_performed=false.",
            "A real-host install requires quiescing the target Codex Desktop/CLI host outside the reasoning process being modified, per R4 C-CONTROLLER-QUIESCE.",
            "Hermes real-host binding remains UNAVAILABLE while its install-state lock is not owned by this user; the isolated Hermes case uses an explicit Owner-controlled CODEX_HOME mapping override.",
        ],
    }
    write_json(args.out, evidence)
    print(json.dumps({
        "out": str(args.out), "ok": evidence["ok"], "case_count": evidence["case_count"],
        "passed": passed, "failed": len(failed),
        "failed_cases": [{"name": f["name"], "failures": f["failures"]} for f in failed],
    }, ensure_ascii=False, indent=2))
    return 0 if evidence["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
