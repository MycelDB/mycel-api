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
PHASE12_REMOVED_FILES = {
    "mycel/admin/v1/intelligence_access.proto",
    "mycel/admin/v1/lexical_maintenance.proto",
    "mycel/admin/v1/semantic.proto",
    "mycel/admin/v1/semantic_maintenance.proto",
    "mycel/admin/v1/semantic_migration.proto",
    "mycel/client/v1/search.proto",
    "mycel/client/v1/semantic.proto",
    "mycel/common/v1/intelligence_access.proto",
}
PHASE12_REMOVED_SERVICES = {
    "AdminIntelligenceAccessCredentialService",
    "AdminIntelligenceAccessGrantService",
    "AdminIntelligenceAccessPolicyService",
    "AdminIntelligenceAccessProfileService",
    "AdminIntelligenceAccessUsageService",
    "AdminLexicalMaintenanceService",
    "AdminSemanticMaintenanceService",
    "AdminSemanticMigrationService",
    "AdminSemanticService",
    "SearchService",
    "SemanticService",
}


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


def validate_descriptor_shape() -> None:
    contract = load("descriptor-shape-contract.json")
    package_policy = contract.get("package_policy", {})
    if package_policy.get("allowed") != ["mycel.admin.v1", "mycel.client.v1", "mycel.common.v1"]:
        raise AssertionError("descriptor package policy must retain the accepted v1 packages")
    if package_policy.get("parallel_v2_forbidden") is not True:
        raise AssertionError("parallel v2 packages must remain forbidden")

    revision = contract.get("domain_revision", {})
    if revision.get("message") != "mycel.common.v1.DomainRevision":
        raise AssertionError("DomainRevision must be owned by mycel.common.v1")
    fields = {item.get("name"): item for item in revision.get("fields", [])}
    if fields.get("consistency_domain_id", {}).get("type") != "string":
        raise AssertionError("DomainRevision.consistency_domain_id must be string")
    revision_field = fields.get("revision", {})
    if revision_field.get("type") != "uint64" or revision_field.get("sdk_representation") != "opaque_string_safe":
        raise AssertionError("DomainRevision.revision must be uint64 and string-safe in SDKs")
    forbidden_raft = set(revision.get("forbidden_data_revision_fields", []))
    if forbidden_raft != {"min_raft_index", "served_raft_index", "base_raft_index", "raft_index"}:
        raise AssertionError("data revision contract must forbid public Raft-index aliases")

    evidence = contract.get("retrieval_revision_evidence", {})
    require_unique(evidence.get("response_fields", []), "retrieval response evidence fields")
    require_unique(evidence.get("per_access_path_fields", []), "per-path evidence fields")
    if evidence.get("collapse_across_paths_forbidden") is not True:
        raise AssertionError("retrieval path evidence must not be collapsed")
    for required in {"requested_revision", "served_revision", "visible_revision", "authorization_revision"}:
        if required not in evidence.get("response_fields", []):
            raise AssertionError(f"retrieval response evidence is missing {required}")
    for required in {"base_revision", "searchable_revision", "durable_revision", "statistics_revision"}:
        if required not in evidence.get("per_access_path_fields", []):
            raise AssertionError(f"per-path evidence is missing {required}")

    vector_input = contract.get("vector_query_input", {})
    if vector_input.get("oneof") != "query_input" or vector_input.get("members") != ["text", "typed_vector"]:
        raise AssertionError("vector query input must be the exclusive text/typed-vector oneof")
    if vector_input.get("precedence_rule_forbidden") is not True:
        raise AssertionError("vector query input must not define precedence")

    hnsw = contract.get("hnsw_construction", {})
    if hnsw.get("message") != "mycel.admin.v1.HnswConstructionConfiguration":
        raise AssertionError("HNSW construction configuration must be owned by mycel.admin.v1")
    if hnsw.get("vector_configuration_field") != "hnsw":
        raise AssertionError("HNSW construction configuration must attach to vector configuration")
    if not all(
        hnsw.get(key) is True
        for key in (
            "immutable_index_version_structure",
            "resolved_defaults_persisted",
            "construction_effort_at_least_maximum_connections",
            "runtime_search_effort_excluded",
        )
    ):
        raise AssertionError("HNSW construction invariants changed")
    if hnsw.get("maximum_connections") != {"minimum": 4, "maximum": 64, "default": 16}:
        raise AssertionError("HNSW maximum-connections contract changed")
    if hnsw.get("construction_effort") != {"minimum": 16, "maximum": 4096, "default": 200}:
        raise AssertionError("HNSW construction-effort contract changed")

    lexical = contract.get("phase7_lexical", {})
    if lexical.get("expression_message") != "mycel.common.v1.LexicalExpression":
        raise AssertionError("Phase 7 lexical expressions must be owned by mycel.common.v1")
    if lexical.get("expression_oneof") != "expression":
        raise AssertionError("Phase 7 lexical expression must use the expression oneof")
    if lexical.get("expression_branches") != [
        "term",
        "and_expression",
        "or_expression",
        "not_expression",
        "phrase",
        "field",
        "keyword",
    ]:
        raise AssertionError("Phase 7 lexical expression branches changed")
    if lexical.get("field_identity") != "lexical_field_id":
        raise AssertionError("Phase 7 lexical fields must use stable lexical_field_id")
    for key in (
        "display_path_identity_forbidden",
        "not_requires_eligible_universe",
        "phrase_cross_field_forbidden",
        "immutable_index_analyzer_versions",
        "retrieval_execution_deferred_to_phase8",
    ):
        if lexical.get(key) is not True:
            raise AssertionError(f"Phase 7 lexical invariant {key} changed")
    if lexical.get("ranking_message") != "mycel.common.v1.LexicalRankingConfiguration":
        raise AssertionError("Phase 7 lexical ranking message changed")
    if lexical.get("ranking_algorithms") != ["BM25", "BM25F"]:
        raise AssertionError("Phase 7 lexical ranking algorithms changed")
    if lexical.get("index_configuration_message") != "mycel.admin.v1.LexicalIndexConfiguration":
        raise AssertionError("Phase 7 lexical index configuration message changed")

    phase8 = contract.get("phase8_lexical_retrieval", {})
    if phase8.get("spec_message") != "mycel.client.v1.LexicalRetrievalSpec":
        raise AssertionError("Phase 8 lexical retrieval spec changed")
    if phase8.get("retrieval_oneof_branch") != "lexical":
        raise AssertionError("Phase 8 lexical retrieval must use the lexical oneof branch")
    if phase8.get("population_message") != "mycel.client.v1.LexicalPopulationSelector":
        raise AssertionError("Phase 8 lexical population selector changed")
    if phase8.get("population_identity_fields") != ["index_id", "index_version_id"]:
        raise AssertionError("Phase 8 lexical population identity changed")
    if phase8.get("eligible_universe_field") != "eligible_entities":
        raise AssertionError("Phase 8 lexical eligible universe changed")
    if phase8.get("projection_filter_field") != "projection_ids":
        raise AssertionError("Phase 8 lexical projection filter changed")
    if phase8.get("result_evidence_message") != "mycel.client.v1.LexicalRetrievalEvidence":
        raise AssertionError("Phase 8 lexical result evidence changed")
    if phase8.get("stable_document_identity_field") != "lexical_document_id":
        raise AssertionError("Phase 8 lexical document identity changed")
    if phase8.get("stable_projection_identity_field") != "projection_id":
        raise AssertionError("Phase 8 lexical projection identity changed")
    if phase8.get("matched_field_identity") != "matched_lexical_field_ids":
        raise AssertionError("Phase 8 lexical matched-field evidence changed")
    if phase8.get("coverage_budget_fields") != [
        "maximum_query_local_lexical_documents",
        "maximum_lexical_source_bytes",
        "maximum_lexical_fallback_documents",
    ]:
        raise AssertionError("Phase 8 lexical coverage budget changed")
    for key in (
        "raw_terms_in_evidence_forbidden",
        "snapshot_complete_never_degrades_to_index_only",
        "mixed_acl_result_filtering_forbidden",
        "legacy_translation_required_before_cutover",
    ):
        if phase8.get(key) is not True:
            raise AssertionError(f"Phase 8 lexical invariant {key} changed")

    phase9 = contract.get("phase9_query_retrieval", {})
    if phase9.get("typed_parameter_message") != "mycel.client.v1.QueryParameterValue":
        raise AssertionError("Phase 9 typed query parameter message changed")
    if phase9.get("typed_parameter_oneof") != "value":
        raise AssertionError("Phase 9 typed query parameter must use the value oneof")
    if phase9.get("typed_parameter_branches") != ["scalar_or_structured", "typed_vector"]:
        raise AssertionError("Phase 9 typed query parameter branches changed")
    if phase9.get("typed_vector_message") != "mycel.client.v1.TypedQueryVector":
        raise AssertionError("Phase 9 query vectors must reuse TypedQueryVector")
    if phase9.get("gql_parameter_maps") != [
        "ExecuteGQLRequest.params",
        "ExplainGQLRequest.params",
        "ExecuteGQLScriptRequest.params",
    ]:
        raise AssertionError("Phase 9 GQL typed parameter surfaces changed")
    if phase9.get("resource_limits_message") != "mycel.client.v1.QueryResourceLimits":
        raise AssertionError("Phase 9 query resource limits message changed")
    if phase9.get("typed_result_values") != ["score", "rank", "evidence"]:
        raise AssertionError("Phase 9 typed result values changed")
    for key in (
        "resource_limits_caller_lowered",
        "search_clause_retrieval_inputs_are_parameters",
        "structural_resource_ids_are_literals",
        "semantic_similar_removed",
        "read_write_retrieval_rejected",
        "explain_side_effect_free",
    ):
        if phase9.get(key) is not True:
            raise AssertionError(f"Phase 9 query invariant {key} changed")
    if phase9.get("zero_means_unbounded") is not False:
        raise AssertionError("Phase 9 zero resource limits must not mean unbounded")
    if phase9.get("text_contains_ranked") is not False:
        raise AssertionError("Phase 9 TEXT_CONTAINS must remain non-ranked")

    phase10 = contract.get("phase10_search_profiles", {})
    expected_phase10 = {
        "admin_service": "mycel.admin.v1.AdminSearchProfileService",
        "profile_message": "mycel.admin.v1.SearchProfile",
        "version_message": "mycel.admin.v1.SearchProfileVersion",
        "validation_plan_message": "mycel.admin.v1.SearchProfileValidationPlan",
        "runtime_parameter_message": "mycel.client.v1.SearchProfileParameterValue",
        "retrieval_oneof_branch": "composed",
        "execute_rpc": "ExecuteSearchProfile",
        "explain_rpc": "ExplainSearchProfile",
        "fusion_algorithm": "WEIGHTED_RECIPROCAL_RANK",
        "default_reciprocal_rank_constant": 60,
    }
    for key, value in expected_phase10.items():
        if phase10.get(key) != value:
            raise AssertionError(f"Phase 10 Search Profile contract {key} changed")
    for key in (
        "profile_inputs_are_parameters",
        "profile_ids_are_structural",
        "active_version_resolves_before_cache_lookup",
        "graph_constraint_is_mandatory",
        "read_write_retrieval_rejected",
        "explain_side_effect_free",
    ):
        if phase10.get(key) is not True:
            raise AssertionError(f"Phase 10 Search Profile invariant {key} changed")
    for key in ("graph_expansion_inherits_score", "typed_vector_invokes_provider"):
        if phase10.get(key) is not False:
            raise AssertionError(f"Phase 10 Search Profile invariant {key} changed")

    phase12 = contract.get("phase12_removal", {})
    if set(phase12.get("removed_proto_files", [])) != PHASE12_REMOVED_FILES:
        raise AssertionError("Phase 12 removed proto file contract changed")
    if phase12.get("removal_ledger") != "api/proto/REMOVED_SYMBOLS.md":
        raise AssertionError("Phase 12 removal ledger path changed")
    if phase12.get("forbidden_top_level_prefixes") != ["Semantic", "IntelligenceAccess"]:
        raise AssertionError("Phase 12 forbidden top-level prefixes changed")
    if phase12.get("domain_semantic_mode_removed") is not True:
        raise AssertionError("Phase 12 must remove Domain.semantic_mode")
    if phase12.get("persisted_format_removal_authorized") is not False:
        raise AssertionError("Phase 12 must retain the persisted-format removal boundary")

    if contract.get("forbidden_target_symbol_prefixes") != ["Semantic", "IntelligenceAccess"]:
        raise AssertionError("target forbidden symbol prefixes changed")


