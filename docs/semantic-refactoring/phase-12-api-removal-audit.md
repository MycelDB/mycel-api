# Phase 12 API removal audit

Status: Approved intentional pre-production removal set

Baseline: `refactor_retrieval_phase11`

## Decision

The Phase 4–11 replacement services are registered and source-qualified. Phase
12 removes the old semantic/search/intelligence-access public contract rather
than retaining aliases or a deprecation line. The permanent top-level symbol
ledger is `api/proto/REMOVED_SYMBOLS.md`.

## Removed files and service families

- `mycel/client/v1/semantic.proto` — replaced by `RetrievalService`, embedding
  definitions, indexes and Search Profiles;
- `mycel/client/v1/search.proto` — replaced by lexical/vector/composed
  `RetrievalService` execution and Explain;
- `mycel/admin/v1/semantic.proto` — replaced by embedding definition, inference
  profile, index and Search Profile services;
- `mycel/admin/v1/semantic_maintenance.proto` — replaced by
  `AdminRetrievalMaintenanceService` and inference budget/attempt services;
- `mycel/admin/v1/semantic_migration.proto` — replaced by guarded
  `AdminRetrievalStorageService` inspection/planning. Destructive migration is
  not enabled;
- `mycel/admin/v1/lexical_maintenance.proto` — replaced by
  `AdminRetrievalMaintenanceService`;
- `mycel/admin/v1/intelligence_access.proto` and
  `mycel/common/v1/intelligence_access.proto` — replaced by inference profile,
  credential, authorization, budget, attempt and inference-control contracts.

## Retained-message breaks

- `CreateDomainRequest.semantic_mode` field 7 is removed and reserves both its
  number and name;
- `Domain.semantic_mode` field 14 is removed and reserves both its number and
  name;
- `DomainSemanticMode` is removed;
- legacy `ModelEndpoint.auth_type_values` retains field 14 and the same enum
  wire shape but now uses `InferenceCredentialAuthType`, removing its final
  dependency on the deleted common intelligence-access file.

## Boundaries

This API removal does not authorize old filesystem archive, authoritative
embedding reset, legacy Raft/WAL/snapshot record deletion, graph compatibility
field removal, or destructive cutover. Those remain governed by the Phase 11
exit boundaries and the Phase 12 persisted-format deferral.

## Enforcement

`scripts/check-semantic-refactoring-contracts.py` now fails when:

- a removed proto file reappears;
- a removed service reappears;
- any top-level `Semantic*` or `IntelligenceAccess*` declaration reappears;
- deleted domain fields are not reserved by number and name;
- the removal ledger omits a removed file or service;
- descriptor metadata claims persisted-format removal is authorized.
