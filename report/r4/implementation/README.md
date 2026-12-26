# CMITP v0.1.0 — R4 Executable AMBP 下游實作施工證據索引

> 本目錄是 R4 AMBP（`2026.12.26-cmitp-v010-r4-full-executable`）的下游實作證據，**additive**；R4 原有 canonical 文件與 R3 歷史 bytes 未被改寫。
> Claim ceiling：`TEST_ENV_ONLY`／本地結構與隔離 native 證據；**product release state = `NOT_RELEASED`**（見 `evidence/release-gate.json`）。

| Artifact | Path | 用途 |
|---|---|---|
| 實作報告 | [`implementation-report.md`](implementation-report.md) | 完整施工、RCA、capability、缺口與 HOLD 說明 |
| CLI qualification | [`evidence/cli-qualification.json`](evidence/cli-qualification.json) | 47 項 CLI／交易／衝突／LKG／crash-recovery／launch-hardening／canary 測試 |
| 官方 direct preflight | [`evidence/official-direct-preflight.json`](evidence/official-direct-preflight.json) | 非計費 `/models`、`/usage`、401 negative |
| 原生 Codex 隔離 qualification | [`evidence/native-direct-qualification.json`](evidence/native-direct-qualification.json) | isolated `CODEX_HOME` via CMITP install/launch：text、real shell tool loop、real Apply Patch、paid 呼叫計數與 HOLD |
| 真實宿主唯讀 binding | [`evidence/host-binding-readonly.json`](evidence/host-binding-readonly.json) | `inspect --host auto` 遮罩讀回（desktop legacy baseline；hermes unavailable） |
| A/B sealed protocol | [`evidence/ab-protocol.json`](evidence/ab-protocol.json) | 執行前封存之配對交錯 protocol |
| A/B 狀態 | [`evidence/ab-status.json`](evidence/ab-status.json) | `HOLD_NO_GAIN`（listener trust 未驗；0 attempts） |
| 本地 assurance readback | [`evidence/assurance-readback.json`](evidence/assurance-readback.json) | AES 1.1.2 doctor、PA bundle-info、CKRS manifest/report audit、R4 validator、歷史不可變檢查 |
| Capability matrix | [`evidence/capability-matrix.json`](evidence/capability-matrix.json) | 每項能力狀態／catalog claim／evidence／observe |
| Secret/PII scan | [`evidence/secret-pii-scan.json`](evidence/secret-pii-scan.json) | exact/pattern/PII 0 命中（R3 公開 vendor 常數分級不輸出值） |
| 逐 AC disposition | [`implementation-disposition.tsv`](implementation-disposition.tsv) | 全部 91 個 acceptance ID 的 PASS_ISO／PASS_AUDIT／PARTIAL_HOLD／NOT_RUN_HOLD 與證據 |
| Release gate | [`evidence/release-gate.json`](evidence/release-gate.json) | 合取式 gate 讀取 disposition；`CANDIDATE_HOLD`／`NOT_RELEASED` |
| 獨立審查 | [`independent-review.md`](independent-review.md) | 先 PASS（Erdos）；其後 late security review FAIL（Ampere；3 HIGH open）→ 依 stop-scale 以 HOLD 結案，blockers 見 `CLOSEOUT.md` |

## 重播

```powershell
python -B scripts\build_cmitp_lock.py
python -B CMITP\tests\qualification\test_cmitp_cli.py --out report\r4\implementation\evidence\cli-qualification.json
python -B scripts\implementation_assurance.py
python -B scripts\scan_implementation_secrets.py --opencode-key-file <owner-key-file> --github-cred-file <owner-github-credential>
python -B CMITP\tests\qualification\ab_harness.py preflight
python -B CMITP\tests\qualification\release_gate.py
```
