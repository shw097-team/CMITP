from __future__ import annotations

import contextlib
import http.server
import json
import os
import pathlib
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[3]
PRODUCT = ROOT / "CMITP"
SCRIPTS = PRODUCT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import cmitp_key_switch as core  # noqa: E402

GUI_IMPORT_ERROR: str | None = None
try:
    import cmitp_key_switch_gui as gui  # noqa: E402
except Exception as exc:  # pragma: no cover
    gui = None  # type: ignore
    GUI_IMPORT_ERROR = type(exc).__name__


def fake_key(tag: str = "A") -> str:
    return "FAKEKEY_" + tag + "_" + uuid.uuid4().hex


class StubServer:
    def __init__(self) -> None:
        outer = self
        self.requests: list[dict] = []
        self.routes: dict[str, tuple[int, object]] = {}
        self.delay = 0.0

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args):  # noqa: D401
                return

            def do_GET(self):  # noqa: N802
                outer.requests.append(
                    {
                        "path": self.path,
                        "authorization": self.headers.get("Authorization", ""),
                        "user_agent": self.headers.get("User-Agent", ""),
                    }
                )
                if outer.delay:
                    time.sleep(outer.delay)
                route = outer.routes.get(self.path, (404, b"{}"))
                status, body = route
                if isinstance(body, str):
                    body = body.encode("utf-8")
                elif isinstance(body, (dict, list)):
                    body = json.dumps(body).encode("utf-8")
                try:
                    self.send_response(int(status))
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                except OSError:
                    pass

        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.httpd.daemon_threads = True
        self.port = self.httpd.server_address[1]
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    @property
    def base(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def __enter__(self) -> "StubServer":
        self.thread.start()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=3)


class KeySwitchTestBase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="cmitp-ks-test-"))
        core.secure_owner_only(self.tmp)
        self.vstore = self.tmp / "cmitp-keys.env"
        self.gostore = self.tmp / "opencode-go-key.txt"
        self.old_ai = fake_key("OLD_AI")
        self.old_mon = fake_key("OLD_MON")
        self.old_go = fake_key("OLD_GO")
        self._write_secure(
            self.vstore,
            f"# fake env\nAI_GATEWAY_API_KEY={self.old_ai}\nVERCEL_GATEWAY_MONITOR_KEY={self.old_mon}\n".encode(),
        )
        self._write_secure(self.gostore, (self.old_go + "\n").encode())
        self.reg_root = f"Software\\CMITP-Card34-Test\\{uuid.uuid4().hex}"
        if core.winreg is not None:
            with core.winreg.CreateKeyEx(
                core.winreg.HKEY_CURRENT_USER,
                self.reg_root,
                0,
                core.winreg.KEY_SET_VALUE | core.winreg.KEY_READ,
            ) as k:
                core.winreg.SetValueEx(k, "OPENCODE_API_KEY", 0, core.winreg.REG_SZ, self.old_go)
        self._extra_reg_roots: list[str] = [self.reg_root]
        self.fake_codex_success = self._make_fake_codex("success_vercel", "AI_GATEWAY_API_KEY", ["OPENCODE_API_KEY", "VERCEL_GATEWAY_MONITOR_KEY"])
        self.fake_codex_go = self._make_fake_codex("success_go", "OPENCODE_API_KEY", ["AI_GATEWAY_API_KEY", "VERCEL_GATEWAY_MONITOR_KEY"])

    def tearDown(self) -> None:
        if core.winreg is not None:
            for root in self._extra_reg_roots:
                try:
                    core.winreg.DeleteKey(core.winreg.HKEY_CURRENT_USER, root)
                except OSError:
                    pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _write_secure(self, path: pathlib.Path, data: bytes) -> None:
        path.write_bytes(data)
        core.secure_owner_only(path)

    def _make_fake_codex(
        self, name: str, required_env: str, forbidden_env: list[str]
    ) -> pathlib.Path:
        p = self.tmp / f"fake_codex_{name}.py"
        script = f"""import os, sys, time
args = sys.argv[1:]
mode = "{name}"
out = None
if "--output-last-message" in args:
    out = args[args.index("--output-last-message") + 1]
required = "{required_env}"
forbidden = {forbidden_env!r}
if not os.environ.get(required):
    sys.exit(31)
for f in forbidden:
    if os.environ.get(f):
        sys.exit(32)
if os.environ.get("CMITP_KEYSTORE_FILE") or os.environ.get("CMITP_OPENCODE_KEY_FILE"):
    sys.exit(33)
if mode.startswith("badmarker"):
    text = "NOT_THE_MARKER"
elif mode.startswith("exitfail"):
    sys.exit(9)
elif mode.startswith("sleep"):
    time.sleep(5)
    text = "CMITP_KEY_OK"
else:
    text = "CMITP_KEY_OK"
if out:
    open(out, "w", encoding="utf-8").write(text)
print(text)
"""
        p.write_text(script, encoding="utf-8")
        return p

    def _make_codex_variant(self, name: str, required_env: str) -> pathlib.Path:
        forbidden = [
            k
            for k in ("OPENCODE_API_KEY", "AI_GATEWAY_API_KEY", "VERCEL_GATEWAY_MONITOR_KEY")
            if k != required_env
        ]
        return self._make_fake_codex(
            name,
            required_env,
            forbidden,
        )

    def _config(
        self,
        endpoints: dict[str, str] | None = None,
        *,
        minimal: bool = False,
        codex_bin: str | pathlib.Path | None = None,
        test_fault: dict | None = None,
        timeout: float = 5.0,
        codex_timeout: float = 3.0,
        keep: int = 5,
    ) -> core.KeySwitchConfig:
        cfg = core.KeySwitchConfig(
            keystore_file=str(self.vstore),
            opencode_key_file=str(self.gostore),
            registry_root=self.reg_root,
            registry_value_name="OPENCODE_API_KEY",
            backup_keep_per_key=keep,
            backup_retention_days=30,
            minimal_session_smoke=minimal,
            probe_timeout_sec=timeout,
            codex_smoke_timeout_sec=codex_timeout,
            codex_bin=str(codex_bin) if codex_bin is not None else None,
            test_mode=True,
            test_endpoints=endpoints or {},
            test_fault=test_fault,
        )
        cfg.validate()
        return cfg

    def _models_routes(self, srv: StubServer, status: int = 200, body: object | None = None) -> None:
        srv.routes["/models"] = (
            status,
            body
            if body is not None
            else {"object": "list", "data": [{"id": "deepseek/deepseek-v4.1-flash-1214"}]},
        )

    def _credits_routes(self, srv: StubServer, status: int = 200, body: object | None = None) -> None:
        srv.routes["/credits"] = (
            status,
            body
            if body is not None
            else {"token_pass": {"granted": 5, "remaining": 4.5, "total_used": 0.5}},
        )

    def _usage_routes(self, srv: StubServer, status: int = 200, body: object | None = None) -> None:
        srv.routes["/usage"] = (
            status,
            body
            if body is not None
            else {
                "usage": {
                    "rolling": {"percent": 1},
                    "weekly": {"percent": 2},
                    "monthly": {"percent": 3},
                }
            },
        )

    def _read_map(self, path: pathlib.Path | None = None) -> dict[str, str]:
        p = path or self.vstore
        return core._parse_env_store(p.read_bytes(), "test")["mapping"]

    def _backup_files(self) -> list[pathlib.Path]:
        bdir = self.vstore.parent / core.ROTATION_DIR_NAME / "backups"
        if not bdir.is_dir():
            return []
        return sorted(
            p for p in bdir.iterdir() if p.is_file() and core.BACKUP_RE.match(p.name)
        )

    def _journal_path(self, store: pathlib.Path | None = None) -> pathlib.Path:
        s = store or self.vstore
        return s.parent / core.ROTATION_DIR_NAME / "txn" / "active.json"

    def _write_config_file(self, cfg: core.KeySwitchConfig, name: str = "config.json") -> pathlib.Path:
        p = self.tmp / name
        p.write_text(
            json.dumps(dataclasses_asdict(cfg), ensure_ascii=True),
            encoding="utf-8",
        )
        return p


