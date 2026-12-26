# Archive (read-only history)

This directory contains superseded R1/R2 snapshots moved out of the active delivery tree during R3 engineering hygiene.

- `r1/` — R1 reviews, R1 AMBP import snapshot, R1 challenge artifacts, initial readback record.
- `r2/` — R2 AMBP import snapshot superseded by R3.

Archived files are retained for audit history only. They are **not** part of the active AMBP admission baseline and are excluded from `RELEASE-MANIFEST.json` and the active run/delta manifests. Their original content is preserved byte-for-byte; see `SHA256SUMS.txt` for local archive digests.

Do not edit archived receipts to make old claims pass. Create a new revision instead.
