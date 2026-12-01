# Semantic refactoring Phase 0 API goldens

These machine-readable artifacts freeze the public contract direction accepted by
MycelDB Technical Design Baseline 2.0 before protobuf implementation begins.
They are executable planning goldens, not generated descriptors and not active
RPCs.

- `target-api-services.json` fixes target package/service names, owning phase,
  required operation names and common contracts. An operation may extend an
  existing service RPC or become a new RPC during the owning API phase; the API
  phase must record the final operation-to-RPC mapping without changing the
  accepted service ownership silently.
- `capability-registry.json` fixes target capability families, scopes and
  implications. Target capabilities never use `semantic.*`.
- `error-reason-registry.json` fixes the `myceldb.io` error domain, stable reason,
  intended gRPC code, retry disposition and typed-detail family.
- `client-operability-contract.json` fixes compatibility discovery, common
  operation/watch semantics, resource introspection and sensitive-input policy.

Run `make test` to validate these files along with Buf lint and formatting.
Changes to service ownership, a stable capability/error name, retry semantics or
security/redaction behavior require review against the design baseline. Protobuf
field numbers and file decomposition remain implementation details until the
owning API tranche.