def proto_text(relative: str) -> str:
    return (ROOT / "api" / "proto" / relative).read_text(encoding="utf-8")


def require_proto_fields(relative: str, message: str, fields: dict[str, str]) -> None:
    text = proto_text(relative)
    match = re.search(rf"message\s+{re.escape(message)}\s*\{{(?P<body>.*?)\n\}}", text, re.DOTALL)
    if match is None:
        raise AssertionError(f"{relative}: missing message {message}")
    body = match.group("body")
    for name, type_name in fields.items():
        pattern = rf"\b{re.escape(type_name)}\s+{re.escape(name)}\s*=\s*\d+\s*;"
        if re.search(pattern, body) is None:
            raise AssertionError(f"{relative}: {message}.{name} must have type {type_name}")


def validate_phase2_proto_shapes() -> None:
    require_proto_fields(
        "mycel/common/v1/revision.proto",
        "DomainRevision",
        {"consistency_domain_id": "string", "revision": "uint64"},
    )
    revision_text = proto_text("mycel/common/v1/revision.proto")
    read_context = re.search(r"message\s+ReadContext\s*\{(?P<body>.*?)\n\}", revision_text, re.DOTALL)
    if read_context is None or "oneof selector" not in read_context.group("body"):
        raise AssertionError("ReadContext must use the exclusive selector oneof")
    for selector in ("latest", "exact_revision", "minimum_revision", "read_only_transaction_id"):
        if re.search(rf"\b{selector}\s*=\s*\d+\s*;", read_context.group("body")) is None:
            raise AssertionError(f"ReadContext is missing {selector}")

    require_proto_fields(
        "mycel/common/v1/compatibility.proto",
        "ServerCompatibility",
        {
            "daemon_build_version": "string",
            "api_contract_id": "string",
            "gql_retrieval_extension_version": "string",
            "planner_resource_policy_version": "string",
        },
    )
    compatibility_text = proto_text("mycel/common/v1/compatibility.proto")
    if "map<string, string> feature_contract_versions" not in compatibility_text:
        raise AssertionError("ServerCompatibility.feature_contract_versions must be a string map")
    if "repeated string enabled_services" not in compatibility_text:
        raise AssertionError("ServerCompatibility.enabled_services must be repeated string")

    auth_text = proto_text("mycel/common/v1/auth.proto")
    if "rpc GetServerCompatibility(" not in auth_text:
        raise AssertionError("AuthService must own GetServerCompatibility")

    operation_text = proto_text("mycel/common/v1/operation.proto")
    for field in load("client-operability-contract.json")["long_running_operation"]["required_fields"]:
        if re.search(rf"\b{re.escape(field)}\s*=\s*\d+\s*;", operation_text) is None:
            raise AssertionError(f"LongRunningOperation is missing {field}")

    error_text = proto_text("mycel/common/v1/error.proto")
    for disposition in load("error-reason-registry.json")["retry_dispositions"]:
        symbol = f"RETRY_DISPOSITION_{disposition}"
        if symbol not in error_text:
            raise AssertionError(f"RetryDisposition is missing {symbol}")

    derived_text = proto_text("mycel/common/v1/derived.proto")
    for message in ("DataRef", "SourceSnapshot", "DerivationProvenance", "DependencyEdge", "SourcePrecondition"):
        if re.search(rf"message\s+{message}\s*\{{", derived_text) is None:
            raise AssertionError(f"derived.proto is missing {message}")
    for state in ("MISSING", "CURRENT", "STALE", "INVALID"):
        if f"FRESHNESS_{state}" not in derived_text:
            raise AssertionError(f"Freshness is missing {state}")


def require_proto_service_rpcs(relative: str, service: str, rpcs: list[str]) -> None:
    text = proto_text(relative)
    match = re.search(rf"service\s+{re.escape(service)}\s*\{{(?P<body>.*?)\n\}}", text, re.DOTALL)
    if match is None:
        raise AssertionError(f"{relative}: missing service {service}")
    body = match.group("body")
    for rpc in rpcs:
        pattern = rf"\brpc\s+{re.escape(rpc)}\s*\("
        if re.search(pattern, body) is None:
            raise AssertionError(f"{relative}: {service} is missing RPC {rpc}")