def dataclasses_asdict(cfg: core.KeySwitchConfig) -> dict:
    return {
        "keystore_file": cfg.keystore_file,
        "opencode_key_file": cfg.opencode_key_file,
        "registry_root": cfg.registry_root,
        "registry_value_name": cfg.registry_value_name,
        "backup_keep_per_key": cfg.backup_keep_per_key,
        "backup_retention_days": cfg.backup_retention_days,
        "minimal_session_smoke": cfg.minimal_session_smoke,
        "probe_timeout_sec": cfg.probe_timeout_sec,
        "codex_smoke_timeout_sec": cfg.codex_smoke_timeout_sec,
        "codex_bin": cfg.codex_bin,
        "test_mode": cfg.test_mode,
        "test_endpoints": cfg.test_endpoints,
        "test_fault": cfg.test_fault,
    }


class TestCoreRotation(KeySwitchTestBase):
    def test_positive_vercel_inference_rotation_and_secret_hygiene(self) -> None:
        new_ai = fake_key("NEW_AI")
        old_bytes = self.vstore.read_bytes()
        with StubServer() as srv:
            self._models_routes(srv)
            self._credits_routes(srv)
            cfg = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"},
                minimal=True,
                codex_bin=self.fake_codex_success,
            )
            rep = core.rotate_key("AI_GATEWAY_API_KEY", candidate=new_ai, config=cfg)
            self.assertTrue(rep["ok"], rep)
            self.assertEqual(
                rep["test_status"], "PASS:VERCEL_MODELS_200;SESSION_OK", rep
            )
            self.assertFalse(rep["rollback_performed"])
            self.assertEqual(self._read_map()["AI_GATEWAY_API_KEY"], new_ai)
            self.assertEqual(self._read_map()["VERCEL_GATEWAY_MONITOR_KEY"], self.old_mon)
            self.assertEqual(len(srv.requests), 1)
            self.assertEqual(srv.requests[0]["path"], "/models")
            self.assertEqual(srv.requests[0]["authorization"], f"Bearer {new_ai}")
            backups = self._backup_files()
            self.assertEqual(len(backups), 1)
            self.assertEqual(backups[0].read_bytes(), old_bytes)
            self.assertTrue(core.is_owner_only(backups[0]))
            blob = json.dumps(rep)
            for bad in (self.old_ai, self.old_mon, new_ai, str(self.tmp)):
                self.assertNotIn(bad, blob)
            for required in (
                "ok",
                "key_id",
                "store_path_masked",
                "backup_path_masked",
                "test_status",
                "rollback_performed",
                "timestamp",
            ):
                self.assertIn(required, rep)
            self.assertNotIn("sha256", blob.lower())

    def test_positive_vercel_monitor_rotation_never_inference(self) -> None:
        new_mon = fake_key("NEW_MON")
        missing_codex = self.tmp / "must-not-run.py"
        with StubServer() as srv:
            self._models_routes(srv)
            self._credits_routes(srv)
            cfg = self._config(
                {"VERCEL_GATEWAY_MONITOR_KEY": srv.base + "/credits"},
                minimal=True,
                codex_bin=missing_codex,
            )
            rep = core.rotate_key(
                "VERCEL_GATEWAY_MONITOR_KEY", candidate=new_mon, config=cfg
            )
            self.assertTrue(rep["ok"], rep)
            self.assertEqual(rep["test_status"], "PASS:VERCEL_CREDITS_200")
            self.assertEqual(len(srv.requests), 1)
            self.assertEqual(srv.requests[0]["path"], "/credits")
            self.assertEqual(srv.requests[0]["authorization"], f"Bearer {new_mon}")
            m = self._read_map()
            self.assertEqual(m["AI_GATEWAY_API_KEY"], self.old_ai)
            self.assertEqual(m["VERCEL_GATEWAY_MONITOR_KEY"], new_mon)

    def test_positive_go_rotation_syncs_file_and_hkcu(self) -> None:
        new_go = fake_key("NEW_GO")
        old_bytes = self.gostore.read_bytes()
        with StubServer() as srv:
            self._usage_routes(srv)
            cfg = self._config(
                {"OPENCODE_API_KEY": srv.base + "/usage"},
                minimal=True,
                codex_bin=self.fake_codex_go,
            )
            rep = core.rotate_key("OPENCODE_API_KEY", candidate=new_go, config=cfg)
            self.assertTrue(rep["ok"], rep)
            self.assertEqual(rep["test_status"], "PASS:GO_USAGE_200;SESSION_OK")
            self.assertEqual(self.gostore.read_text(encoding="utf-8").strip(), new_go)
            self.assertEqual(core._registry_read("OPENCODE_API_KEY", self.reg_root), new_go)
            self.assertEqual(len(srv.requests), 1)
            self.assertEqual(srv.requests[0]["path"], "/usage")
            self.assertEqual(srv.requests[0]["user_agent"], "CMITP-doctor/0.1")
            self.assertEqual(srv.requests[0]["authorization"], f"Bearer {new_go}")
            self.assertEqual(self._backup_files()[0].read_bytes(), old_bytes)
            blob = json.dumps(rep)
            self.assertNotIn(new_go, blob)
            self.assertNotIn(self.old_go, blob)
            self.assertNotIn(str(self.tmp), blob)

    def test_go_source_drift_fails_closed(self) -> None:
        with core.winreg.OpenKey(
            core.winreg.HKEY_CURRENT_USER,
            self.reg_root,
            0,
            core.winreg.KEY_SET_VALUE,
        ) as k:
            core.winreg.SetValueEx(
                k, "OPENCODE_API_KEY", 0, core.winreg.REG_SZ, fake_key("DRIFT")
            )
        with StubServer() as srv:
            self._usage_routes(srv)
            cfg = self._config({"OPENCODE_API_KEY": srv.base + "/usage"})
            rep = core.rotate_key(
                "OPENCODE_API_KEY", candidate=fake_key("TRY"), config=cfg
            )
            self.assertFalse(rep["ok"])
            self.assertEqual(rep["error_code"], "GO_SOURCE_DRIFT")
            self.assertEqual(self.gostore.read_text(encoding="utf-8").strip(), self.old_go)
            self.assertEqual(len(self._backup_files()), 0)

    def test_probe_failures_rollback_all_codes(self) -> None:
        for status in (401, 403, 429, 500):
            with self.subTest(status=status):
                self._write_secure(
                    self.vstore,
                    f"AI_GATEWAY_API_KEY={self.old_ai}\nVERCEL_GATEWAY_MONITOR_KEY={self.old_mon}\n".encode(),
                )
                with StubServer() as srv:
                    self._models_routes(srv, status=status)
                    cfg = self._config(
                        {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
                    )
                    rep = core.rotate_key(
                        "AI_GATEWAY_API_KEY", candidate=fake_key("BAD"), config=cfg
                    )
                    self.assertFalse(rep["ok"])
                    self.assertTrue(rep["rollback_performed"], rep)
                    self.assertEqual(
                        rep["error_code"], f"LIVE_TEST_FAILED_HTTP_{status}"
                    )
                    self.assertEqual(
                        self._read_map()["AI_GATEWAY_API_KEY"], self.old_ai
                    )
                    self.assertFalse(self._journal_path().exists())

    def test_schema_failures_rollback(self) -> None:
        cases = [
            ("html", "<html>bad</html>"),
            ("bad_schema", {"data": []}),
        ]
        for name, body in cases:
            with self.subTest(name=name):
                self._write_secure(
                    self.vstore,
                    f"AI_GATEWAY_API_KEY={self.old_ai}\nVERCEL_GATEWAY_MONITOR_KEY={self.old_mon}\n".encode(),
                )
                with StubServer() as srv:
                    self._models_routes(srv, body=body)
                    cfg = self._config(
                        {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
                    )
                    rep = core.rotate_key(
                        "AI_GATEWAY_API_KEY", candidate=fake_key("BAD"), config=cfg
                    )
                    self.assertFalse(rep["ok"])
                    self.assertTrue(rep["rollback_performed"])
                    self.assertTrue(rep["error_code"].startswith("LIVE_TEST_FAILED_"))
                    self.assertEqual(
                        self._read_map()["AI_GATEWAY_API_KEY"], self.old_ai
                    )

    def test_minimal_session_failure_and_timeout_rollback(self) -> None:
        bad = self._make_codex_variant("badmarker", "AI_GATEWAY_API_KEY")
        slow = self._make_codex_variant("sleep", "AI_GATEWAY_API_KEY")
        for codex_bin, timeout, expected in (
            (bad, 3.0, "LIVE_TEST_FAILED_SESSION_MARKER_MISSING"),
            (slow, 0.4, "LIVE_TEST_FAILED_SESSION_TIMEOUT"),
        ):
            with self.subTest(codex=str(codex_bin)):
                self._write_secure(
                    self.vstore,
                    f"AI_GATEWAY_API_KEY={self.old_ai}\nVERCEL_GATEWAY_MONITOR_KEY={self.old_mon}\n".encode(),
                )
                with StubServer() as srv:
                    self._models_routes(srv)
                    cfg = self._config(
                        {"AI_GATEWAY_API_KEY": srv.base + "/models"},
                        minimal=True,
                        codex_bin=codex_bin,
                        codex_timeout=timeout,
                    )
                    t0 = time.monotonic()
                    rep = core.rotate_key(
                        "AI_GATEWAY_API_KEY", candidate=fake_key("BAD"), config=cfg
                    )
                    elapsed = time.monotonic() - t0
                    self.assertFalse(rep["ok"])
                    self.assertTrue(rep["rollback_performed"], rep)
                    self.assertEqual(rep["error_code"], expected)
                    self.assertEqual(
                        self._read_map()["AI_GATEWAY_API_KEY"], self.old_ai
                    )
                    self.assertLess(elapsed, 4.0)

    def test_invalid_inputs_fail_before_any_write(self) -> None:
        bads = [
            "",
            "short",
            "x" * 15,
            "x" * 513,
            "FAKEKEY_" + "A" * 20 + "\nsecond",
            'FAKEKEY_"quoted"1234567890',
            "FAKEKEY_\\backslash_1234567890",
        ]
        for i, bad in enumerate(bads):
            with self.subTest(i=i):
                with StubServer() as srv:
                    self._models_routes(srv)
                    cfg = self._config(
                        {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
                    )
                    rep = core.rotate_key("AI_GATEWAY_API_KEY", candidate=bad, config=cfg)
                    self.assertFalse(rep["ok"])
                    self.assertEqual(rep["error_code"], "INVALID_KEY_VALUE")
                    self.assertEqual(self._read_map()["AI_GATEWAY_API_KEY"], self.old_ai)
                    self.assertEqual(len(self._backup_files()), 0)

    def test_input_file_validation_and_hardlink_rejection(self) -> None:
        good = self.tmp / "good-key.txt"
        self._write_secure(good, (fake_key("FILE") + "\n").encode())
        with StubServer() as srv:
            self._models_routes(srv)
            cfg = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
            )
            # success through file path
            rep = core.rotate_key(
                "AI_GATEWAY_API_KEY", input_key_file=good, config=cfg
            )
            self.assertTrue(rep["ok"], rep)
        multi = self.tmp / "multi.txt"
        self._write_secure(multi, b"AAAA\nBBBB\n")
        envfmt = self.tmp / "envfmt.txt"
        self._write_secure(envfmt, b"AI_GATEWAY_API_KEY=FAKEKEY_1234567890123456\n")
        big = self.tmp / "big.txt"
        self._write_secure(big, b"x" * 9000)
        hard = self.tmp / "hardlink.txt"
        os.link(good, hard)
        for p, code in (
            (self.tmp / "missing.txt", "INPUT_KEY_FILE_INVALID"),
            (self.tmp, "INPUT_KEY_FILE_INVALID"),
            (multi, "INPUT_KEY_FILE_INVALID"),
            (envfmt, "INPUT_KEY_FILE_INVALID"),
            (big, "INPUT_KEY_FILE_INVALID"),
            (hard, "INPUT_KEY_FILE_INVALID"),
        ):
            with self.subTest(path=str(p)):
                cfg = self._config({}, minimal=False)
                rep = core.rotate_key(
                    "AI_GATEWAY_API_KEY", input_key_file=p, config=cfg
                )
                self.assertFalse(rep["ok"])
                self.assertEqual(rep["error_code"], code)
                self.assertNotIn(str(self.tmp), json.dumps(rep))
        loose = self.tmp / "loose-acl-key.txt"
        self._write_secure(loose, (fake_key("LOOSE") + "\n").encode())
        subprocess.run(
            ["icacls.exe", str(loose), "/grant", "*S-1-1-0:(R)", "/Q"],
            capture_output=True,
            check=False,
        )
        cfg = self._config({}, minimal=False)
        rep = core.rotate_key(
            "AI_GATEWAY_API_KEY", input_key_file=loose, config=cfg
        )
        self.assertFalse(rep["ok"])
        self.assertEqual(rep["error_code"], "INPUT_KEY_FILE_ACL_INVALID")
        # A normally-created file inside an owner-only directory inherits a single
        # owner ACE; that is acceptable for an input file (store files stay strict).
        drop = self.tmp / "owner-only-drop"
        drop.mkdir()
        core.secure_owner_only(drop)
        inherited = drop / "new-key.txt"
        inherited.write_bytes((fake_key("INHERITED") + "\n").encode())
        self.assertFalse(core.is_owner_only(inherited))
        self.assertTrue(core.is_owner_only(inherited, allow_inherited_ace=True))
        self.assertTrue(core.read_key_input_file(inherited).startswith("FAKEKEY_INHERITED_"))

    def test_store_validation_and_role_collision(self) -> None:
        cases = [
            (
                b"AI_GATEWAY_API_KEY=FAKEKEY_1234567890123456\nAI_GATEWAY_API_KEY=FAKEKEY_6543210987654321\nVERCEL_GATEWAY_MONITOR_KEY=FAKEKEY_2222222222222222\n",
                "STORE_DUPLICATE_KEY",
                "AI_GATEWAY_API_KEY",
            ),
            (
                b"AI_GATEWAY_API_KEY=FAKEKEY_1234567890123456\n",
                "STORE_MISSING_COMPANION_KEY",
                "AI_GATEWAY_API_KEY",
            ),
            (
                b"AI_GATEWAY_API_KEY=FAKEKEY_1234567890123456\nVERCEL_GATEWAY_MONITOR_KEY=FAKEKEY_1234567890123456\n",
                "KEYS_MUST_BE_DISTINCT",
                "AI_GATEWAY_API_KEY",
            ),
            (
                b"AI_GATEWAY_API_KEY=FAKEKEY_1234567890123456\nVERCEL_GATEWAY_MONITOR_KEY=FAKEKEY_2222222222222222\nBROKENLINE\n",
                "STORE_MALFORMED",
                "AI_GATEWAY_API_KEY",
            ),
        ]
        for data, code, kid in cases:
            with self.subTest(code=code):
                self._write_secure(self.vstore, data)
                cfg = self._config({}, minimal=False)
                rep = core.rotate_key(kid, candidate=fake_key("NEW"), config=cfg)
                self.assertFalse(rep["ok"])
                self.assertEqual(rep["error_code"], code)
                self.assertEqual(len(self._backup_files()), 0)
        # candidate equals companion
        self._write_secure(
            self.vstore,
            f"AI_GATEWAY_API_KEY={self.old_ai}\nVERCEL_GATEWAY_MONITOR_KEY={self.old_mon}\n".encode(),
        )
        cfg = self._config({}, minimal=False)
        rep = core.rotate_key(
            "AI_GATEWAY_API_KEY", candidate=self.old_mon, config=cfg
        )
        self.assertFalse(rep["ok"])
        self.assertEqual(rep["error_code"], "KEY_EQUALS_OTHER_ROLE_KEY")

    def test_acl_loose_permissions_rejected(self) -> None:
        subprocess.run(
            ["icacls.exe", str(self.vstore), "/grant", "*S-1-1-0:(R)", "/Q"],
            capture_output=True,
            check=False,
        )
        self.assertFalse(core.is_owner_only(self.vstore))
        with StubServer() as srv:
            self._models_routes(srv)
            cfg = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
            )
            rep = core.rotate_key(
                "AI_GATEWAY_API_KEY", candidate=fake_key("NEW"), config=cfg
            )
            self.assertFalse(rep["ok"])
            self.assertEqual(rep["error_code"], "STORE_ACL_INVALID")
            self.assertEqual(len(srv.requests), 0)
            self.assertEqual(len(self._backup_files()), 0)

    def test_proxy_and_endpoint_env_overrides_do_not_affect_probe(self) -> None:
        cfg = self._config({}, minimal=False)
        names = (
            "CMITP_VERCEL_CREDITS_URL",
            "CMITP_GO_USAGE_URL",
            "HTTP_PROXY",
            "HTTPS_PROXY",
            "http_proxy",
            "https_proxy",
        )
        old = {n: os.environ.get(n) for n in names}
        os.environ["CMITP_VERCEL_CREDITS_URL"] = self._unused_url("credits")
        os.environ["CMITP_GO_USAGE_URL"] = self._unused_url("usage")
        for n in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"):
            os.environ[n] = "http://127.0.0.1:1"
        try:
            self.assertEqual(
                core._probe_url("AI_GATEWAY_API_KEY", cfg),
                core.DEFAULT_AI_MODELS_URL,
            )
            self.assertEqual(
                core._probe_url("VERCEL_GATEWAY_MONITOR_KEY", cfg),
                core.DEFAULT_VERCEL_CREDITS_URL,
            )
            self.assertEqual(
                core._probe_url("OPENCODE_API_KEY", cfg),
                core.DEFAULT_GO_USAGE_URL,
            )
            with StubServer() as srv:
                self._models_routes(srv)
                cfg_local = self._config(
                    {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
                )
                rep = core.rotate_key(
                    "AI_GATEWAY_API_KEY", candidate=fake_key("NOPROXY"), config=cfg_local
                )
                self.assertTrue(rep["ok"], rep)
                self.assertEqual(len(srv.requests), 1)
        finally:
            for n, v in old.items():
                if v is None:
                    os.environ.pop(n, None)
                else:
                    os.environ[n] = v
        with self.assertRaises(core.KeySwitchError) as ctx:
            core.KeySwitchConfig.from_dict(
                {
                    "keystore_file": str(self.vstore),
                    "test_mode": False,
                    "test_endpoints": {"AI_GATEWAY_API_KEY": "http://127.0.0.1/x"},
                }
            )
        self.assertEqual(ctx.exception.code, "CONFIG_TEST_OVERRIDE_FORBIDDEN")

    def test_http_timeout_and_body_too_large_rollback(self) -> None:
        with StubServer() as srv:
            self._models_routes(srv)
            srv.delay = 1.0
            cfg = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"},
                minimal=False,
                timeout=0.2,
            )
            rep = core.rotate_key(
                "AI_GATEWAY_API_KEY", candidate=fake_key("TIMEOUT"), config=cfg
            )
            self.assertFalse(rep["ok"])
            self.assertTrue(rep["rollback_performed"], rep)
            self.assertEqual(rep["error_code"], "LIVE_TEST_FAILED_TIMEOUT")
            self.assertEqual(self._read_map()["AI_GATEWAY_API_KEY"], self.old_ai)
            srv.delay = 0.0
        with StubServer() as srv:
            self._models_routes(srv, body=b"x" * (core.MAX_PROBE_BODY_BYTES + 1))
            cfg = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"},
                minimal=False,
                timeout=3.0,
            )
            rep = core.rotate_key(
                "AI_GATEWAY_API_KEY", candidate=fake_key("BIGBODY"), config=cfg
            )
            self.assertFalse(rep["ok"])
            self.assertTrue(rep["rollback_performed"], rep)
            self.assertEqual(rep["error_code"], "LIVE_TEST_FAILED_BODY_TOO_LARGE")
            self.assertEqual(self._read_map()["AI_GATEWAY_API_KEY"], self.old_ai)

    def _unused_url(self, path: str) -> str:
        return f"http://127.0.0.1:1/{path}"

    def test_manual_rollback_only_selected_key(self) -> None:
        new_ai = fake_key("NEW_AI")
        new_mon = fake_key("NEW_MON")
        with StubServer() as srv:
            self._models_routes(srv)
            self._credits_routes(srv)
            cfg = self._config(
                {
                    "AI_GATEWAY_API_KEY": srv.base + "/models",
                    "VERCEL_GATEWAY_MONITOR_KEY": srv.base + "/credits",
                },
                minimal=False,
            )
            r1 = core.rotate_key("AI_GATEWAY_API_KEY", candidate=new_ai, config=cfg)
            self.assertTrue(r1["ok"], r1)
            r2 = core.rotate_key(
                "VERCEL_GATEWAY_MONITOR_KEY", candidate=new_mon, config=cfg
            )
            self.assertTrue(r2["ok"], r2)
            self.assertTrue(core.backup_available("AI_GATEWAY_API_KEY", config=cfg))
            r3 = core.rollback_last("AI_GATEWAY_API_KEY", config=cfg)
            self.assertTrue(r3["ok"], r3)
            self.assertEqual(r3["operation"], "rollback_last")
            m = self._read_map()
            self.assertEqual(m["AI_GATEWAY_API_KEY"], self.old_ai)
            self.assertEqual(m["VERCEL_GATEWAY_MONITOR_KEY"], new_mon)
            self.assertTrue(
                core.backup_available("VERCEL_GATEWAY_MONITOR_KEY", config=cfg)
            )

    def test_rollback_no_backup(self) -> None:
        cfg = self._config({}, minimal=False)
        rep = core.rollback_last("AI_GATEWAY_API_KEY", config=cfg)
        self.assertFalse(rep["ok"])
        self.assertEqual(rep["error_code"], "NO_PREVIOUS_KEY")
        self.assertTrue(core.is_owner_only(self.vstore))

    def test_backup_retention_and_unknown_file_untouched(self) -> None:
        with StubServer() as srv:
            self._models_routes(srv)
            cfg = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"},
                minimal=False,
                keep=5,
            )
            for i in range(7):
                rep = core.rotate_key(
                    "AI_GATEWAY_API_KEY", candidate=fake_key(f"R{i}"), config=cfg
                )
                self.assertTrue(rep["ok"], rep)
        bdir = self.vstore.parent / core.ROTATION_DIR_NAME / "backups"
        unknown = bdir / "owner-note.txt"
        unknown.write_text("not-a-backup", encoding="utf-8")
        core.secure_owner_only(unknown)
        with StubServer() as srv:
            self._models_routes(srv)
            cfg = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"},
                minimal=False,
                keep=5,
            )
            # trigger one more prune; unknown must remain
            rep = core.rotate_key(
                "AI_GATEWAY_API_KEY", candidate=fake_key("R7"), config=cfg
            )
            self.assertTrue(rep["ok"], rep)
        idx = json.loads((bdir / "index.json").read_text(encoding="utf-8"))
        ai_entries = [e for e in idx["entries"] if e["key_id"] == "AI_GATEWAY_API_KEY"]
        self.assertLessEqual(len(ai_entries), 5)
        self.assertLessEqual(len(self._backup_files()), 5)
        self.assertTrue(unknown.is_file())


