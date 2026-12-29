# L2 Integration/Guardrail Spot Review（pre-implementation）

- Reviewer: Tesla（read-only integration guardrail subagent）
- Date: 2026-12-29
- Scope: CMITP accepted lock, standing gate/state, product file boundaries, Codex/tkinter/shortcut environment. No file edits, no `API KEY` content read.

## Key conclusions (actual reviewer findings)

- Accepted lock digest `d2428ea4928f085fca64f075b634e497f2e3d54b45639dc96cbe6ff64f1c1166`; four lock-managed files hashes match; standing gate read-only shows `gate=WAIT`, `lock_match=true`, no provider drift; local standing state remains `hosts={}`, `blocked={}`, `applying=null`.
- Must never modify: `CMITP/cmitp.lock.json`, `CMITP/config/*`, `CMITP/scripts/cmitp.ps1`, `standing-authorization.json`, `policy/HOST-BINDING-STANDING-POLICY.md`, standing scripts, construction lease, current host configs, standing local state; do not run tick/apply as tests.
- New files are lock-safe if they do not overwrite tracked locked files: `CMITP/scripts/cmitp_key_switch.py`, `CMITP/scripts/cmitp_key_switch_gui.py`, `CMITP/tests/qualification/test_cmitp_key_switch.py`, `report/r4/implementation/card34-key-switch/**`.
- Existing 82-entry CLI suite passed before implementation; adding new files does not affect its logic, but root `RELEASE-MANIFEST.json` must be rebuilt at closure because manifest records new report/product files. Manifest rebuild does not change lock digest or standing gate.
- `python`/`pythonw` are not on PATH; runtime Python 3.12.16 / Tk 8.6 lives under the Codex primary runtime. Tcl/Tk data must be accessible from a normal path (copied non-secret data to `%LOCALAPPDATA%/CMITP/key-switch/tcl`; GUI bootstrap handles it).
- Desktop shortcut path: `%USERPROFILE%/Desktop/CMITP 快捷換 KEY.lnk`; target runtime `pythonw.exe`, arguments quoted GUI script, working directory repo.
- Risk noted: Go KEY is a dual-source mirror (owner key file + HKCU `OPENCODE_API_KEY`); implementation must make it a single synchronized transaction and fail closed on drift. Backup policy tension with lock `persisted_anywhere=false` must be documented and backups kept only in owner-only key directory, never repo/log.
- Risk noted: `standing-authorization.json` prohibits key-switch GUI inside its own narrow authorization; card34 is a separate Owner authorization, and standing record is not modified.
- Residual noted: WindowsApps runtime version path in shortcut can break after runtime update; native `codex.exe` version string is `0.180.0-alpha.5.1` while npm `codex.cmd` reports `0.180.0`; prefer npm wrapper when available.