def validate_phase3_proto_shapes() -> None:
    mapping = load("operation-rpc-map.json")
    phase3_services = {
        item["name"]: item
        for item in load("target-api-services.json")["services"]
        if item.get("phase") == 3
    }
    mapped = {item["service"]: item for item in mapping["services"]}
    for service_name, target in phase3_services.items():
        service = mapped[service_name]
        relative = service["proto_file"]
        require_proto_service_rpcs(
            relative,
            service_name,
            [item["rpc"] for item in service["operations"]],
        )
        text = proto_text(relative)
        for operation in service["operations"]:
            for message in (operation["request"], operation["response"]):
                if re.search(rf"message\s+{re.escape(message)}\s*\{{", text) is None:
                    raise AssertionError(f"{relative}: missing message {message}")
            request = re.search(
                rf"message\s+{re.escape(operation['request'])}\s*\{{(?P<body>.*?)\n\}}",
                text,
                re.DOTALL,
            )
            response = re.search(
                rf"message\s+{re.escape(operation['response'])}\s*\{{(?P<body>.*?)\n\}}",
                text,
                re.DOTALL,
            )
            if request is None or response is None:
                raise AssertionError(f"{relative}: cannot inspect {operation['rpc']} messages")
            if operation["idempotency"] == "idempotency_key" and not re.search(
                r"\bstring\s+idempotency_key\s*=\s*\d+\s*;", request.group("body")
            ):
                raise AssertionError(f"{relative}: {operation['request']} is missing idempotency_key")
            if operation["pagination"]:
                if not re.search(r"\b(?:int32|uint32)\s+page_size\s*=\s*\d+\s*;", request.group("body")):
                    raise AssertionError(f"{relative}: {operation['request']} is missing page_size")
                if not re.search(r"\bstring\s+page_token\s*=\s*\d+\s*;", request.group("body")):
                    raise AssertionError(f"{relative}: {operation['request']} is missing page_token")
                if not re.search(r"\bstring\s+next_page_token\s*=\s*\d+\s*;", response.group("body")):
                    raise AssertionError(f"{relative}: {operation['response']} is missing next_page_token")
        if service_name != "AdminSchemaService" and target.get("operations") != [
            item["operation"] for item in service["operations"]
        ]:
            raise AssertionError(f"{service_name}: target operation order changed")

    require_proto_fields(
        "mycel/admin/v1/embedding_type.proto",
        "EmbeddingType",
        {
            "embedding_type_id": "string",
            "space_id": "string",
            "dimensions": "uint32",
            "structural_fingerprint": "bytes",
            "etag": "bytes",
        },
    )
    require_proto_fields(
        "mycel/admin/v1/embedding_type.proto",
        "EmbeddingTypeUsageClaim",
        {
            "usage_claim_id": "string",
            "embedding_type_id": "string",
            "embedding_type_fingerprint": "bytes",
            "owner_partition_id": "string",
            "operation_identity": "string",
        },
    )
    require_proto_fields(
        "mycel/admin/v1/embedding_definition.proto",
        "EmbeddingDefinitionVersion",
        {
            "embedding_definition_version_id": "string",
            "embedding_type_id": "string",
            "embedding_type_fingerprint": "bytes",
            "embedding_type_usage_claim_id": "string",
            "structural_fingerprint": "bytes",
        },
    )
    require_proto_fields(
        "mycel/admin/v1/analyzer.proto",
        "AnalyzerVersion",
        {
            "analyzer_version_id": "string",
            "structural_fingerprint": "bytes",
            "etag": "bytes",
        },
    )
    require_proto_fields(
        "mycel/admin/v1/schema.proto",
        "SchemaPlan",
        {
            "schema_plan_id": "string",
            "domain_id": "string",
            "input_fingerprint": "bytes",
            "structural_fingerprint": "bytes",
            "applicable": "bool",
        },
    )

    credential_text = proto_text("mycel/admin/v1/inference_credential.proto")
    for response_name in (
        "CreateInferenceCredentialResponse",
        "GetInferenceCredentialMetadataResponse",
        "ListInferenceCredentialsResponse",
        "RotateInferenceCredentialResponse",
        "SetInferenceCredentialStatusResponse",
        "DeleteInferenceCredentialResponse",
    ):
        response = re.search(
            rf"message\s+{response_name}\s*\{{(?P<body>.*?)\n\}}",
            credential_text,
            re.DOTALL,
        )
        if response is None:
            raise AssertionError(f"inference_credential.proto: missing {response_name}")
        if re.search(r"\b(secret_value|ciphertext|encrypted_secret)\b", response.group("body"), re.IGNORECASE):
            raise AssertionError(f"{response_name}: credential responses must not expose secret material")

    access_text = proto_text("mycel/common/v1/access.proto")
    for capability in (
        "EMBEDDING_TYPE_READ",
        "EMBEDDING_TYPE_MANAGE",
        "EMBEDDING_DEFINITION_READ",
        "EMBEDDING_DEFINITION_MANAGE",
        "ANALYZER_READ",
        "ANALYZER_MANAGE",
        "SCHEMA_READ",
        "SCHEMA_MANAGE",
        "INFERENCE_AUTHORIZATION_READ",
        "INFERENCE_AUTHORIZATION_MANAGE",
        "INFERENCE_BUDGET_READ",
        "INFERENCE_BUDGET_MANAGE",
        "INFERENCE_ATTEMPT_READ",
    ):
        if f"CAPABILITY_{capability}" not in access_text:
            raise AssertionError(f"access.proto is missing Phase 3 capability {capability}")

    for relative in (
        "mycel/admin/v1/embedding_type.proto",
        "mycel/admin/v1/embedding_definition.proto",
        "mycel/admin/v1/analyzer.proto",
        "mycel/admin/v1/inference_catalog.proto",
        "mycel/admin/v1/inference_profile.proto",
        "mycel/admin/v1/inference_credential.proto",
        "mycel/admin/v1/inference_authorization.proto",
        "mycel/admin/v1/inference_budget.proto",
        "mycel/admin/v1/inference_attempt.proto",
    ):
        text = proto_text(relative)
        if re.search(r"\b(?:service|message|enum)\s+IntelligenceAccess", text):
            raise AssertionError(f"{relative}: target IntelligenceAccess symbols are forbidden")


def validate_phase4_proto_shapes() -> None:
    mapping = load("operation-rpc-map.json")
    phase4_services = {
        item["name"]: item
        for item in load("target-api-services.json")["services"]
        if item.get("phase") == 4
    }
    mapped = {item["service"]: item for item in mapping["services"]}
    for service_name, target in phase4_services.items():
        service = mapped[service_name]
        relative = service["proto_file"]
        require_proto_service_rpcs(
            relative,
            service_name,
            [item["rpc"] for item in service["operations"]],
        )
        text = proto_text(relative)
        if target.get("operations") != [item["operation"] for item in service["operations"]]:
            raise AssertionError(f"{service_name}: target operation order changed")
        for operation in service["operations"]:
            for message in (operation["request"], operation["response"]):
                if re.search(rf"message\s+{re.escape(message)}\s*\{{", text) is None:
                    raise AssertionError(f"{relative}: missing message {message}")
            request = re.search(
                rf"message\s+{re.escape(operation['request'])}\s*\{{(?P<body>.*?)\n\}}",
                text,
                re.DOTALL,
            )
            response = re.search(
                rf"message\s+{re.escape(operation['response'])}\s*\{{(?P<body>.*?)\n\}}",
                text,
                re.DOTALL,
            )
            if request is None or response is None:
                raise AssertionError(f"{relative}: cannot inspect {operation['rpc']} messages")
            if operation["idempotency"] == "idempotency_key" and not re.search(
                r"\bstring\s+idempotency_key\s*=\s*\d+\s*;", request.group("body")
            ):
                raise AssertionError(f"{relative}: {operation['request']} is missing idempotency_key")
            if operation["pagination"]:
                if not re.search(r"\b(?:int32|uint32)\s+page_size\s*=\s*\d+\s*;", request.group("body")):
                    raise AssertionError(f"{relative}: {operation['request']} is missing page_size")
                if not re.search(r"\bstring\s+page_token\s*=\s*\d+\s*;", request.group("body")):
                    raise AssertionError(f"{relative}: {operation['request']} is missing page_token")
                if not re.search(r"\bstring\s+next_page_token\s*=\s*\d+\s*;", response.group("body")):
                    raise AssertionError(f"{relative}: {operation['response']} is missing next_page_token")

    require_proto_fields(
        "mycel/client/v1/embedding.proto",
        "EmbeddingSet",
        {
            "embedding_set_id": "string",
            "embedding_definition_version_id": "string",
            "embedding_type_id": "string",
            "embedding_type_fingerprint": "bytes",
            "generation": "uint64",
            "revision_token": "bytes",
            "publication_token": "bytes",
        },
    )
    require_proto_fields(
        "mycel/client/v1/embedding.proto",
        "EmbeddingVectorInput",
        {
            "embedding_id": "string",
            "instance_key": "string",
            "vector_float32_le": "bytes",
        },
    )
    require_proto_fields(
        "mycel/client/v1/embedding.proto",
        "EmbeddingBatchProgress",
        {
            "batch_id": "string",
            "content_digest": "bytes",
            "committed_revision": "mycel.common.v1.DomainRevision",
            "committed_vector_count": "uint64",
            "committed_vector_bytes": "uint64",
        },
    )
    require_proto_fields(
        "mycel/client/v1/derived_data.proto",
        "DerivedDataWork",
        {
            "work_epoch_id": "string",
            "embedding_definition_version_id": "string",
            "embedding_type_id": "string",
            "embedding_type_fingerprint": "bytes",
            "next_generation": "uint64",
        },
    )
    require_proto_fields(
        "mycel/client/v1/derived_data.proto",
        "DerivedSourceSnapshot",
        {
            "source_snapshot_token": "bytes",
        },
    )

    embedding_text = proto_text("mycel/client/v1/embedding.proto")
    if re.search(r"\b(?:float|double)\s+(?:values?|components?|vector)\b", embedding_text):
        raise AssertionError("embedding.proto: authoritative vectors must use exact Float32 bytes")
    for forbidden_field in ("segment_id", "slot", "physical_location", "file_path", "offset"):
        if re.search(rf"\b[a-zA-Z0-9_.<>]+\s+{forbidden_field}\s*=\s*\d+\s*;", embedding_text):
            raise AssertionError(f"embedding.proto: public physical field {forbidden_field} is forbidden")

    access_text = proto_text("mycel/common/v1/access.proto")
    for capability in (
        "EMBEDDING_SET_READ",
        "EMBEDDING_SET_WRITE",
        "EMBEDDING_SET_DELETE",
        "DERIVED_DATA_READ",
        "DERIVED_DATA_PUBLISH",
        "DERIVED_DATA_SUBSCRIBE",
    ):
        if f"CAPABILITY_{capability}" not in access_text:
            raise AssertionError(f"access.proto is missing Phase 4 capability {capability}")


