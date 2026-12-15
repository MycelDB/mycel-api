# Removed protobuf symbols

Phase 12 intentionally removes the following pre-production compatibility
symbols. Protobuf cannot reserve top-level declarations, so this ledger is the
permanent no-reuse record. Removed names must not be reintroduced in
`mycel.admin.v1`, `mycel.client.v1`, or `mycel.common.v1`.

Baseline: `refactor_retrieval_phase11`

## `mycel/client/v1/semantic.proto`

Replacement: `RetrievalService`, embedding definitions, indexes, and Search
Profiles.

- service `mycel.client.v1.SemanticService`
  - `SemanticService/ListSemanticRules`
  - `SemanticService/SemanticSearch`
- messages: `ListSemanticRulesRequest`, `ListSemanticRulesResponse`,
  `SemanticSearchRequest`, `SemanticSearchResponse`, `SemanticEligibilityFilter`,
  `SemanticPropertyPredicate`, `SemanticSearchResult`,
  `SemanticResultProvenance`, `SemanticGenerationRuleSummary`,
  `SemanticEmbeddingBindingSummary`, `SearchIndexStatus`, `SemanticRuleStatus`
- enums: `SemanticPropertyOperator`, `SemanticRuleState`, `SearchIndexState`

## `mycel/client/v1/search.proto`

Replacement: `RetrievalService` lexical/vector/composed execution and Explain.

- service `mycel.client.v1.SearchService`
  - `SearchService/Search`
  - `SearchService/GetLexicalIndexStatus`
- messages: `SearchRequest`, `SearchResponse`, `SearchResult`,
  `HybridSearchOptions`, `LexicalSearchOptions`, `SemanticSearchOptions`,
  `SearchFilters`, `PropertyFilter`, `SearchResultSource`, `SearchFreshness`,
  `SearchDiagnostics`, `ProjectionConsistencyPolicy`,
  `SearchChannelDiagnostics`, `SearchChannelStatus`, `SearchScoreComponent`,
  `GetLexicalIndexStatusRequest`, `GetLexicalIndexStatusResponse`,
  `LexicalIndexStatus`
- enums: `ProjectionConsistency`, `StaleProjectionBehavior`, `SearchMode`,
  `SearchScoreKind`, `HybridFusionStrategy`, `FilterOperator`,
  `SearchResultSourceKind`, `SearchFreshnessState`

## `mycel/admin/v1/semantic.proto`

Replacement: `AdminEmbeddingDefinitionService`, `AdminInferenceProfileService`,
`AdminIndexService`, and `AdminSearchProfileService`.

- service `mycel.admin.v1.AdminSemanticService`
  - `AdminSemanticService/ListSemanticRules`
  - `AdminSemanticService/GetSemanticRule`
  - `AdminSemanticService/ValidateSemanticRule`
  - `AdminSemanticService/CreateSemanticRule`
  - `AdminSemanticService/UpdateSemanticRule`
  - `AdminSemanticService/SetSemanticRuleEnabled`
  - `AdminSemanticService/DeleteSemanticRule`
- messages: `ListSemanticRulesRequest`, `ListSemanticRulesResponse`,
  `GetSemanticRuleRequest`, `GetSemanticRuleResponse`,
  `ValidateSemanticRuleRequest`, `ValidateSemanticRuleResponse`,
  `CreateSemanticRuleRequest`, `CreateSemanticRuleResponse`,
  `UpdateSemanticRuleRequest`, `UpdateSemanticRuleResponse`,
  `SetSemanticRuleEnabledRequest`, `SetSemanticRuleEnabledResponse`,
  `DeleteSemanticRuleRequest`, `DeleteSemanticRuleResponse`,
  `SemanticGenerationRule`, `SemanticTriggerPolicy`, `SemanticTargetSelector`,
  `SemanticSourceAssemblyPolicy`, `SemanticEmbeddingBinding`,
  `SemanticProviderBudgetPolicy`, `SemanticProviderCostLimit`,
  `SemanticMaintenancePolicy`, `SemanticStoragePolicy`,
  `SemanticRuleValidationDiagnostic`
- enums: `SemanticTriggerEventType`, `SemanticProviderBatchingMode`

## `mycel/admin/v1/semantic_maintenance.proto`

Replacement: `AdminRetrievalMaintenanceService` and replacement inference
budget/attempt services.

- service `mycel.admin.v1.AdminSemanticMaintenanceService`
  - `AdminSemanticMaintenanceService/GetSemanticMaintenanceStatus`
  - `AdminSemanticMaintenanceService/GetSemanticReliabilityStatus`
  - `AdminSemanticMaintenanceService/RebuildSemanticRule`
  - `AdminSemanticMaintenanceService/ListSemanticMaintenanceWork`
  - `AdminSemanticMaintenanceService/RetrySemanticMaintenanceWork`
  - `AdminSemanticMaintenanceService/CancelSemanticMaintenanceWork`
  - `AdminSemanticMaintenanceService/AnalyzeSemanticDirtyWork`
  - `AdminSemanticMaintenanceService/ProcessSemanticDirtyWork`
  - `AdminSemanticMaintenanceService/BackfillSemanticRule`
  - `AdminSemanticMaintenanceService/GetSemanticProviderBudgetCapabilities`
  - `AdminSemanticMaintenanceService/GetSemanticProviderBudgetStatus`
  - `AdminSemanticMaintenanceService/ListSemanticProviderBudgetScopes`
  - `AdminSemanticMaintenanceService/ListSemanticProviderBudgetAttemptEvents`
