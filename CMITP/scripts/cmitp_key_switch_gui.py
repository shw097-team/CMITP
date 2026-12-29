#!/usr/bin/env python3
"""CMITP 快捷換 KEY 小視窗 (卡34).

Run with pythonw.exe so there is no console window.  The GUI is intentionally
minimal: provider/role dropdown, masked paste or .txt path, three buttons
(換上並實測 / 切回上一把 / 取消), and one status line.  No usage display.

All rotation logic lives in cmitp_key_switch.py; this file never reads key
files itself and never keeps the pasted key in a widget/instance attribute.
"""

from __future__ import annotations

import argparse
import ctypes
import os
import pathlib
import queue
import shutil
import sys
import threading
from typing import Any, Callable


def _safe_isfile(path: pathlib.Path) -> bool:
    try:
        return path.is_file()
    except OSError:
        return False


def _bootstrap_tk_library() -> None:
    """Make bundled Tcl/Tk data usable when runtime lives under WindowsApps.

    The packaged runtime ships tcl/tk files, but Tcl cannot always initialize
    them in-place from the package path.  Copying the non-secret runtime data
    to LocalAppData once and pointing TCL_LIBRARY/TK_LIBRARY there fixes it.
    """
    try:
        cur_tcl = os.environ.get("TCL_LIBRARY")
        cur_tk = os.environ.get("TK_LIBRARY")
        if (
            cur_tcl
            and cur_tk
            and _safe_isfile(pathlib.Path(cur_tcl) / "init.tcl")
            and _safe_isfile(pathlib.Path(cur_tk) / "tk.tcl")
        ):
            return
        local_app = pathlib.Path(
            os.environ.get("LOCALAPPDATA")
            or (pathlib.Path.home() / "AppData" / "Local")
        )
        local_tcl_root = local_app / "CMITP" / "key-switch" / "tcl"
        tcl_dir = local_tcl_root / "tcl8.6"
        tk_dir = local_tcl_root / "tk8.6"
        if not _safe_isfile(tcl_dir / "init.tcl") or not _safe_isfile(
            tk_dir / "tk.tcl"
        ):
            src = pathlib.Path(sys.base_prefix) / "tcl"
            if _safe_isfile(src / "tcl8.6" / "init.tcl") and _safe_isfile(
                src / "tk8.6" / "tk.tcl"
            ):
                try:
                    local_tcl_root.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copytree(src, local_tcl_root, dirs_exist_ok=True)
                except Exception:
                    pass
        if _safe_isfile(tcl_dir / "init.tcl") and _safe_isfile(tk_dir / "tk.tcl"):
            os.environ["TCL_LIBRARY"] = str(tcl_dir)
            os.environ["TK_LIBRARY"] = str(tk_dir)
    except Exception:
        # Tk import/main will surface a fixed error path; never crash module import silently.
        return


TK_IMPORT_ERROR: str | None = None
try:
    _bootstrap_tk_library()
    import tkinter as tk  # noqa: E402
    from tkinter import ttk  # noqa: E402
except Exception as exc:  # pragma: no cover - exercised only on broken runtimes
    tk = None  # type: ignore[assignment]
    ttk = None  # type: ignore[assignment]
    TK_IMPORT_ERROR = type(exc).__name__

import cmitp_key_switch as core


PROVIDER_CHOICES: list[tuple[str, str]] = [
    ("OpenCode Go（推論）", "OPENCODE_API_KEY"),
    ("Vercel Token Pass（推論）", "AI_GATEWAY_API_KEY"),
    ("Vercel Token Pass（監控，唯讀）", "VERCEL_GATEWAY_MONITOR_KEY"),
]
KEY_ID_TO_LABEL = {kid: label for label, kid in PROVIDER_CHOICES}


def _safe_result(err_code: str = "UI_INTERNAL_ERROR") -> dict[str, Any]:
    return {
        "ok": False,
        "error_code": err_code,
        "test_status": err_code,
        "rollback_performed": False,
        "recovery_required": False,
    }


def _fatal_message(text: str) -> None:
    try:
        ctypes.windll.user32.MessageBoxW(0, text, "CMITP 快捷換 KEY", 0x10)
    except Exception:
        pass