def validate_phase5_proto_shapes() -> None:
    mapping = load("operation-rpc-map.json")
    mapped = {item["service"]: item for item in mapping["services"]}

    for service_name in ("AdminIndexService", "AdminRetrievalMaintenanceService"):
        service = mapped[service_name]
        relative = service["proto_file"]
        require_proto_service_rpcs(
            relative,
            service_name,
            [item["rpc"] for item in service["operations"]],
        )
        text = proto_text(relative)
        for operation in service["operations"]:
            for message in (operation["request"], operation["response"]):
                if re.search(rf"message\s+{re.escape(message)}\s*\{{", text) is None:
                    raise AssertionError(f"{relative}: missing message {message}")
            request = re.search(
                rf"message\s+{re.escape(operation['request'])}\s*\{{(?P<body>.*?)\n\}}",
                text,
                re.DOTALL,
            )
            response = re.search(
                rf"message\s+{re.escape(operation['response'])}\s*\{{(?P<body>.*?)\n\}}",
                text,
                re.DOTALL,
            )
            if request is None or response is None:
                raise AssertionError(f"{relative}: cannot inspect {operation['rpc']} messages")
            if operation["idempotency"] == "idempotency_key" and not re.search(
                r"\bstring\s+idempotency_key\s*=\s*\d+\s*;", request.group("body")
            ):
                raise AssertionError(f"{relative}: {operation['request']} is missing idempotency_key")
            if operation["idempotency"] == "operation_identity" and not re.search(
                r"\bstring\s+operation_id\s*=\s*\d+\s*;", request.group("body")
            ):
                raise AssertionError(f"{relative}: {operation['request']} is missing operation_id")
            if operation["pagination"]:
                if not re.search(r"\b(?:int32|uint32)\s+page_size\s*=\s*\d+\s*;", request.group("body")):
                    raise AssertionError(f"{relative}: {operation['request']} is missing page_size")
                if not re.search(r"\bstring\s+page_token\s*=\s*\d+\s*;", request.group("body")):
                    raise AssertionError(f"{relative}: {operation['request']} is missing page_token")
                if not re.search(r"\bstring\s+next_page_token\s*=\s*\d+\s*;", response.group("body")):
                    raise AssertionError(f"{relative}: {operation['response']} is missing next_page_token")

    retrieval_relative = mapped["RetrievalService"]["proto_file"]
    require_proto_service_rpcs(
        retrieval_relative,
        "RetrievalService",
        ["ExecuteRetrieval", "ExplainRetrieval"],
    )
    retrieval_text = proto_text(retrieval_relative)
    for message in (
        "ExecuteRetrievalRequest",
        "ExecuteRetrievalResponse",
        "ExplainRetrievalRequest",
        "ExplainRetrievalResponse",
    ):
        if re.search(rf"message\s+{message}\s*\{{", retrieval_text) is None:
            raise AssertionError(f"{retrieval_relative}: missing message {message}")
    vector_input = re.search(
        r"message\s+VectorQueryInput\s*\{(?P<body>.*?)\n\}", retrieval_text, re.DOTALL
    )
    if vector_input is None or "oneof query_input" not in vector_input.group("body"):
        raise AssertionError("retrieval.proto: VectorQueryInput must use query_input oneof")
    for branch in ("text", "typed_vector"):
        if re.search(rf"\b{branch}\s*=\s*\d+\s*;", vector_input.group("body")) is None:
            raise AssertionError(f"retrieval.proto: VectorQueryInput is missing {branch}")

    retrieval_spec = re.search(
        r"message\s+RetrievalSpec\s*\{(?P<body>.*?)\n\}", retrieval_text, re.DOTALL
    )
    if retrieval_spec is None or "oneof retrieval" not in retrieval_spec.group("body"):
        raise AssertionError("retrieval.proto: RetrievalSpec must use a retrieval oneof")
    if re.search(r"\bVectorRetrievalSpec\s+vector\s*=\s*\d+\s*;", retrieval_spec.group("body")) is None:
        raise AssertionError("retrieval.proto: Phase 5 RetrievalSpec must expose vector retrieval")
    for forbidden in ("hybrid", "search_profile"):
        if re.search(rf"\b{forbidden}\s*=\s*\d+\s*;", retrieval_spec.group("body")):
            raise AssertionError(f"retrieval.proto: unsupported {forbidden} retrieval branch is advertised")

    require_proto_fields(
        "mycel/client/v1/retrieval.proto",
        "TypedQueryVector",
        {"embedding_type_id": "string", "vector_float32_le": "bytes"},
    )
    require_proto_fields(
        "mycel/client/v1/retrieval.proto",
        "RetrievalResult",
        {"score": "double", "rank": "uint32"},
    )
    if re.search(r"\b(?:repeated\s+)?(?:float|double)\s+(?:values?|components?|vector)\b", retrieval_text):
        raise AssertionError("retrieval.proto: raw query vectors must use exact Float32 bytes")

    require_proto_fields(
        "mycel/admin/v1/index.proto",
        "IndexVersion",
        {
            "index_version_id": "string",
            "structural_fingerprint": "bytes",
            "lifecycle": "IndexVersionLifecycle",
            "activation_revision": "mycel.common.v1.DomainRevision",
            "etag": "bytes",
        },
    )
    require_proto_fields(
        "mycel/admin/v1/index.proto",
        "IndexGeneration",
        {
            "index_generation_id": "string",
            "index_version_id": "string",
            "build_revision": "mycel.common.v1.DomainRevision",
            "applied_revision": "mycel.common.v1.DomainRevision",
            "durable_revision": "mycel.common.v1.DomainRevision",
            "entry_count": "uint64",
            "storage_bytes": "uint64",
            "manifest_digest": "bytes",
        },
    )
    index_text = proto_text("mycel/admin/v1/index.proto")
    for forbidden_field in ("file_path", "segment_id", "slot", "offset", "physical_location"):
        if re.search(rf"\b[a-zA-Z0-9_.<>]+\s+{forbidden_field}\s*=\s*\d+\s*;", index_text):
            raise AssertionError(f"index.proto: public physical field {forbidden_field} is forbidden")

    common_retrieval = proto_text("mycel/common/v1/retrieval.proto")
    for enum_name in (
        "FreshnessPolicy",
        "IndexCoveragePolicy",
        "AccuracyPolicy",
        "PartialResultPolicy",
        "RetrievalFallback",
    ):
        if re.search(rf"enum\s+{enum_name}\s*\{{", common_retrieval) is None:
            raise AssertionError(f"common retrieval.proto is missing {enum_name}")
    require_proto_fields(
        "mycel/common/v1/retrieval.proto",
        "RetrievalReadEvidence",
        {
            "requested_revision": "DomainRevision",
            "served_revision": "DomainRevision",
            "visible_revision": "DomainRevision",
            "authorization_revision": "bytes",
        },
    )
    require_proto_fields(
        "mycel/common/v1/retrieval.proto",
        "RetrievalPathEvidence",
        {
            "base_revision": "DomainRevision",
            "searchable_revision": "DomainRevision",
            "durable_revision": "DomainRevision",
            "statistics_revision": "DomainRevision",
        },
    )

    error_text = proto_text("mycel/common/v1/error.proto")
    for field in ("retrieval", "limit", "inference"):
        if re.search(rf"\b[a-zA-Z0-9_.]+\s+{field}\s*=\s*\d+\s*;", error_text) is None:
            raise AssertionError(f"error.proto: MycelErrorDetail is missing typed {field} evidence")

    access_text = proto_text("mycel/common/v1/access.proto")
    for capability in (
        "INDEX_READ",
        "INDEX_MANAGE",
        "RETRIEVAL_EXECUTE",
        "RETRIEVAL_EXPLAIN",
        "RETRIEVAL_MAINTENANCE_READ",
        "RETRIEVAL_MAINTENANCE_MANAGE",
    ):
        if f"CAPABILITY_{capability}" not in access_text:
            raise AssertionError(f"access.proto is missing Phase 5 capability {capability}")


