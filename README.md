# Mycel API

Language-independent protobuf and gRPC contract for MycelDB.

This repository is the source of truth for the public MycelDB daemon API surface. It defines the protobuf packages, messages, enums, and gRPC services used by the daemon, consoles, SDKs, and applications. It intentionally contains no daemon implementation code, SDK convenience helpers, or committed generated language bindings.

## API packages

The protobuf definitions live under `api/proto/` and are grouped by audience:

| Package | Purpose | Examples |
| --- | --- | --- |
| `mycel.common.v1` | Shared primitives used by both admin and client APIs. | Authentication, access/capability concepts, inference metadata. |
| `mycel.client.v1` | Application-facing APIs for graph users and client SDKs. | Spaces, sessions, transactions, graph operations, queries, blobs, schema, metadata catalogs, lexical search, semantic search, import/export, automation, graph-change streaming. |
| `mycel.admin.v1` | Operator and administrative APIs. | Principals, role/capability grants, spaces/domains, cluster state, backups, usage accounting/admission, inference catalog, lexical/semantic maintenance, activity/audit APIs. |

All current public API packages are versioned as `v1`. Package version is the compatibility boundary.

## Repository boundaries

This repo **does** contain:

- `.proto` source files for public MycelDB APIs.
- Buf configuration for linting and breaking-change checks.
- Documentation for API evolution, gRPC conventions, and public metric semantics.

This repo **does not** contain:

- MycelDB daemon/server implementation.
- Generated Go, Rust, TypeScript, Java, Python, or other bindings.
- SDK-level helper APIs or ergonomic wrappers.
- Product-specific client logic.

Generated code belongs in downstream consumers:

- `mycel` generates the Go server/client stubs it needs for the daemon and CLI.
- `mycel-go-sdk` generates the Go client stubs it needs for SDK helpers.
- `mycel-rust-sdk` generates Rust client stubs during Cargo builds.
- `mycel-console` and future tools should generate or consume bindings from `api/proto/` rather than committing generated output here.

The proto files avoid language-specific generation options such as Go `go_package`; consumers provide those mappings in their own generation configuration.

## gRPC conventions

MycelDB APIs use protobuf `proto3` service definitions exposed over gRPC.

### Authentication

Authentication is unified through `mycel.common.v1.AuthService`, which issues short-lived access tokens and durable refresh sessions for all principals.

Authenticated RPCs should receive the access token as gRPC metadata:

```text
authorization: Bearer <access-token>
```

Administrative authorization is modeled through `mycel.admin.v1.AdminPrincipalService` role bindings and capability grants, not through separate admin/operator/user auth services.

### Errors

Implementations should use canonical gRPC status codes consistently:

| Status | Typical meaning |
| --- | --- |
| `INVALID_ARGUMENT` | The request shape or field values are invalid. |
| `UNAUTHENTICATED` | Authentication is missing, expired, or invalid. |
| `PERMISSION_DENIED` | The principal is authenticated but lacks required capability. |
| `NOT_FOUND` | The requested space, domain, session, transaction, graph object, blob, or other resource does not exist. |
| `ALREADY_EXISTS` | Creation conflicts with an existing resource or unique constraint. |
| `FAILED_PRECONDITION` | The resource exists but is not in a state that allows the operation. |
| `ABORTED` | A transaction or optimistic concurrency operation conflicted. |
| `RESOURCE_EXHAUSTED` | A quota, limit, or capacity constraint was reached. |
| `UNAVAILABLE` | The daemon or dependent service is temporarily unavailable. |
| `INTERNAL` | An unexpected server-side failure occurred. |

Clients should not parse human-readable error strings for control flow. Use gRPC status codes and any structured error details exposed by the implementation.

### Application readiness

`AdminClusterService.GetClusterHealth` can return `application_readiness` to an
authenticated caller with `cluster.read`. It describes the responding daemon's
ability to serve or route its full core graph workload: `ready`, `degraded`
(known blocker), or `unknown` (insufficient evidence). Blocking groups can
include a graph partition ID, a known Raft leader, intended replica placement,
and the age of the latest applicable probe. A failed probe does not establish
quorum loss, and placement does not establish replica reachability.

The field is additive. If it is absent, the caller lacks access or the daemon
does not provide this signal; clients must not treat absence as ready. The
existing health and readiness fields keep their previous meaning. This signal
is not proof that stopping another voter is safe.

### Revision-fenced graph commits

Graph and query read responses may include an opaque `ReadMetadata.revision_witness`.
Clients that derive delayed write content from those reads can pass one or more
witnesses in `CommitTransactionRequest.revision_witnesses`. The daemon validates
the complete read set atomically at the graph commit boundary. Entity reads
fence node/edge revisions; query predicate reads fence the committed domain
revision; authenticated reads also fence the authorization and visibility
revisions governing the principal's scope. If any declared dependency changed, the commit returns `ABORTED` with
`ErrorInfo.reason` `GRAPH_REVISION_FENCE_CONFLICT` and applies no mutation.
Clients must re-read and regenerate derived output rather than retrying stale
content. Witnesses are authenticated opaque values derived from the daemon's
cluster-stable secret; they must not be logged or decoded by clients.