- messages: `GetSemanticMaintenanceStatusRequest`,
  `GetSemanticMaintenanceStatusResponse`, `GetSemanticReliabilityStatusRequest`,
  `GetSemanticReliabilityStatusResponse`,
  `GetSemanticProviderBudgetCapabilitiesRequest`,
  `GetSemanticProviderBudgetCapabilitiesResponse`,
  `SemanticProviderBudgetBindingSelector`,
  `GetSemanticProviderBudgetStatusRequest`,
  `GetSemanticProviderBudgetStatusResponse`, `SemanticProviderBudgetStatus`,
  `ListSemanticProviderBudgetScopesRequest`,
  `ListSemanticProviderBudgetScopesResponse`,
  `SemanticProviderBudgetScopeReference`, `SemanticProviderBudgetUsage`,
  `ListSemanticProviderBudgetAttemptEventsRequest`,
  `ListSemanticProviderBudgetAttemptEventsResponse`,
  `SemanticProviderBudgetAttemptEvent`, `SemanticRebuildStatus`,
  `RebuildSemanticRuleRequest`, `RebuildSemanticRuleResponse`,
  `ListSemanticMaintenanceWorkRequest`, `ListSemanticMaintenanceWorkResponse`,
  `SemanticMaintenanceWorkItem`, `RetrySemanticMaintenanceWorkRequest`,
  `RetrySemanticMaintenanceWorkResponse`, `CancelSemanticMaintenanceWorkRequest`,
  `CancelSemanticMaintenanceWorkResponse`, `AnalyzeSemanticDirtyWorkRequest`,
  `AnalyzeSemanticDirtyWorkResponse`, `ProcessSemanticDirtyWorkRequest`,
  `ProcessSemanticDirtyWorkResponse`, `BackfillSemanticRuleRequest`,
  `BackfillSemanticRuleResponse`, `BackfillSkipped`, `BackfillFailure`
- enums: `SemanticProviderBudgetScopeState`,
  `SemanticProviderBudgetDenialReason`, `SemanticProviderBudgetAttemptState`,
  `SemanticProviderBudgetOutcomeCategory`

## `mycel/admin/v1/semantic_migration.proto`

Replacement: `AdminRetrievalStorageService` inspection/planning. Destructive
migration remains unavailable.

- service `mycel.admin.v1.AdminSemanticMigrationService`
  - `AdminSemanticMigrationService/MigrateLegacyEmbeddings`
- messages: `MigrateLegacyEmbeddingsRequest`,
  `MigrateLegacyEmbeddingsResponse`

## `mycel/admin/v1/lexical_maintenance.proto`

Replacement: `AdminRetrievalMaintenanceService`.

- service `mycel.admin.v1.AdminLexicalMaintenanceService`
  - `AdminLexicalMaintenanceService/GetLexicalMaintenanceStatus`
  - `AdminLexicalMaintenanceService/RebuildLexicalIndex`
- messages: `GetLexicalMaintenanceStatusRequest`,
  `GetLexicalMaintenanceStatusResponse`, `RebuildLexicalIndexRequest`,
  `RebuildLexicalIndexResponse`
- enum `LexicalRebuildState`

## `mycel/admin/v1/intelligence_access.proto`

Replacement: `AdminInferenceProfileService`, `AdminInferenceCredentialService`,
`AdminInferenceAuthorizationService`, `AdminInferenceBudgetService`, and
`AdminInferenceAttemptService`.

- services and RPCs:
  - `AdminIntelligenceAccessProfileService`: `CreateIntelligenceProfile`,
    `ListIntelligenceProfiles`, `GetIntelligenceProfile`,
    `SetIntelligenceProfileEnabled`, `DeleteIntelligenceProfile`
  - `AdminIntelligenceAccessCredentialService`: `CreateCredential`,
    `ListCredentials`, `SetCredentialStatus`, `RotateCredential`,
    `DeleteCredential`
  - `AdminIntelligenceAccessGrantService`: `CreateCredentialGrant`,
    `ListCredentialGrants`, `ExpireCredentialGrant`, `DeleteCredentialGrant`
  - `AdminIntelligenceAccessPolicyService`: `CreateAccessPolicy`,
    `ListAccessPolicies`, `ExpireAccessPolicy`, `DeleteAccessPolicy`,
    `GetPolicyDecision`
  - `AdminIntelligenceAccessUsageService`: `ListUsageEvents`, `SummarizeUsage`
