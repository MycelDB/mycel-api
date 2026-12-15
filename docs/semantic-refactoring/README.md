# Semantic refactoring API contracts

These machine-readable artifacts freeze the public contract direction accepted by
MycelDB Technical Design Baseline 2.0. They combine executable target goldens
with the active Phase 2 common revision, compatibility, operation and error
contracts, the active Phase 3 schema/catalog/inference contracts, the Phase 4
embedding-set and derived-data contracts, and the Phase 5 index, exact-vector
retrieval, policy/evidence and retrieval-maintenance contracts. The
[`phase-6-api-gap-audit.md`](phase-6-api-gap-audit.md) records which approximate
vector contracts are already sufficient and the one additive HNSW construction
configuration required before Phase 6 daemon enablement. The
[`phase-7-api-gap-audit.md`](phase-7-api-gap-audit.md) records the additive typed
lexical expression, ranking and immutable index-configuration contract. The
[`phase-8-api-gap-audit.md`](phase-8-api-gap-audit.md) adds the typed lexical
execute/explain branch, bounded coverage fields and authorization-safe result
evidence to the existing retrieval service. The
[`phase-9-api-gap-audit.md`](phase-9-api-gap-audit.md) replaces untyped GQL
parameters, removes the transitional semantic predicate, and adds typed query
retrieval values, resource limits and diagnostics. The
[`phase-10-api-gap-audit.md`](phase-10-api-gap-audit.md) adds versioned Search
Profiles, composed retrieval, graph roles, projection, weighted RRF and bounded
path evidence. The
[`phase-11-api-gap-audit.md`](phase-11-api-gap-audit.md) fills the reserved
retrieval-storage inspection, digest-bound planning, guarded apply and operation
contract. The [`phase-12-api-removal-audit.md`](phase-12-api-removal-audit.md)
records the intentional removal of qualified semantic/search/intelligence-access
compatibility services and the permanent `api/proto/REMOVED_SYMBOLS.md` ledger.

- `target-api-services.json` fixes target package/service names, owning phase,
  required operation names and common contracts.
- `operation-rpc-map.json` fixes the exact proto file, RPC/request/response name,
  streaming shape, pagination, idempotency and capability for every operation.
  It also assigns authenticated compatibility discovery to
  `mycel.common.v1.AuthService.GetServerCompatibility`. The file is generated
  deterministically by `scripts/generate-semantic-operation-map.py`.
- `descriptor-shape-contract.json` freezes v1 package placement, authoritative-ID
  rules, composite `DomainRevision`, read selectors, per-path revision evidence,
  exclusive text/typed-vector inputs, pagination bindings and forbidden target
  symbol prefixes.
- `capability-registry.json` fixes target capability families, scopes and
  implications. Target capabilities never use `semantic.*`.
- `error-reason-registry.json` fixes the `myceldb.io` error domain, stable reason,
  intended gRPC code, retry disposition and typed-detail family.
- `client-operability-contract.json` fixes compatibility discovery, common
  operation/watch semantics, resource introspection and sensitive-input policy.
- `phase-6-api-gap-audit.md` freezes the Phase 6 additive-contract verdict and
  rejects ANN-specific services, coverage policies, physical graph exposure and
  unbounded caller-controlled search effort.
- `phase-7-api-gap-audit.md` freezes typed TERM/AND/OR/NOT/PHRASE/FIELD/KEYWORD
  expression structure, BM25/BM25F ranking configuration, stable lexical field
  identities and immutable lexical index membership/configuration.
- `phase-8-api-gap-audit.md` freezes typed lexical execute/explain, explicit
  eligible-universe semantics, bounded catch-up/fallback fields and redacted
  lexical result evidence.
- `phase-9-api-gap-audit.md` freezes typed scalar/structured/vector GQL
  parameters, direct structural `SEARCH`, typed score/rank/evidence values,
  caller-lowered query limits, resource-specific failures, and side-effect-free
  Explain behavior.
- `phase-9-buf-breaking-report.md` archives the explicitly approved QueryService
  parameter-map and `SemanticSearchExpr` compatibility findings.
- `phase-10-api-gap-audit.md` freezes the Search Profile lifecycle and validation
  plan, composed lexical/vector paths, graph roles, common projection, weighted
  reciprocal-rank fusion, typed runtime parameters and redacted provenance.
- `phase-10-buf-breaking-report.md` records the additive Phase 10 Buf review with
  no breaking findings against the Phase 9 branch.
- `phase-11-api-gap-audit.md` freezes classified retrieval-storage inventory,
  digest-bound plans, typed consequences and confirmation/backup/quiescence
  safeguards.
- `phase-11-buf-breaking-report.md` records the additive Phase 11 Buf review with
  no breaking findings against the Phase 10 branch.
- `phase-12-api-removal-audit.md` records the qualified replacement matrix,
  removed files/services, retained-message reservations and persisted-format
  boundary.
- `phase-12-buf-breaking-report.md` archives the expected intentional deletion
  findings against the Phase 11 branch.
- `api/proto/REMOVED_SYMBOLS.md` is the permanent no-reuse ledger for deleted
  top-level declarations.
- `testdata/phase13_sdk_interoperability_v1.json` freezes opaque retrieval and
  maintenance cursor bytes, storage inventory/plan/confirmation evidence, and a
  binary `google.rpc.Status` expected-error envelope for coordinated Go/Rust
  preservation and decoding tests without message-text parsing.

Run `make test` to validate these files along with Buf lint and formatting. Run
`make generate-semantic-operation-map` after an intentional mapping change.
Changes to service ownership, a stable capability/error name, retry semantics or
security/redaction behavior require review against the design baseline. Phase 3
credentials remain write-only, versioned resources expose exact dependency
fingerprints, and retirement/deletion uses the common operation envelope.
Inference price definitions are immutable catalog versions bound to exact
capability versions; attempts expose only the pinned price-version identity and
integer reserved/charged cost evidence. Phase 5 exposes exact Float32 query
vectors only as little-endian bytes, keeps freshness/coverage/accuracy/partial
policies independent, reports per-path revisions without collapsing evidence,
and originally left composed and Search Profile retrieval unadvertised until
Phase 10. Phase 8 adds lexical execution to `RetrievalSpec` while preserving
snapshot-complete, security-population and bounded-fallback contracts. Phase 9
moves GQL retrieval to typed parameters and structural `SEARCH`; the explicitly
approved breaks are limited to the archived Buf report. Phase 10 advertises the
previously planned Search Profile service and composed/profile execution only
with their accepted typed, bounded and redacted contracts. Phase 11 advertises
retrieval-storage operations only with read-only inspection, complete inventory
binding, explicit confirmation and fail-closed destructive safeguards. Phase 12
removes the old semantic/search/intelligence-access descriptors and reserves
removed fields in retained messages; it does not authorize persisted-format
archive, reset or destructive cutover. Protobuf field numbers and file
decomposition remain implementation details until the owning API tranche.
