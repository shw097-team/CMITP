#!/usr/bin/env python3
"""CMITP quick key-switch mechanical core (卡34).

Shared by the tkinter GUI and background agents.  The core:
  * reads one candidate key from memory or an owner-controlled .txt file,
  * backs up the current credential source to owner-only storage,
  * atomically writes the canonical store with fsync + replace,
  * reads back and verifies every key,
  * runs the VT-02 live probe (and, for inference keys, an optional/configured
    minimal Codex session smoke),
  * automatically restores the verified backup on any failure,
  * keeps a bounded owner-only undo history for "切回上一把".

Security invariants:
  * credential values never appear on argv, stdout/stderr, reports, logs, or UI;
  * all credential files and rotation state are owner-only ACLs, no reparse/hardlinks;
  * the operation lock spans the entire transaction; a second writer fails closed;
  * production endpoints are fixed and never read proxy or endpoint override env.
"""

from __future__ import annotations

import argparse
import ctypes
import ctypes.wintypes as wt
import dataclasses
import datetime as _dt
import hashlib
import hmac
import json
import msvcrt
import os
import pathlib
import re
import secrets as _secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlsplit
import http.client

try:
    import winreg  # type: ignore
except Exception:  # pragma: no cover - non-Windows import only
    winreg = None  # type: ignore

VERSION = "0.1.0"
KEY_IDS = ("OPENCODE_API_KEY", "AI_GATEWAY_API_KEY", "VERCEL_GATEWAY_MONITOR_KEY")
ROLE_SPECS: dict[str, dict[str, Any]] = {
    "OPENCODE_API_KEY": {
        "provider": "opencode-go",
        "role": "inference",
        "store_kind": "single_line",
        "label": "OpenCode Go（推論）",
        "env_name": "OPENCODE_API_KEY",
    },
    "AI_GATEWAY_API_KEY": {
        "provider": "vercel-token-pass",
        "role": "inference",
        "store_kind": "env",
        "companion": "VERCEL_GATEWAY_MONITOR_KEY",
        "label": "Vercel Token Pass（推論）",
        "env_name": "AI_GATEWAY_API_KEY",
    },
    "VERCEL_GATEWAY_MONITOR_KEY": {
        "provider": "vercel-token-pass",
        "role": "monitor",
        "store_kind": "env",
        "companion": "AI_GATEWAY_API_KEY",
        "label": "Vercel Token Pass（監控，唯讀）",
        "env_name": "VERCEL_GATEWAY_MONITOR_KEY",
    },
}

DEFAULT_AI_MODELS_URL = "https://ai-gateway.vercel.sh/codex/v1/models"
DEFAULT_VERCEL_CREDITS_URL = "https://ai-gateway.vercel.sh/v1/credits"
DEFAULT_GO_USAGE_URL = "https://opencode.ai/inference/go/v1/usage"
DEFAULT_ENDPOINTS = {
    "AI_GATEWAY_API_KEY": DEFAULT_AI_MODELS_URL,
    "VERCEL_GATEWAY_MONITOR_KEY": DEFAULT_VERCEL_CREDITS_URL,
    "OPENCODE_API_KEY": DEFAULT_GO_USAGE_URL,
}

MAX_KEY_LEN = 512
MAX_INPUT_FILE_BYTES = 8192
MAX_PROBE_BODY_BYTES = 262144
MAX_SESSION_CAPTURE_BYTES = 65536
MIN_KEY_LEN = 16
ROTATION_DIR_NAME = ".cmitp-key-rotation"
BACKUP_SUFFIX = ".keybak"
BACKUP_RE = re.compile(r"^\d{8}T\d{6}\d{6}Z__[A-Z_]+__[0-9a-f]{8}\.keybak$")
TEMP_NAME_RE = re.compile(r"^\.cmitp-ks-(?:tmp|write)-[A-Za-z0-9_]+$")
DEFAULT_CONFIG_REL = Path("CMITP") / "key-switch" / "config.json"

_PROCESS_LOCK_GUARD = threading.Lock()
_HELD_LOCKS: set[str] = set()


class KeySwitchError(Exception):
    """Fixed-code error; never carries secret values or raw exception text."""

    def __init__(
        self,
        code: str,
        *,
        phase: str = "",
        http_status: int | None = None,
        recovery_required: bool = False,
    ) -> None:
        super().__init__(code)
        self.code = code
        self.phase = phase
        self.http_status = http_status
        self.recovery_required = recovery_required
        self.test_failed = False


class ProbeFailure(Exception):
    """Fixed-code live-probe failure (mapped to test_status + rollback)."""

    def __init__(self, reason: str, *, status_code: int | None = None) -> None:
        super().__init__(reason)
        self.reason = reason
        self.status_code = status_code


def utc_now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _backup_stamp() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _hmac_eq(a: str, b: str) -> bool:
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


def _redact_no_paths(value: Any) -> Any:
    """Defensive: never stringify Path/exception objects into reports."""
    if isinstance(value, Path):
        return value.name
    return value


@dataclass
class KeySwitchConfig:
    keystore_file: str | None = None
    opencode_key_file: str | None = None
    registry_root: str = "Environment"
    registry_value_name: str = "OPENCODE_API_KEY"
    backup_keep_per_key: int = 5
    backup_retention_days: int = 30
    minimal_session_smoke: bool = True
    probe_timeout_sec: float = 15.0
    codex_smoke_timeout_sec: float = 90.0
    codex_bin: str | None = None
    test_mode: bool = False
    test_endpoints: dict[str, str] = field(default_factory=dict)
    test_fault: dict[str, Any] | None = None

    @classmethod
    def from_dict(cls, obj: dict[str, Any]) -> "KeySwitchConfig":
        if not isinstance(obj, dict):
            raise KeySwitchError("CONFIG_INVALID")
        allowed = {f.name for f in dataclasses.fields(cls)}
        unknown = set(obj) - allowed
        if unknown:
            raise KeySwitchError("CONFIG_INVALID")
        cfg = cls(
            keystore_file=obj.get("keystore_file"),
            opencode_key_file=obj.get("opencode_key_file"),
            registry_root=str(obj.get("registry_root", "Environment")),
            registry_value_name=str(obj.get("registry_value_name", "OPENCODE_API_KEY")),
            backup_keep_per_key=int(obj.get("backup_keep_per_key", 5)),
            backup_retention_days=int(obj.get("backup_retention_days", 30)),
            minimal_session_smoke=bool(obj.get("minimal_session_smoke", True)),
            probe_timeout_sec=float(obj.get("probe_timeout_sec", 15.0)),
            codex_smoke_timeout_sec=float(obj.get("codex_smoke_timeout_sec", 90.0)),
            codex_bin=obj.get("codex_bin"),
            test_mode=bool(obj.get("test_mode", False)),
            test_endpoints=dict(obj.get("test_endpoints") or {}),
            test_fault=dict(obj["test_fault"]) if obj.get("test_fault") is not None else None,
        )
        cfg.validate()
        return cfg

    def validate(self) -> None:
        if self.registry_value_name != "OPENCODE_API_KEY":
            raise KeySwitchError("CONFIG_INVALID")
        if not self.test_mode:
            if self.test_endpoints or self.test_fault is not None:
                raise KeySwitchError("CONFIG_TEST_OVERRIDE_FORBIDDEN")
            if self.registry_root != "Environment":
                raise KeySwitchError("CONFIG_TEST_OVERRIDE_FORBIDDEN")
        if not (1 <= self.backup_keep_per_key <= 50):
            raise KeySwitchError("CONFIG_INVALID")
        if not (1 <= self.backup_retention_days <= 3650):
            raise KeySwitchError("CONFIG_INVALID")
        if not (0.1 <= self.probe_timeout_sec <= 300.0):
            raise KeySwitchError("CONFIG_INVALID")
        if not (0.1 <= self.codex_smoke_timeout_sec <= 1800.0):
            raise KeySwitchError("CONFIG_INVALID")
        for value in (self.keystore_file, self.opencode_key_file, self.codex_bin):
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise KeySwitchError("CONFIG_INVALID")
        if self.test_endpoints:
            if set(self.test_endpoints) - set(KEY_IDS):
                raise KeySwitchError("CONFIG_INVALID")
            for key_id, url in self.test_endpoints.items():
                if not isinstance(url, str) or urlsplit(url).scheme not in ("http", "https"):
                    raise KeySwitchError("CONFIG_INVALID")


def local_appdata_dir() -> Path:
    raw = os.environ.get("LOCALAPPDATA")
    if raw:
        return Path(raw)
    return Path.home() / "AppData" / "Local"


def default_config_path() -> Path:
    return local_appdata_dir() / DEFAULT_CONFIG_REL


def resolve_config_path(config_path: str | os.PathLike[str] | None = None) -> Path:
    if config_path is not None:
        return Path(config_path)
    env = os.environ.get("CMITP_KEY_SWITCH_CONFIG")
    if env and env.strip():
        return Path(env.strip())
    return default_config_path()


def load_config(config_path: str | os.PathLike[str] | None = None) -> KeySwitchConfig:
    path = resolve_config_path(config_path)
    if not path.is_file():
        raise KeySwitchError("CONFIG_MISSING")
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        raise KeySwitchError("CONFIG_INVALID") from None
    return KeySwitchConfig.from_dict(data)


# ------------------------------------------------------------------ Windows ACL
_advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)
_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

_TOKEN_QUERY = 0x0008
_TokenUser = 1
_SE_FILE_OBJECT = 1
_OWNER_SECURITY_INFORMATION = 0x00000001
_DACL_SECURITY_INFORMATION = 0x00000004
_PROTECTED_DACL_SECURITY_INFORMATION = 0x80000000
_SE_DACL_PROTECTED = 0x1000
_ACCESS_ALLOWED_ACE_TYPE = 0
_INHERITED_ACE = 0x10
_OBJECT_INHERIT_ACE = 0x1
_CONTAINER_INHERIT_ACE = 0x2
_FILE_ALL_ACCESS = 0x001F01FF
_FILE_ATTRIBUTE_REPARSE_POINT = 0x0400
_MOVEFILE_REPLACE_EXISTING = 0x1
_MOVEFILE_WRITE_THROUGH = 0x8
_CREATE_NO_WINDOW = 0x08000000

