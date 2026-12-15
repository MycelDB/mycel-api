#!/usr/bin/env python3
"""Generate or check the exact Phase 0 semantic operation-to-RPC map."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT_ROOT = ROOT / "docs" / "semantic-refactoring"
SOURCE = CONTRACT_ROOT / "target-api-services.json"
OUTPUT = CONTRACT_ROOT / "operation-rpc-map.json"


def rpc(operation: str, rpc_name: str, capability: str, *, streaming: str = "unary", pagination: bool = False, idempotency: str = "none") -> dict:
    return {
        "operation": operation,
        "rpc": rpc_name,
        "request": f"{rpc_name}Request",
        "response": f"{rpc_name}Response",
        "streaming": streaming,
        "pagination": pagination,
        "idempotency": idempotency,
        "capability": capability,
    }


def lifecycle(resource: str, plural: str, read: str, manage: str, operations: list[str], *, extra: dict[str, tuple[str, str, str, bool]] | None = None) -> list[dict]:
    names = {
        "Create": f"Create{resource}",
        "Get": f"Get{resource}",
        "List": f"List{plural}",
        "UpdateMetadata": f"Update{resource}Metadata",
        "Deprecate": f"Deprecate{resource}",
        "Reactivate": f"Reactivate{resource}",
        "Retire": f"Retire{resource}",
        "Delete": f"Delete{resource}",
        "CreateVersion": f"Create{resource}Version",
        "GetVersion": f"Get{resource}Version",
        "ListVersions": f"List{resource}Versions",
        "ValidateVersion": f"Validate{resource}Version",
        "ActivateVersion": f"Activate{resource}Version",
        "DeprecateVersion": f"Deprecate{resource}Version",
        "ReactivateVersion": f"Reactivate{resource}Version",
        "RetireVersion": f"Retire{resource}Version",
        "ListUsage": f"List{resource}Usage",
        "ListUsageClaims": f"List{resource}UsageClaims",
        "ReconcileUsageClaims": f"Reconcile{resource}UsageClaims",
        "GetGeneration": f"Get{resource}Generation",
        "ListGenerations": f"List{resource}Generations",
    }
    read_operations = {"Get", "List", "GetVersion", "ListVersions", "ListUsage", "ListUsageClaims", "GetGeneration", "ListGenerations"}
    result: list[dict] = []
    extra = extra or {}
    for operation in operations:
        if operation in extra:
            rpc_name, capability, idempotency, pagination = extra[operation]
        else:
            rpc_name = names[operation]
            capability = read if operation in read_operations else manage
            idempotency = "none" if operation in read_operations or operation == "ValidateVersion" else "idempotency_key"
            pagination = operation in {"List", "ListVersions", "ListUsage", "ListUsageClaims", "ListGenerations"}
        result.append(rpc(operation, rpc_name, capability, pagination=pagination, idempotency=idempotency))
    return result


def explicit(operations: list[str], mapping: dict[str, tuple[str, str, str, bool, str]]) -> list[dict]:
    result = []
    for operation in operations:
        rpc_name, capability, idempotency, pagination, streaming = mapping[operation]
        result.append(rpc(operation, rpc_name, capability, streaming=streaming, pagination=pagination, idempotency=idempotency))
    return result


def build() -> dict:
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    by_name = {service["name"]: service for service in source["services"]}

    configs: dict[str, tuple[str, list[dict]]] = {}

    def add_lifecycle(service: str, proto_file: str, resource: str, plural: str, read: str, manage: str, **kwargs: object) -> None:
        configs[service] = (
            proto_file,
            lifecycle(resource, plural, read, manage, by_name[service]["operations"], **kwargs),
        )

    add_lifecycle("AdminEmbeddingTypeService", "mycel/admin/v1/embedding_type.proto", "EmbeddingType", "EmbeddingTypes", "embedding.type.read", "embedding.type.manage")
    add_lifecycle("AdminEmbeddingDefinitionService", "mycel/admin/v1/embedding_definition.proto", "EmbeddingDefinition", "EmbeddingDefinitions", "embedding.definition.read", "embedding.definition.manage")
    add_lifecycle("AdminAnalyzerService", "mycel/admin/v1/analyzer.proto", "Analyzer", "Analyzers", "analyzer.read", "analyzer.manage")
    add_lifecycle("AdminIndexService", "mycel/admin/v1/index.proto", "Index", "Indexes", "index.read", "index.manage")
    add_lifecycle("AdminSearchProfileService", "mycel/admin/v1/search_profile.proto", "SearchProfile", "SearchProfiles", "search.profile.read", "search.profile.manage")
    add_lifecycle("AdminInferenceProfileService", "mycel/admin/v1/inference_profile.proto", "InferenceProfile", "InferenceProfiles", "inference.profile.read", "inference.profile.manage")

    configs["AdminInferenceCatalogService"] = (
        "mycel/admin/v1/inference_catalog.proto",
        explicit(by_name["AdminInferenceCatalogService"]["operations"], {
            "CreateEndpoint": ("CreateInferenceEndpoint", "inference.catalog.manage", "idempotency_key", False, "unary"),
            "GetEndpoint": ("GetInferenceEndpoint", "inference.catalog.read", "none", False, "unary"),
            "ListEndpoints": ("ListInferenceEndpoints", "inference.catalog.read", "none", True, "unary"),
            "CreateModel": ("CreateInferenceModel", "inference.catalog.manage", "idempotency_key", False, "unary"),
            "GetModel": ("GetInferenceModel", "inference.catalog.read", "none", False, "unary"),
            "ListModels": ("ListInferenceModels", "inference.catalog.read", "none", True, "unary"),
            "CreateCapability": ("CreateInferenceCapability", "inference.catalog.manage", "idempotency_key", False, "unary"),
            "GetCapability": ("GetInferenceCapability", "inference.catalog.read", "none", False, "unary"),
            "ListCapabilities": ("ListInferenceCapabilities", "inference.catalog.read", "none", True, "unary"),
            "CreatePriceDefinition": ("CreateInferencePriceDefinition", "inference.catalog.manage", "idempotency_key", False, "unary"),
            "GetPriceDefinition": ("GetInferencePriceDefinition", "inference.catalog.read", "none", False, "unary"),
            "ListPriceDefinitions": ("ListInferencePriceDefinitions", "inference.catalog.read", "none", True, "unary"),
            "CreateVersion": ("CreateInferenceCatalogVersion", "inference.catalog.manage", "idempotency_key", False, "unary"),
            "GetVersion": ("GetInferenceCatalogVersion", "inference.catalog.read", "none", False, "unary"),
            "ListVersions": ("ListInferenceCatalogVersions", "inference.catalog.read", "none", True, "unary"),
            "ActivateVersion": ("ActivateInferenceCatalogVersion", "inference.catalog.manage", "idempotency_key", False, "unary"),
            "RetireVersion": ("RetireInferenceCatalogVersion", "inference.catalog.manage", "idempotency_key", False, "unary"),
        }),
    )
    configs["AdminInferenceCredentialService"] = (
        "mycel/admin/v1/inference_credential.proto",
        explicit(by_name["AdminInferenceCredentialService"]["operations"], {
            "Create": ("CreateInferenceCredential", "inference.credential.manage", "idempotency_key", False, "unary"),
            "GetMetadata": ("GetInferenceCredentialMetadata", "inference.credential.read", "none", False, "unary"),
            "List": ("ListInferenceCredentials", "inference.credential.read", "none", True, "unary"),
            "Rotate": ("RotateInferenceCredential", "inference.credential.manage", "idempotency_key", False, "unary"),
            "SetStatus": ("SetInferenceCredentialStatus", "inference.credential.manage", "idempotency_key", False, "unary"),
            "Delete": ("DeleteInferenceCredential", "inference.credential.manage", "idempotency_key", False, "unary"),
        }),
    )
    configs["AdminInferenceAuthorizationService"] = (
        "mycel/admin/v1/inference_authorization.proto",
        explicit(by_name["AdminInferenceAuthorizationService"]["operations"], {
            "CreateGrant": ("CreateInferenceCredentialGrant", "inference.authorization.manage", "idempotency_key", False, "unary"),
            "GetGrant": ("GetInferenceCredentialGrant", "inference.authorization.read", "none", False, "unary"),
            "ListGrants": ("ListInferenceCredentialGrants", "inference.authorization.read", "none", True, "unary"),
            "RevokeGrant": ("RevokeInferenceCredentialGrant", "inference.authorization.manage", "idempotency_key", False, "unary"),
            "CreatePolicy": ("CreateInferenceAuthorizationPolicy", "inference.authorization.manage", "idempotency_key", False, "unary"),
            "GetPolicy": ("GetInferenceAuthorizationPolicy", "inference.authorization.read", "none", False, "unary"),
            "ListPolicies": ("ListInferenceAuthorizationPolicies", "inference.authorization.read", "none", True, "unary"),
            "ExpirePolicy": ("ExpireInferenceAuthorizationPolicy", "inference.authorization.manage", "idempotency_key", False, "unary"),
        }),
    )
    configs["AdminInferenceBudgetService"] = (
        "mycel/admin/v1/inference_budget.proto",
        explicit(by_name["AdminInferenceBudgetService"]["operations"], {
            "CreatePolicy": ("CreateInferenceBudgetPolicy", "inference.budget.manage", "idempotency_key", False, "unary"),
            "GetPolicy": ("GetInferenceBudgetPolicy", "inference.budget.read", "none", False, "unary"),
            "ListPolicies": ("ListInferenceBudgetPolicies", "inference.budget.read", "none", True, "unary"),
            "CreateVersion": ("CreateInferenceBudgetPolicyVersion", "inference.budget.manage", "idempotency_key", False, "unary"),
            "GetVersion": ("GetInferenceBudgetPolicyVersion", "inference.budget.read", "none", False, "unary"),
            "ListVersions": ("ListInferenceBudgetPolicyVersions", "inference.budget.read", "none", True, "unary"),
            "ActivateVersion": ("ActivateInferenceBudgetPolicyVersion", "inference.budget.manage", "idempotency_key", False, "unary"),
            "GetUsage": ("GetInferenceBudgetUsage", "inference.budget.read", "none", False, "unary"),
        }),
    )
    configs["AdminInferenceAttemptService"] = (
        "mycel/admin/v1/inference_attempt.proto",
        explicit(by_name["AdminInferenceAttemptService"]["operations"], {
            "GetAttempt": ("GetInferenceAttempt", "inference.attempt.read", "none", False, "unary"),
            "ListAttempts": ("ListInferenceAttempts", "inference.attempt.read", "none", True, "unary"),
            "WatchAttempts": ("WatchInferenceAttempts", "inference.attempt.read", "none", False, "server_streaming"),
        }),
    )
    configs["AdminRetrievalMaintenanceService"] = (
        "mycel/admin/v1/retrieval_maintenance.proto",
        explicit(by_name["AdminRetrievalMaintenanceService"]["operations"], {
            "Inspect": ("InspectRetrievalMaintenance", "retrieval.maintenance.read", "none", False, "unary"),
            "Validate": ("ValidateRetrievalMaintenance", "retrieval.maintenance.read", "none", False, "unary"),
            "StartRebuild": ("StartRetrievalRebuild", "retrieval.maintenance.manage", "idempotency_key", False, "unary"),
            "StartCompaction": ("StartRetrievalCompaction", "retrieval.maintenance.manage", "idempotency_key", False, "unary"),
            "StartManagedGeneration": ("StartManagedEmbeddingGeneration", "retrieval.maintenance.manage", "idempotency_key", False, "unary"),
            "StartBackfill": ("StartEmbeddingBackfill", "retrieval.maintenance.manage", "idempotency_key", False, "unary"),
            "StartReconciliation": ("StartRetrievalReconciliation", "retrieval.maintenance.manage", "idempotency_key", False, "unary"),
            "RetryOperation": ("RetryRetrievalMaintenanceOperation", "retrieval.maintenance.manage", "operation_identity", False, "unary"),
            "GetOperation": ("GetRetrievalMaintenanceOperation", "retrieval.maintenance.read", "none", False, "unary"),
            "ListOperations": ("ListRetrievalMaintenanceOperations", "retrieval.maintenance.read", "none", True, "unary"),
            "WatchOperation": ("WatchRetrievalMaintenanceOperation", "retrieval.maintenance.read", "none", False, "server_streaming"),
            "CancelOperation": ("CancelRetrievalMaintenanceOperation", "retrieval.maintenance.manage", "operation_identity", False, "unary"),
        }),
    )
    configs["AdminRetrievalStorageService"] = (
        "mycel/admin/v1/retrieval_storage.proto",
        explicit(by_name["AdminRetrievalStorageService"]["operations"], {
            "InspectRetrievalStorage": ("InspectRetrievalStorage", "retrieval.storage.inspect", "none", False, "unary"),
            "PlanRetrievalStorageAction": ("PlanRetrievalStorageAction", "retrieval.storage.inspect", "none", False, "unary"),
            "ApplyRetrievalStorageAction": ("ApplyRetrievalStorageAction", "retrieval.storage.apply", "idempotency_key", False, "unary"),
            "GetRetrievalStorageOperation": ("GetRetrievalStorageOperation", "retrieval.storage.inspect", "none", False, "unary"),
            "ListRetrievalStorageOperations": ("ListRetrievalStorageOperations", "retrieval.storage.inspect", "none", True, "unary"),
            "WatchRetrievalStorageOperation": ("WatchRetrievalStorageOperation", "retrieval.storage.inspect", "none", False, "server_streaming"),
            "CancelRetrievalStorageOperation": ("CancelRetrievalStorageOperation", "retrieval.storage.apply", "operation_identity", False, "unary"),
        }),
    )
    configs["AdminSchemaService"] = (
        "mycel/admin/v1/schema.proto",
        explicit(by_name["AdminSchemaService"]["operations"], {
            "ValidateSchema": ("ValidateSchema", "schema.manage", "none", False, "unary"),
            "PlanSchema": ("PlanSchema", "schema.manage", "none", False, "unary"),
            "ApplySchema": ("ApplySchema", "schema.manage", "idempotency_key", False, "unary"),
        }),
    )
    configs["EmbeddingService"] = (
        "mycel/client/v1/embedding.proto",
        explicit(by_name["EmbeddingService"]["operations"], {
            "CreateEmbeddingSet": ("CreateEmbeddingSet", "embedding.set.write", "idempotency_key", False, "unary"),
            "PutEmbeddingBatch": ("PutEmbeddingBatch", "embedding.set.write", "idempotency_key", False, "unary"),
            "FinalizeEmbeddingSet": ("FinalizeEmbeddingSet", "embedding.set.write", "idempotency_key", False, "unary"),
            "PublishEmbeddingSet": ("PublishEmbeddingSet", "embedding.set.write", "idempotency_key", False, "unary"),
            "AbortEmbeddingSet": ("AbortEmbeddingSet", "embedding.set.write", "idempotency_key", False, "unary"),
            "GetEmbeddingSet": ("GetEmbeddingSet", "embedding.set.read", "none", False, "unary"),
            "ListEmbeddingSets": ("ListEmbeddingSets", "embedding.set.read", "none", True, "unary"),
            "ExportEmbeddingSet": ("ExportEmbeddingSet", "embedding.set.read", "none", False, "server_streaming"),
            "DeleteEmbeddingSet": ("DeleteEmbeddingSet", "embedding.set.delete", "idempotency_key", False, "unary"),
            "ReplaceEmbedding": ("ReplaceEmbedding", "embedding.set.write", "idempotency_key", False, "unary"),
        }),
    )
    configs["DerivedDataService"] = (
        "mycel/client/v1/derived_data.proto",
        explicit(by_name["DerivedDataService"]["operations"], {
            "ListDerivedDataWork": ("ListDerivedDataWork", "derived.data.read", "none", True, "unary"),
            "GetDerivedSourceSnapshot": ("GetDerivedSourceSnapshot", "derived.data.read", "none", False, "unary"),
            "PublishDerivedData": ("PublishDerivedData", "derived.data.publish", "idempotency_key", False, "unary"),
            "SubscribeDerivedDataInvalidations": ("SubscribeDerivedDataInvalidations", "derived.data.subscribe", "none", False, "server_streaming"),
        }),
    )
    configs["RetrievalService"] = (
        "mycel/client/v1/retrieval.proto",
        explicit(by_name["RetrievalService"]["operations"], {
            "ExecuteRetrieval": ("ExecuteRetrieval", "retrieval.execute", "none", False, "unary"),
            "ExplainRetrieval": ("ExplainRetrieval", "retrieval.explain", "none", False, "unary"),
            "ExecuteSearchProfile": ("ExecuteSearchProfile", "search.profile.execute", "none", False, "unary"),
            "ExplainSearchProfile": ("ExplainSearchProfile", "retrieval.explain", "none", False, "unary"),
        }),
    )
    configs["QueryService"] = (
        "mycel/client/v1/query.proto",
        explicit(by_name["QueryService"]["operations"], {
            "ExecuteGQLWithTypedParameters": ("ExecuteGQL", "query.run", "none", False, "unary"),
            "ExplainGQLWithTypedParameters": ("ExplainGQL", "query.run", "none", False, "unary"),
        }),
    )

    missing = sorted(set(by_name) - set(configs))
    extra = sorted(set(configs) - set(by_name))
    if missing or extra:
        raise SystemExit(f"operation map config mismatch: missing={missing}, extra={extra}")

    services = []
    for service in source["services"]:
        proto_file, operations = configs[service["name"]]
        configured = [item["operation"] for item in operations]
        if configured != service["operations"]:
            raise SystemExit(f"{service['name']}: operation order mismatch")
        services.append({
            "package": service["package"],
            "service": service["name"],
            "proto_file": proto_file,
            "operations": operations,
        })

    return {
        "schema_version": 1,
        "design_baseline": "2.0",
        "bootstrap_rpcs": [
            {
                "package": "mycel.common.v1",
                "service": "AuthService",
                "proto_file": "mycel/common/v1/auth.proto",
                "operation": "GetServerCompatibility",
                "rpc": "GetServerCompatibility",
                "request": "GetServerCompatibilityRequest",
                "response": "GetServerCompatibilityResponse",
                "streaming": "unary",
                "pagination": False,
                "idempotency": "none",
                "capability": "authenticated",
            }
        ],
        "services": services,
    }


def encoded() -> str:
    return json.dumps(build(), indent=2, sort_keys=False) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    expected = encoded()
    if args.check:
        actual = OUTPUT.read_text(encoding="utf-8")
        if actual != expected:
            raise SystemExit("operation-rpc-map.json is stale; run scripts/generate-semantic-operation-map.py")
        print("semantic operation-to-RPC map is current")
        return
    OUTPUT.write_text(expected, encoding="utf-8")
    print(f"wrote {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
