from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CMITP = ROOT / "CMITP"
OUT = CMITP / "cmitp.lock.json"


def sha256(rel: str) -> str:
    return hashlib.sha256((CMITP / rel).read_bytes()).hexdigest()


def main() -> int:
    lock = {
        "schema_version": 1,
        "kind": "CMITPLockV1",
        "product": "CMITP",
        "name": "CMITP — Codex Model Integration & Tuning Pack",
        "version": "0.1.0",
        "identity": {
            "product": "CMITP",
            "machine_prefix": "cmitp",
            "historical_alias": "AES Tuned (history only; never used in provider/profile/catalog slugs)",
            "independent_of_aes_core": True,
            "no_persistent_runtime": True,
        },
        "route": {
            "provider_id": "opencode-go",
            "provider_name": "OpenCode Go Official Direct",
            "base_url": "https://opencode.ai/inference/go/openai/v1",
            "responses_endpoint": "https://opencode.ai/inference/go/openai/v1/responses",
            "wire_api": "responses",
            "env_key": "OPENCODE_API_KEY",
            "model": "deepseek-v4.1-flash",
            "canonical_model_alias": "deepseek/deepseek-v4.1-flash-1214",
            "identity_status": "DOCUMENTED_ALIAS",
            "model_release_family": "DeepSeek V4.1 Flash 1214 Standard",
            "allowed_efforts": ["low", "high", "max"],
            "default_effort": "high",
            "formal_route_only": "official_direct",
            "legacy_loopback": "baseline_A_or_owner_manual_fallback_only",
            "auto_fallback": False,
            "direct_route_forbidden_markers": ["/zen/go/v1", "desktop_router", "127.0.0.1:10102"],
            "portable_responses": {
                "previous_response_id_supported": False,
                "strategy": "full_conversation_replay_native_codex",
                "custom_gateway_or_adapter": False,
            },
        },
        "hosts": ["desktop", "hermes"],
        "interface": {
            "script": "scripts/cmitp.ps1",
            "commands": ["inspect", "plan", "install", "doctor", "rollback", "launch"],
            "json_envelope_schema": "report/r4/acceptance/cli-json-envelope.schema.json",
            "receipt_contract": "report/r4/acceptance/receipt-contract.tsv",
            "receipt_schema": "CMITPReceiptV2",
            "exit_codes": {
                "0": "success_or_no_op",
                "2": "usage_or_input_error",
                "3": "fail_closed_gate_or_unsupported",
                "4": "conflict_or_mutation_not_applied",
                "5": "recovery_required",
            },
            "state_root_default": "%LOCALAPPDATA%/CMITP",
            "state_dirs": ["releases", "state", "receipts", "backups"],
            "read_only_commands": ["inspect", "plan", "doctor"],
            "read_only_zero_writes": True,
        },
        "version_floors": {
            "codex_min": "0.164.0",
            "codex_qualified": "0.180.0",
            "powershell_min": "5.1",
            "windows_min": "10.0",
            "python_tooling_min": "3.11",
            "toml_spec": "1.0",
            "json_schema": "2020-12",
            "encoding": "utf-8-no-bom",
            "line_endings": "preserve_input_style",
        },
        "files": {
            "config/models.json": sha256("config/models.json"),
            "config/deepseek-go.config.toml": sha256("config/deepseek-go.config.toml"),
            "scripts/cmitp.ps1": sha256("scripts/cmitp.ps1"),
        },
        "config_template_policy": {
            "managed_block_markers": [
                "# >>> CMITP-MANAGED v0.1.0 BEGIN (managed by cmitp.ps1; do not edit) >>>",
                "# <<< CMITP-MANAGED v0.1.0 END <<<",
            ],
            "managed_root_keys": ["model", "model_provider", "model_catalog_json", "model_reasoning_effort"],
            "managed_provider_table": "model_providers.opencode-go",
            "managed_profile_table": "profiles.cmitp-direct",
            "unmanaged_surfaces_preserved": [
                "mcp_servers", "plugins", "marketplaces", "projects", "skills",
                "computer_use", "desktop", "features", "hooks", "notify",
                "shell_environment_policy", "windows", "auth.json",
                "other providers/models", "sessions", "approval_policy", "sandbox_mode",
                "legacy model_providers.desktop_router", "legacy model_providers.opencode_go",
            ],
            "raw_secret_backup_never_created": True,
        },
        "capability_matrix": {
            "install_rollback_lkg_cli": {
                "status": "VERIFIED_ISOLATED_TEMP_HOME", "catalog_claim": False, "observe": False,
                "evidence": ["report/r4/implementation/evidence/cli-qualification.json"],
            },
            "version_floor_drift_fail_closed": {
                "status": "VERIFIED_ISOLATED_TEST", "catalog_claim": False, "observe": False,
                "evidence": ["report/r4/implementation/evidence/cli-qualification.json"],
            },
            "official_responses_direct": {
                "status": "VERIFIED_HTTP_AND_ISOLATED_NATIVE_CLI", "catalog_claim": True, "observe": False,
                "evidence": [
                    "report/r4/evidence/direct-route-r4.json",
                    "report/r4/implementation/evidence/official-direct-preflight.json",
                    "report/r4/implementation/evidence/native-direct-qualification.json",
                ],
            },
            "native_text_direct": {
                "status": "VERIFIED_ISOLATED_NATIVE_CLI", "catalog_claim": True, "observe": False,
                "evidence": ["report/r4/implementation/evidence/native-direct-qualification.json"],
            },
            "native_tool_result_loop": {
                "status": "VERIFIED_ISOLATED_NATIVE_CLI_REAL_SHELL_COMMAND", "catalog_claim": True, "observe": False,
                "evidence": ["report/r4/implementation/evidence/native-direct-qualification.json"],
            },
            "apply_patch_freeform": {
                "status": "VERIFIED_ISOLATED_NATIVE_CLI_REAL_FILE_EDIT", "catalog_claim": True, "observe": False,
                "evidence": ["report/r4/implementation/evidence/native-direct-qualification.json"],
            },
            "reasoning_levels_low_high_max": {
                "status": "VERIFIED_OFFICIAL_HTTP_METADATA_AND_PROBES", "catalog_claim": True, "observe": False,
                "evidence": ["report/r4/evidence/direct-route-r4.json", "report/r4/implementation/evidence/official-direct-preflight.json"],
            },
            "credential_launcher_direct_child": {
                "status": "VERIFIED_ISOLATED_CANARY", "catalog_claim": False, "observe": False,
                "evidence": ["report/r4/implementation/evidence/cli-qualification.json"],
            },
            "transaction_crash_recovery_cli": {
                "status": "VERIFIED_ISOLATED_TEST", "catalog_claim": False, "observe": False,
                "evidence": ["report/r4/implementation/evidence/cli-qualification.json"],
            },
            "launch_route_state_hardening": {
                "status": "VERIFIED_ISOLATED_TEST", "catalog_claim": False, "observe": False,
                "evidence": ["report/r4/implementation/evidence/cli-qualification.json"],
            },
            "secret_echo_redaction": {
                "status": "VERIFIED_ISOLATED_TEST", "catalog_claim": False, "observe": False,
                "evidence": ["report/r4/implementation/evidence/cli-qualification.json"],
            },
            "code_mode": {
                "status": "VERIFIED_REAL_HOST_NATIVE_PROBE", "catalog_claim": True, "observe": False,
                "evidence": ["report/r4/implementation/evidence/capability-probes.json"],
            },
            "parallel_tool_calls": {
                "status": "VERIFIED_REAL_HOST_NATIVE_PROBE", "catalog_claim": True, "observe": False,
                "evidence": ["report/r4/implementation/evidence/capability-probes.json"],
            },
            "native_subagents": {
                "status": "VERIFIED_REAL_HOST_NATIVE_PROBE", "catalog_claim": True, "observe": False,
                "evidence": ["report/r4/implementation/evidence/capability-probes.json"],
            },
            "context_compaction_resume": {
                "status": "VERIFIED_REAL_HOST_NATIVE_PROBE", "catalog_claim": True, "observe": False,
                "evidence": ["report/r4/implementation/evidence/capability-probes.json"],
            },
            "image_input": {
                "status": "VERIFIED_REAL_HOST_NATIVE_PROBE", "catalog_claim": True, "observe": False,
                "evidence": ["report/r4/implementation/evidence/capability-probes.json"],
            },
            "credential_grandchild_isolation": {
                "status": "UNVERIFIED_PENDING", "catalog_claim": False, "observe": True,
                "evidence": ["report/r4/implementation/evidence/native-direct-qualification.json"],
                "observed": "NOT_OBSERVED_NATIVE_SANDBOX_BLOCKED_PROBE",
                "residual_risk_hold": True,
            },
            "desktop_store_native_e2e": {
                "status": "UNVERIFIED_PENDING", "catalog_claim": False, "observe": True,
                "evidence": ["report/r4/implementation/evidence/host-binding-readonly.json"],
            },
            "hermes_native_e2e": {
                "status": "UNVERIFIED_PENDING", "catalog_claim": False, "observe": True,
                "evidence": ["report/r4/implementation/evidence/host-binding-readonly.json"],
            },
            "ab_engineering_gain": {
                "status": "UNVERIFIED_PENDING", "catalog_claim": False, "observe": True,
                "evidence": ["report/r4/implementation/evidence/ab-status.json"],
            },
        },
        "capability_policy": {
            "unverified_pending_rule": "UNVERIFIED_PENDING stays false/null/observe and is never promoted by metadata or a single HTTP emission.",
            "confirmed_unsupported_rule": "CONFIRMED_UNSUPPORTED requires HOLD plus Owner explicit new revision/waiver.",
            "drift_rule": "Upstream Codex/donor/provider schema or metadata drift triggers doctor fail-closed and re-qualification while preserving the LKG rollback path.",
        },
        "credential_policy": {
            "source": "owner_controlled_credential_file_or_injected_process_env",
            "source_env": "CMITP_OPENCODE_KEY_FILE",
            "injected_env_key": "OPENCODE_API_KEY",
            "scope": "minimal_child_process_environment_only",
            "persisted_anywhere": False,
            "forbidden_locations": ["config", "argv", "logs", "receipts", "backups", "repo", "journal"],
            "fail_closed_on": ["missing_source", "unreadable_source", "401", "403", "429", "route_mismatch"],
            "retry_on_auth_or_rate_limit": False,
            "console_api_readonly_only": True,
        },
        "model_catalog": {
            "source": "OpenCode Go official /inference/go/v1/models metadata (2026-12-26 snapshot)",
            "donor_reference": "DeepSeek Codex Setup v1.7.0 schema reference only; not executed and not a dependency",
            "context_window": 1000000,
            "max_output_tokens_documented": 384000,
            "auto_compact_token_limit": 900000,
            "reasoning_levels": ["low", "high", "max"],
            "conservative_flags": {
                "supports_parallel_tool_calls": False,
                "supports_image_detail_original": False,
                "input_modalities": ["text"],
                "supports_search_tool": False,
            },
        },
        "tool_dependency_closure": {
            "ledger": "report/r4/acceptance/tools-technologies.tsv",
            "v01_product_scope_only": True,
            "runtime_dependencies": [
                "Windows 10+",
                "PowerShell 5.1+",
                "Codex native config/profile/catalog",
                "OpenCode Go official Responses direct endpoint",
            ],
            "excluded_classes": [
                "DONOR_REFERENCE_ONLY", "FUTURE_NOT_V01", "EVIDENCE_ONLY",
                "OBSERVE_ONLY", "REJECTED_NO_DEPENDENCY", "LEGACY_MANUAL_ONLY",
                "PRESERVED_UNMANAGED", "V01_TOOLCHAIN_OR_NATIVE",
            ],
            "no_gateway_no_vault_no_daemon": True,
        },
        "provenance": {
            "ambp_revision": "2026.12.26-cmitp-v010-r4-full-executable",
            "construction_lease": "report/r4/construction-lease.json",
            "source_of_truth": [
                "source/CMITP v0.1.0_方案.md",
                "source/CMITP v0.1.0_討論.md",
                "report/r4/blueprint/04-implementation-verification.md",
                "report/r4/acceptance/cli-interface.tsv",
            ],
        },
        "generated_at": "2026-12-26",
    }
    OUT.write_text(json.dumps(lock, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"out": "CMITP/cmitp.lock.json", "files": lock["files"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