### IDs and names

Resource IDs are opaque unless a field comment says otherwise. Clients should store and round-trip IDs exactly as returned by the API and should not infer meaning from their format.

### Pagination and limits

List/search RPCs should expose bounded result sets and cursor-style continuation where needed. Clients should treat cursors as opaque values and should not assume cursor stability across unrelated queries.

### Usage metric identifiers

Admin usage APIs expose metric identifiers as strings so the metric catalog can
be extended without changing protobuf shapes. Metric names and formulas are still
public API semantics; see [Admin usage metric names](docs/admin-usage-metrics.md)
for the current quota-safe graph/blob metrics, including `graph.logical_bytes`,
and the distinction between logical quota-safe metrics and diagnostic physical
observations.

### Bounded predicate negation

The structured query contract adds a recursive `NotExpr` on opt-in methods.
See [bounded predicate negation](docs/bounded-predicate-negation.md) for
capability discovery, candidate bounds, and fail-closed client behavior when
an older daemon does not implement the feature.

### Channel-specific search queries

`mycel.client.v1.SearchRequest` carries query text only inside the enabled
retrieval channel options. `lexical.query` contains lexical query-language
syntax, while `semantic.query` contains natural-language text to embed. Lexical
mode requires `lexical.query`; hybrid mode requires a non-empty query for each
weighted or otherwise required channel. The former top-level field 4 is reserved
and is not used as fallback input.

### Semantic projection consistency

Hybrid search is strict by default: semantic retrieval fails when the current
projection cannot be certified ready. Callers may set
`SearchRequest.semantic_consistency` to request read-your-writes,
bounded-stale last-good projection serving, or best-effort semantic retrieval
that skips the semantic channel when it is unavailable. Consistency bounds
control retrieval freshness only; authorization, space/domain authority,
visibility, deletion, and policy enforcement remain strict. Search responses
include per-channel usage and freshness diagnostics when available.

### Typed semantic trigger events

`mycel.admin.v1.SemanticTriggerPolicy.events` is an enum-only representation
for the closed set of semantic graph-change triggers. Trigger values are treated
as a set, and an omitted set defaults to `CHANGED`. `UNSPECIFIED` and unknown
numeric values are invalid when explicitly supplied.

The earlier string-valued `events` contract and transitional `event_types`
field are not supported. Clients must regenerate their bindings and send typed
`events`; implementations do not accept or project legacy trigger strings.

### Vector-store catalog identity

`mycel.admin.v1.VectorStore.vector_store_id` is the immutable authoritative
identity and durable foreign-reference target. `key` is the stable machine key;
`name` is the renameable operator-facing display label. Both key and name are
required and unique within the system catalog after removing surrounding Unicode
whitespace and applying the Unicode default lowercase mapping. Keys are stored in
normalized form; names preserve their trimmed spelling.

A package definition with an ID updates that UUID. For package compatibility, a
definition without an ID may update the single existing store with the same
normalized key, but ambiguous lookup fails closed. New uniqueness collisions use
`ALREADY_EXISTS`; ambiguous legacy catalogs use `FAILED_PRECONDITION`. Both carry
a sanitized `mycel.admin.v1.VectorStoreCatalogConflict` status detail. Blank
values use `INVALID_ARGUMENT`.

Legacy ambiguous catalogs remain listable for diagnosis and UUID-directed
remediation. Restores reject blank or ambiguous catalogs. Implementations and
clients must never silently rename, merge, replace, delete, or arbitrarily select
a store to resolve a collision. Display names are not foreign keys, so renaming a
store does not affect UUID-backed semantic rules.

### Daemon-owned semantic provider budgets

`mycel.admin.v1.SemanticEmbeddingBinding.provider_budget` declares operator
limits for provider-backed semantic work. The daemon owns the resulting budget
scope, pins it to the resolved route, and reserves every provider attempt;
clients cannot create scopes or reserve/release capacity directly.

`AdminSemanticMaintenanceService` exposes authenticated capability discovery and
read-only scope and append-only attempt-transition evidence so operators can
fail closed before resolving a live credential and reconcile requests, retries,
tokens, duration, cost, and ambiguous outcomes afterward. Event pagination is
bounded, ascending, and fixed to a snapshot high-water mark using opaque,
filter-bound cursors. A reported history gap is not complete reconciliation.

### Transaction commit idempotency

`mycel.client.v1.CommitTransactionRequest.idempotency_key` provides durable
retry safety for ambiguous graph commit responses. The key is scoped by the
authenticated principal plus the explicit `space_id` and `domain_id`. Clients
must persist the transaction ID, scope, and key until the commit is reconciled.
A successful replay returns the original `TransactionCommit` and sets
`CommitTransactionResponse.idempotent_replay`; it does not advance the graph
revision or emit duplicate downstream work. Reusing a retained key for a
different canonical mutation fails with `ALREADY_EXISTS`.