class KeySwitchApp:
    def __init__(
        self,
        root: tk.Misc,
        *,
        config_path: str | None = None,
        rotate_fn: Callable[..., dict[str, Any]] | None = None,
        rollback_fn: Callable[..., dict[str, Any]] | None = None,
        backup_fn: Callable[[str], bool] | None = None,
        pending_fn: Callable[[str], bool] | None = None,
        recover_fn: Callable[..., dict[str, Any]] | None = None,
        config_loader: Callable[..., core.KeySwitchConfig] = core.load_config,
        core_factory: Callable[[core.KeySwitchConfig], core.KeySwitchCore] = core.KeySwitchCore,
    ) -> None:
        self.root = root
        self._busy = False
        self._closed = False
        self._recovery_blocked = False
        self._after_id: str | None = None
        self._queue: queue.Queue[tuple[str, dict[str, Any]]] = queue.Queue()
        self._config: core.KeySwitchConfig | None = None
        self._core: core.KeySwitchCore | None = None
        self._config_error: str | None = None
        self._injected_rotate = rotate_fn
        self._injected_rollback = rollback_fn
        self._injected_backup = backup_fn
        self._injected_pending = pending_fn
        self._injected_recover = recover_fn
        try:
            cfg = config_loader(config_path)
            self._config = cfg
            self._core = core_factory(cfg)
        except core.KeySwitchError as err:
            self._config_error = err.code
        except Exception:
            self._config_error = "CONFIG_INVALID"

        root.title("CMITP 快捷換 KEY")
        root.geometry("560x270")
        root.resizable(False, False)
        try:
            root.report_callback_exception = self._on_tk_exception  # type: ignore[attr-defined]
        except Exception:
            pass
        root.protocol("WM_DELETE_WINDOW", self._on_close)

        self.provider_var = tk.StringVar(value=PROVIDER_CHOICES[0][0])
        self.mode_var = tk.StringVar(value="paste")
        self.status_var = tk.StringVar(value="就緒")

        outer = ttk.Frame(root, padding=14)
        outer.pack(fill="both", expand=True)
        outer.columnconfigure(1, weight=1)

        ttk.Label(outer, text="換成哪家").grid(row=0, column=0, sticky="w", padx=(0, 10), pady=6)
        self.provider_combo = ttk.Combobox(
            outer,
            state="readonly",
            values=[label for label, _ in PROVIDER_CHOICES],
            textvariable=self.provider_var,
            width=42,
        )
        self.provider_combo.grid(row=0, column=1, sticky="ew", pady=6)
        self.provider_combo.bind("<<ComboboxSelected>>", self._on_provider_change)

        ttk.Label(outer, text="輸入方式").grid(row=1, column=0, sticky="nw", padx=(0, 10), pady=6)
        mode_box = ttk.Frame(outer)
        mode_box.grid(row=1, column=1, sticky="ew", pady=2)
        self.paste_radio = ttk.Radiobutton(
            mode_box,
            text="貼上 KEY（遮罩）",
            variable=self.mode_var,
            value="paste",
            command=self._on_mode_change,
        )
        self.paste_radio.pack(anchor="w")
        self.key_entry = tk.Entry(mode_box, show="\u2022", exportselection=False)
        self.key_entry.pack(fill="x", pady=(2, 6))

        self.file_radio = ttk.Radiobutton(
            mode_box,
            text="從 .txt 讀取",
            variable=self.mode_var,
            value="file",
            command=self._on_mode_change,
        )
        self.file_radio.pack(anchor="w")
        self.path_entry = tk.Entry(mode_box, exportselection=False)
        self.path_entry.pack(fill="x", pady=(2, 4))

        buttons = ttk.Frame(outer)
        buttons.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(12, 8))
        self.rotate_btn = ttk.Button(
            buttons, text="換上並實測", command=self._on_rotate
        )
        self.rotate_btn.pack(side="left", padx=(0, 8))
        self.rollback_btn = ttk.Button(
            buttons, text="切回上一把", command=self._on_rollback
        )
        self.rollback_btn.pack(side="left", padx=8)
        self.cancel_btn = ttk.Button(buttons, text="取消", command=self._on_cancel)
        self.cancel_btn.pack(side="left", padx=8)

        self.status_label = ttk.Label(
            outer,
            textvariable=self.status_var,
            anchor="w",
            relief="sunken",
            padding=(6, 4),
        )
        self.status_label.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        outer.columnconfigure(1, weight=1)

        self._on_mode_change()
        if self._config_error:
            self._set_status(f"無法啟動：{self._config_error}", error=True)
        self._refresh_state()
        self._after_id = self.root.after(60, self._poll_queue)
        self._startup_recovery_check()

    # ---- state helpers
    def _key_id(self) -> str:
        label = self.provider_var.get()
        for lab, kid in PROVIDER_CHOICES:
            if lab == label:
                return kid
        return PROVIDER_CHOICES[0][1]

    def _set_status(self, text: str, *, error: bool = False) -> None:
        self.status_var.set(text)
        try:
            self.status_label.configure(foreground="#b00020" if error else "")
        except Exception:
            pass

    def _backup_available(self) -> bool:
        kid = self._key_id()
        try:
            if self._injected_backup is not None:
                return bool(self._injected_backup(kid))
            if self._core is not None:
                return bool(self._core.backup_available(kid))
        except Exception:
            return False
        return False

    def _pending_transaction(self, key_id: str) -> bool:
        try:
            if self._injected_pending is not None:
                return bool(self._injected_pending(key_id))
            if self._core is not None:
                return bool(self._core.pending_transaction_present(key_id))
        except Exception:
            return False
        return False

    def _refresh_state(self) -> None:
        if self._closed:
            return
        usable = (
            self._config_error is None
            and not self._busy
            and not self._recovery_blocked
        )
        paste_mode = self.mode_var.get() == "paste"
        try:
            self.provider_combo.configure(
                state="readonly" if usable else "disabled"
            )
            self.paste_radio.configure(state="normal" if usable else "disabled")
            self.file_radio.configure(state="normal" if usable else "disabled")
            self.key_entry.configure(
                state="normal" if usable and paste_mode else "disabled"
            )
            self.path_entry.configure(
                state="normal" if usable and not paste_mode else "disabled"
            )
            self.rotate_btn.configure(state="normal" if usable else "disabled")
            rb_ok = usable and self._backup_available()
            self.rollback_btn.configure(state="normal" if rb_ok else "disabled")
            self.cancel_btn.configure(state="normal" if not self._busy else "disabled")
        except tk.TclError:
            return

    def _on_provider_change(self, _event: Any = None) -> None:
        if self._busy:
            return
        self._clear_entries()
        self._refresh_state()

    def _on_mode_change(self) -> None:
        if self._busy:
            return
        if self.mode_var.get() == "paste":
            self._clear_entry(self.path_entry)
        else:
            self._clear_entry(self.key_entry)
        self._refresh_state()

    # ---- worker/queue
    def _production_rotate(self, **kwargs: Any) -> dict[str, Any]:
        if self._core is None:
            return _safe_result("CONFIG_MISSING")
        return self._core.rotate_key(
            kwargs["key_id"],
            candidate=kwargs.get("candidate"),
            input_key_file=kwargs.get("input_key_file"),
            store_file=kwargs.get("store_file"),
        )

    def _production_rollback(self, **kwargs: Any) -> dict[str, Any]:
        if self._core is None:
            return _safe_result("CONFIG_MISSING")
        return self._core.rollback_last(
            kwargs["key_id"], store_file=kwargs.get("store_file")
        )

    def _production_recover(self, **kwargs: Any) -> dict[str, Any]:
        if self._core is None:
            return _safe_result("CONFIG_MISSING")
        return self._core.recover_pending(
            kwargs["key_id"], store_file=kwargs.get("store_file")
        )

    def _startup_recovery_check(self) -> None:
        if self._config_error or self._busy or self._closed:
            return
        seen: set[str] = set()
        for _label, key_id in PROVIDER_CHOICES:
            if key_id in seen:
                continue
            seen.add(key_id)
            try:
                pending = self._pending_transaction(key_id)
            except Exception:
                pending = False
            if pending:
                self._start_worker("recover", {"key_id": key_id})
                return

    def _start_worker(self, operation: str, payload: dict[str, Any]) -> None:
        fn = (
            self._injected_rotate
            if operation == "rotate" and self._injected_rotate is not None
            else self._injected_rollback
            if operation == "rollback" and self._injected_rollback is not None
            else self._injected_recover
            if operation == "recover" and self._injected_recover is not None
            else self._production_recover
            if operation == "recover"
            else self._production_rotate
            if operation == "rotate"
            else self._production_rollback
        )

        def run() -> None:
            try:
                result = fn(**payload)
                if not isinstance(result, dict):
                    result = _safe_result()
            except Exception:
                result = _safe_result()
            finally:
                payload.clear()
            self._queue.put((operation, result))

        self._busy = True
        self._refresh_state()
        if operation == "rotate":
            self._set_status("正在更換並實測…")
        elif operation == "recover":
            self._set_status("偵測到中斷交易，正在自動復原…")
        else:
            self._set_status("正在切回上一把並實測…")
        thread = threading.Thread(target=run, name="cmitp-key-switch-worker", daemon=True)
        thread.start()

    def _poll_queue(self) -> None:
        self._after_id = None
        if self._closed:
            return
        try:
            while True:
                operation, result = self._queue.get_nowait()
                self._finish_operation(operation, result)
        except queue.Empty:
            pass
        if not self._closed:
            self._after_id = self.root.after(60, self._poll_queue)

    def _finish_operation(self, operation: str, result: dict[str, Any]) -> None:
        self._busy = False
        self._clear_entries()
        ok = bool(result.get("ok"))
        code = str(result.get("error_code") or result.get("test_status") or "UNKNOWN")
        rollback_performed = bool(result.get("rollback_performed"))
        recovery_required = bool(result.get("recovery_required"))
        key_id = str(result.get("key_id") or self._key_id())
        label = KEY_ID_TO_LABEL.get(key_id, key_id)
        if ok:
            if operation == "recover":
                self._recovery_blocked = False
            if operation == "rotate":
                suffix = "；新工作階段生效"
                if key_id == "OPENCODE_API_KEY":
                    suffix = "；新開的 Codex／終端生效"
                self._set_status(f"已換上並實測成功（{label}）{suffix}")
            elif operation == "rollback":
                self._set_status(f"已切回上一把並實測成功（{label}）")
            else:
                pre = result.get("pre_recovery") or {}
                if pre.get("rollback_performed"):
                    self._set_status("已自動復原中斷交易，切回上一把")
                elif pre.get("committed_transaction_kept"):
                    self._set_status("已自動完成上一交易清理")
                else:
                    self._set_status("中斷交易檢查完成")
        elif recovery_required:
            if operation == "recover":
                self._recovery_blocked = True
            if operation == "recover":
                self._set_status(f"自動復原失敗，請勿繼續操作，需復原（{code}）", error=True)
            else:
                self._set_status(f"切回失敗，請勿繼續操作，需復原（{code}）", error=True)
        elif operation == "recover":
            self._recovery_blocked = True
            self._set_status(f"自動復原失敗：{code}", error=True)
        elif rollback_performed:
            if operation == "rollback":
                self._set_status(f"上一把實測失敗，已保留目前 KEY（{code}）", error=True)
            else:
                self._set_status(f"失敗，已自動切回上一把（{code}）", error=True)
        else:
            self._set_status(f"未變更：{code}", error=True)
        self._refresh_state()

    # ---- button handlers
    def _on_rotate(self) -> None:
        if self._busy or self._closed or self._config_error:
            return
        key_id = self._key_id()
        if self.mode_var.get() == "paste":
            secret = self.key_entry.get().strip()
            self.key_entry.delete(0, tk.END)
            if not secret:
                self._set_status("未變更：INVALID_KEY_VALUE", error=True)
                return
            payload: dict[str, Any] = {"key_id": key_id, "candidate": secret}
            secret = ""  # best-effort drop of the local reference
        else:
            path = self.path_entry.get().strip()
            self.path_entry.delete(0, tk.END)
            if not path:
                self._set_status("未變更：INPUT_KEY_FILE_INVALID", error=True)
                return
            payload = {"key_id": key_id, "input_key_file": path}
        self._start_worker("rotate", payload)

    def _on_rollback(self) -> None:
        if self._busy or self._closed or self._config_error:
            return
        self._start_worker("rollback", {"key_id": self._key_id()})

    def _on_cancel(self) -> None:
        if self._busy:
            self._set_status("交易進行中，完成後才能關閉", error=True)
            return
        self._clear_entries()
        self._closed = True
        if self._after_id is not None:
            try:
                self.root.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None
        # Drop Tk variables while the interpreter still exists so deferred
        # garbage collection cannot touch a destroyed Tcl interpreter.
        self.provider_var = None  # type: ignore[assignment]
        self.mode_var = None  # type: ignore[assignment]
        self.status_var = None  # type: ignore[assignment]
        try:
            self.root.destroy()
        except Exception:
            pass

    def _on_close(self) -> None:
        self._on_cancel()

    def _on_tk_exception(self, exc_type: Any, exc_value: Any, tb: Any) -> None:
        _ = (exc_type, exc_value, tb)
        self._set_status("介面錯誤（UI_INTERNAL_ERROR）", error=True)

    def _clear_entries(self) -> None:
        self._clear_entry(self.key_entry)
        self._clear_entry(self.path_entry)

    @staticmethod
    def _clear_entry(entry: tk.Entry) -> None:
        try:
            state = entry.cget("state")
            if state != "normal":
                entry.configure(state="normal")
            entry.delete(0, tk.END)
            if state != "normal":
                entry.configure(state=state)
        except Exception:
            pass


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("--config", default=None)
    args = parser.parse_args(argv)
    if tk is None or ttk is None:
        _fatal_message(
            "tkinter 無法載入" + (f"（{TK_IMPORT_ERROR}）" if TK_IMPORT_ERROR else "")
        )
        return 2
    try:
        root = tk.Tk()
    except Exception:
        _fatal_message("視窗初始化失敗；請確認 tkinter 與 Tcl/Tk 資料完整。")
        return 2
    KeySwitchApp(root, config_path=args.config)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