_advapi32.OpenProcessToken.argtypes = [wt.HANDLE, wt.DWORD, ctypes.POINTER(wt.HANDLE)]
_advapi32.OpenProcessToken.restype = wt.BOOL
_advapi32.GetTokenInformation.argtypes = [
    wt.HANDLE,
    ctypes.c_int,
    ctypes.c_void_p,
    wt.DWORD,
    ctypes.POINTER(wt.DWORD),
]
_advapi32.GetTokenInformation.restype = wt.BOOL
_advapi32.ConvertSidToStringSidW.argtypes = [
    ctypes.c_void_p,
    ctypes.POINTER(ctypes.c_wchar_p),
]
_advapi32.ConvertSidToStringSidW.restype = wt.BOOL
_advapi32.GetNamedSecurityInfoW.argtypes = [
    wt.LPCWSTR,
    ctypes.c_int,
    wt.DWORD,
    ctypes.POINTER(ctypes.c_void_p),
    ctypes.POINTER(ctypes.c_void_p),
    ctypes.POINTER(ctypes.c_void_p),
    ctypes.POINTER(ctypes.c_void_p),
    ctypes.POINTER(ctypes.c_void_p),
]
_advapi32.GetNamedSecurityInfoW.restype = wt.DWORD
_advapi32.GetSecurityDescriptorControl.argtypes = [
    ctypes.c_void_p,
    ctypes.POINTER(wt.WORD),
    ctypes.POINTER(wt.DWORD),
]
_advapi32.GetSecurityDescriptorControl.restype = wt.BOOL
_advapi32.GetSecurityDescriptorDacl.argtypes = [
    ctypes.c_void_p,
    ctypes.POINTER(wt.BOOL),
    ctypes.POINTER(ctypes.c_void_p),
    ctypes.POINTER(wt.BOOL),
]
_advapi32.GetSecurityDescriptorDacl.restype = wt.BOOL
_advapi32.GetAclInformation.argtypes = [
    ctypes.c_void_p,
    ctypes.c_void_p,
    wt.DWORD,
    ctypes.c_int,
]
_advapi32.GetAclInformation.restype = wt.BOOL
_advapi32.GetAce.argtypes = [
    ctypes.c_void_p,
    wt.DWORD,
    ctypes.POINTER(ctypes.c_void_p),
]
_advapi32.GetAce.restype = wt.BOOL
_advapi32.ConvertStringSidToSidW.argtypes = [
    wt.LPCWSTR,
    ctypes.POINTER(ctypes.c_void_p),
]
_advapi32.ConvertStringSidToSidW.restype = wt.BOOL
_advapi32.GetLengthSid.argtypes = [ctypes.c_void_p]
_advapi32.GetLengthSid.restype = wt.DWORD
_advapi32.InitializeAcl.argtypes = [ctypes.c_void_p, wt.DWORD, wt.DWORD]
_advapi32.InitializeAcl.restype = wt.BOOL
_advapi32.AddAccessAllowedAceEx.argtypes = [
    ctypes.c_void_p,
    wt.DWORD,
    wt.DWORD,
    wt.DWORD,
    ctypes.c_void_p,
]
_advapi32.AddAccessAllowedAceEx.restype = wt.BOOL
_advapi32.SetNamedSecurityInfoW.argtypes = [
    wt.LPWSTR,
    ctypes.c_int,
    wt.DWORD,
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.c_void_p,
]
_advapi32.SetNamedSecurityInfoW.restype = wt.DWORD
_kernel32.LocalFree.argtypes = [ctypes.c_void_p]
_kernel32.LocalFree.restype = ctypes.c_void_p
_kernel32.GetFileAttributesW.argtypes = [wt.LPCWSTR]
_kernel32.GetFileAttributesW.restype = wt.DWORD
_kernel32.GetCurrentProcess.restype = wt.HANDLE
_kernel32.CloseHandle.argtypes = [wt.HANDLE]
_kernel32.CloseHandle.restype = wt.BOOL
_kernel32.MoveFileExW.argtypes = [wt.LPCWSTR, wt.LPCWSTR, wt.DWORD]
_kernel32.MoveFileExW.restype = wt.BOOL


class _SID_AND_ATTRIBUTES(ctypes.Structure):
    _fields_ = [("Sid", ctypes.c_void_p), ("Attributes", wt.DWORD)]


class _TOKEN_USER(ctypes.Structure):
    _fields_ = [("User", _SID_AND_ATTRIBUTES)]


class _ACL_SIZE_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("AceCount", wt.DWORD),
        ("AclBytesInUse", wt.DWORD),
        ("AclBytesFree", wt.DWORD),
    ]


class _ACE_HEADER(ctypes.Structure):
    _fields_ = [
        ("AceType", ctypes.c_ubyte),
        ("AceFlags", ctypes.c_ubyte),
        ("AceSize", wt.WORD),
    ]


class _ACCESS_ALLOWED_ACE(ctypes.Structure):
    _fields_ = [
        ("Header", _ACE_HEADER),
        ("Mask", wt.DWORD),
        ("SidStart", wt.DWORD),
    ]


def _sid_to_str(psid: Any) -> str:
    out = ctypes.c_wchar_p()
    if not _advapi32.ConvertSidToStringSidW(psid, ctypes.byref(out)):
        raise KeySwitchError("ACL_READ_FAILED")
    try:
        return str(out.value)
    finally:
        _kernel32.LocalFree(out)


def current_user_sid() -> str:
    handle = wt.HANDLE()
    if not _advapi32.OpenProcessToken(
        _kernel32.GetCurrentProcess(), _TOKEN_QUERY, ctypes.byref(handle)
    ):
        raise KeySwitchError("ACL_READ_FAILED")
    try:
        needed = wt.DWORD(0)
        _advapi32.GetTokenInformation(
            handle, _TokenUser, None, 0, ctypes.byref(needed)
        )
        if not needed.value:
            raise KeySwitchError("ACL_READ_FAILED")
        buf = ctypes.create_string_buffer(needed.value)
        if not _advapi32.GetTokenInformation(
            handle, _TokenUser, buf, needed.value, ctypes.byref(needed)
        ):
            raise KeySwitchError("ACL_READ_FAILED")
        token_user = ctypes.cast(buf, ctypes.POINTER(_TOKEN_USER)).contents
        return _sid_to_str(token_user.User.Sid)
    finally:
        _kernel32.CloseHandle(handle)


def _is_reparse(path: Path) -> bool:
    attrs = _kernel32.GetFileAttributesW(str(path))
    if attrs == 0xFFFFFFFF:
        return False
    return bool(attrs & _FILE_ATTRIBUTE_REPARSE_POINT)


def _acl_info(path: Path) -> dict[str, Any]:
    owner = ctypes.c_void_p()
    dacl = ctypes.c_void_p()
    sd = ctypes.c_void_p()
    rc = _advapi32.GetNamedSecurityInfoW(
        str(path),
        _SE_FILE_OBJECT,
        _OWNER_SECURITY_INFORMATION | _DACL_SECURITY_INFORMATION,
        ctypes.byref(owner),
        None,
        ctypes.byref(dacl),
        None,
        ctypes.byref(sd),
    )
    if rc != 0:
        raise KeySwitchError("ACL_READ_FAILED")
    try:
        ctrl = wt.WORD()
        rev = wt.DWORD()
        if not _advapi32.GetSecurityDescriptorControl(
            sd, ctypes.byref(ctrl), ctypes.byref(rev)
        ):
            raise KeySwitchError("ACL_READ_FAILED")
        present = wt.BOOL()
        defaulted = wt.BOOL()
        p_dacl = ctypes.c_void_p()
        if not _advapi32.GetSecurityDescriptorDacl(
            sd, ctypes.byref(present), ctypes.byref(p_dacl), ctypes.byref(defaulted)
        ):
            raise KeySwitchError("ACL_READ_FAILED")
        aces: list[tuple[int, int, int | None, str | None]] = []
        if present and p_dacl:
            info = _ACL_SIZE_INFORMATION()
            if not _advapi32.GetAclInformation(
                p_dacl, ctypes.byref(info), ctypes.sizeof(info), 2
            ):
                raise KeySwitchError("ACL_READ_FAILED")
            for i in range(info.AceCount):
                pace = ctypes.c_void_p()
                if not _advapi32.GetAce(p_dacl, i, ctypes.byref(pace)):
                    raise KeySwitchError("ACL_READ_FAILED")
                hdr = ctypes.cast(pace, ctypes.POINTER(_ACE_HEADER)).contents
                if hdr.AceType == _ACCESS_ALLOWED_ACE_TYPE:
                    ace = ctypes.cast(pace, ctypes.POINTER(_ACCESS_ALLOWED_ACE)).contents
                    sid_ptr = ctypes.c_void_p(
                        ctypes.addressof(ace) + _ACCESS_ALLOWED_ACE.SidStart.offset
                    )
                    aces.append((hdr.AceType, hdr.AceFlags, int(ace.Mask), _sid_to_str(sid_ptr)))
                else:
                    aces.append((hdr.AceType, hdr.AceFlags, None, None))
        return {
            "owner": _sid_to_str(owner),
            "protected": bool(ctrl.value & _SE_DACL_PROTECTED),
            "present": bool(present),
            "aces": aces,
        }
    finally:
        _kernel32.LocalFree(sd)


def is_owner_only(
    path: str | os.PathLike[str], *, allow_inherited_ace: bool = False
) -> bool:
    p = Path(path)
    if not p.exists() or _is_reparse(p):
        return False
    try:
        st = p.stat()
        if p.is_file() and int(getattr(st, "st_nlink", 1)) != 1:
            return False
        info = _acl_info(p)
        sid = current_user_sid()
        if info["owner"] != sid or not info["present"]:
            return False
        if len(info["aces"]) != 1:
            return False
        ace_type, ace_flags, mask, ace_sid = info["aces"][0]
        if ace_type != _ACCESS_ALLOWED_ACE_TYPE:
            return False
        is_inherited = bool(ace_flags & _INHERITED_ACE)
        if is_inherited and not allow_inherited_ace:
            return False
        if not info["protected"] and not (allow_inherited_ace and is_inherited):
            return False
        if ace_sid != sid or mask is None:
            return False
        return (mask & _FILE_ALL_ACCESS) == _FILE_ALL_ACCESS
    except KeySwitchError:
        return False
    except OSError:
        return False