class TestFaultInjection(KeySwitchTestBase):
    def test_inprocess_write_and_readback_faults_rollback(self) -> None:
        stages = [
            ("after_backup", False),
            ("after_journal", True),
            ("after_temp_ready", True),
            ("after_replace", True),
            ("after_store_readback", True),
            ("after_env_sync", True),
        ]
        for stage, expect_rb in stages:
            with self.subTest(stage=stage):
                self._write_secure(
                    self.vstore,
                    f"AI_GATEWAY_API_KEY={self.old_ai}\nVERCEL_GATEWAY_MONITOR_KEY={self.old_mon}\n".encode(),
                )
                for p in self._backup_files():
                    p.unlink(missing_ok=True)
                jp = self._journal_path()
                jp.unlink(missing_ok=True)
                with StubServer() as srv:
                    self._models_routes(srv)
                    cfg = self._config(
                        {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
                    )

                    def hook(st: str, target: str = stage) -> None:
                        if st == target:
                            raise core.KeySwitchError("INJECTED_FAIL", phase=st)

                    rep = core.rotate_key(
                        "AI_GATEWAY_API_KEY",
                        candidate=fake_key("FAULT"),
                        config=cfg,
                        fault_callback=hook,
                    )
                    self.assertFalse(rep["ok"])
                    self.assertEqual(rep["rollback_performed"], expect_rb)
                    self.assertEqual(
                        self._read_map()["AI_GATEWAY_API_KEY"], self.old_ai
                    )
                    self.assertFalse(self._journal_path().exists())

    def test_readback_corruption_triggers_rollback(self) -> None:
        new_ai = fake_key("NEW_AI")
        with StubServer() as srv:
            self._models_routes(srv)
            cfg = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
            )

            def hook(st: str) -> None:
                if st == "after_replace":
                    data = self.vstore.read_bytes()
                    data = data.replace(new_ai.encode(), (new_ai[:-1] + "Z").encode())
                    with open(self.vstore, "wb") as fh:
                        fh.write(data)

            rep = core.rotate_key(
                "AI_GATEWAY_API_KEY",
                candidate=new_ai,
                config=cfg,
                fault_callback=hook,
            )
            self.assertFalse(rep["ok"])
            self.assertTrue(rep["rollback_performed"], rep)
            self.assertTrue(rep["error_code"].startswith("READBACK_"), rep)
            self.assertEqual(self._read_map()["AI_GATEWAY_API_KEY"], self.old_ai)
            self.assertFalse(self._journal_path().exists())

    def test_rollback_failure_reports_recovery_required(self) -> None:
        with StubServer() as srv:
            self._models_routes(srv, status=500)
            cfg = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
            )

            def hook(st: str) -> None:
                if st == "after_replace":
                    backups = self._backup_files()
                    self.assertEqual(len(backups), 1)
                    with open(backups[0], "wb") as fh:
                        fh.write(b"corrupted-backup")

            rep = core.rotate_key(
                "AI_GATEWAY_API_KEY",
                candidate=fake_key("NEW"),
                config=cfg,
                fault_callback=hook,
            )
            self.assertFalse(rep["ok"])
            self.assertFalse(rep["rollback_performed"])
            self.assertTrue(rep["recovery_required"])
            self.assertEqual(rep["error_code"], "ROLLBACK_FAILED")
            jp = self._journal_path()
            self.assertTrue(jp.is_file())
            journal = json.loads(jp.read_text(encoding="utf-8"))
            self.assertEqual(journal["phase"], "RECOVERY_REQUIRED")

    def test_commit_cleanup_fault_keeps_committed_new_key(self) -> None:
        new_ai = fake_key("COMMITTED")
        with StubServer() as srv:
            self._models_routes(srv)
            cfg = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
            )

            def hook(st: str) -> None:
                if st == "before_cleanup":
                    raise core.KeySwitchError("CLEANUP_FAULT", phase=st)

            rep = core.rotate_key(
                "AI_GATEWAY_API_KEY",
                candidate=new_ai,
                config=cfg,
                fault_callback=hook,
            )
            self.assertTrue(rep["ok"], rep)
            self.assertEqual(rep["test_status"], "PASS_COMMIT_CLEANUP_DEFERRED")
            self.assertEqual(self._read_map()["AI_GATEWAY_API_KEY"], new_ai)
            self.assertFalse(self._journal_path().exists())

    def test_after_commit_raise_keeps_committed_journal_for_recovery(self) -> None:
        new_ai = fake_key("AFTER_COMMIT")
        with StubServer() as srv:
            self._models_routes(srv)
            cfg = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
            )

            def hook(st: str) -> None:
                if st == "after_commit":
                    raise core.KeySwitchError("AFTER_COMMIT_FAULT", phase=st)

            rep = core.rotate_key(
                "AI_GATEWAY_API_KEY",
                candidate=new_ai,
                config=cfg,
                fault_callback=hook,
            )
            self.assertTrue(rep["ok"], rep)
            self.assertEqual(rep["test_status"], "PASS_COMMIT_CLEANUP_DEFERRED")
            self.assertEqual(self._read_map()["AI_GATEWAY_API_KEY"], new_ai)
            jp = self._journal_path()
            self.assertTrue(jp.is_file())
            self.assertEqual(json.loads(jp.read_text())["phase"], "COMMITTED")
            self.assertFalse(
                core.backup_available("AI_GATEWAY_API_KEY", config=cfg)
            )
            rec = core.recover_pending("AI_GATEWAY_API_KEY", config=cfg)
            self.assertTrue(rec["ok"], rec)
            self.assertFalse(jp.exists())
            self.assertTrue(
                core.backup_available("AI_GATEWAY_API_KEY", config=cfg)
            )
            self.assertEqual(self._read_map()["AI_GATEWAY_API_KEY"], new_ai)

    def test_go_after_env_sync_fault_rolls_back_both_sources(self) -> None:
        with StubServer() as srv:
            self._usage_routes(srv)
            cfg = self._config(
                {"OPENCODE_API_KEY": srv.base + "/usage"}, minimal=False
            )

            def hook(st: str) -> None:
                if st == "after_env_sync":
                    raise core.KeySwitchError("AFTER_ENV_SYNC_FAULT", phase=st)

            rep = core.rotate_key(
                "OPENCODE_API_KEY",
                candidate=fake_key("GO_FAULT"),
                config=cfg,
                fault_callback=hook,
            )
            self.assertFalse(rep["ok"])
            self.assertTrue(rep["rollback_performed"], rep)
            self.assertEqual(self.gostore.read_text(encoding="utf-8").strip(), self.old_go)
            self.assertEqual(core._registry_read("OPENCODE_API_KEY", self.reg_root), self.old_go)
            self.assertFalse(self._journal_path(self.gostore).exists())

    def test_after_probe_fault_rolls_back(self) -> None:
        with StubServer() as srv:
            self._models_routes(srv)
            cfg = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
            )

            def hook(st: str) -> None:
                if st == "after_probe":
                    raise core.KeySwitchError("AFTER_PROBE_FAULT", phase=st)

            rep = core.rotate_key(
                "AI_GATEWAY_API_KEY",
                candidate=fake_key("PROBE_FAULT"),
                config=cfg,
                fault_callback=hook,
            )
            self.assertFalse(rep["ok"])
            self.assertTrue(rep["rollback_performed"], rep)
            self.assertEqual(self._read_map()["AI_GATEWAY_API_KEY"], self.old_ai)
            self.assertFalse(self._journal_path().exists())

    def test_exception_text_not_leaked(self) -> None:
        secret = fake_key("EXC")
        with StubServer() as srv:
            self._models_routes(srv)
            cfg = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
            )

            def hook(st: str) -> None:
                if st == "after_replace":
                    raise RuntimeError(f"boom {secret} {self.tmp}")

            rep = core.rotate_key(
                "AI_GATEWAY_API_KEY",
                candidate=fake_key("NEW"),
                config=cfg,
                fault_callback=hook,
            )
            blob = json.dumps(rep)
            self.assertFalse(rep["ok"])
            self.assertEqual(rep["error_code"], "INTERNAL_ERROR")
            self.assertNotIn(secret, blob)
            self.assertNotIn(str(self.tmp), blob)
            self.assertTrue(rep["rollback_performed"])
            self.assertEqual(self._read_map()["AI_GATEWAY_API_KEY"], self.old_ai)