- messages: `AdminIntelligenceAccessProfileServiceCreateIntelligenceProfileRequest`,
  `AdminIntelligenceAccessProfileServiceCreateIntelligenceProfileResponse`,
  `AdminIntelligenceAccessProfileServiceListIntelligenceProfilesRequest`,
  `AdminIntelligenceAccessProfileServiceListIntelligenceProfilesResponse`,
  `AdminIntelligenceAccessProfileServiceGetIntelligenceProfileRequest`,
  `AdminIntelligenceAccessProfileServiceGetIntelligenceProfileResponse`,
  `AdminIntelligenceAccessProfileServiceSetIntelligenceProfileEnabledRequest`,
  `AdminIntelligenceAccessProfileServiceSetIntelligenceProfileEnabledResponse`,
  `AdminIntelligenceAccessProfileServiceDeleteIntelligenceProfileRequest`,
  `AdminIntelligenceAccessProfileServiceDeleteIntelligenceProfileResponse`,
  `AdminIntelligenceAccessCredentialServiceCreateCredentialRequest`,
  `AdminIntelligenceAccessCredentialServiceCreateCredentialResponse`,
  `AdminIntelligenceAccessCredentialServiceListCredentialsRequest`,
  `AdminIntelligenceAccessCredentialServiceListCredentialsResponse`,
  `AdminIntelligenceAccessCredentialServiceSetCredentialStatusRequest`,
  `AdminIntelligenceAccessCredentialServiceSetCredentialStatusResponse`,
  `AdminIntelligenceAccessCredentialServiceRotateCredentialRequest`,
  `AdminIntelligenceAccessCredentialServiceRotateCredentialResponse`,
  `AdminIntelligenceAccessCredentialServiceDeleteCredentialRequest`,
  `AdminIntelligenceAccessCredentialServiceDeleteCredentialResponse`,
  `AdminIntelligenceAccessGrantServiceCreateCredentialGrantRequest`,
  `AdminIntelligenceAccessGrantServiceCreateCredentialGrantResponse`,
  `AdminIntelligenceAccessGrantServiceListCredentialGrantsRequest`,
  `AdminIntelligenceAccessGrantServiceListCredentialGrantsResponse`,
  `AdminIntelligenceAccessGrantServiceExpireCredentialGrantRequest`,
  `AdminIntelligenceAccessGrantServiceExpireCredentialGrantResponse`,
  `AdminIntelligenceAccessGrantServiceDeleteCredentialGrantRequest`,
  `AdminIntelligenceAccessGrantServiceDeleteCredentialGrantResponse`,
  `AdminIntelligenceAccessPolicyServiceCreateAccessPolicyRequest`,
  `AdminIntelligenceAccessPolicyServiceCreateAccessPolicyResponse`,
  `AdminIntelligenceAccessPolicyServiceListAccessPoliciesRequest`,
  `AdminIntelligenceAccessPolicyServiceListAccessPoliciesResponse`,
  `AdminIntelligenceAccessPolicyServiceExpireAccessPolicyRequest`,
  `AdminIntelligenceAccessPolicyServiceExpireAccessPolicyResponse`,
  `AdminIntelligenceAccessPolicyServiceDeleteAccessPolicyRequest`,
  `AdminIntelligenceAccessPolicyServiceDeleteAccessPolicyResponse`,
  `AdminIntelligenceAccessPolicyServiceGetPolicyDecisionRequest`,
  `AdminIntelligenceAccessPolicyServiceGetPolicyDecisionResponse`,
  `AdminIntelligenceAccessUsageServiceListUsageEventsRequest`,
  `AdminIntelligenceAccessUsageServiceListUsageEventsResponse`,
  `AdminIntelligenceAccessUsageServiceSummarizeUsageRequest`,
  `AdminIntelligenceAccessUsageServiceSummarizeUsageResponse`,
  `IntelligenceSecret`, `IntelligenceCredential`, `IntelligenceProfile`,
  `IntelligenceCredentialGrant`, `IntelligenceAccessPolicy`,
  `IntelligenceAccessPolicyDecision`, `IntelligenceAccessUsageEvent`, and
  `IntelligenceAccessUsageSummary`

## `mycel/common/v1/intelligence_access.proto`

Replacement: generic inference-control contracts.

- message `mycel.common.v1.IntelligenceAccessScope`
- enums `IntelligenceAccessUsageMode`, `IntelligenceAccessCredentialOwnerType`,
  `IntelligenceAccessCredentialAuthType`, `IntelligenceAccessCredentialStatus`,
  `IntelligenceAccessPolicyAction`, `IntelligenceAccessPolicyDecisionAction`,
  `IntelligenceAccessGrantState`, `IntelligenceAccessPolicyState`, and
  `IntelligenceAccessUsageStatus`

## Removed fields from retained messages

- `mycel.client.v1.CreateDomainRequest.semantic_mode` — field 7, reserved with
  its name in `domain.proto`
- `mycel.client.v1.Domain.semantic_mode` — field 14, reserved with its name in
  `domain.proto`
- enum `mycel.client.v1.DomainSemanticMode`