def secure_owner_only(path: str | os.PathLike[str]) -> None:
    p = Path(path)
    if not p.exists():
        raise KeySwitchError("ACL_APPLY_FAILED")
    sid = current_user_sid()
    p_sid = ctypes.c_void_p()
    if not _advapi32.ConvertStringSidToSidW(sid, ctypes.byref(p_sid)):
        raise KeySwitchError("ACL_APPLY_FAILED")
    try:
        sid_len = int(_advapi32.GetLengthSid(p_sid))
        acl_size = 8 + 8 + sid_len + 16
        acl_buf = ctypes.create_string_buffer(acl_size)
        if not _advapi32.InitializeAcl(acl_buf, acl_size, 2):
            raise KeySwitchError("ACL_APPLY_FAILED")
        ace_flags = 0
        if p.is_dir():
            ace_flags = _OBJECT_INHERIT_ACE | _CONTAINER_INHERIT_ACE
        if not _advapi32.AddAccessAllowedAceEx(
            acl_buf, 2, ace_flags, _FILE_ALL_ACCESS, p_sid
        ):
            raise KeySwitchError("ACL_APPLY_FAILED")
        rc = _advapi32.SetNamedSecurityInfoW(
            str(p),
            _SE_FILE_OBJECT,
            _OWNER_SECURITY_INFORMATION
            | _DACL_SECURITY_INFORMATION
            | _PROTECTED_DACL_SECURITY_INFORMATION,
            p_sid,
            None,
            acl_buf,
            None,
        )
        if rc != 0:
            raise KeySwitchError("ACL_APPLY_FAILED")
    except KeySwitchError:
        raise
    except Exception:
        raise KeySwitchError("ACL_APPLY_FAILED") from None
    finally:
        _kernel32.LocalFree(p_sid)
    if not is_owner_only(p):
        raise KeySwitchError("ACL_APPLY_FAILED")


def verify_owner_only(path: str | os.PathLike[str], code: str, phase: str) -> None:
    if not is_owner_only(path):
        raise KeySwitchError(code, phase=phase)


def _move_replace(src: Path, dst: Path, phase: str) -> None:
    ok = _kernel32.MoveFileExW(
        str(src),
        str(dst),
        _MOVEFILE_REPLACE_EXISTING | _MOVEFILE_WRITE_THROUGH,
    )
    if not ok:
        try:
            src.unlink()
        except OSError:
            pass
        raise KeySwitchError("ATOMIC_REPLACE_FAILED", phase=phase)


def _create_secure_temp(parent: Path, prefix: str, phase: str) -> Path:
    try:
        fd, name = tempfile.mkstemp(prefix=prefix, dir=str(parent))
        os.close(fd)
    except OSError:
        raise KeySwitchError("TEMP_CREATE_FAILED", phase=phase) from None
    p = Path(name)
    try:
        secure_owner_only(p)
        verify_owner_only(p, "TEMP_ACL_INVALID", phase)
        return p
    except Exception:
        try:
            p.unlink()
        except OSError:
            pass
        raise


def atomic_write_secure(
    path: Path,
    data: bytes,
    *,
    phase: str,
    verify_target: bool = True,
) -> None:
    parent = path.parent
    temp = _create_secure_temp(parent, ".cmitp-ks-tmp-", phase)
    try:
        with open(temp, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        verify_owner_only(temp, "TEMP_ACL_INVALID", phase)
        _move_replace(temp, path, phase)
        if verify_target:
            verify_owner_only(path, "STORE_ACL_INVALID", phase)
    except Exception:
        try:
            if temp.exists():
                temp.unlink()
        except OSError:
            pass
        raise


def _read_secure_file(path: Path, *, max_bytes: int, phase: str) -> bytes:
    verify_owner_only(path, "STORE_ACL_INVALID", phase)
    try:
        size = path.stat().st_size
    except OSError:
        raise KeySwitchError("STORE_READ_FAILED", phase=phase) from None
    if size > max_bytes:
        raise KeySwitchError("STORE_TOO_LARGE", phase=phase)
    try:
        return path.read_bytes()
    except OSError:
        raise KeySwitchError("STORE_READ_FAILED", phase=phase) from None


# ------------------------------------------------------------------ formats
def _validate_key_value(value: str) -> str:
    if not isinstance(value, str):
        raise KeySwitchError("INVALID_KEY_VALUE", phase="input")
    v = value.strip()
    if len(v) < MIN_KEY_LEN or len(v) > MAX_KEY_LEN:
        raise KeySwitchError("INVALID_KEY_VALUE", phase="input")
    for ch in v:
        o = ord(ch)
        if o < 33 or o > 126 or ch in "\"'\\":
            raise KeySwitchError("INVALID_KEY_VALUE", phase="input")
    return v


def read_key_input_file(path: str | os.PathLike[str]) -> str:
    p = Path(path)
    try:
        if not p.is_file() or _is_reparse(p):
            raise KeySwitchError("INPUT_KEY_FILE_INVALID", phase="input")
        st = p.stat()
        if int(getattr(st, "st_nlink", 1)) != 1 or st.st_size > MAX_INPUT_FILE_BYTES:
            raise KeySwitchError("INPUT_KEY_FILE_INVALID", phase="input")
        if not is_owner_only(p.parent) or not is_owner_only(
            p, allow_inherited_ace=True
        ):
            raise KeySwitchError("INPUT_KEY_FILE_ACL_INVALID", phase="input")
        raw = p.read_bytes()
    except KeySwitchError:
        raise
    except OSError:
        raise KeySwitchError("INPUT_KEY_FILE_INVALID", phase="input") from None
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise KeySwitchError("INPUT_KEY_FILE_INVALID", phase="input") from None
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if len(lines) != 1 or "=" in lines[0]:
        raise KeySwitchError("INPUT_KEY_FILE_INVALID", phase="input")
    return _validate_key_value(lines[0])


def _parse_env_store(data: bytes, phase: str) -> dict[str, Any]:
    bom = data.startswith(b"\xef\xbb\xbf")
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise KeySwitchError("STORE_MALFORMED", phase=phase) from None
    lines: list[dict[str, Any]] = []
    mapping: dict[str, str] = {}
    nl_seen = "\r\n" if "\r\n" in text else "\n"
    for raw in text.splitlines(keepends=True):
        ending = ""
        body = raw
        if body.endswith("\r\n"):
            ending, body = "\r\n", body[:-2]
        elif body.endswith("\n"):
            ending, body = "\n", body[:-1]
        elif body.endswith("\r"):
            ending, body = "\r", body[:-1]
        stripped = body.strip()
        key = None
        value = None
        prefix = None
        if stripped and not body.lstrip().startswith("#"):
            eq = body.find("=")
            if eq <= 0:
                raise KeySwitchError("STORE_MALFORMED", phase=phase)
            key = body[:eq].strip()
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
                raise KeySwitchError("STORE_MALFORMED", phase=phase)
            val_raw = body[eq + 1 :].strip()
            if len(val_raw) >= 2 and val_raw[0] == val_raw[-1] and val_raw[0] in "\"'":
                val_raw = val_raw[1:-1]
            if out_of_safe := any(ord(c) < 32 for c in val_raw):
                _ = out_of_safe
                raise KeySwitchError("STORE_MALFORMED", phase=phase)
            value = val_raw
            if key in mapping:
                raise KeySwitchError("STORE_DUPLICATE_KEY", phase=phase)
            mapping[key] = value
            prefix = body[: eq + 1]
        lines.append(
            {"body": body, "ending": ending, "key": key, "value": value, "prefix": prefix}
        )
    return {
        "bom": bom,
        "text": text,
        "mapping": mapping,
        "lines": lines,
        "newline": nl_seen,
    }


def _build_env_store(parsed: dict[str, Any], key_id: str, new_value: str) -> tuple[bytes, dict[str, str]]:
    mapping = dict(parsed["mapping"])
    old_value = mapping.get(key_id)
    mapping[key_id] = new_value
    found = False
    out_parts: list[str] = []
    for line in parsed["lines"]:
        if line["key"] == key_id:
            found = True
            out_parts.append(f"{line['prefix']}{new_value}{line['ending']}")
        else:
            out_parts.append(f"{line['body']}{line['ending']}")
    if not found:
        if out_parts and not out_parts[-1].endswith(("\r\n", "\n", "\r")):
            out_parts.append(parsed["newline"])
        out_parts.append(f"{key_id}={new_value}{parsed['newline']}")
    text = "".join(out_parts)
    raw = text.encode("utf-8-sig" if parsed["bom"] else "utf-8")
    _ = old_value
    return raw, mapping


def _parse_single_line_store(data: bytes, phase: str) -> tuple[str, bool, str]:
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise KeySwitchError("STORE_MALFORMED", phase=phase) from None
    if "\x00" in text:
        raise KeySwitchError("STORE_MALFORMED", phase=phase)
    nonempty = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if len(nonempty) != 1:
        raise KeySwitchError("STORE_MALFORMED", phase=phase)
    value = _validate_key_value(nonempty[0])
    had_nl = text.endswith(("\n", "\r"))
    nl = "\r\n" if "\r\n" in text[: len(text)] else "\n"
    return value, had_nl, nl


def _build_single_line_store(value: str, had_nl: bool, nl: str) -> bytes:
    return (value + (nl if had_nl else "")).encode("utf-8")


# ------------------------------------------------------------------ registry/HKCU
def _registry_read(value_name: str, root: str) -> str:
    if winreg is None:
        raise KeySwitchError("REGISTRY_UNAVAILABLE", phase="registry")
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, root, 0, winreg.KEY_READ) as key:
            value, typ = winreg.QueryValueEx(key, value_name)
    except FileNotFoundError:
        raise KeySwitchError("GO_SOURCE_DRIFT", phase="registry") from None
    except OSError:
        raise KeySwitchError("REGISTRY_READ_FAILED", phase="registry") from None
    if typ != winreg.REG_SZ or not isinstance(value, str):
        raise KeySwitchError("GO_SOURCE_DRIFT", phase="registry")
    return value


def _registry_write(value_name: str, root: str, value: str) -> None:
    if winreg is None:
        raise KeySwitchError("REGISTRY_UNAVAILABLE", phase="registry")
    try:
        with winreg.CreateKeyEx(
            winreg.HKEY_CURRENT_USER,
            root,
            0,
            winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE,
        ) as key:
            winreg.SetValueEx(key, value_name, 0, winreg.REG_SZ, value)
    except OSError:
        raise KeySwitchError("REGISTRY_WRITE_FAILED", phase="registry") from None


def _broadcast_environment_change() -> None:
    try:
        result = wt.DWORD(0)
        ok = ctypes.windll.user32.SendMessageTimeoutW(
            0xFFFF,
            0x001A,
            0,
            "Environment",
            0x0002,
            5000,
            ctypes.byref(result),
        )
    except Exception:
        raise KeySwitchError("REGISTRY_BROADCAST_FAILED", phase="registry") from None
    if not ok:
        raise KeySwitchError("REGISTRY_BROADCAST_FAILED", phase="registry")