class TestProcessLockingAndCrashRecovery(KeySwitchTestBase):
    def _run_cli(
        self,
        args: list[str],
        cfg_path: pathlib.Path,
        extra_env: dict[str, str] | None = None,
        timeout: int = 30,
    ) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        for k in list(env):
            if k in {
                "OPENCODE_API_KEY",
                "CMITP_KEYSTORE_FILE",
                "CMITP_OPENCODE_KEY_FILE",
                "CMITP_KEY_SWITCH_CONFIG",
            }:
                env.pop(k, None)
        env.update(extra_env or {})
        cmd = [
            sys.executable,
            "-B",
            str(SCRIPTS / "cmitp_key_switch.py"),
            *args,
            "--config",
            str(cfg_path),
            "--json",
        ]
        return subprocess.run(
            cmd,
            cwd=str(ROOT),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )

    def test_cli_contract_and_secret_scan(self) -> None:
        new_ai = fake_key("CLI")
        key_file = self.tmp / "input-key.txt"
        self._write_secure(key_file, (new_ai + "\n").encode())
        with StubServer() as srv:
            self._models_routes(srv)
            cfg = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
            )
            cfg_path = self._write_config_file(cfg)
            r = self._run_cli(
                [
                    "rotate",
                    "--key-id",
                    "AI_GATEWAY_API_KEY",
                    "--input-key-file",
                    str(key_file),
                ],
                cfg_path,
            )
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            rep = json.loads(r.stdout)
            self.assertTrue(rep["ok"])
            self.assertEqual(rep["key_id"], "AI_GATEWAY_API_KEY")
            for k in (
                "ok",
                "key_id",
                "store_path_masked",
                "backup_path_masked",
                "test_status",
                "rollback_performed",
                "timestamp",
            ):
                self.assertIn(k, rep)
            combined = r.stdout + r.stderr
            for bad in (new_ai, self.old_ai, self.old_mon, str(self.tmp)):
                self.assertNotIn(bad, combined)
                self.assertNotIn(bad.encode().hex(), combined)
            # non-secret state files must not contain the key
            rdir = self.vstore.parent / core.ROTATION_DIR_NAME
            for p in rdir.rglob("*"):
                if p.is_file() and p.parent.name in {"txn", "backups"} and p.name == "index.json":
                    self.assertNotIn(new_ai, p.read_text(encoding="utf-8", errors="ignore"))
                if p.is_file() and p.name == "active.json":
                    self.assertNotIn(new_ai, p.read_text(encoding="utf-8", errors="ignore"))
            # invalid CLI input -> exit 2, JSON still safe
            badfile = self.tmp / "bad.txt"
            self._write_secure(badfile, b"short\n")
            r2 = self._run_cli(
                [
                    "rotate",
                    "--key-id",
                    "AI_GATEWAY_API_KEY",
                    "--input-key-file",
                    str(badfile),
                ],
                cfg_path,
            )
            self.assertEqual(r2.returncode, 2)
            self.assertEqual(json.loads(r2.stdout)["error_code"], "INVALID_KEY_VALUE")

    def test_duplicate_process_lock_returns_busy(self) -> None:
        cfg = self._config({}, minimal=False)
        paths = core.KeySwitchCore(cfg)._prepare_rotation_dirs(self.vstore)
        lock_path = paths["lock"]
        ready = self.tmp / "ready.txt"
        helper = self.tmp / "lock_holder.py"
        helper.write_text(
            "import pathlib, sys, time\n"
            f"sys.path.insert(0, r'{SCRIPTS}')\n"
            "import cmitp_key_switch as c\n"
            "lock = pathlib.Path(sys.argv[1])\n"
            "ready = pathlib.Path(sys.argv[2])\n"
            "with c.RotationLock(lock):\n"
            "    ready.write_text('ready')\n"
            "    time.sleep(8)\n",
            encoding="utf-8",
        )
        proc = subprocess.Popen(
            [sys.executable, "-B", str(helper), str(lock_path), str(ready)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            deadline = time.time() + 5
            while time.time() < deadline and not ready.exists():
                time.sleep(0.05)
            self.assertTrue(ready.exists())
            with StubServer() as srv:
                self._models_routes(srv)
                cfg2 = self._config(
                    {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
                )
                rep = core.rotate_key(
                    "AI_GATEWAY_API_KEY", candidate=fake_key("BUSY"), config=cfg2
                )
                self.assertFalse(rep["ok"])
                self.assertEqual(rep["error_code"], "BUSY_ANOTHER_ROTATION")
                self.assertEqual(len(srv.requests), 0)
                self.assertEqual(self._read_map()["AI_GATEWAY_API_KEY"], self.old_ai)
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except Exception:
                proc.kill()
        # OS lock released after process death
        with StubServer() as srv:
            self._models_routes(srv)
            cfg3 = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
            )
            rep = core.rotate_key(
                "AI_GATEWAY_API_KEY", candidate=fake_key("AFTER"), config=cfg3
            )
            self.assertTrue(rep["ok"], rep)

    def test_real_process_crash_after_replace_recovers(self) -> None:
        new_ai = fake_key("CRASH")
        key_file = self.tmp / "crash-key.txt"
        self._write_secure(key_file, (new_ai + "\n").encode())
        with StubServer() as srv:
            self._models_routes(srv)
            cfg_crash = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"},
                minimal=False,
                test_fault={"stage": "after_replace", "mode": "exit", "code": 77},
            )
            cfg_ok = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
            )
            r = self._run_cli(
                [
                    "rotate",
                    "--key-id",
                    "AI_GATEWAY_API_KEY",
                    "--input-key-file",
                    str(key_file),
                ],
                self._write_config_file(cfg_crash, "cfg-crash.json"),
            )
            self.assertEqual(r.returncode, 77, r.stdout + r.stderr)
            self.assertNotEqual(self._read_map()["AI_GATEWAY_API_KEY"], self.old_ai)
            self.assertTrue(self._journal_path().is_file())
            r2 = self._run_cli(
                ["recover", "--key-id", "AI_GATEWAY_API_KEY"],
                self._write_config_file(cfg_ok, "cfg-ok.json"),
            )
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            rep = json.loads(r2.stdout)
            self.assertTrue(rep["ok"])
            self.assertTrue(rep["rollback_performed"])
            self.assertEqual(self._read_map()["AI_GATEWAY_API_KEY"], self.old_ai)
            self.assertFalse(self._journal_path().exists())

    def test_real_process_crash_after_temp_ready_cleans_temp_on_recovery(self) -> None:
        new_ai = fake_key("TEMPREADY")
        key_file = self.tmp / "temp-ready-key.txt"
        self._write_secure(key_file, (new_ai + "\n").encode())
        with StubServer() as srv:
            self._models_routes(srv)
            cfg_crash = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"},
                minimal=False,
                test_fault={"stage": "after_temp_ready", "mode": "exit", "code": 76},
            )
            cfg_ok = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
            )
            r = self._run_cli(
                [
                    "rotate",
                    "--key-id",
                    "AI_GATEWAY_API_KEY",
                    "--input-key-file",
                    str(key_file),
                ],
                self._write_config_file(cfg_crash, "cfg-temp-crash.json"),
            )
            self.assertEqual(r.returncode, 76, r.stdout + r.stderr)
            leftovers = list(self.tmp.glob(".cmitp-ks-write-*"))
            self.assertEqual(len(leftovers), 1)
            owner_notes = self.tmp / ".cmitp-keys.env.notes"
            owner_swp = self.tmp / ".cmitp-keys.env.swp"
            self._write_secure(owner_notes, b"owner-note")
            self._write_secure(owner_swp, b"owner-swap")
            self.assertEqual(self._read_map()["AI_GATEWAY_API_KEY"], self.old_ai)
            r2 = self._run_cli(
                ["recover", "--key-id", "AI_GATEWAY_API_KEY"],
                self._write_config_file(cfg_ok, "cfg-temp-ok.json"),
            )
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            self.assertFalse(list(self.tmp.glob(".cmitp-ks-write-*")))
            self.assertFalse(list(self.tmp.glob(".cmitp-ks-tmp-*")))
            self.assertTrue(owner_notes.is_file())
            self.assertTrue(owner_swp.is_file())
            self.assertEqual(self._read_map()["AI_GATEWAY_API_KEY"], self.old_ai)
            self.assertFalse(self._journal_path().exists())

    def test_real_process_crash_after_commit_keeps_new_key(self) -> None:
        new_ai = fake_key("COMMIT")
        key_file = self.tmp / "commit-key.txt"
        self._write_secure(key_file, (new_ai + "\n").encode())
        with StubServer() as srv:
            self._models_routes(srv)
            cfg_crash = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"},
                minimal=False,
                test_fault={"stage": "after_commit", "mode": "exit", "code": 78},
            )
            cfg_ok = self._config(
                {"AI_GATEWAY_API_KEY": srv.base + "/models"}, minimal=False
            )
            r = self._run_cli(
                [
                    "rotate",
                    "--key-id",
                    "AI_GATEWAY_API_KEY",
                    "--input-key-file",
                    str(key_file),
                ],
                self._write_config_file(cfg_crash, "cfg-commit-crash.json"),
            )
            self.assertEqual(r.returncode, 78, r.stdout + r.stderr)
            self.assertEqual(self._read_map()["AI_GATEWAY_API_KEY"], new_ai)
            jp = self._journal_path()
            self.assertTrue(jp.is_file())
            self.assertEqual(json.loads(jp.read_text())["phase"], "COMMITTED")
            r2 = self._run_cli(
                ["recover", "--key-id", "AI_GATEWAY_API_KEY"],
                self._write_config_file(cfg_ok, "cfg-commit-ok.json"),
            )
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            rep = json.loads(r2.stdout)
            self.assertTrue(rep["ok"])
            self.assertFalse(rep["rollback_performed"])
            self.assertEqual(self._read_map()["AI_GATEWAY_API_KEY"], new_ai)
            self.assertFalse(jp.exists())

    def test_go_real_process_crash_recovers_file_and_hkcu(self) -> None:
        new_go = fake_key("GO_CRASH")
        key_file = self.tmp / "go-crash-key.txt"
        self._write_secure(key_file, (new_go + "\n").encode())
        with StubServer() as srv:
            self._usage_routes(srv)
            cfg_crash = self._config(
                {"OPENCODE_API_KEY": srv.base + "/usage"},
                minimal=False,
                test_fault={"stage": "after_replace", "mode": "exit", "code": 79},
            )
            cfg_ok = self._config(
                {"OPENCODE_API_KEY": srv.base + "/usage"}, minimal=False
            )
            r = self._run_cli(
                [
                    "rotate",
                    "--key-id",
                    "OPENCODE_API_KEY",
                    "--input-key-file",
                    str(key_file),
                ],
                self._write_config_file(cfg_crash, "cfg-go-crash.json"),
            )
            self.assertEqual(r.returncode, 79, r.stdout + r.stderr)
            self.assertEqual(self.gostore.read_text(encoding="utf-8").strip(), new_go)
            self.assertEqual(core._registry_read("OPENCODE_API_KEY", self.reg_root), self.old_go)
            r2 = self._run_cli(
                ["recover", "--key-id", "OPENCODE_API_KEY"],
                self._write_config_file(cfg_ok, "cfg-go-ok.json"),
            )
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            self.assertTrue(json.loads(r2.stdout)["rollback_performed"])
            self.assertEqual(self.gostore.read_text(encoding="utf-8").strip(), self.old_go)
            self.assertEqual(core._registry_read("OPENCODE_API_KEY", self.reg_root), self.old_go)


