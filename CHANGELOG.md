# Changelog

All notable changes to Mycel API should be documented in this file.

This project follows the spirit of [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Protobuf packages use explicit package versions such as `mycel.client.v1`; compatibility-affecting changes should be called out clearly even before a stable `v1.0.0` repository release.

## [Unreleased]

## [v0.27.0] - 2026-12-15

### Added

- Added common revision, read-context, operation, structured-error, catalog, derived-data, lexical, retrieval, and inference-control contracts used by the coordinated semantic retrieval and storage refactoring.
- Added managed catalog and lifecycle APIs for analyzers, embedding types and definitions, embedding sets, inference catalogs, profiles, credentials, authorizations, budgets, attempts, indexes, and Search Profiles.
- Added `RetrievalService` contracts for exact lexical, vector, composed, and Search Profile retrieval, explain evidence, graph expansion, typed policies, and opaque continuation tokens.
- Added typed QueryService retrieval clauses, bounded predicate negation, revision evidence, and transaction read-context contracts.
- Added `AdminRetrievalMaintenanceService` and `AdminRetrievalStorageService` for maintenance status and operations, read-only classified storage inspection, digest-bound planning, validated apply, and opaque confirmation evidence.
- Added retrieval-storage access capabilities and frozen semantic-refactoring operation, capability, error-reason, descriptor-shape, client-operability, and SDK interoperability contracts.

### Changed

- Consolidated lexical, semantic, and hybrid retrieval around the shared retrieval model and Search Profiles.
- Replaced legacy intelligence-access and semantic configuration surfaces with explicit managed inference, catalog, authorization, budget, embedding, index, and Search Profile resources.

### Removed

- Removed the pre-production `SearchService`, `SemanticService`, `AdminSemanticService`, `AdminSemanticMaintenanceService`, `AdminSemanticMigrationService`, `AdminLexicalMaintenanceService`, and legacy intelligence-access services and messages.
- Removed legacy domain semantic-mode fields. Removed field numbers are reserved, and deleted top-level declarations are permanently recorded in `api/proto/REMOVED_SYMBOLS.md`.

### Compatibility

- This is an intentional pre-`v1.0.0` source-breaking API release. Consumers must regenerate bindings from this exact API release and migrate from removed search/semantic/intelligence-access surfaces to `RetrievalService` and the replacement admin services.
- Use coordinated v0.27 daemon and SDK releases for the replacement contracts. An API tag alone does not make the new RPCs available on an older daemon.
- ANN configuration contracts do not authorize or imply production advancement of HNSW, Vamana, IVF-Flat, or IVF-PQ implementations.

## [v0.26.1] - 2026-12-02

### Added

- Added `GetClusterHealthResponse.application_readiness` to report verified application readiness separately from process liveness (Mycel #425).
- Added `TransactionService.GetCommitOutcome`, a read-only lookup for an ambiguous idempotent graph commit. It returns the exact retained receipt when the commit is proven; `UNKNOWN` does not mean that the write failed (Mycel #427).

### Compatibility

- Both changes are additive in the existing `v1` packages. Existing clients can continue using the prior contract; regenerate bindings to use the new field and RPC, and use a daemon that implements them.
- This publishes the API contract only, not new daemon, SDK, or Console releases.

## [v0.26.0] - 2026-11-26

### Added

- Documented public admin usage metric identifiers and formulas, including `graph.logical_bytes`: the UTF-8 byte total of scalar values in committed graph node payloads. It is quota-safe but is not eligible for hard-limit enforcement (#75).

### Compatibility

- This is an additive contract documentation release. Protobuf packages, fields, enums, RPCs, and wire format are unchanged from v0.25.0. Existing SDK bindings can read the metric from a daemon that supports it; no binding regeneration is required.

## [v0.25.0] - 2026-11-24

### Changed

- Generalized repository-backed backup/restore RPCs and messages from cluster-specific names to deployment-wide names (`StartBackup`, `ListBackupSets`, `PlanRestore`, `BackupOperation`, `BackupSetSummary`, etc.) so the same contract covers standalone daemons and clustered installations.
- Added explicit `BackupDeploymentMode` metadata and deployment identifiers to backup operations, backup sets, and restore targets; standalone backups are represented as one-node repository-backed backup sets.

### Removed

- Removed the legacy daemon-local backup RPCs (`TriggerBackup`, `GetBackupStatus`, `ListBackups`, and `DeleteBackup`) so public backup operations use repository-backed backup sets only.
- Removed daemon-local backup policy scheduling/archive fields from `BackupPolicy`; the remaining policy fields define repository-backed defaults such as default repository, capture/quiesce behavior, derived subsystem policy, validation, and retention.
- Removed local filesystem backup-set inputs (`StartClusterBackup.output_dir`, `ValidateClusterBackupSet.backup_set_path`, and the ambiguous `ListClusterBackups` RPC) from the public backup contract.

### Compatibility

- This release intentionally changes the backup API relative to v0.24.0. Clients must migrate to repository-backed repositories plus `StartBackup.repository_id`, `ListBackupSets`, `GetBackupSet`, `ValidateBackupSet`, repository retention, observability, and repository-backed restore planning.
- Because the API is not yet stable, the remaining repository-only backup policy/start/validation messages use clean field numbering instead of reserving removed local-backup fields.
- Daemon-local paths may still be used by implementations as temporary scratch or restore targets, but they are no longer durable backup artifacts in the public API.

## [v0.24.0] - 2026-11-23

### Added

- Added `AdminUsageAccountingService` plus usage scope, metric, revision, status, list, batch, and health messages for read-only quota-safe space/domain usage accounting snapshots.
- Added `AdminUsageAdmissionService` plus `UsageLimit` CRUD messages for daemon-side hard write-gate configuration of quota-safe hard-limit-eligible usage metrics.
- Added usage-accounting capabilities (`CAPABILITY_USAGE_READ`, `CAPABILITY_USAGE_DIAGNOSTIC_READ`, `CAPABILITY_USAGE_RECONCILE`, `CAPABILITY_USAGE_LIMIT_MANAGE`, and `CAPABILITY_USAGE_LIMIT_OVERRIDE`) for read APIs, diagnostics, reconciliation, and future admission controls.
- Added `GetBackupObservability` plus backup metric and alert-condition messages so operators can poll credential-free backup/restore health, stale-operation, retention, and blocker signals.
- Added restored-cluster derived subsystem readiness fields to cluster readiness so operators can see post-restore rebuild requirements for lexical, graph/checkpoint, and semantic/vector-derived artifacts.
- Added repository backup retention planning/apply RPCs and plan/action messages so operators can preview and execute keep-last-successful, keep-for, and incomplete-prefix cleanup policies.
- Added per-node restore progress evidence so Kubernetes restore controller/helper status can report target PVC actions, source-fencing tokens, helper pod phase, logs, and event tails.
- Extended the cluster restore contract with explicit target cluster/node mappings, staging location, clean-target proof, source-fencing precondition evidence, and per-node/progress fields required before safe `NEW_CLUSTER_BOOTSTRAP` restore execution can be enabled.
- Added the first repository-backed production backup/restore contract foundation, including backup repository CRUD/validation, repository-backed cluster backup and backup-set catalog fields, restore planning/operation messages, credential-reference/encryption/capacity/compatibility summaries, and derived-state policy enums.
- Extended backup-set validation, compatibility, capacity, and manifest summaries so clients can display schema/version, required feature, storage format, supported restore mode, artifact count, and byte-size evidence returned by daemon validators.
- Extended quiesce participant status with active read/write counts, read allowlist profile, deadline, and admission-state fields for backup safety UX.

### Compatibility

- Coordinated API evolution for MycelDB v0.24.0. Daemon and SDK clients should be upgraded together to use repository-backed production backup/restore, backup observability, restored-derived readiness, usage accounting, and hard usage admission contracts.
- Existing protobuf package names remain `mycel.*.v1`; new admin RPCs, fields, enum values, and capabilities require regenerated client bindings.

### Validation

- `make test` and pull-request CI passed for the merged v0.24 API contract.

## [v0.23.0] - 2026-11-17

### Added

- Added request-level semantic projection consistency policies for hybrid search, including strict, read-your-writes, bounded-stale last-good snapshots, and best-effort semantic-channel skipping (#357).
- Added per-channel lexical and semantic freshness, usage, revision-lag, retryability, and degradation diagnostics to search responses.

### Changed

- Semantic freshness relaxation applies only to retrieval projections; authorization, domain authority, visibility, deletion, and policy enforcement remain strict.

### Compatibility

- This is a coordinated API evolution with the daemon and SDKs. Clients and daemons must update together; no legacy semantic-search compatibility bridge is provided.

## [v0.22.0] - 2026-11-09

### Added

- Added additive Graph Automation Reconciliation start, progress, and cancellation RPCs with sanitized durable operation state and idempotent start semantics (#311).
- Added authenticated graph read and visibility revision metadata plus opaque revision-fence witnesses for conflict-safe graph writes (#54).

### Compatibility

- The v0.22.0 contract remains additive and wire-compatible within the existing `mycel.client.v1` packages. Clients must regenerate bindings to use reconciliation and revision-fence fields and RPCs.
- Revision-fence witnesses are opaque, authenticated values; clients must not decode, log, or blindly retry them.

## [v0.21.0] - 2026-10-27

### Added

- Added direct semantic continuation tokens, typed hard-eligibility filters, authorization-safe filter diagnostics, and safe per-result generation/route provenance.
- Added Admin semantic reliability and rebuild RPCs with separately named analyzed/fresh frontiers, bounded gap/capacity diagnostics, generation/rebuild state, and work revision/generation evidence.
- Added typed, sanitized procedure-inference attempt/current-state/change-polling contracts, typed automation-run projections, procedure enable/disable barriers, and procedure/binding Intelligence Access selectors.
- Added daemon-owned semantic provider-budget policy, authenticated enforcement-capability discovery, retained-scope status/discovery, and append-only attempt-event reconciliation contracts for bounded live-provider operation.
- Defined UUID-authoritative vector-store identity, required system-catalog-unique normalized keys and display names, rename semantics, legacy remediation behavior, and structured uniqueness-conflict status details.

### Changed

- `SearchRequest` now requires query text in the enabled retrieval channel's options. The deprecated top-level `query` field was removed and reserved; lexical and semantic retrieval no longer share fallback text.
- `SemanticTriggerPolicy.events` is now the sole typed enum field for semantic graph-change triggers. The transitional `event_types` field was removed and reserved.

### Compatibility

- The Search query change is intentionally source-incompatible: clients must regenerate bindings and populate `lexical.query` and/or `semantic.query`. Legacy top-level field 4 is reserved and ignored by the protobuf contract; implementations do not use it as fallback input.
- The semantic trigger change is intentionally source- and wire-incompatible: field 1 changed from repeated strings to repeated enum values. Clients must regenerate bindings and cannot dual-write legacy trigger strings.
- Other additive `mycel.client.v1` and `mycel.admin.v1` fields and RPCs preserve existing field numbers and wire compatibility. Clients must capability-check the new RPCs before requiring SGT5 or procedure-inference observability/control proof.
- Generated Go service interfaces gain the new automation RPC methods and four Admin Semantic Maintenance provider-budget RPC methods; custom implementations must update or embed the generated unimplemented servers. Additive Rust message fields affect exhaustive struct literals while preserving protobuf wire compatibility.
- Existing `VectorStore` field numbers are unchanged. The new conflict message and enum are additive, while daemon validation now rejects blank or normalized-colliding vector-store keys and names instead of resolving them implicitly.

## [v0.20.1] - 2026-10-20

### Fixed

- Corrected `GraphTransaction`, `base_revision`, `QueryService.ExecuteQuery`, and `ImportExportService.ExportDomain` documentation to describe the implemented repeatable-read contract: read-only graph, query, and export operations remain pinned to the revision observed through the strong-read path when the transaction begins.

### Compatibility

- Documentation-only correction. Protobuf field numbers, types, services, RPCs, and wire behavior are unchanged from v0.20.0.

## [v0.20.0] - 2026-10-19

### Added

- Added durable graph transaction commit idempotency fields, including explicit scope, replay indication, the original idempotency key, and its retention expiry.
- Added graph idempotency replay, mismatch, capacity, eviction, and active-record diagnostics to cluster runtime status.

### Compatibility

- These `mycel.client.v1` and `mycel.admin.v1` additions are backward compatible; no existing fields or RPCs were removed or renumbered.

## [v0.19.0] - 2026-10-09

### Removed

- Removed the legacy `AdminSpaceService.GrantSpacePrincipal` RPC and request/response messages; space access grants are moving to identity scoped roles/capabilities while `Space.owner` remains the ownership field.

## [v0.18.0] - 2026-10-07

### Added

- Added asynchronous cluster backup operation API contracts to `mycel.admin.v1.AdminBackupService`, including start/status/cancel flow, lifecycle states, cancellation status, retry hints, and structured readiness blockers for Raft convergence.

### Removed

- Removed the synchronous `TriggerClusterBackup` API in favor of the cluster backup operation state machine.

## [v0.17.0] - 2026-09-30

### Added

- Added client space export job APIs to `mycel.client.v1.ImportExportService`, including create, status/list, download, delete, options, counts, and status messages.
- Added admin Raft snapshot and graph checkpoint status APIs, including explicit snapshot creation and graph checkpoint create/status requests.
- Added persistent graph index visibility to `mycel.admin.v1.GraphCheckpointStatus` so operators can inspect local derived index set presence, load result, fallback reason, and entry counts alongside checkpoint status.

## [v0.16.0] - 2026-09-24

### Added

- Added the graph `replace_references` operation, including reference replacement modes, targets, and operation results so clients can reconcile relationship edges in one transaction-scoped graph operation.

## [v0.15.0] - 2026-09-18

### Added

- Added dimensioned cluster readiness fields to `mycel.admin.v1.ClusterReadiness`, including process, metadata, Raft, read, and write readiness signals.

## [v0.12.0] - 2026-09-09

### Added

- Added hybrid search API seams to `mycel.client.v1.SearchService`, including `SEARCH_MODE_HYBRID`, lexical/semantic candidate options, weighted reciprocal-rank fusion options, structured metadata filters, and source diagnostics.

## [v0.11.0] - 2026-09-07

### Added

- Added lexical search API contracts: `mycel.client.v1.SearchService` for lexical search/status and `mycel.admin.v1.AdminLexicalMaintenanceService` for rebuild maintenance.

## [v0.9.0] - 2026-08-31

### Added

- First public-release baseline for the MycelDB protobuf/gRPC API contract.
- Open-source project documentation: contributing guide, security policy, code of conduct, changelog, pull request template, and issue templates.

### Changed

- Documented repository boundaries for daemon, SDK, console, and generated binding consumers.
- Documented protobuf compatibility, authoring, validation, authentication, error, pagination, and streaming conventions.

## Release notes policy

For each release, add a dated section such as:

```md
## [v0.9.0] - YYYY-MM-DD

### Added
### Changed
### Deprecated
### Removed
### Fixed
### Security
```

Include notes for public package/service/RPC/message/field changes, compatibility impact, deprecations, breaking-change checks, migration requirements, and matching daemon/SDK/console versions.
