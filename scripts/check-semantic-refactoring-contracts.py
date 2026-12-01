#!/usr/bin/env python3
"""Validate semantic refactoring Phase 0 API planning goldens."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT_ROOT = ROOT / "docs" / "semantic-refactoring"

EXPECTED_SERVICES = {
    "AdminEmbeddingTypeService",
    "AdminEmbeddingDefinitionService",
    "AdminAnalyzerService",
    "AdminIndexService",
    "AdminSearchProfileService",
    "AdminInferenceCatalogService",
    "AdminInferenceProfileService",
    "AdminInferenceCredentialService",
    "AdminInferenceAuthorizationService",
    "AdminInferenceBudgetService",
    "AdminInferenceAttemptService",
    "AdminRetrievalMaintenanceService",
    "AdminRetrievalStorageService",
    "AdminSchemaService",
    "EmbeddingService",
    "DerivedDataService",
    "RetrievalService",
    "QueryService",
}
ALLOWED_PACKAGES = {"mycel.admin.v1", "mycel.client.v1", "mycel.common.v1"}
ALLOWED_SCOPES = {"system", "space", "domain"}
ALLOWED_GRPC_CODES = {
    "INVALID_ARGUMENT",
    "PERMISSION_DENIED",
    "ABORTED",
    "FAILED_PRECONDITION",
    "RESOURCE_EXHAUSTED",
    "DEADLINE_EXCEEDED",
    "UNAVAILABLE",
    "DATA_LOSS",
}
CAPABILITY_PATTERN = re.compile(r"^[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)+$")
REASON_PATTERN = re.compile(r"^[A-Z][A-Z0-9_]*$")
OPERATION_PATTERN = re.compile(r"^[A-Z][A-Za-z0-9]*$")


def load(name: str) -> dict:
    path = CONTRACT_ROOT / name
    with path.open(encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise AssertionError(f"{path}: root must be an object")
    return value


def require_unique(values: list[str], label: str) -> None:
    duplicates = sorted({value for value in values if values.count(value) > 1})
    if duplicates:
        raise AssertionError(f"duplicate {label}: {', '.join(duplicates)}")


def validate_services() -> None:
    contract = load("target-api-services.json")
    if contract.get("schema_version") != 1 or contract.get("design_baseline") != "2.0":
        raise AssertionError("target API golden must declare schema 1 and design baseline 2.0")
    if set(contract.get("packages", [])) != ALLOWED_PACKAGES:
        raise AssertionError("target API packages must be the accepted existing v1 packages")

    services = contract.get("services")
    if not isinstance(services, list):
        raise AssertionError("target API services must be an array")
    names = [service.get("name") for service in services]
    require_unique(names, "service names")
    if set(names) != EXPECTED_SERVICES:
        missing = sorted(EXPECTED_SERVICES - set(names))
        extra = sorted(set(names) - EXPECTED_SERVICES)
        raise AssertionError(f"target service set mismatch; missing={missing}, extra={extra}")

    forbidden_prefixes = tuple(contract.get("forbidden_target_prefixes", []))
    for service in services:
        name = service.get("name", "")
        package = service.get("package")
        phase = service.get("phase")
        operations = service.get("operations")
        if package not in ALLOWED_PACKAGES:
            raise AssertionError(f"{name}: unsupported package {package!r}")
        if not isinstance(phase, int) or phase < 2 or phase > 11:
            raise AssertionError(f"{name}: invalid owning phase {phase!r}")
        if name.startswith(forbidden_prefixes):
            raise AssertionError(f"{name}: forbidden target service prefix")
        if not isinstance(operations, list) or not operations:
            raise AssertionError(f"{name}: operations must be non-empty")
        require_unique(operations, f"operations for {name}")
        for operation in operations:
            if not isinstance(operation, str) or not OPERATION_PATTERN.fullmatch(operation):
                raise AssertionError(f"{name}: invalid operation {operation!r}")

    common = contract.get("common_contracts")
    if not isinstance(common, list) or not common:
        raise AssertionError("common contracts must be non-empty")
    require_unique(common, "common contracts")
    for required in {"DomainRevision", "ServerCompatibility", "MycelErrorDetail", "RetryDisposition", "LongRunningOperation"}:
        if required not in common:
            raise AssertionError(f"missing common contract {required}")


def validate_capabilities() -> None:
    registry = load("capability-registry.json")
    capabilities = registry.get("capabilities")
    if not isinstance(capabilities, list) or not capabilities:
        raise AssertionError("capability registry must be non-empty")
    names = [capability.get("name") for capability in capabilities]
    require_unique(names, "capabilities")
    name_set = set(names)
    forbidden_prefixes = tuple(registry.get("forbidden_target_prefixes", []))

    for capability in capabilities:
        name = capability.get("name", "")
        scopes = capability.get("scopes")
        implies = capability.get("implies")
        if not CAPABILITY_PATTERN.fullmatch(name):
            raise AssertionError(f"invalid capability name {name!r}")
        if name.startswith(forbidden_prefixes):
            raise AssertionError(f"forbidden target capability {name}")
        if not isinstance(scopes, list) or not scopes or not set(scopes) <= ALLOWED_SCOPES:
            raise AssertionError(f"{name}: invalid scopes {scopes!r}")
        require_unique(scopes, f"scopes for {name}")
        if not isinstance(implies, list):
            raise AssertionError(f"{name}: implies must be an array")
        require_unique(implies, f"implications for {name}")
        for implied in implies:
            if implied == name or implied not in name_set:
                raise AssertionError(f"{name}: invalid implication {implied!r}")


def validate_errors() -> None:
    registry = load("error-reason-registry.json")
    if registry.get("domain") != "myceldb.io":
        raise AssertionError("error registry domain must be myceldb.io")
    dispositions = registry.get("retry_dispositions")
    if not isinstance(dispositions, list) or not dispositions:
        raise AssertionError("retry dispositions must be non-empty")
    require_unique(dispositions, "retry dispositions")

    reasons = registry.get("reasons")
    if not isinstance(reasons, list) or not reasons:
        raise AssertionError("error reason registry must be non-empty")
    names = [reason.get("reason") for reason in reasons]
    require_unique(names, "error reasons")
    for reason in reasons:
        name = reason.get("reason", "")
        if not REASON_PATTERN.fullmatch(name):
            raise AssertionError(f"invalid error reason {name!r}")
        if reason.get("grpc_code") not in ALLOWED_GRPC_CODES:
            raise AssertionError(f"{name}: invalid gRPC code")
        if reason.get("retry") not in dispositions:
            raise AssertionError(f"{name}: invalid retry disposition")
        if not isinstance(reason.get("detail"), str) or not reason["detail"]:
            raise AssertionError(f"{name}: missing typed detail family")

    forbidden = set(registry.get("redaction", {}).get("forbidden_fields", []))
    required_forbidden = {"credential", "password", "provider_body", "query_text", "raw_vector", "secret", "token"}
    if not required_forbidden <= forbidden:
        raise AssertionError("error redaction registry is missing sensitive fields")


def validate_operability() -> None:
    contract = load("client-operability-contract.json")
    compatibility = contract.get("server_compatibility", {})
    required_compatibility = {
        "daemon_build_version",
        "api_contract_id",
        "feature_contract_versions",
        "enabled_services",
        "gql_retrieval_extension_version",
        "planner_resource_policy_version",
    }
    if set(compatibility.get("required_fields", [])) != required_compatibility:
        raise AssertionError("server compatibility fields do not match the accepted contract")
    if compatibility.get("client_behavior") != "fail_closed_before_mutation":
        raise AssertionError("version-pinned clients must fail closed before mutation")

    operation = contract.get("long_running_operation", {})
    required_operation_fields = {
        "operation_id",
        "operation_type",
        "scope",
        "target",
        "state",
        "progress",
        "cancellable",
        "logical_intent_revision",
        "node_progress",
        "terminal_error",
        "watch_cursor",
    }
    if set(operation.get("required_fields", [])) != required_operation_fields:
        raise AssertionError("common operation fields do not match the accepted contract")
    states = operation.get("states", [])
    require_unique(states, "operation states")
    for terminal in {"SUCCEEDED", "FAILED", "CANCELLED"}:
        if terminal not in states:
            raise AssertionError(f"missing terminal operation state {terminal}")
    watch = operation.get("watch_contract", {})
    if not all(watch.get(key) is True for key in ("resumable", "monotonic_event_sequence", "terminal_state_retained")):
        raise AssertionError("operation watch contract must be resumable and retain terminal state")

    introspection = contract.get("versioned_resource_introspection", {})
    for key in ("parameter_fields", "resource_fields", "lifecycle_states"):
        values = introspection.get(key)
        if not isinstance(values, list) or not values:
            raise AssertionError(f"resource introspection {key} must be non-empty")
        require_unique(values, f"resource introspection {key}")
    sensitive = contract.get("sensitive_input_policy", {})
    if set(sensitive) != {"credential_secret", "query_text", "raw_vector", "provider_body"}:
        raise AssertionError("sensitive input policy is incomplete")
    if any("persist" in value for value in sensitive.values()):
        raise AssertionError("sensitive input policy must not authorize persistence")


def main() -> None:
    validate_services()
    validate_capabilities()
    validate_errors()
    validate_operability()
    print("semantic refactoring API contract goldens passed")


if __name__ == "__main__":
    main()