class TestGui(KeySwitchTestBase):
    @classmethod
    def setUpClass(cls) -> None:
        if gui is None:
            raise AssertionError(
                f"GUI_IMPORT_FAILED:{GUI_IMPORT_ERROR or 'unknown'}"
            )
        import tkinter as tk

        cls._tk_root = tk.Tk()
        cls._tk_root.withdraw()

    @classmethod
    def tearDownClass(cls) -> None:
        try:
            cls._tk_root.destroy()
        except Exception:
            pass

    def _root(self):
        import tkinter as tk

        root = tk.Toplevel(self._tk_root)
        root.withdraw()
        return root

    def test_gui_widgets_masked_three_buttons_no_usage_and_paste_flow(self) -> None:
        import tkinter as tk

        root = self._root()
        started = threading.Event()
        release = threading.Event()
        calls: list[dict] = []
        cfg = self._config({}, minimal=False)
        secret = fake_key("GUI")

        def fake_rotate(**kwargs):
            calls.append(dict(kwargs))
            started.set()
            release.wait(3)
            return {
                "ok": True,
                "key_id": kwargs["key_id"],
                "test_status": "PASS",
                "rollback_performed": False,
                "recovery_required": False,
            }

        backup_true = lambda kid: True
        app = gui.KeySwitchApp(
            root,
            config_loader=lambda _p: cfg,
            rotate_fn=fake_rotate,
            rollback_fn=lambda **kw: {"ok": True, "key_id": kw["key_id"]},
            backup_fn=backup_true,
        )
        try:
            self.assertEqual(len(app.provider_combo.cget("values")), 3)
            self.assertEqual(str(app.key_entry.cget("show")), "\u2022")
            self.assertEqual(str(app.rotate_btn.cget("text")), "換上並實測")
            self.assertEqual(str(app.rollback_btn.cget("text")), "切回上一把")
            self.assertEqual(str(app.cancel_btn.cget("text")), "取消")
            self.assertNotIn("用量", app.status_var.get())
            self.assertNotIn("餘額", app.status_var.get())
            self.assertEqual(str(app.rollback_btn.cget("state")), "normal")
            app.provider_var.set(gui.PROVIDER_CHOICES[1][0])
            app.key_entry.insert(0, secret)
            app._on_rotate()
            self.assertTrue(started.wait(2))
            self.assertEqual(app.key_entry.get(), "")
            self.assertEqual(len(calls), 1)
            app._on_rotate()  # busy: ignored
            self.assertEqual(len(calls), 1)
            release.set()
            deadline = time.time() + 3
            while time.time() < deadline and app._busy:
                root.update()
                time.sleep(0.02)
            root.update()
            self.assertFalse(app._busy)
            self.assertIn("已換上並實測成功", app.status_var.get())
            self.assertNotIn(secret, app.status_var.get())
            self.assertEqual(calls[0]["candidate"], secret)
        finally:
            app._on_cancel()
            if not app._closed:
                app._closed = True
                root.destroy()

    def test_gui_file_mode_passes_path_only_and_failure_statuses(self) -> None:
        import tkinter as tk

        root = self._root()
        cfg = self._config({}, minimal=False)
        seen: list[dict] = []
        result = {
            "ok": False,
            "key_id": "AI_GATEWAY_API_KEY",
            "error_code": "LIVE_TEST_FAILED_HTTP_401",
            "test_status": "LIVE_TEST_FAILED_HTTP_401",
            "rollback_performed": True,
            "recovery_required": False,
        }
        current_result = [result]

        def fake_rotate(**kwargs):
            seen.append(dict(kwargs))
            return current_result[0]

        app = gui.KeySwitchApp(
            root,
            config_loader=lambda _p: cfg,
            rotate_fn=fake_rotate,
            rollback_fn=lambda **kw: result,
            backup_fn=lambda kid: False,
        )
        try:
            app.provider_var.set(gui.PROVIDER_CHOICES[1][0])
            app.mode_var.set("file")
            app._on_mode_change()
            path = str(self.tmp / "some-key.txt")
            app.path_entry.insert(0, path)
            app._on_rotate()
            deadline = time.time() + 2
            while time.time() < deadline and (app._busy or not seen):
                root.update()
                time.sleep(0.02)
            root.update()
            self.assertEqual(seen[0].get("input_key_file"), path)
            self.assertNotIn("candidate", seen[0])
            self.assertIn("已自動切回上一把", app.status_var.get())
            self.assertEqual(str(app.rollback_btn.cget("state")), "disabled")
            # recovery-required is visually distinct and never claims rollback
            result2 = dict(result)
            result2.update(
                {"recovery_required": True, "rollback_performed": False, "error_code": "ROLLBACK_FAILED"}
            )
            current_result[0] = result2
            app.path_entry.insert(0, path)
            app._on_rotate()
            deadline = time.time() + 2
            while time.time() < deadline and app._busy:
                root.update()
                time.sleep(0.02)
            root.update()
            self.assertIn("需復原", app.status_var.get())
        finally:
            app._on_cancel()
            if not app._closed:
                app._closed = True
                root.destroy()

    def test_gui_cancel_idle_closes(self) -> None:
        root = self._root()
        cfg = self._config({}, minimal=False)
        app = gui.KeySwitchApp(
            root,
            config_loader=lambda _p: cfg,
            rotate_fn=lambda **kw: {"ok": True},
            rollback_fn=lambda **kw: {"ok": True},
            backup_fn=lambda kid: False,
        )
        app._closed = False
        app._on_cancel()
        self.assertTrue(app._closed)

    def test_gui_startup_auto_recovers_pending_transaction(self) -> None:
        root = self._root()
        cfg = self._config({}, minimal=False)
        seen: list[dict] = []

        def fake_recover(**kwargs):
            seen.append(dict(kwargs))
            return {
                "ok": True,
                "key_id": kwargs["key_id"],
                "test_status": "RECOVERED_INTERRUPTED",
                "rollback_performed": True,
                "recovery_required": False,
                "pre_recovery": {
                    "recovered": True,
                    "rollback_performed": True,
                    "committed_transaction_kept": False,
                },
            }

        app = gui.KeySwitchApp(
            root,
            config_loader=lambda _p: cfg,
            rotate_fn=lambda **kw: {"ok": True},
            rollback_fn=lambda **kw: {"ok": True},
            backup_fn=lambda kid: True,
            pending_fn=lambda kid: kid == "AI_GATEWAY_API_KEY",
            recover_fn=fake_recover,
        )
        try:
            deadline = time.time() + 2
            while time.time() < deadline and (app._busy or not seen):
                root.update()
                time.sleep(0.02)
            root.update()
            self.assertEqual(len(seen), 1)
            self.assertEqual(seen[0]["key_id"], "AI_GATEWAY_API_KEY")
            self.assertIn("已自動復原中斷交易", app.status_var.get())
            self.assertEqual(str(app.rollback_btn.cget("state")), "normal")
        finally:
            app._on_cancel()
            if not app._closed:
                app._closed = True
                root.destroy()

    def test_gui_startup_recovery_failure_requires_recovery(self) -> None:
        root = self._root()
        cfg = self._config({}, minimal=False)
        seen: list[dict] = []

        def fake_recover(**kwargs):
            seen.append(dict(kwargs))
            return {
                "ok": False,
                "key_id": kwargs["key_id"],
                "test_status": "RECOVERY_REQUIRED",
                "error_code": "RECOVERY_REQUIRED",
                "rollback_performed": False,
                "recovery_required": True,
            }

        app = gui.KeySwitchApp(
            root,
            config_loader=lambda _p: cfg,
            rotate_fn=lambda **kw: {"ok": True},
            rollback_fn=lambda **kw: {"ok": True},
            backup_fn=lambda kid: False,
            pending_fn=lambda kid: kid == "OPENCODE_API_KEY",
            recover_fn=fake_recover,
        )
        try:
            deadline = time.time() + 2
            while time.time() < deadline and (app._busy or not seen):
                root.update()
                time.sleep(0.02)
            root.update()
            self.assertEqual(seen[0]["key_id"], "OPENCODE_API_KEY")
            self.assertIn("需復原", app.status_var.get())
            self.assertEqual(str(app.rotate_btn.cget("state")), "disabled")
            self.assertEqual(str(app.rollback_btn.cget("state")), "disabled")
            self.assertEqual(str(app.cancel_btn.cget("state")), "normal")
        finally:
            app._on_cancel()
            if not app._closed:
                app._closed = True
                root.destroy()


if __name__ == "__main__":
    unittest.main(verbosity=2)