`TransactionCommit.idempotency_expire_time` is the authoritative retention
boundary. After it passes, the key may be reused for a new commit. Keys are
opaque non-secret values of at most 128 UTF-8 bytes. Application-generated
stable node and edge IDs make individual entity writes naturally retryable;
transaction idempotency complements those IDs by deduplicating the complete
multi-effect commit.

`TransactionService.GetCommitOutcome` checks the original transaction ID, key,
space and domain without replaying `CommitTransaction` or using the transaction
home. It requires the original authenticated principal and current domain and
graph read access. In Raft mode the lookup checks quorum; a node that cannot
serve the request returns an RPC error, not a decision about the write.

- `COMMITTED` contains the exact original `TransactionCommit`.
- `UNKNOWN` carries no commit. A missing, expired or mismatched record does not
  prove that the write failed and is not a cue to replay it.

The lookup does not finalize transaction state, deliver change events or extend
idempotency retention. This method is additive: clients must handle daemons
that return `UNIMPLEMENTED` without assuming any commit outcome.

`BeginTransactionRequest.operation_id` remains correlation metadata only. It is
not an idempotency key or replay-protection mechanism.

### Streaming

Streaming RPCs must document:

- Whether the stream is server-streaming, client-streaming, or bidirectional.
- The meaning of initial checkpoint messages, live event messages, heartbeats, and gap messages.
- How clients should resume after reconnecting.
- Whether stream events are best-effort, at-least-once, or exactly-once.

## Compatibility and evolution

API stability matters more in this repository than in an implementation repository. Treat every committed protobuf definition as a public contract.

Compatible changes within a `v1` package include:

- Adding a new field with a new field number.
- Adding a new message, enum, service, or RPC.
- Adding a new enum value when clients are expected to handle unknown values.
- Marking a field, enum value, service, or RPC as deprecated before a later package-version migration.
- Clarifying comments without changing behavior.

Breaking changes include:

- Removing or renaming a field, message, enum, enum value, service, RPC, or package.
- Reusing a field number or changing a field type incompatibly.
- Moving a type between packages.
- Changing request/response cardinality, such as unary to streaming or streaming to unary.
- Changing semantics in a way existing clients cannot safely tolerate.

When a field is removed in a future breaking package version, reserve both the field number and name in the old message shape to prevent accidental reuse:

```proto
message Example {
  reserved 3;
  reserved "old_field";
}
```

Substantial breaking changes should normally happen in a new package version, for example `mycel.client.v2`, with migration notes.

## Authoring protobuf changes

When changing `.proto` files:

- Keep `// SPDX-License-Identifier: Apache-2.0` at the top of each file.
- Use package names under `mycel.common.v1`, `mycel.client.v1`, or `mycel.admin.v1` unless introducing a deliberate new version or API area.
- Prefer explicit request and response messages for every RPC, even when the current request or response is empty.
- Add comments for public services, RPCs, messages, fields, and enum values when behavior is not obvious from the name.
- Do not reuse field numbers.
- Do not commit generated bindings.
- Do not add language-specific generation options to these proto files.
- Prefer additive evolution and deprecation over removal.
- Document streaming, pagination, authorization, and concurrency semantics at the service or field level when they are part of the contract.

## Validate the contract

Install [Buf](https://buf.build/) or run it through your preferred toolchain, then validate:

```sh
make test
```

`make test` runs protobuf linting and verifies that proto files are already formatted. To rewrite proto files in place, run:

```sh
make format
```

Before merging changes that may affect compatibility, also run a breaking-change check against the appropriate baseline:

```sh
make breaking BREAKING_AGAINST=<baseline>
```

The baseline may be a previous release tag, a remote branch, a Buf Schema Registry module reference, or another agreed contract source.

## Consuming the API

Downstream projects should pin this repository by tag, commit, or registry reference, then generate bindings in their own build system.

Examples:

- Go consumers can use Buf or `protoc` with `protoc-gen-go` and `protoc-gen-go-grpc` in the consuming repository.
- Rust consumers can use `tonic-build` from `build.rs`.
- TypeScript/JavaScript consumers can use their preferred protobuf/gRPC generator in the consuming repository.

Keep generated output out of this repository. If generated output is committed anywhere, it should be committed in the consuming project that owns its language-specific build and release lifecycle.

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for API compatibility rules, protobuf authoring expectations, and the pull request checklist. See [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) for community standards and [`CHANGELOG.md`](CHANGELOG.md) for release notes.

## Security

Please report suspected vulnerabilities privately through GitHub Security Advisories / private vulnerability reporting. See [`SECURITY.md`](SECURITY.md).

## License

Licensed under the Apache License, Version 2.0. See [`LICENSE`](LICENSE).