# ------------------------------------------------------------------ lock
class RotationLock:
    def __init__(self, path: Path, phase: str = "lock") -> None:
        self.path = path
        self.phase = phase
        self.fd: int | None = None
        self.key = str(path.resolve()).lower()

    def __enter__(self) -> "RotationLock":
        verify_owner_only(self.path, "ROTATION_LOCK_ACL_INVALID", self.phase)
        with _PROCESS_LOCK_GUARD:
            if self.key in _HELD_LOCKS:
                raise KeySwitchError("BUSY_ANOTHER_ROTATION", phase=self.phase)
            _HELD_LOCKS.add(self.key)
        try:
            self.fd = os.open(str(self.path), os.O_RDWR | getattr(os, "O_BINARY", 0))
            os.lseek(self.fd, 0, os.SEEK_SET)
            try:
                if os.fstat(self.fd).st_size == 0:
                    os.write(self.fd, b"\0")
                    os.fsync(self.fd)
                    os.lseek(self.fd, 0, os.SEEK_SET)
                msvcrt.locking(self.fd, msvcrt.LK_NBLCK, 1)
            except OSError:
                os.close(self.fd)
                self.fd = None
                raise KeySwitchError("BUSY_ANOTHER_ROTATION", phase=self.phase) from None
        except Exception:
            with _PROCESS_LOCK_GUARD:
                _HELD_LOCKS.discard(self.key)
            raise
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        try:
            if self.fd is not None:
                try:
                    os.lseek(self.fd, 0, os.SEEK_SET)
                    msvcrt.locking(self.fd, msvcrt.LK_UNLCK, 1)
                except OSError:
                    pass
                try:
                    os.close(self.fd)
                except OSError:
                    pass
                self.fd = None
        finally:
            with _PROCESS_LOCK_GUARD:
                _HELD_LOCKS.discard(self.key)


# ------------------------------------------------------------------ paths
def resolve_store_path(
    key_id: str, config: KeySwitchConfig, store_override: str | os.PathLike[str] | None = None
) -> Path:
    if key_id not in ROLE_SPECS:
        raise KeySwitchError("USAGE_INVALID_KEY_ID", phase="input")
    if store_override is not None:
        return Path(store_override)
    if key_id == "OPENCODE_API_KEY":
        env_override = os.environ.get("CMITP_OPENCODE_KEY_FILE")
        if env_override and env_override.strip():
            return Path(env_override.strip())
        if not config.opencode_key_file:
            raise KeySwitchError("STORE_NOT_CONFIGURED", phase="config")
        return Path(config.opencode_key_file)
    env_store = os.environ.get("CMITP_KEYSTORE_FILE")
    if env_store and env_store.strip():
        return Path(env_store.strip())
    if not config.keystore_file:
        raise KeySwitchError("STORE_NOT_CONFIGURED", phase="config")
    return Path(config.keystore_file)


def _mask_store(key_id: str) -> str:
    if key_id == "OPENCODE_API_KEY":
        return "$OWNER_KEY_DIR/<opencode-go-key-file>"
    return "$KEYSTORE_DIR/cmitp-keys.env"


def _mask_backup_name(name: str | None) -> str | None:
    if not name:
        return None
    return f"$ROTATION_BACKUP_DIR/{Path(name).name}"


# ------------------------------------------------------------------ HTTP probe
def _default_transport(
    method: str, url: str, headers: dict[str, str], timeout: float
) -> tuple[int, bytes]:
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise OSError("bad url")
    port = parts.port
    if parts.scheme == "https":
        conn: http.client.HTTPConnection = http.client.HTTPSConnection(
            parts.hostname, port=port, timeout=timeout
        )
    else:
        conn = http.client.HTTPConnection(parts.hostname, port=port, timeout=timeout)
    target = parts.path or "/"
    if parts.query:
        target += "?" + parts.query
    try:
        conn.request(method, target, headers=headers)
        resp = conn.getresponse()
        data = resp.read(MAX_PROBE_BODY_BYTES + 1)
        status = int(resp.status)
    finally:
        try:
            conn.close()
        except Exception:
            pass
    if len(data) > MAX_PROBE_BODY_BYTES:
        raise ProbeFailure("BODY_TOO_LARGE")
    return status, data


def _probe_url(key_id: str, config: KeySwitchConfig) -> str:
    if config.test_mode and key_id in config.test_endpoints:
        return config.test_endpoints[key_id]
    return DEFAULT_ENDPOINTS[key_id]


def _json_obj(body: bytes) -> dict[str, Any]:
    try:
        obj = json.loads(body.decode("utf-8"))
    except Exception:
        raise ProbeFailure("BAD_JSON") from None
    if not isinstance(obj, dict):
        raise ProbeFailure("BAD_SCHEMA")
    return obj


def _run_http_probe(
    key_id: str,
    secret: str,
    config: KeySwitchConfig,
    transport: Callable[..., tuple[int, bytes]],
) -> str:
    url = _probe_url(key_id, config)
    headers = {
        "Authorization": f"Bearer {secret}",
        "Accept": "application/json",
    }
    if key_id == "OPENCODE_API_KEY":
        headers["User-Agent"] = "CMITP-doctor/0.1"
    else:
        headers["User-Agent"] = "CMITP-KeySwitch/0.1"
    try:
        status, body = transport("GET", url, headers, config.probe_timeout_sec)
    except ProbeFailure:
        raise
    except (socket.timeout, TimeoutError):
        raise ProbeFailure("TIMEOUT") from None
    except (OSError, http.client.HTTPException):
        raise ProbeFailure("NETWORK_ERROR") from None
    if status != 200:
        raise ProbeFailure(f"HTTP_{status}", status_code=status)
    if len(body) > MAX_PROBE_BODY_BYTES:
        raise ProbeFailure("BODY_TOO_LARGE")
    obj = _json_obj(body)
    if key_id == "AI_GATEWAY_API_KEY":
        models = obj.get("data")
        if models is None:
            models = obj.get("models")
        if not isinstance(models, list) or not models:
            raise ProbeFailure("BAD_SCHEMA")
        return "PASS:VERCEL_MODELS_200"
    if key_id == "VERCEL_GATEWAY_MONITOR_KEY":
        tp = obj.get("token_pass")
        if not isinstance(tp, dict):
            raise ProbeFailure("BAD_SCHEMA")
        for field_name in ("granted", "remaining"):
            val = tp.get(field_name)
            if not isinstance(val, (int, float)) or isinstance(val, bool):
                raise ProbeFailure("BAD_SCHEMA")
        return "PASS:VERCEL_CREDITS_200"
    usage = obj.get("usage")
    if not isinstance(usage, dict):
        raise ProbeFailure("BAD_SCHEMA")
    for window_name in ("rolling", "weekly", "monthly"):
        if not isinstance(usage.get(window_name), dict):
            raise ProbeFailure("BAD_SCHEMA")
    return "PASS:GO_USAGE_200"


# ------------------------------------------------------------------ minimal Codex session
def _codex_candidates(config: KeySwitchConfig) -> list[str]:
    if config.codex_bin:
        return [config.codex_bin]
    out: list[str] = []
    appdata = os.environ.get("APPDATA")
    if appdata:
        cand = Path(appdata) / "npm" / "codex.cmd"
        if cand.is_file():
            out.append(str(cand))
    for name in ("codex.cmd", "codex.exe", "codex"):
        found = shutil.which(name)
        if found:
            out.append(found)
    for base in (os.environ.get("ProgramFiles"), os.environ.get("ProgramW6432")):
        if not base:
            continue
        try:
            for cand in Path(base).glob(
                "WindowsApps/OpenAI.Codex_*/app/resources/codex.exe"
            ):
                if cand.is_file():
                    out.append(str(cand))
        except OSError:
            pass
    # stable de-dup preserving priority order
    return list(dict.fromkeys(out))


def _minimal_codex_config_text(key_id: str, config: KeySwitchConfig) -> str:
    product_root = Path(__file__).resolve().parents[1]
    if key_id == "OPENCODE_API_KEY":
        catalog = product_root / "config" / "models.json"
        provider = "opencode-go"
        model = "deepseek-v4.1-flash"
        base_url = "https://opencode.ai/inference/go/openai/v1"
        env_key = "OPENCODE_API_KEY"
        name = "OpenCode Go Official Direct"
    else:
        catalog = product_root / "config" / "vercel-models.json"
        provider = "vercel-token-pass"
        model = "deepseek/deepseek-v4.1-flash-1214"
        base_url = "https://ai-gateway.vercel.sh/codex/v1"
        env_key = "AI_GATEWAY_API_KEY"
        name = "Vercel Token Pass"
    if not catalog.is_file():
        raise ProbeFailure("SESSION_CATALOG_MISSING")
    cat_esc = str(catalog).replace("\\", "\\\\").replace('"', '\\"')
    return (
        f'model = "{model}"\n'
        f'model_provider = "{provider}"\n'
        f'model_catalog_json = "{cat_esc}"\n'
        'model_reasoning_effort = "high"\n\n'
        f"[model_providers.{provider}]\n"
        f'name = "{name}"\n'
        f'base_url = "{base_url}"\n'
        f'env_key = "{env_key}"\n'
        'wire_api = "responses"\n'
    )


_MINIMAL_ENV_ALLOW = (
    "SYSTEMROOT",
    "WINDIR",
    "COMSPEC",
    "PATHEXT",
    "PATH",
    "TEMP",
    "TMP",
    "USERPROFILE",
    "HOMEDRIVE",
    "HOMEPATH",
    "APPDATA",
    "LOCALAPPDATA",
    "PROGRAMDATA",
    "PROGRAMFILES",
    "PROGRAMFILES(X86)",
    "COMMONPROGRAMFILES",
    "SYSTEMDRIVE",
    "NUMBER_OF_PROCESSORS",
    "PROCESSOR_ARCHITECTURE",
    "OS",
    "USERNAME",
    "USERDOMAIN",
    "COMPUTERNAME",
    "LANG",
    "LC_ALL",
)