def validate_phase6_proto_shapes() -> None:
    relative = "mycel/admin/v1/index.proto"
    text = proto_text(relative)
    configuration = re.search(
        r"message\s+HnswConstructionConfiguration\s*\{(?P<body>.*?)\n\}",
        text,
        re.DOTALL,
    )
    if configuration is None:
        raise AssertionError(f"{relative}: missing HnswConstructionConfiguration")
    body = configuration.group("body")
    for field in ("maximum_connections", "construction_effort"):
        if re.search(rf"\boptional\s+uint32\s+{field}\s*=\s*\d+\s*;", body) is None:
            raise AssertionError(f"{relative}: HnswConstructionConfiguration.{field} must be optional uint32")
    for forbidden in ("search_effort", "ef_search", "file_path", "entry_point", "adjacency"):
        if re.search(rf"\b{forbidden}\s*=\s*\d+\s*;", body):
            raise AssertionError(f"{relative}: HNSW construction exposes forbidden field {forbidden}")

    vector_configuration = re.search(
        r"message\s+VectorIndexConfiguration\s*\{(?P<body>.*?)\n\}",
        text,
        re.DOTALL,
    )
    if vector_configuration is None or re.search(
        r"\bHnswConstructionConfiguration\s+hnsw\s*=\s*5\s*;",
        vector_configuration.group("body"),
    ) is None:
        raise AssertionError(f"{relative}: VectorIndexConfiguration.hnsw must use field 5")


def validate_phase7_proto_shapes() -> None:
    lexical_relative = "mycel/common/v1/lexical.proto"
    lexical_text = proto_text(lexical_relative)

    expression = re.search(
        r"message\s+LexicalExpression\s*\{(?P<body>.*?)\n\}",
        lexical_text,
        re.DOTALL,
    )
    if expression is None or "oneof expression" not in expression.group("body"):
        raise AssertionError(f"{lexical_relative}: LexicalExpression must use expression oneof")
    expression_fields = {
        "term": "LexicalTermExpression",
        "and_expression": "LexicalBooleanExpression",
        "or_expression": "LexicalBooleanExpression",
        "not_expression": "LexicalNotExpression",
        "phrase": "LexicalPhraseExpression",
        "field": "LexicalFieldExpression",
        "keyword": "LexicalKeywordExpression",
    }
    for name, type_name in expression_fields.items():
        if re.search(
            rf"\b{re.escape(type_name)}\s+{re.escape(name)}\s*=\s*\d+\s*;",
            expression.group("body"),
        ) is None:
            raise AssertionError(f"{lexical_relative}: LexicalExpression is missing {name}")

    require_proto_fields(
        lexical_relative,
        "LexicalFieldExpression",
        {"lexical_field_id": "string", "child": "LexicalExpression"},
    )
    require_proto_fields(
        lexical_relative,
        "LexicalKeywordExpression",
        {"lexical_field_id": "string", "value": "string"},
    )
    for symbol in (
        "LEXICAL_RANKING_ALGORITHM_BM25",
        "LEXICAL_RANKING_ALGORITHM_BM25F",
    ):
        if symbol not in lexical_text:
            raise AssertionError(f"{lexical_relative}: missing {symbol}")
    ranking = re.search(
        r"message\s+LexicalRankingConfiguration\s*\{(?P<body>.*?)\n\}",
        lexical_text,
        re.DOTALL,
    )
    if ranking is None:
        raise AssertionError(f"{lexical_relative}: missing LexicalRankingConfiguration")
    ranking_body = ranking.group("body")
    for field in ("k1", "b"):
        if re.search(rf"\boptional\s+double\s+{field}\s*=\s*\d+\s*;", ranking_body) is None:
            raise AssertionError(f"{lexical_relative}: ranking {field} must be optional double")
    if re.search(r"\brepeated\s+LexicalFieldRanking\s+fields\s*=\s*\d+\s*;", ranking_body) is None:
        raise AssertionError(f"{lexical_relative}: ranking fields must be repeated LexicalFieldRanking")

    index_relative = "mycel/admin/v1/index.proto"
    index_text = proto_text(index_relative)
    membership = re.search(
        r"message\s+IndexMembershipDefinition\s*\{(?P<body>.*?)\n\}",
        index_text,
        re.DOTALL,
    )
    if membership is None or re.search(
        r"\brepeated\s+LexicalDocumentProjection\s+lexical_projections\s*=\s*2\s*;",
        membership.group("body"),
    ) is None:
        raise AssertionError(f"{index_relative}: lexical projection membership must use field 2")
    require_proto_fields(
        index_relative,
        "LexicalDocumentProjection",
        {
            "projection_id": "string",
            "entity_kind": "mycel.common.v1.EntityKind",
        },
    )
    projection = re.search(
        r"message\s+LexicalDocumentProjection\s*\{(?P<body>.*?)\n\}",
        index_text,
        re.DOTALL,
    )
    if projection is None or re.search(
        r"\brepeated\s+LexicalFieldConfiguration\s+fields\s*=\s*3\s*;",
        projection.group("body"),
    ) is None:
        raise AssertionError(f"{index_relative}: lexical document projection fields changed")
    require_proto_fields(
        index_relative,
        "LexicalFieldConfiguration",
        {
            "lexical_field_id": "string",
            "source_field_id": "string",
            "index_analyzer_version_id": "string",
            "search_analyzer_version_id": "string",
            "emit_positions": "bool",
            "emit_offsets": "bool",
        },
    )
    require_proto_fields(
        index_relative,
        "LexicalIndexConfiguration",
        {"default_ranking": "mycel.common.v1.LexicalRankingConfiguration"},
    )
    require_proto_fields(
        index_relative,
        "IndexVersion",
        {"lexical_configuration": "LexicalIndexConfiguration"},
    )
    require_proto_fields(
        index_relative,
        "CreateIndexVersionRequest",
        {"lexical_configuration": "LexicalIndexConfiguration"},
    )
    if "INDEX_ALGORITHM_LEXICAL_NATIVE = 3;" not in index_text:
        raise AssertionError(f"{index_relative}: missing native lexical algorithm identity")

    for text, relative in ((lexical_text, lexical_relative), (index_text, index_relative)):
        for forbidden_field in (
            "file_path",
            "segment_id",
            "slot",
            "offset",
            "physical_location",
            "posting_offset",
            "dictionary_offset",
        ):
            if re.search(rf"\b[a-zA-Z0-9_.<>]+\s+{forbidden_field}\s*=\s*\d+\s*;", text):
                raise AssertionError(f"{relative}: public physical field {forbidden_field} is forbidden")


