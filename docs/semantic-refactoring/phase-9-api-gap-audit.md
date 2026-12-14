# Phase 9 shared query and retrieval API gap audit

Status: Accepted for the Phase 9 public-contract tranche

Authority: MycelDB Technical Design Baseline 2.1, ADR-SR-012, the semantic
retrieval/storage refactoring Phase 9 plan, and the approved Phase 8 exit review

## Verdict

`mycel.client.v1.QueryService` remains the public owner of structured and Mycel
GQL query execution. Phase 9 replaces its untyped GQL parameter maps, removes
the transitional semantic predicate, and adds bounded query-resource and typed
retrieval-result evidence. No new service or RPC is required.

The accepted breaking findings are archived in
[`phase-9-buf-breaking-report.md`](phase-9-buf-breaking-report.md).

## Typed parameters

`QueryParameterValue` is an exclusive union of:

- `google.protobuf.Value` for ordinary null, boolean, number, string, list, and
  object parameters;
- `TypedQueryVector` for canonical little-endian Float32 bytes with immutable
  embedding-type identity.

`ExecuteGQL`, `ExplainGQL`, and `ExecuteGQLScript` use this map value. Retrieval
query text and vectors are parameters. Index and optional immutable version IDs
are structural string literals and are never parameters.

## Accepted direct SEARCH grammar

Phase 9 implements one direct retrieval path per read statement:

```text
SEARCH <alias> USING LEXICAL INDEX '<index-id>'
  [VERSION '<version-id>'] QUERY TEXT $parameter
  [TOP $parameter] AS <hit>

SEARCH <alias> USING VECTOR INDEX '<index-id>'
  [VERSION '<version-id>'] QUERY TEXT|VECTOR $parameter
  [TOP $parameter] AS <hit>
```

The clause occurs after `MATCH` and before `WHERE`. `SCORE(hit)`, `RANK(hit)`,
and authorization-safe `EVIDENCE(hit)` are defined only for the search alias.
`TOP` bounds retrieval discovery candidates; `FETCH FIRST` bounds final output.
Without explicit ordering, retrieval rank followed by stable entity identity is
authoritative. Search Profile syntax and multi-path fusion remain Phase 10 work.

`SEMANTIC_SIMILAR` and `SemanticSearchExpr` are removed. `Expr.semantic` field
number 11 and name `semantic` are reserved. `TEXT_CONTAINS` remains a non-ranked
substring predicate.

## Resource limits

`QueryResourceLimits` carries caller-lowered ceilings for retrieval paths, term
expansion, postings/index entries, candidates, vectors, graph work, intermediate
and output rows, retained memory, workers, depth, and deadline. Omitted fields
use the strictest effective server, policy, profile, plan, transaction, and
caller limit. Zero never means unbounded and page size is never a work budget.

`QueryResourceLimitEvidence` reports resource-specific effective limits, usage,
and a stable `QueryResourceExhaustionReason`. The error registry contains a
stable reason for every accepted query input or execution resource. Mandatory
path exhaustion fails with `RESOURCE_EXHAUSTED`; time exhaustion fails with
`DEADLINE_EXCEEDED`. Partial output requires explicit policy.

## Results and diagnostics

`QueryValue` adds typed score, rank, and retrieval-evidence branches.
`QueryRetrievalEvidence` reuses the authorization-safe vector and lexical
contracts and never returns query text, raw vectors, unrestricted corpus
statistics, unauthorized identities, local paths, or physical offsets.

Diagnostics add:

- GQL retrieval-extension and planner/resource-policy versions;
- resolved resource-limit evidence;
- execution preconditions and read-write executability;
- aggregate, redacted daemon-local plan-cache counters.

Explain remains side-effect-free and performs no graph, posting, vector,
provider, mutation, or budget-reservation work.

## Transaction contract

Pure graph queries retain bounded read-your-writes behavior. Every retrieval-
bearing GQL or structured operation is rejected in a read-write transaction,
even with an empty overlay, before index/provider/budget access or mutation.
Explain may return the plan and a failed read-only execution precondition.

## Compatibility

The server compatibility handshake advances the GQL retrieval-extension and
planner/resource-policy versions when the daemon implementation becomes
available. Clients must fail closed and hide the new query actions on version
mismatch.

## Validation

The semantic-refactoring contract checker asserts typed parameter maps, typed
vectors, caller-lowered limits, typed result values, diagnostics, stable resource
reasons, removal/reservation of the semantic predicate, and retained redaction
boundaries.

Run:

```text
make format
make test
make breaking BREAKING_AGAINST='.git#branch=refactor_retrieval_phase8'
git diff --check
```

The breaking command is expected to report only the findings archived above.