def _run_minimal_codex_session(
    key_id: str, secret: str, config: KeySwitchConfig
) -> str:
    candidates = _codex_candidates(config)
    if not candidates:
        raise ProbeFailure("SESSION_CODEX_NOT_FOUND")
    codex_bin = candidates[0]
    work_root = Path(tempfile.mkdtemp(prefix="cmitp-ks-smoke-"))
    try:
        secure_owner_only(work_root)
        codex_home = work_root / "codex-home"
        workdir = work_root / "work"
        codex_home.mkdir()
        workdir.mkdir()
        secure_owner_only(codex_home)
        secure_owner_only(workdir)
        cfg_path = codex_home / "config.toml"
        cfg_path.write_text(
            _minimal_codex_config_text(key_id, config), encoding="utf-8"
        )
        last_msg = work_root / "last-message.txt"
        out_path = work_root / "stdout.txt"
        err_path = work_root / "stderr.txt"
        args = [
            codex_bin,
            "exec",
            "--skip-git-repo-check",
            "--ephemeral",
            "--color",
            "never",
            "--sandbox",
            "read-only",
            "--json",
            "--output-last-message",
            str(last_msg),
            "Reply with exactly CMITP_KEY_OK and do not call any tools.",
        ]
        if codex_bin.lower().endswith(".py"):
            args = [sys.executable, *args]
        env: dict[str, str] = {}
        for name in _MINIMAL_ENV_ALLOW:
            val = os.environ.get(name)
            if val is not None:
                env[name] = val
        env["CODEX_HOME"] = str(codex_home)
        env["NO_COLOR"] = "1"
        env[ROLE_SPECS[key_id]["env_name"]] = secret
        for forbidden in (
            "OPENAI_API_KEY",
            "OPENCODE_GO_API_KEY",
            "ANTHROPIC_API_KEY",
            "GITHUB_TOKEN",
            "GH_TOKEN",
            "VERCEL_GATEWAY_MONITOR_KEY",
            "CMITP_KEYSTORE_FILE",
            "CMITP_OPENCODE_KEY_FILE",
        ):
            env.pop(forbidden, None)
        if key_id != "OPENCODE_API_KEY":
            env.pop("OPENCODE_API_KEY", None)
        if key_id != "AI_GATEWAY_API_KEY":
            env.pop("AI_GATEWAY_API_KEY", None)
        with open(out_path, "wb") as out_f, open(err_path, "wb") as err_f:
            proc = subprocess.Popen(
                args,
                cwd=str(workdir),
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=out_f,
                stderr=err_f,
                creationflags=_CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
            try:
                proc.wait(timeout=config.codex_smoke_timeout_sec)
            except subprocess.TimeoutExpired:
                try:
                    subprocess.run(
                        ["taskkill.exe", "/F", "/T", "/PID", str(proc.pid)],
                        capture_output=True,
                        timeout=10,
                        creationflags=_CREATE_NO_WINDOW if os.name == "nt" else 0,
                    )
                except Exception:
                    pass
                try:
                    proc.kill()
                except Exception:
                    pass
                try:
                    proc.wait(timeout=5)
                except Exception:
                    pass
                raise ProbeFailure("SESSION_TIMEOUT") from None
        if proc.returncode != 0:
            raise ProbeFailure("SESSION_EXIT_NONZERO")
        marker_ok = False
        try:
            if last_msg.is_file():
                txt = last_msg.read_bytes()[:MAX_SESSION_CAPTURE_BYTES].decode(
                    "utf-8", errors="replace"
                )
                marker_ok = txt.strip().strip("\"'").strip() == "CMITP_KEY_OK"
            if not marker_ok:
                txt = out_path.read_bytes()[:MAX_SESSION_CAPTURE_BYTES].decode(
                    "utf-8", errors="replace"
                )
                marker_ok = "CMITP_KEY_OK" in txt
        except OSError:
            marker_ok = False
        if not marker_ok:
            raise ProbeFailure("SESSION_MARKER_MISSING")
        return "SESSION_OK"
    finally:
        shutil.rmtree(work_root, ignore_errors=True)


# ------------------------------------------------------------------ core
class KeySwitchCore:
    def __init__(
        self,
        config: KeySwitchConfig,
        *,
        transport: Callable[..., tuple[int, bytes]] | None = None,
        fault_callback: Callable[[str], None] | None = None,
    ) -> None:
        self.config = config
        self.transport = transport or _default_transport
        self.fault_callback = fault_callback

    # ---- small helpers
    def _fault(self, stage: str) -> None:
        if self.fault_callback is not None:
            self.fault_callback(stage)
        if self.config.test_mode and self.config.test_fault:
            tf = self.config.test_fault
            if str(tf.get("stage")) == stage:
                mode = str(tf.get("mode", "raise"))
                if mode == "exit":
                    os._exit(int(tf.get("code", 77)))
                raise KeySwitchError(str(tf.get("code", "INJECTED_FAULT")), phase=stage)

    def _report(
        self,
        key_id: str,
        *,
        ok: bool,
        operation: str = "rotate",
        backup_path: Path | None = None,
        test_status: str = "",
        rollback_performed: bool = False,
        error_code: str | None = None,
        recovery_required: bool = False,
        pre_recovery: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        rep: dict[str, Any] = {
            "ok": bool(ok),
            "key_id": key_id,
            "store_path_masked": _mask_store(key_id) if key_id in ROLE_SPECS else "$UNKNOWN",
            "backup_path_masked": _mask_backup_name(backup_path.name if backup_path else None),
            "test_status": test_status or ("PASS" if ok else "FAIL"),
            "rollback_performed": bool(rollback_performed),
            "timestamp": utc_now(),
            "operation": operation,
            "error_code": error_code,
            "recovery_required": bool(recovery_required),
        }
        if pre_recovery:
            rep["pre_recovery"] = pre_recovery
        return rep

    def _paths(self, store_path: Path) -> dict[str, Path]:
        root = store_path.parent / ROTATION_DIR_NAME
        return {
            "root": root,
            "backups": root / "backups",
            "txn": root / "txn",
            "lock": root / "rotation.lock",
            "journal": root / "txn" / "active.json",
            "index": root / "backups" / "index.json",
        }

    def _prepare_rotation_dirs(self, store_path: Path) -> dict[str, Path]:
        parent = store_path.parent
        try:
            if not parent.is_dir() or _is_reparse(parent):
                raise KeySwitchError("STORE_DIR_INVALID", phase="preflight")
        except OSError:
            raise KeySwitchError("STORE_DIR_INVALID", phase="preflight") from None
        verify_owner_only(parent, "STORE_DIR_ACL_INVALID", "preflight")
        paths = self._paths(store_path)
        for key in ("root", "backups", "txn"):
            p = paths[key]
            if p.exists():
                if not p.is_dir() or _is_reparse(p):
                    raise KeySwitchError("ROTATION_DIR_INVALID", phase="preflight")
                verify_owner_only(p, "ROTATION_DIR_ACL_INVALID", "preflight")
            else:
                try:
                    p.mkdir(mode=0o700, exist_ok=True)
                except OSError:
                    raise KeySwitchError("ROTATION_DIR_CREATE_FAILED", phase="preflight") from None
                if not is_owner_only(p):
                    secure_owner_only(p)
        if not paths["lock"].exists():
            try:
                fd = os.open(
                    str(paths["lock"]),
                    os.O_CREAT | os.O_EXCL | os.O_RDWR | getattr(os, "O_BINARY", 0),
                    0o600,
                )
                os.close(fd)
            except FileExistsError:
                pass
            except OSError:
                raise KeySwitchError("ROTATION_LOCK_CREATE_FAILED", phase="preflight") from None
            secure_owner_only(paths["lock"])
        else:
            verify_owner_only(paths["lock"], "ROTATION_LOCK_ACL_INVALID", "preflight")
        return paths

    def _cleanup_stale_temps(self, store_path: Path, paths: dict[str, Path]) -> None:
        """Remove only exact temp prefixes left by an interrupted transaction.

        Called while holding the rotation lock, so no live transaction can own
        these files.  Unknown files in the key directory are never touched.
        """
        for folder in (store_path.parent, paths["root"], paths["backups"], paths["txn"]):
            try:
                for p in folder.iterdir():
                    if not p.is_file() or _is_reparse(p):
                        continue
                    if TEMP_NAME_RE.match(p.name):
                        try:
                            p.unlink()
                        except OSError:
                            pass
            except OSError:
                continue

    def _verify_store_file(self, store_path: Path, phase: str) -> None:
        try:
            if not store_path.is_file() or _is_reparse(store_path):
                raise KeySwitchError("STORE_NOT_FOUND", phase=phase)
            st = store_path.stat()
            if int(getattr(st, "st_nlink", 1)) != 1:
                raise KeySwitchError("STORE_HARDLINK_FORBIDDEN", phase=phase)
        except KeySwitchError:
            raise
        except OSError:
            raise KeySwitchError("STORE_NOT_FOUND", phase=phase) from None
        verify_owner_only(store_path, "STORE_ACL_INVALID", phase)

    def _load_index(self, paths: dict[str, Path], *, create: bool = False) -> dict[str, Any]:
        idx = paths["index"]
        if not idx.exists():
            return {"schema_version": 1, "entries": []}
        verify_owner_only(idx, "BACKUP_INDEX_ACL_INVALID", "backup")
        try:
            obj = json.loads(idx.read_text(encoding="utf-8"))
        except Exception:
            raise KeySwitchError("BACKUP_INDEX_CORRUPT", phase="backup") from None
        if not isinstance(obj, dict) or not isinstance(obj.get("entries"), list):
            raise KeySwitchError("BACKUP_INDEX_CORRUPT", phase="backup")
        for e in obj["entries"]:
            if (
                not isinstance(e, dict)
                or e.get("key_id") not in KEY_IDS
                or not isinstance(e.get("file"), str)
                or not BACKUP_RE.match(e["file"])
                or not isinstance(e.get("sha256"), str)
            ):
                raise KeySwitchError("BACKUP_INDEX_CORRUPT", phase="backup")
        _ = create
        return obj

    def _write_index(self, paths: dict[str, Path], obj: dict[str, Any]) -> None:
        data = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode(
            "utf-8"
        )
        atomic_write_secure(paths["index"], data, phase="backup")

    def _write_journal(self, paths: dict[str, Path], journal: dict[str, Any]) -> None:
        data = json.dumps(journal, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode(
            "utf-8"
        )
        atomic_write_secure(paths["journal"], data, phase="journal")

    def _read_journal(self, paths: dict[str, Path]) -> dict[str, Any] | None:
        jp = paths["journal"]
        if not jp.exists():
            return None
        verify_owner_only(jp, "JOURNAL_ACL_INVALID", "journal")
        try:
            j = json.loads(jp.read_text(encoding="utf-8"))
        except Exception:
            raise KeySwitchError("JOURNAL_CORRUPT", phase="journal") from None
        if not isinstance(j, dict) or j.get("key_id") not in KEY_IDS:
            raise KeySwitchError("JOURNAL_CORRUPT", phase="journal")
        if not isinstance(j.get("backup_file"), str) or not BACKUP_RE.match(j["backup_file"]):
            raise KeySwitchError("JOURNAL_CORRUPT", phase="journal")
        if not isinstance(j.get("store_filename"), str) or Path(j["store_filename"]).name != j["store_filename"]:
            raise KeySwitchError("JOURNAL_CORRUPT", phase="journal")
        return j

    def _remove_journal(self, paths: dict[str, Path]) -> None:
        try:
            paths["journal"].unlink()
        except FileNotFoundError:
            pass
        except OSError:
            pass

    def _delete_backup_file(self, paths: dict[str, Path], filename: str) -> None:
        if not BACKUP_RE.match(filename):
            return
        p = paths["backups"] / filename
        try:
            if p.is_file() and not _is_reparse(p):
                p.unlink()
        except OSError:
            pass

    def _backup_path(self, paths: dict[str, Path], key_id: str) -> Path:
        name = f"{_backup_stamp()}__{key_id}__{_secrets.token_hex(4)}{BACKUP_SUFFIX}"
        return paths["backups"] / name

    def _read_store(self, store_path: Path, key_id: str, phase: str) -> bytes:
        self._verify_store_file(store_path, phase)
        return _read_secure_file(store_path, max_bytes=MAX_INPUT_FILE_BYTES * 4, phase=phase)

    def _store_model(
        self, key_id: str, data: bytes, phase: str
    ) -> dict[str, Any]:
        if ROLE_SPECS[key_id]["store_kind"] == "env":
            return _parse_env_store(data, phase)
        value, had_nl, nl = _parse_single_line_store(data, phase)
        return {"mapping": {key_id: value}, "had_nl": had_nl, "nl": nl}

    def _preflight_store(
        self, key_id: str, store_path: Path, candidate: str, phase: str
    ) -> tuple[bytes, dict[str, Any], bytes, dict[str, str]]:
        old_bytes = self._read_store(store_path, key_id, phase)
        kind = ROLE_SPECS[key_id]["store_kind"]
        if kind == "env":
            parsed = _parse_env_store(old_bytes, phase)
            mapping = parsed["mapping"]
            companion = ROLE_SPECS[key_id]["companion"]
            if companion not in mapping:
                raise KeySwitchError("STORE_MISSING_COMPANION_KEY", phase=phase)
            if key_id in mapping and _hmac_eq(mapping[key_id], mapping[companion]):
                raise KeySwitchError("KEYS_MUST_BE_DISTINCT", phase=phase)
            if _hmac_eq(candidate, mapping[companion]):
                raise KeySwitchError("KEY_EQUALS_OTHER_ROLE_KEY", phase=phase)
            new_bytes, expected_map = _build_env_store(parsed, key_id, candidate)
            return old_bytes, parsed, new_bytes, expected_map
        parsed = _parse_single_line_store(old_bytes, phase)
        old_value, had_nl, nl = parsed
        new_bytes = _build_single_line_store(candidate, had_nl, nl)
        return old_bytes, parsed, new_bytes, {key_id: candidate}

    def _verify_after_write(
        self,
        key_id: str,
        store_path: Path,
        expected_map: dict[str, str],
        candidate: str,
        phase: str,
    ) -> str:
        self._verify_store_file(store_path, phase)
        new_bytes = _read_secure_file(store_path, max_bytes=MAX_INPUT_FILE_BYTES * 4, phase=phase)
        kind = ROLE_SPECS[key_id]["store_kind"]
        if kind == "env":
            parsed = _parse_env_store(new_bytes, phase)
            mapping = parsed["mapping"]
            if set(mapping) != set(expected_map):
                raise KeySwitchError("READBACK_KEY_SET_MISMATCH", phase=phase)
            for k, v in expected_map.items():
                if not _hmac_eq(mapping.get(k, ""), v):
                    raise KeySwitchError("READBACK_VALUE_MISMATCH", phase=phase)
            if not _hmac_eq(mapping.get(key_id, ""), candidate):
                raise KeySwitchError("READBACK_TARGET_MISMATCH", phase=phase)
            return mapping[key_id]
        value, _, _ = _parse_single_line_store(new_bytes, phase)
        if not _hmac_eq(value, candidate):
            raise KeySwitchError("READBACK_TARGET_MISMATCH", phase=phase)
        return value

    def _registry_preflight_go(self, file_value: str) -> str:
        reg_value = _registry_read(self.config.registry_value_name, self.config.registry_root)
        if not _hmac_eq(reg_value.strip(), file_value):
            raise KeySwitchError("GO_SOURCE_DRIFT", phase="preflight")
        return reg_value.strip()

    def _sync_registry_go(self, value: str, phase: str) -> None:
        _registry_write(self.config.registry_value_name, self.config.registry_root, value)
        reg_value = _registry_read(self.config.registry_value_name, self.config.registry_root)
        if not _hmac_eq(reg_value.strip(), value):
            raise KeySwitchError("REGISTRY_READBACK_MISMATCH", phase=phase)
        if not self.config.test_mode:
            _broadcast_environment_change()

    def _probe_and_smoke(self, key_id: str, secret: str) -> str:
        try:
            status = _run_http_probe(key_id, secret, self.config, self.transport)
            if ROLE_SPECS[key_id]["role"] == "inference" and self.config.minimal_session_smoke:
                self._fault("before_session")
                session_status = _run_minimal_codex_session(key_id, secret, self.config)
                status = f"{status};{session_status}"
            return status
        except ProbeFailure as pf:
            raise KeySwitchError(f"LIVE_TEST_FAILED_{pf.reason}", phase="live_test") from None

    # ---- backup/index/prune
    def _prune_entries(
        self,
        paths: dict[str, Path],
        index: dict[str, Any],
        *,
        protected: set[str] | None = None,
    ) -> list[str]:
        protected = protected or set()
        now = _dt.datetime.now(_dt.timezone.utc)
        by_key: dict[str, list[dict[str, Any]]] = {k: [] for k in KEY_IDS}
        for e in index["entries"]:
            by_key.setdefault(e["key_id"], []).append(e)
        to_delete: list[str] = []
        kept: list[dict[str, Any]] = []
        for kid, entries in by_key.items():
            entries.sort(
                key=lambda e: (str(e.get("created_at", "")), str(e.get("file", ""))),
                reverse=True,
            )
            for idx, e in enumerate(entries):
                name = e["file"]
                keep = idx < self.config.backup_keep_per_key
                created = str(e.get("created_at", ""))
                try:
                    dt = _dt.datetime.strptime(created, "%Y-%m-%dT%H:%M:%SZ").replace(
                        tzinfo=_dt.timezone.utc
                    )
                    if (now - dt).days > self.config.backup_retention_days:
                        keep = False
                except Exception:
                    pass
                if name in protected:
                    keep = True
                if keep:
                    kept.append(e)
                else:
                    to_delete.append(name)
        index["entries"] = kept
        return to_delete

    def _index_backup(
        self,
        paths: dict[str, Path],
        *,
        key_id: str,
        backup_file: str,
        sha256: str,
        created_at: str,
        protected: set[str] | None = None,
    ) -> None:
        index = self._load_index(paths)
        if not any(e.get("file") == backup_file for e in index["entries"]):
            index["entries"].append(
                {
                    "key_id": key_id,
                    "file": backup_file,
                    "sha256": sha256,
                    "created_at": created_at,
                }
            )
        to_delete = self._prune_entries(paths, index, protected=protected)
        self._write_index(paths, index)
        for name in to_delete:
            if name not in (protected or set()):
                self._delete_backup_file(paths, name)

    def _cleanup_orphans(self, paths: dict[str, Path]) -> None:
        """Remove only files matching our exact backup grammar and older than retention."""
        cutoff = time.time() - self.config.backup_retention_days * 86400
        try:
            for p in paths["backups"].iterdir():
                if not p.is_file() or not BACKUP_RE.match(p.name):
                    continue
                try:
                    if p.stat().st_mtime < cutoff:
                        p.unlink()
                except OSError:
                    continue
        except OSError:
            return

    # ---- rollback/recovery
    def _restore_backup_locked(
        self,
        paths: dict[str, Path],
        journal: dict[str, Any],
        store_dir: Path,
    ) -> bool:
        try:
            key_id = journal["key_id"]
            backup_file = journal["backup_file"]
            if not BACKUP_RE.match(backup_file):
                return False
            backup_path = paths["backups"] / backup_file
            if not backup_path.is_file() or _is_reparse(backup_path):
                return False
            verify_owner_only(backup_path, "BACKUP_ACL_INVALID", "rollback")
            backup_bytes = backup_path.read_bytes()
            if not _hmac_eq(_sha256_hex(backup_bytes), str(journal.get("backup_sha256", ""))):
                return False
            store_path = store_dir / journal["store_filename"]
            atomic_write_secure(store_path, backup_bytes, phase="rollback")
            # readback every key against backup bytes
            readback = _read_secure_file(
                store_path, max_bytes=MAX_INPUT_FILE_BYTES * 4, phase="rollback"
            )
            if not _hmac_eq(_sha256_hex(readback), _sha256_hex(backup_bytes)):
                return False
            kind = ROLE_SPECS[key_id]["store_kind"]
            if kind == "env":
                old_map = _parse_env_store(backup_bytes, "rollback")["mapping"]
                new_map = _parse_env_store(readback, "rollback")["mapping"]
                if set(old_map) != set(new_map):
                    return False
                for k, v in old_map.items():
                    if not _hmac_eq(new_map.get(k, ""), v):
                        return False
            else:
                old_val, _, _ = _parse_single_line_store(backup_bytes, "rollback")
                new_val, _, _ = _parse_single_line_store(readback, "rollback")
                if not _hmac_eq(old_val, new_val):
                    return False
                self._sync_registry_go(new_val, "rollback")
                reg_now = _registry_read(
                    self.config.registry_value_name, self.config.registry_root
                )
                if not _hmac_eq(reg_now.strip(), new_val):
                    return False
            return True
        except Exception:
            return False

    def _rollback_current_locked(
        self,
        paths: dict[str, Path],
        journal: dict[str, Any],
        store_dir: Path,
    ) -> bool:
        ok = self._restore_backup_locked(paths, journal, store_dir)
        if ok:
            self._remove_journal(paths)
            self._delete_backup_file(paths, journal["backup_file"])
            return True
        try:
            journal = dict(journal)
            journal["phase"] = "RECOVERY_REQUIRED"
            self._write_journal(paths, journal)
        except Exception:
            pass
        return False

    def _recover_pending_locked(
        self, paths: dict[str, Path], store_dir: Path
    ) -> dict[str, Any] | None:
        journal = self._read_journal(paths)
        if journal is None:
            return None
        if journal.get("phase") == "COMMITTED":
            index_ok = False
            try:
                self._index_backup(
                    paths,
                    key_id=journal["key_id"],
                    backup_file=journal["backup_file"],
                    sha256=str(journal.get("backup_sha256", "")),
                    created_at=str(journal.get("created_at", utc_now())),
                )
                index_ok = True
            except Exception:
                index_ok = False
            if not index_ok:
                raise KeySwitchError(
                    "RECOVERY_REQUIRED", phase="recovery", recovery_required=True
                )
            self._remove_journal(paths)
            self._cleanup_orphans(paths)
            return {
                "recovered": True,
                "committed_transaction_kept": True,
                "rollback_performed": False,
            }
        ok = self._rollback_current_locked(paths, journal, store_dir)
        if not ok:
            raise KeySwitchError(
                "RECOVERY_REQUIRED", phase="recovery", recovery_required=True
            )
        self._cleanup_orphans(paths)
        return {
            "recovered": True,
            "committed_transaction_kept": False,
            "rollback_performed": True,
        }

    # ---- main transaction
    def _perform_rotate_locked(
        self,
        *,
        key_id: str,
        store_path: Path,
        candidate: str,
        paths: dict[str, Path],
        operation: str,
        pre_recovery: dict[str, Any] | None,
    ) -> dict[str, Any]:
        backup_path: Path | None = None
        journal: dict[str, Any] | None = None
        temp_path: Path | None = None
        committed = False
        index_completed = False
        try:
            old_bytes, parsed, new_bytes, expected_map = self._preflight_store(
                key_id, store_path, candidate, "preflight"
            )
            if key_id == "OPENCODE_API_KEY":
                old_file_value, _, _ = _parse_single_line_store(old_bytes, "preflight")
                self._registry_preflight_go(old_file_value)
            # Validate backup index before mutating anything; corrupt history is fail-closed.
            self._load_index(paths)

            # 1) backup current credential source
            backup_path = self._backup_path(paths, key_id)
            atomic_write_secure(backup_path, old_bytes, phase="backup")
            backup_sha = _sha256_hex(old_bytes)
            self._fault("after_backup")

            # 2) durable private journal (no key values)
            journal = {
                "schema_version": 1,
                "txn_id": _secrets.token_hex(8),
                "key_id": key_id,
                "store_filename": store_path.name,
                "backup_file": backup_path.name,
                "backup_sha256": backup_sha,
                "phase": "PREPARED",
                "created_at": utc_now(),
            }
            self._write_journal(paths, journal)
            self._fault("after_journal")

            # 3) same-directory secure temp + fsync + atomic replace
            temp_path = _create_secure_temp(store_path.parent, ".cmitp-ks-write-", "write")
            with open(temp_path, "wb") as fh:
                fh.write(new_bytes)
                fh.flush()
                os.fsync(fh.fileno())
            verify_owner_only(temp_path, "TEMP_ACL_INVALID", "write")
            self._fault("after_temp_ready")
            _move_replace(temp_path, store_path, "write")
            temp_path = None
            verify_owner_only(store_path, "STORE_ACL_INVALID", "write")
            self._fault("after_replace")

            # 4) read back every key from disk
            readback_value = self._verify_after_write(
                key_id, store_path, expected_map, candidate, "readback"
            )
            journal["phase"] = "INSTALLED"
            self._write_journal(paths, journal)
            self._fault("after_store_readback")

            # 5) Go: synchronize HKCU environment mirror and verify both sources
            if key_id == "OPENCODE_API_KEY":
                self._sync_registry_go(readback_value, "registry")
                self._verify_after_write(
                    key_id, store_path, expected_map, candidate, "readback"
                )
                reg_now = _registry_read(
                    self.config.registry_value_name, self.config.registry_root
                )
                if not _hmac_eq(reg_now.strip(), readback_value):
                    raise KeySwitchError("REGISTRY_READBACK_MISMATCH", phase="registry")
                journal["phase"] = "ENV_SYNCED"
                self._write_journal(paths, journal)
            self._fault("after_env_sync")

            # 6) live probe + configured minimal Codex session using the readback value
            readback_again = self._verify_after_write(
                key_id, store_path, expected_map, candidate, "live_test"
            )
            if key_id == "OPENCODE_API_KEY":
                reg_now = _registry_read(
                    self.config.registry_value_name, self.config.registry_root
                )
                if not _hmac_eq(reg_now.strip(), readback_again):
                    raise KeySwitchError("REGISTRY_READBACK_MISMATCH", phase="live_test")
            test_status = self._probe_and_smoke(key_id, readback_again)
            self._fault("after_probe")

            # 7) commit marker first; after this point cleanup failure must not roll back
            journal["phase"] = "COMMITTED"
            journal["test_status"] = test_status
            journal["committed_at"] = utc_now()
            self._write_journal(paths, journal)
            committed = True
            self._fault("after_commit")

            # 8) index backup + bounded pruning; failure here leaves journal for next recovery
            cleanup_deferred = False
            try:
                self._index_backup(
                    paths,
                    key_id=key_id,
                    backup_file=backup_path.name,
                    sha256=backup_sha,
                    created_at=str(journal["created_at"]),
                    protected={backup_path.name},
                )
                index_completed = True
            except Exception:
                cleanup_deferred = True
            self._fault("before_cleanup")
            if index_completed:
                self._remove_journal(paths)
            self._cleanup_orphans(paths)
            return self._report(
                key_id,
                ok=True,
                operation=operation,
                backup_path=backup_path,
                test_status=test_status if index_completed else "PASS_COMMIT_CLEANUP_DEFERRED",
                rollback_performed=False,
                error_code=None,
                recovery_required=False,
                pre_recovery=pre_recovery,
            )
        except Exception as exc:
            if temp_path is not None:
                try:
                    if temp_path.exists():
                        temp_path.unlink()
                except OSError:
                    pass
            if isinstance(exc, KeySwitchError):
                err = exc
            else:
                err = KeySwitchError("INTERNAL_ERROR", phase="operation")
            if committed:
                # Commit is durable: never roll back after the COMMITTED marker.
                if index_completed:
                    try:
                        self._remove_journal(paths)
                    except Exception:
                        pass
                return self._report(
                    key_id,
                    ok=True,
                    operation=operation,
                    backup_path=backup_path,
                    test_status="PASS_COMMIT_CLEANUP_DEFERRED",
                    rollback_performed=False,
                    error_code=None,
                    recovery_required=False,
                    pre_recovery=pre_recovery,
                )
            # If journal exists, restore the verified backup atomically.
            if journal is not None:
                ok_rb = self._rollback_current_locked(paths, journal, store_path.parent)
                if ok_rb:
                    return self._report(
                        key_id,
                        ok=False,
                        operation=operation,
                        backup_path=backup_path,
                        test_status=err.code,
                        rollback_performed=True,
                        error_code=err.code,
                        recovery_required=False,
                        pre_recovery=pre_recovery,
                    )
                return self._report(
                    key_id,
                    ok=False,
                    operation=operation,
                    backup_path=backup_path,
                    test_status=err.code,
                    rollback_performed=False,
                    error_code="ROLLBACK_FAILED",
                    recovery_required=True,
                    pre_recovery=pre_recovery,
                )
            # Failure before journal: store untouched.
            if backup_path is not None:
                self._delete_backup_file(paths, backup_path.name)
            return self._report(
                key_id,
                ok=False,
                operation=operation,
                backup_path=None,
                test_status=err.code,
                rollback_performed=False,
                error_code=err.code,
                recovery_required=bool(err.recovery_required),
                pre_recovery=pre_recovery,
            )

    def _rotate_internal(
        self,
        key_id: str,
        candidate: str,
        store_path: Path,
        *,
        operation: str,
    ) -> dict[str, Any]:
        paths = self._prepare_rotation_dirs(store_path)
        with RotationLock(paths["lock"]):
            self._cleanup_stale_temps(store_path, paths)
            pre = self._recover_pending_locked(paths, store_path.parent)
            return self._perform_rotate_locked(
                key_id=key_id,
                store_path=store_path,
                candidate=candidate,
                paths=paths,
                operation=operation,
                pre_recovery=pre,
            )

    # ---- public API
    def rotate_key(
        self,
        key_id: str,
        *,
        candidate: str | None = None,
        input_key_file: str | os.PathLike[str] | None = None,
        store_file: str | os.PathLike[str] | None = None,
    ) -> dict[str, Any]:
        try:
            if key_id not in ROLE_SPECS:
                raise KeySwitchError("USAGE_INVALID_KEY_ID", phase="input")
            if (candidate is None) == (input_key_file is None):
                raise KeySwitchError("USAGE_INPUT_REQUIRED", phase="input")
            if input_key_file is not None:
                value = read_key_input_file(input_key_file)
            else:
                value = _validate_key_value(str(candidate))
            store_path = resolve_store_path(key_id, self.config, store_file)
            return self._rotate_internal(key_id, value, store_path, operation="rotate")
        except KeySwitchError as err:
            return self._report(
                key_id if key_id in KEY_IDS else "UNKNOWN",
                ok=False,
                operation="rotate",
                test_status=err.code,
                rollback_performed=False,
                error_code=err.code,
                recovery_required=bool(err.recovery_required),
            )
        except Exception:
            err = KeySwitchError("INTERNAL_ERROR", phase="rotate")
            return self._report(
                key_id if key_id in KEY_IDS else "UNKNOWN",
                ok=False,
                operation="rotate",
                test_status=err.code,
                rollback_performed=False,
                error_code=err.code,
                recovery_required=False,
            )

    def backup_available(
        self,
        key_id: str,
        *,
        store_file: str | os.PathLike[str] | None = None,
    ) -> bool:
        try:
            if key_id not in ROLE_SPECS:
                return False
            store_path = resolve_store_path(key_id, self.config, store_file)
            paths = self._paths(store_path)
            if not paths["backups"].is_dir():
                return False
            if not is_owner_only(paths["backups"]):
                return False
            index = self._load_index(paths)
            entries = [e for e in index["entries"] if e["key_id"] == key_id]
            entries.sort(
                key=lambda e: (str(e.get("created_at", "")), str(e.get("file", ""))),
                reverse=True,
            )
            for e in entries:
                p = paths["backups"] / e["file"]
                if p.is_file() and not _is_reparse(p) and is_owner_only(p):
                    return True
            return False
        except Exception:
            return False

    def pending_transaction_present(
        self,
        key_id: str,
        *,
        store_file: str | os.PathLike[str] | None = None,
    ) -> bool:
        """Read-only check used by GUI startup; does not create dirs or locks."""
        try:
            if key_id not in ROLE_SPECS:
                return False
            store_path = resolve_store_path(key_id, self.config, store_file)
            return self._paths(store_path)["journal"].is_file()
        except Exception:
            return False

    def rollback_last(
        self,
        key_id: str,
        *,
        store_file: str | os.PathLike[str] | None = None,
    ) -> dict[str, Any]:
        try:
            if key_id not in ROLE_SPECS:
                raise KeySwitchError("USAGE_INVALID_KEY_ID", phase="input")
            store_path = resolve_store_path(key_id, self.config, store_file)
            paths = self._prepare_rotation_dirs(store_path)
            with RotationLock(paths["lock"]):
                self._cleanup_stale_temps(store_path, paths)
                pre = self._recover_pending_locked(paths, store_path.parent)
                index = self._load_index(paths)
                entries = [e for e in index["entries"] if e["key_id"] == key_id]
                entries.sort(
                    key=lambda e: (str(e.get("created_at", "")), str(e.get("file", ""))),
                    reverse=True,
                )
                chosen: dict[str, Any] | None = None
                backup_path: Path | None = None
                backup_bytes: bytes | None = None
                for e in entries:
                    p = paths["backups"] / e["file"]
                    if not p.is_file() or _is_reparse(p):
                        continue
                    if not is_owner_only(p):
                        continue
                    raw = p.read_bytes()
                    if not _hmac_eq(_sha256_hex(raw), str(e.get("sha256", ""))):
                        continue
                    chosen, backup_path, backup_bytes = e, p, raw
                    break
                if chosen is None or backup_path is None or backup_bytes is None:
                    return self._report(
                        key_id,
                        ok=False,
                        operation="rollback_last",
                        backup_path=None,
                        test_status="NO_PREVIOUS_KEY",
                        rollback_performed=False,
                        error_code="NO_PREVIOUS_KEY",
                        recovery_required=False,
                        pre_recovery=pre,
                    )
                if ROLE_SPECS[key_id]["store_kind"] == "env":
                    mapping = _parse_env_store(backup_bytes, "rollback")["mapping"]
                    if key_id not in mapping:
                        raise KeySwitchError("BACKUP_CORRUPT", phase="rollback")
                    candidate = _validate_key_value(mapping[key_id])
                else:
                    candidate, _, _ = _parse_single_line_store(backup_bytes, "rollback")
                    candidate = _validate_key_value(candidate)
                return self._perform_rotate_locked(
                    key_id=key_id,
                    store_path=store_path,
                    candidate=candidate,
                    paths=paths,
                    operation="rollback_last",
                    pre_recovery=pre,
                )
        except KeySwitchError as err:
            return self._report(
                key_id if key_id in KEY_IDS else "UNKNOWN",
                ok=False,
                operation="rollback_last",
                test_status=err.code,
                rollback_performed=False,
                error_code=err.code,
                recovery_required=bool(err.recovery_required),
            )
        except Exception:
            err = KeySwitchError("INTERNAL_ERROR", phase="rollback_last")
            return self._report(
                key_id if key_id in KEY_IDS else "UNKNOWN",
                ok=False,
                operation="rollback_last",
                test_status=err.code,
                rollback_performed=False,
                error_code=err.code,
                recovery_required=False,
            )

    def recover_pending(
        self,
        key_id: str,
        *,
        store_file: str | os.PathLike[str] | None = None,
    ) -> dict[str, Any]:
        try:
            if key_id not in ROLE_SPECS:
                raise KeySwitchError("USAGE_INVALID_KEY_ID", phase="input")
            store_path = resolve_store_path(key_id, self.config, store_file)
            paths = self._prepare_rotation_dirs(store_path)
            with RotationLock(paths["lock"]):
                self._cleanup_stale_temps(store_path, paths)
                pre = self._recover_pending_locked(paths, store_path.parent)
                if pre is None:
                    return self._report(
                        key_id,
                        ok=True,
                        operation="recover",
                        test_status="NO_PENDING_TRANSACTION",
                        rollback_performed=False,
                        error_code=None,
                        recovery_required=False,
                    )
                return self._report(
                    key_id,
                    ok=True,
                    operation="recover",
                    test_status="RECOVERED_INTERRUPTED",
                    rollback_performed=bool(pre.get("rollback_performed")),
                    error_code=None,
                    recovery_required=False,
                    pre_recovery=pre,
                )
        except KeySwitchError as err:
            return self._report(
                key_id if key_id in KEY_IDS else "UNKNOWN",
                ok=False,
                operation="recover",
                test_status=err.code,
                rollback_performed=False,
                error_code=err.code,
                recovery_required=bool(err.recovery_required),
            )
        except Exception:
            err = KeySwitchError("INTERNAL_ERROR", phase="recover")
            return self._report(
                key_id if key_id in KEY_IDS else "UNKNOWN",
                ok=False,
                operation="recover",
                test_status=err.code,
                rollback_performed=False,
                error_code=err.code,
                recovery_required=False,
            )


def rotate_key(
    key_id: str,
    *,
    candidate: str | None = None,
    input_key_file: str | os.PathLike[str] | None = None,
    store_file: str | os.PathLike[str] | None = None,
    config: KeySwitchConfig | None = None,
    config_path: str | os.PathLike[str] | None = None,
    transport: Callable[..., tuple[int, bytes]] | None = None,
    fault_callback: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    try:
        cfg = config or load_config(config_path)
    except KeySwitchError as err:
        return _standalone_error(key_id, "rotate", err)
    core = KeySwitchCore(cfg, transport=transport, fault_callback=fault_callback)
    return core.rotate_key(
        key_id,
        candidate=candidate,
        input_key_file=input_key_file,
        store_file=store_file,
    )


def rollback_last(
    key_id: str,
    *,
    store_file: str | os.PathLike[str] | None = None,
    config: KeySwitchConfig | None = None,
    config_path: str | os.PathLike[str] | None = None,
    transport: Callable[..., tuple[int, bytes]] | None = None,
    fault_callback: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    try:
        cfg = config or load_config(config_path)
    except KeySwitchError as err:
        return _standalone_error(key_id, "rollback_last", err)
    core = KeySwitchCore(cfg, transport=transport, fault_callback=fault_callback)
    return core.rollback_last(key_id, store_file=store_file)


def recover_pending(
    key_id: str,
    *,
    store_file: str | os.PathLike[str] | None = None,
    config: KeySwitchConfig | None = None,
    config_path: str | os.PathLike[str] | None = None,
) -> dict[str, Any]:
    try:
        cfg = config or load_config(config_path)
    except KeySwitchError as err:
        return _standalone_error(key_id, "recover", err)
    core = KeySwitchCore(cfg)
    return core.recover_pending(key_id, store_file=store_file)


def backup_available(
    key_id: str,
    *,
    store_file: str | os.PathLike[str] | None = None,
    config: KeySwitchConfig | None = None,
    config_path: str | os.PathLike[str] | None = None,
) -> bool:
    try:
        cfg = config or load_config(config_path)
    except Exception:
        return False
    return KeySwitchCore(cfg).backup_available(key_id, store_file=store_file)


def pending_transaction_present(
    key_id: str,
    *,
    store_file: str | os.PathLike[str] | None = None,
    config: KeySwitchConfig | None = None,
    config_path: str | os.PathLike[str] | None = None,
) -> bool:
    try:
        cfg = config or load_config(config_path)
    except Exception:
        return False
    return KeySwitchCore(cfg).pending_transaction_present(
        key_id, store_file=store_file
    )


def _standalone_error(key_id: str, operation: str, err: KeySwitchError) -> dict[str, Any]:
    return {
        "ok": False,
        "key_id": key_id if key_id in KEY_IDS else "UNKNOWN",
        "store_path_masked": _mask_store(key_id) if key_id in KEY_IDS else "$UNKNOWN",
        "backup_path_masked": None,
        "test_status": err.code,
        "rollback_performed": False,
        "timestamp": utc_now(),
        "operation": operation,
        "error_code": err.code,
        "recovery_required": bool(err.recovery_required),
    }


# ------------------------------------------------------------------ CLI
class _FixedParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # no tracebacks / no secret values
        raise KeySwitchError("USAGE_INVALID", phase="cli")


def _build_parser() -> argparse.ArgumentParser:
    p = _FixedParser(prog="cmitp_key_switch.py", add_help=True)
    p.add_argument(
        "command",
        nargs="?",
        default="rotate",
        choices=("rotate", "rollback", "recover", "status"),
    )
    p.add_argument("--key-id", required=True, choices=KEY_IDS)
    p.add_argument("--input-key-file", default=None)
    p.add_argument("--store-file", default=None)
    p.add_argument("--config", default=None)
    p.add_argument("--json", action="store_true")
    return p


def _exit_code_for(report: dict[str, Any]) -> int:
    if report.get("ok"):
        return 0
    code = str(report.get("error_code") or "")
    if report.get("recovery_required"):
        return 6
    if code == "BUSY_ANOTHER_ROTATION":
        return 4
    if code.startswith(("USAGE_", "INVALID_KEY_VALUE", "INPUT_KEY_FILE_INVALID")):
        return 2
    if code.startswith(("LIVE_TEST_FAILED_", "ROLLBACK_FAILED")):
        return 5
    return 3


def cli_main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    try:
        args = parser.parse_args(argv)
        key_id = args.key_id
        cfg = load_config(args.config)
        core = KeySwitchCore(cfg)
        if args.command == "rotate":
            if not args.input_key_file:
                raise KeySwitchError("USAGE_INPUT_REQUIRED", phase="cli")
            report = core.rotate_key(
                key_id,
                input_key_file=args.input_key_file,
                store_file=args.store_file,
            )
        elif args.command == "rollback":
            report = core.rollback_last(key_id, store_file=args.store_file)
        elif args.command == "recover":
            report = core.recover_pending(key_id, store_file=args.store_file)
        else:
            try:
                store_path = resolve_store_path(key_id, cfg, args.store_file)
                store_ok = store_path.is_file() and is_owner_only(store_path)
            except Exception:
                store_ok = False
            report = {
                "ok": bool(store_ok),
                "key_id": key_id,
                "store_path_masked": _mask_store(key_id),
                "backup_path_masked": None,
                "test_status": "STATUS_READBACK" if store_ok else "STORE_OR_ACL_UNAVAILABLE",
                "rollback_performed": False,
                "timestamp": utc_now(),
                "operation": "status",
                "error_code": None if store_ok else "STORE_OR_ACL_UNAVAILABLE",
                "recovery_required": False,
                "backup_available": core.backup_available(key_id, store_file=args.store_file),
            }
        sys.stdout.write(json.dumps(report, ensure_ascii=True, separators=(",", ":")) + "\n")
        sys.stdout.flush()
        return _exit_code_for(report)
    except KeySwitchError as err:
        report = _standalone_error("UNKNOWN", getattr(err, "phase", "cli") or "cli", err)
        sys.stdout.write(json.dumps(report, ensure_ascii=True, separators=(",", ":")) + "\n")
        sys.stdout.flush()
        return _exit_code_for(report)
    except Exception:
        report = _standalone_error(
            "UNKNOWN", "cli", KeySwitchError("INTERNAL_ERROR", phase="cli")
        )
        sys.stdout.write(json.dumps(report, ensure_ascii=True, separators=(",", ":")) + "\n")
        sys.stdout.flush()
        return 3


if __name__ == "__main__":
    raise SystemExit(cli_main())
