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
lexical expression, ranking and immutable index-configuration contract while
keeping lexical retrieval execution deferred to Phase 8. Later-phase target
services and retrieval variants remain planning goldens until their owning
protobuf tranche lands.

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
  identities and immutable lexical index membership/configuration without
  advertising the Phase 8 execution branch early.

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
and leaves lexical execution, composed and Search Profile retrieval
unadvertised until their owning phases. Phase 7 publishes reusable structured
lexical expressions and immutable configuration only; `RetrievalSpec` remains
vector-only until Phase 8. Protobuf field numbers and file decomposition remain
implementation details until the owning API tranche.
