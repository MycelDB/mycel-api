# Phase 11 managed generation and retrieval-storage API gap audit

Status: Accepted for the Phase 11 public-contract tranche

Authority: MycelDB Technical Design Baseline 2.1, ADR-SR-012/013, the Phase 11
implementation plan, and the approved Phase 10 exit review

## Verdict

Phase 11 fills the previously reserved `AdminRetrievalStorageService` contract
and adds typed storage-compatibility evidence to the common structured error.
The tranche is additive relative to Phase 10.

The existing replacement `AdminRetrievalMaintenanceService`, embedding-set,
derived-data and managed inference contracts already expose the necessary
managed generation, backfill, reconciliation, publication and operation
surfaces. Phase 11 therefore does not add a second generation service or expose
provider execution through storage APIs.

The daemon must not register `AdminRetrievalStorageService` until inspection is
read-only, inventory classification is complete, plans are digest-bound, apply
safeguards fail closed and operation lifecycle/reconnect/cancel behavior is
functional.

## Classified storage inventory

`InspectRetrievalStorage` returns a complete scope inventory classified as:

- authoritative;
- rebuildable derived; or
- ambiguous legacy.

Inventory item identities are opaque and stable. The public contract contains
logical resource/version/node and format identities, but no absolute local
path. Diagnostics contain no credentials, source/query text, prompts, provider
bodies or raw vectors. Inspection performs no repair, deletion, provider call,
index build, compaction or budget work.

The inspection carries one digest over the complete classified inventory.
Unknown or ambiguous roots can block readiness but are never automatically
reclassified or deleted.

## Storage action planning

`PlanRetrievalStorageAction` supports validation, derived rebuild,
ambiguous-legacy archival and guarded authoritative-embedding reset. A request
must present the exact digest from a current inspection. The returned bounded,
expiring plan binds:

- scope, action and base domain revision;
- complete inventory digest;
- exact selected item identities;
- typed consequences and requirements;
- plan digest and opaque confirmation token.

Clients do not construct digests or confirmation tokens. Planning performs no
mutation.

## Guarded apply

`ApplyRetrievalStorageAction` requires the exact plan ID/digest, opaque
confirmation token and idempotency key. Apply re-inspects and rejects stale
inventory or revision evidence before mutation.

Authoritative embedding reset additionally requires domain quiescence, a
server-verified backup/export identity outside development mode and explicit
acknowledgement when externally generated data cannot be regenerated. Removal
is performed through replicated logical tombstone/deletion transactions rather
than direct filesystem deletion. Rollback requires backup restore.

Apply returns a common long-running operation. Get/list/watch/cancel preserve
monotonic event sequence, resumable opaque cursor, retained terminal state,
bounded sanitized progress and the distinction between replicated logical
intent and node-local work.

## Structured failures

`MycelErrorDetail.storage_compatibility` carries only bounded classification,
plan/digest and safeguard evidence. Stable reasons include
`MIGRATION_REQUIRED`, `STORAGE_PLAN_STALE`,
`STORAGE_CONFIRMATION_REQUIRED`, `STORAGE_BACKUP_REQUIRED`,
`STORAGE_QUIESCENCE_REQUIRED` and `AUTHORITATIVE_STORAGE_CORRUPT`.

The storage detail does not expose local paths or unrestricted inventory data.
Unknown future reasons remain preservable by SDKs and clients.

## Authorization

Inspection and planning require `retrieval.storage.inspect`. Apply and cancel
require `retrieval.storage.apply`. The service does not infer authority from a
role label and does not let inspect authority mint apply authority.

## Compatibility and validation

The compatibility handshake advances only when daemon support lands. Existing
clients remain wire-compatible because this tranche is additive.

Run:

```text
make format
make test
make breaking BREAKING_AGAINST='.git#branch=refactor_retrieval_phase10'
git diff --check
```
