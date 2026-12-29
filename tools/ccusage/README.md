# ccusage pinned read-only sidecar (v20.1.5)

Pinned npm package tarballs and Windows x64 native helper for CMITP `doctor --usage`.

- Run: `DO_NOT_TRACK=1 node tools/ccusage/package/src/cli.js codex daily --json --offline` with `CODEX_HOME` set.
- Telemetry: disabled via `DO_NOT_TRACK=1` (verified `ccusage telemetry status` -> `disabled by DO_NOT_TRACK`); `--offline` avoids pricing network fetches.
- Fingerprints: see `VERSION.json` (SHA-256 of tarballs, JS entry, native package files + npm registry sha512 integrity).
- Limits: costs are estimated from local session logs; cannot see vendor balance or split provider; provider attribution comes from CMITP launch ledger (`attribution/launches.jsonl`) join by time/host.
- Never modified in place; read-only sidecar.