def validate_phase8_proto_shapes() -> None:
    retrieval_relative = "mycel/client/v1/retrieval.proto"
    retrieval_text = proto_text(retrieval_relative)
    retrieval_spec = re.search(
        r"message\s+RetrievalSpec\s*\{(?P<body>.*?)\n\}",
        retrieval_text,
        re.DOTALL,
    )
    if retrieval_spec is None or re.search(
        r"\bLexicalRetrievalSpec\s+lexical\s*=\s*2\s*;",
        retrieval_spec.group("body"),
    ) is None:
        raise AssertionError(f"{retrieval_relative}: lexical retrieval must use branch 2")

    require_proto_fields(
        retrieval_relative,
        "LexicalPopulationSelector",
        {"index_id": "string", "index_version_id": "string"},
    )
    population = re.search(
        r"message\s+LexicalPopulationSelector\s*\{(?P<body>.*?)\n\}",
        retrieval_text,
        re.DOTALL,
    )
    if population is None:
        raise AssertionError(f"{retrieval_relative}: missing LexicalPopulationSelector")
    if re.search(r"\brepeated\s+string\s+projection_ids\s*=\s*3\s*;", population.group("body")) is None:
        raise AssertionError(f"{retrieval_relative}: lexical projection filter changed")
    if re.search(
        r"\brepeated\s+RetrievalEntityRef\s+eligible_entities\s*=\s*4\s*;",
        population.group("body"),
    ) is None:
        raise AssertionError(f"{retrieval_relative}: lexical eligible universe changed")

    require_proto_fields(
        retrieval_relative,
        "LexicalRetrievalSpec",
        {
            "expression": "mycel.common.v1.LexicalExpression",
            "population": "LexicalPopulationSelector",
            "ranking": "mycel.common.v1.LexicalRankingConfiguration",
            "limit": "uint32",
            "policy": "mycel.common.v1.RetrievalPolicy",
        },
    )
    lexical_spec = re.search(
        r"message\s+LexicalRetrievalSpec\s*\{(?P<body>.*?)\n\}",
        retrieval_text,
        re.DOTALL,
    )
    if lexical_spec is None or re.search(
        r"\boptional\s+double\s+minimum_score\s*=\s*5\s*;",
        lexical_spec.group("body"),
    ) is None:
        raise AssertionError(f"{retrieval_relative}: lexical minimum score changed")

    require_proto_fields(
        retrieval_relative,
        "LexicalRetrievalEvidence",
        {
            "lexical_document_id": "string",
            "projection_id": "string",
            "index_id": "string",
            "index_version_id": "string",
            "index_generation_id": "string",
            "ranking_algorithm": "mycel.common.v1.LexicalRankingAlgorithm",
        },
    )
    lexical_evidence = re.search(
        r"message\s+LexicalRetrievalEvidence\s*\{(?P<body>.*?)\n\}",
        retrieval_text,
        re.DOTALL,
    )
    if lexical_evidence is None or re.search(
        r"\brepeated\s+string\s+matched_lexical_field_ids\s*=\s*7\s*;",
        lexical_evidence.group("body"),
    ) is None:
        raise AssertionError(f"{retrieval_relative}: lexical matched-field evidence changed")
    for forbidden in ("matched_terms", "query_text", "source_text", "normalized_terms"):
        if re.search(rf"\b{forbidden}\s*=\s*\d+\s*;", lexical_evidence.group("body")):
            raise AssertionError(f"{retrieval_relative}: lexical evidence exposes {forbidden}")

    require_proto_fields(
        retrieval_relative,
        "RetrievalResult",
        {"lexical_evidence": "LexicalRetrievalEvidence"},
    )
    require_proto_fields(
        retrieval_relative,
        "ExplainRetrievalResponse",
        {"resolved_lexical_ranking": "mycel.common.v1.LexicalRankingConfiguration"},
    )
    for operator in (
        "LEXICAL_TERM_SCAN",
        "LEXICAL_DICTIONARY_SCAN",
        "LEXICAL_POSTING_INTERSECT",
        "LEXICAL_POSTING_UNION",
        "LEXICAL_POSTING_DIFFERENCE",
        "LEXICAL_PHRASE_MATCH",
        "LEXICAL_SCORE",
        "LEXICAL_DELTA_SCAN",
    ):
        if f"RETRIEVAL_PLAN_OPERATOR_KIND_{operator}" not in retrieval_text:
            raise AssertionError(f"{retrieval_relative}: missing {operator} explain operator")

    common_relative = "mycel/common/v1/retrieval.proto"
    require_proto_fields(
        common_relative,
        "CoverageBudget",
        {
            "maximum_query_local_lexical_documents": "optional uint64",
            "maximum_lexical_source_bytes": "optional uint64",
            "maximum_lexical_fallback_documents": "optional uint64",
        },
    )
    require_proto_fields(
        common_relative,
        "RetrievalPathEvidence",
        {
            "query_local_lexical_documents": "uint64",
            "lexical_source_bytes_analyzed": "uint64",
            "lexical_fallback_documents_scored": "uint64",
        },
    )
    require_proto_fields(
        common_relative,
        "RetrievalExecutionStatistics",
        {
            "lexical_documents_analyzed": "uint64",
            "lexical_source_bytes_read": "uint64",
            "postings_decoded": "uint64",
        },
    )
    for forbidden_field in (
        "file_path",
        "segment_id",
        "slot",
        "offset",
        "posting_offset",
        "dictionary_offset",
    ):
        if re.search(rf"\b[a-zA-Z0-9_.<>]+\s+{forbidden_field}\s*=\s*\d+\s*;", retrieval_text):
            raise AssertionError(f"{retrieval_relative}: public physical field {forbidden_field} is forbidden")
    reasons = {item.get("reason") for item in load("error-reason-registry.json").get("reasons", [])}
    if "LEXICAL_FALLBACK_DOCUMENT_LIMIT_EXCEEDED" not in reasons:
        raise AssertionError("Phase 8 lexical fallback limit reason is missing")


def validate_phase9_proto_shapes() -> None:
    relative = "mycel/client/v1/query.proto"
    text = proto_text(relative)

    parameter = re.search(
        r"message\s+QueryParameterValue\s*\{(?P<body>.*?)\n\}", text, re.DOTALL
    )
    if parameter is None or "oneof value" not in parameter.group("body"):
        raise AssertionError(f"{relative}: QueryParameterValue must use value oneof")
    for field, type_name in (
        ("scalar_or_structured", "google.protobuf.Value"),
        ("typed_vector", "TypedQueryVector"),
    ):
        if re.search(
            rf"\b{re.escape(type_name)}\s+{field}\s*=\s*\d+\s*;",
            parameter.group("body"),
        ) is None:
            raise AssertionError(f"{relative}: QueryParameterValue is missing {field}")

    for message in ("ExecuteGQLRequest", "ExplainGQLRequest", "ExecuteGQLScriptRequest"):
        body = re.search(rf"message\s+{message}\s*\{{(?P<body>.*?)\n\}}", text, re.DOTALL)
        if body is None or "map<string, QueryParameterValue> params" not in body.group("body"):
            raise AssertionError(f"{relative}: {message}.params must use QueryParameterValue")
        if "google.protobuf.Value> params" in body.group("body"):
            raise AssertionError(f"{relative}: {message}.params retains untyped values")

    limits = re.search(
        r"message\s+QueryResourceLimits\s*\{(?P<body>.*?)\n\}", text, re.DOTALL
    )
    if limits is None:
        raise AssertionError(f"{relative}: missing QueryResourceLimits")
    for field in (
        "maximum_retrieval_paths",
        "maximum_term_expansions",
        "maximum_postings_or_index_entries",
        "maximum_candidates_examined",
        "maximum_vectors_scored",
        "maximum_graph_start_nodes",
        "maximum_nodes_loaded",
        "maximum_edges_loaded",
        "maximum_adjacency_calls",
        "maximum_intermediate_rows",
        "maximum_output_rows",
        "maximum_retained_memory_bytes",
    ):
        if re.search(rf"\boptional\s+uint64\s+{field}\s*=\s*\d+\s*;", limits.group("body")) is None:
            raise AssertionError(f"{relative}: QueryResourceLimits.{field} must be optional uint64")
    for field in ("maximum_parallel_workers", "maximum_traversal_depth"):
        if re.search(rf"\boptional\s+uint32\s+{field}\s*=\s*\d+\s*;", limits.group("body")) is None:
            raise AssertionError(f"{relative}: QueryResourceLimits.{field} must be optional uint32")
    if "google.protobuf.Duration maximum_execution_time" not in limits.group("body"):
        raise AssertionError(f"{relative}: QueryResourceLimits is missing maximum_execution_time")

    for message in (
        "ExecuteQueryRequest",
        "ExecuteGQLRequest",
        "ExplainQueryRequest",
        "ExplainGQLRequest",
        "ExecuteGQLScriptRequest",
    ):
        body = re.search(rf"message\s+{message}\s*\{{(?P<body>.*?)\n\}}", text, re.DOTALL)
        if body is None or re.search(
            r"\bQueryResourceLimits\s+resource_limits\s*=\s*\d+\s*;", body.group("body")
        ) is None:
            raise AssertionError(f"{relative}: {message} is missing resource_limits")

    query_value = re.search(r"message\s+QueryValue\s*\{(?P<body>.*?)\n\}", text, re.DOTALL)
    if query_value is None:
        raise AssertionError(f"{relative}: missing QueryValue")
    for field, type_name in (
        ("score", "QueryScoreValue"),
        ("rank", "QueryRankValue"),
        ("evidence", "QueryRetrievalEvidence"),
    ):
        if re.search(
            rf"\b{type_name}\s+{field}\s*=\s*\d+\s*;", query_value.group("body")
        ) is None:
            raise AssertionError(f"{relative}: QueryValue is missing typed {field}")

    diagnostics = re.search(
        r"message\s+QueryDiagnostics\s*\{(?P<body>.*?)\n\}", text, re.DOTALL
    )
    if diagnostics is None:
        raise AssertionError(f"{relative}: missing QueryDiagnostics")
    for field, type_name in (
        ("gql_retrieval_extension_version", "string"),
        ("planner_resource_policy_version", "string"),
        ("executable_in_selected_transaction", "bool"),
        ("plan_cache_statistics", "QueryPlanCacheStatistics"),
    ):
        if re.search(
            rf"\b{type_name}\s+{field}\s*=\s*\d+\s*;", diagnostics.group("body")
        ) is None:
            raise AssertionError(f"{relative}: QueryDiagnostics is missing {field}")
    if "repeated QueryResourceLimitEvidence resource_limit_evidence" not in diagnostics.group("body"):
        raise AssertionError(f"{relative}: QueryDiagnostics is missing resource limit evidence")
    if "repeated QueryExecutionPrecondition execution_preconditions" not in diagnostics.group("body"):
        raise AssertionError(f"{relative}: QueryDiagnostics is missing execution preconditions")

    expr = re.search(r"message\s+Expr\s*\{(?P<body>.*?)\n\}", text, re.DOTALL)
    if expr is None or 'reserved "semantic";' not in expr.group("body") or "reserved 11;" not in expr.group("body"):
        raise AssertionError(f"{relative}: removed semantic expression field must be reserved")
    if re.search(r"message\s+SemanticSearchExpr\s*\{", text):
        raise AssertionError(f"{relative}: SemanticSearchExpr must be removed in Phase 9")
    if re.search(r"\bSemanticSearchExpr\s+semantic\s*=", text):
        raise AssertionError(f"{relative}: semantic expression branch remains")

    reasons = {item.get("reason") for item in load("error-reason-registry.json").get("reasons", [])}
    required_reasons = {
        "QUERY_GQL_BYTES_LIMIT_EXCEEDED",
        "QUERY_SCRIPT_BYTES_LIMIT_EXCEEDED",
        "QUERY_SCRIPT_STATEMENT_LIMIT_EXCEEDED",
        "QUERY_PARAMETER_COUNT_LIMIT_EXCEEDED",
        "QUERY_PARAMETER_BYTES_LIMIT_EXCEEDED",
        "QUERY_TEXT_BYTES_LIMIT_EXCEEDED",
        "QUERY_RETRIEVAL_PATH_LIMIT_EXCEEDED",
        "QUERY_TERM_EXPANSION_LIMIT_EXCEEDED",
        "QUERY_POSTINGS_OR_INDEX_ENTRY_LIMIT_EXCEEDED",
        "QUERY_CANDIDATE_LIMIT_EXCEEDED",
        "QUERY_VECTOR_LIMIT_EXCEEDED",
        "QUERY_GRAPH_START_LIMIT_EXCEEDED",
        "QUERY_NODE_LIMIT_EXCEEDED",
        "QUERY_EDGE_LIMIT_EXCEEDED",
        "QUERY_ADJACENCY_CALL_LIMIT_EXCEEDED",
        "QUERY_INTERMEDIATE_ROW_LIMIT_EXCEEDED",
        "QUERY_OUTPUT_ROW_LIMIT_EXCEEDED",
        "QUERY_RETAINED_MEMORY_LIMIT_EXCEEDED",
        "QUERY_PARALLEL_WORKER_LIMIT_EXCEEDED",
        "QUERY_TRAVERSAL_DEPTH_LIMIT_EXCEEDED",
        "QUERY_DEADLINE_EXCEEDED",
    }
    missing = sorted(required_reasons - reasons)
    if missing:
        raise AssertionError(f"Phase 9 query resource reasons are missing: {missing}")


def validate_phase10_proto_shapes() -> None:
    mapping = load("operation-rpc-map.json")
    mapped = {item["service"]: item for item in mapping["services"]}
    service = mapped["AdminSearchProfileService"]
    relative = service["proto_file"]
    require_proto_service_rpcs(relative, service["service"], [item["rpc"] for item in service["operations"]])
    text = proto_text(relative)
    for operation in service["operations"]:
        for message in (operation["request"], operation["response"]):
            if re.search(rf"message\s+{re.escape(message)}\s*\{{", text) is None:
                raise AssertionError(f"{relative}: missing message {message}")
        request = re.search(rf"message\s+{re.escape(operation['request'])}\s*\{{(?P<body>.*?)\n\}}", text, re.DOTALL)
        response = re.search(rf"message\s+{re.escape(operation['response'])}\s*\{{(?P<body>.*?)\n\}}", text, re.DOTALL)
        if request is None or response is None:
            raise AssertionError(f"{relative}: cannot inspect {operation['rpc']} messages")
        if operation["idempotency"] == "idempotency_key" and not re.search(r"\bstring\s+idempotency_key\s*=\s*\d+\s*;", request.group("body")):
            raise AssertionError(f"{relative}: {operation['request']} is missing idempotency_key")
        if operation["pagination"]:
            if not re.search(r"\b(?:int32|uint32)\s+page_size\s*=\s*\d+\s*;", request.group("body")):
                raise AssertionError(f"{relative}: {operation['request']} is missing page_size")
            if not re.search(r"\bstring\s+page_token\s*=\s*\d+\s*;", request.group("body")):
                raise AssertionError(f"{relative}: {operation['request']} is missing page_token")
            if not re.search(r"\bstring\s+next_page_token\s*=\s*\d+\s*;", response.group("body")):
                raise AssertionError(f"{relative}: {operation['response']} is missing next_page_token")

    for message in ("SearchProfile", "SearchProfileVersion", "SearchProfileValidationPlan"):
        if re.search(rf"message\s+{message}\s*\{{", text) is None:
            raise AssertionError(f"{relative}: missing {message}")
    require_proto_fields(relative, "SearchProfileVersion", {
        "search_profile_version_id": "string",
        "structural_fingerprint": "bytes",
        "lifecycle": "SearchProfileVersionLifecycle",
        "activation_revision": "mycel.common.v1.DomainRevision",
        "etag": "bytes",
    })
    require_proto_fields(relative, "SearchProfileValidationPlan", {
        "validation_plan_id": "string",
        "profile_structural_fingerprint": "bytes",
        "validation_digest": "bytes",
        "valid": "bool",
    })

    retrieval_relative = mapped["RetrievalService"]["proto_file"]
    retrieval_text = proto_text(retrieval_relative)
    require_proto_service_rpcs(retrieval_relative, "RetrievalService", [
        "ExecuteRetrieval", "ExplainRetrieval", "ExecuteSearchProfile", "ExplainSearchProfile",
    ])
    retrieval_spec = re.search(r"message\s+RetrievalSpec\s*\{(?P<body>.*?)\n\}", retrieval_text, re.DOTALL)
    if retrieval_spec is None or re.search(r"\bComposedRetrievalSpec\s+composed\s*=\s*\d+\s*;", retrieval_spec.group("body")) is None:
        raise AssertionError("retrieval.proto: Phase 10 RetrievalSpec must expose composed retrieval")
    for message in (
        "ComposedRetrievalSpec",
        "SearchProfileParameterValue",
        "ExecuteSearchProfileRequest",
        "ExecuteSearchProfileResponse",
        "ExplainSearchProfileRequest",
        "ExplainSearchProfileResponse",
        "RetrievalResultPathEvidence",
        "RetrievalFusionEvidence",
    ):
        if re.search(rf"message\s+{message}\s*\{{", retrieval_text) is None:
            raise AssertionError(f"{retrieval_relative}: missing {message}")
    if "oneof value" not in re.search(r"message\s+SearchProfileParameterValue\s*\{(?P<body>.*?)\n\}", retrieval_text, re.DOTALL).group("body"):
        raise AssertionError("retrieval.proto: SearchProfileParameterValue must use a value oneof")

    common_catalog = proto_text("mycel/common/v1/catalog.proto")
    if "PARAMETER_VALUE_TYPE_TYPED_VECTOR" not in common_catalog:
        raise AssertionError("catalog.proto: typed profile vector parameters are missing")
    common_retrieval = proto_text("mycel/common/v1/retrieval.proto")
    if re.search(r"message\s+RetrievalExecutionLimits\s*\{", common_retrieval) is None:
        raise AssertionError("common retrieval.proto: RetrievalExecutionLimits is missing")
    access_text = proto_text("mycel/common/v1/access.proto")
    for capability in ("SEARCH_PROFILE_READ", "SEARCH_PROFILE_MANAGE", "SEARCH_PROFILE_EXECUTE"):
        if f"CAPABILITY_{capability}" not in access_text:
            raise AssertionError(f"access.proto is missing Phase 10 capability {capability}")
    reasons = {item.get("reason") for item in load("error-reason-registry.json").get("reasons", [])}
    required_reasons = {
        "SEARCH_PROFILE_PARAMETER_INVALID",
        "SEARCH_PROFILE_VALIDATION_STALE",
        "SEARCH_PROFILE_PRECONDITION_CHANGED",
        "SEARCH_PROFILE_VERSION_INCOMPATIBLE",
        "SEARCH_PROFILE_DEPENDENCY_CHANGED",
        "SEARCH_PROFILE_REQUIRED_PATH_FAILED",
        "SEARCH_PROFILE_LIFECYCLE_TRANSITION_INVALID",
    }
    missing = sorted(required_reasons - reasons)
    if missing:
        raise AssertionError(f"Phase 10 Search Profile reasons are missing: {missing}")


def validate_operation_map() -> None:
    target = load("target-api-services.json")
    mapping = load("operation-rpc-map.json")
    capability_names = {
        item["name"] for item in load("capability-registry.json").get("capabilities", [])
    }
    target_services = {item["name"]: item for item in target["services"]}
    mapped_services = {item["service"]: item for item in mapping.get("services", [])}
    if set(mapped_services) != set(target_services):
        raise AssertionError("operation-to-RPC map service set does not match target services")

    full_rpc_names: list[str] = []
    for service_name, service in mapped_services.items():
        target_service = target_services[service_name]
        if service.get("package") != target_service.get("package"):
            raise AssertionError(f"{service_name}: package differs from target service golden")
        proto_file = service.get("proto_file", "")
        package_path = service["package"].replace(".", "/")
        if not proto_file.startswith(package_path + "/") or not proto_file.endswith(".proto"):
            raise AssertionError(f"{service_name}: invalid proto file {proto_file!r}")
        operations = service.get("operations", [])
        if [item.get("operation") for item in operations] != target_service.get("operations"):
            raise AssertionError(f"{service_name}: operation order differs from target service golden")
        for item in operations:
            rpc_name = item.get("rpc", "")
            if not OPERATION_PATTERN.fullmatch(rpc_name):
                raise AssertionError(f"{service_name}: invalid RPC name {rpc_name!r}")
            if item.get("request") != f"{rpc_name}Request" or item.get("response") != f"{rpc_name}Response":
                raise AssertionError(f"{service_name}.{rpc_name}: request/response naming mismatch")
            if item.get("streaming") not in {"unary", "client_streaming", "server_streaming", "bidirectional_streaming"}:
                raise AssertionError(f"{service_name}.{rpc_name}: invalid streaming shape")
            if item.get("idempotency") not in {"none", "idempotency_key", "operation_identity"}:
                raise AssertionError(f"{service_name}.{rpc_name}: invalid idempotency contract")
            if item.get("capability") not in capability_names:
                raise AssertionError(f"{service_name}.{rpc_name}: unknown capability {item.get('capability')!r}")
            if not isinstance(item.get("pagination"), bool):
                raise AssertionError(f"{service_name}.{rpc_name}: pagination must be boolean")
            full_rpc_names.append(f"{service['package']}.{service_name}/{rpc_name}")
    require_unique(full_rpc_names, "fully-qualified RPC names")

    bootstrap = mapping.get("bootstrap_rpcs", [])
    if len(bootstrap) != 1:
        raise AssertionError("exactly one compatibility bootstrap RPC is required")
    compatibility = bootstrap[0]
    if (
        compatibility.get("package") != "mycel.common.v1"
        or compatibility.get("service") != "AuthService"
        or compatibility.get("rpc") != "GetServerCompatibility"
        or compatibility.get("capability") != "authenticated"
        or compatibility.get("streaming") != "unary"
    ):
        raise AssertionError("compatibility bootstrap RPC must be authenticated AuthService.GetServerCompatibility")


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


def validate_phase12_removed_symbols() -> None:
    proto_root = ROOT / "api" / "proto"
    for relative in PHASE12_REMOVED_FILES:
        if (proto_root / relative).exists():
            raise AssertionError(f"Phase 12 removed proto file reappeared: {relative}")

    declarations: list[tuple[str, str, str]] = []
    for path in sorted(proto_root.rglob("*.proto")):
        text = path.read_text(encoding="utf-8")
        for kind, name in re.findall(r"^\s*(service|message|enum)\s+(\w+)", text, re.MULTILINE):
            declarations.append((kind, name, path.relative_to(proto_root).as_posix()))
    for kind, name, relative in declarations:
        if name in PHASE12_REMOVED_SERVICES:
            raise AssertionError(f"Phase 12 removed {kind} reappeared in {relative}: {name}")
        if name.startswith(("Semantic", "IntelligenceAccess")):
            raise AssertionError(f"forbidden Phase 12 top-level symbol in {relative}: {name}")

    domain = proto_text("mycel/client/v1/domain.proto")
    for message, field, name in (("CreateDomainRequest", 7, "semantic_mode"), ("Domain", 14, "semantic_mode")):
        match = re.search(rf"message\s+{message}\s*\{{(?P<body>.*?)\n\}}", domain, re.DOTALL)
        if match is None:
            raise AssertionError(f"domain.proto is missing retained message {message}")
        body = match.group("body")
        if f"reserved {field};" not in body or f'reserved "{name}";' not in body:
            raise AssertionError(f"{message} must reserve removed {name} field {field}")
    if re.search(r"\benum\s+DomainSemanticMode\b", domain):
        raise AssertionError("DomainSemanticMode reappeared after Phase 12 removal")

    ledger = (proto_root / "REMOVED_SYMBOLS.md").read_text(encoding="utf-8")
    for relative in PHASE12_REMOVED_FILES:
        if relative not in ledger:
            raise AssertionError(f"removal ledger is missing {relative}")
    for service in PHASE12_REMOVED_SERVICES:
        if service not in ledger:
            raise AssertionError(f"removal ledger is missing {service}")


def validate_phase13_sdk_interoperability() -> None:
    fixture = load("testdata/phase13_sdk_interoperability_v1.json")
    if fixture.get("contract") != "semantic-refactoring-phase13-sdk-interoperability-v1":
        raise AssertionError("Phase 13 SDK interoperability contract identity changed")
    continuation = fixture.get("continuation", {})
    token = continuation.get("tokenBytes")
    if not isinstance(token, list) or len(token) < 16 or any(not isinstance(value, int) or value < 0 or value > 255 for value in token):
        raise AssertionError("Phase 13 continuation token bytes are invalid")
    if not {0, 127, 128, 255} <= set(token):
        raise AssertionError("Phase 13 continuation fixture must exercise opaque binary boundaries")
    if continuation.get("pageSize") != 2 or set(continuation.get("expected", {}).values()) != {True}:
        raise AssertionError("Phase 13 continuation omission/preservation contract changed")
    structured = fixture.get("structuredError", {})
    details = structured.get("statusDetailsBytes")
    expected = structured.get("expected", {})
    if structured.get("grpcCode") != 8 or not isinstance(details, list) or len(details) < 64 or any(not isinstance(value, int) or value < 0 or value > 255 for value in details):
        raise AssertionError("Phase 13 structured-error wire fixture is invalid")
    if expected.get("reason") != "COVERAGE_MEMORY_LIMIT_EXCEEDED" or expected.get("domain") != "myceldb.io" or expected.get("retryDisposition") != 4:
        raise AssertionError("Phase 13 structured-error identity changed")
    if expected.get("revision") != "9007199254740993" or expected.get("searchableRevision") != "9007199254740992" or expected.get("requested") != "9007199254740993":
        raise AssertionError("Phase 13 structured-error fixture must preserve uint64 values above JavaScript integer precision")
    evidence = fixture.get("maintenanceStorageEvidence", {})
    cursor = evidence.get("watchCursorBytes")
    inventory = evidence.get("inventoryDigestBytes")
    plan_digest = evidence.get("planDigestBytes")
    confirmation = evidence.get("confirmationTokenBytes")
    if not isinstance(cursor, list) or not {0, 128, 255} <= set(cursor):
        raise AssertionError("Phase 13 maintenance cursor must preserve opaque binary boundaries")
    if not isinstance(inventory, list) or len(inventory) != 32 or inventory != list(range(32)):
        raise AssertionError("Phase 13 storage inventory digest fixture changed")
    if not isinstance(plan_digest, list) or len(plan_digest) != 32 or plan_digest != list(range(32, 64)):
        raise AssertionError("Phase 13 storage plan digest fixture changed")
    if not isinstance(confirmation, list) or not {0, 128, 255} <= set(confirmation):
        raise AssertionError("Phase 13 storage confirmation token must preserve opaque binary boundaries")
    evidence_expected = evidence.get("expected", {})
    if evidence.get("action") != 2 or evidence_expected.get("evidenceSynthesizedBySdk") is not False or set(value for key, value in evidence_expected.items() if key != "evidenceSynthesizedBySdk") != {True}:
        raise AssertionError("Phase 13 maintenance/storage evidence preservation contract changed")


def main() -> None:
    validate_services()
    validate_capabilities()
    validate_descriptor_shape()
    validate_phase2_proto_shapes()
    validate_phase3_proto_shapes()
    validate_phase4_proto_shapes()
    validate_phase5_proto_shapes()
    validate_phase6_proto_shapes()
    validate_phase7_proto_shapes()
    validate_phase8_proto_shapes()
    validate_phase9_proto_shapes()
    validate_phase10_proto_shapes()
    validate_phase12_removed_symbols()
    validate_phase13_sdk_interoperability()
    validate_operation_map()
    validate_errors()
    validate_operability()
    print("semantic refactoring API contract goldens passed")


if __name__ == "__main__":
    main()
