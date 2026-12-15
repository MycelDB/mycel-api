# Phase 8 API gap audit

Status: Accepted for the Phase 8 typed lexical retrieval contract tranche

Authority: MycelDB Technical Design Baseline 2.1, ADR-SR-006,
ADR-SR-007, ADR-SR-009, ADR-SR-010, the semantic retrieval/storage
refactoring Phase 8 plan, and the approved Phase 7 exit review

## Verdict

The existing `mycel.client.v1.RetrievalService` remains the sole owner of direct
typed retrieval execution and explanation. Phase 8 adds a lexical branch to the
existing `RetrievalSpec`; it does not add a lexical-only service or RPC.

The additive contract includes:

- `LexicalPopulationSelector` bound to an immutable index version, optional
  stable projection identities, and an explicit eligible entity universe;
- `LexicalRetrievalSpec` using the Phase 7 structured expression and ranking
  messages;
- `LexicalRetrievalEvidence` identifying the stable logical document,
  projection, index version, generation, ranking algorithm, and matched stable
  field identities without returning raw terms or source text;
- lexical catch-up and exhaustive-fallback coverage budget fields;
- lexical per-path and execution work evidence;
- lexical physical-plan operator identities for side-effect-free Explain.

Existing execute/explain capabilities, revision evidence, structured error
details, pagination binding, and service ownership remain sufficient.

## Request contract

`RetrievalSpec.lexical` uses `LexicalRetrievalSpec` with:

- one structured `mycel.common.v1.LexicalExpression`;
- one `LexicalPopulationSelector`;
- one query-time `LexicalRankingConfiguration`;
- a bounded result limit and optional minimum score;
- the existing independent freshness, coverage, accuracy, partial-result, and
  coverage-budget policy.

The population selector requires `index_id` and `index_version_id`.
`projection_ids` uses immutable projection identities rather than display paths.
`eligible_entities`, when non-empty, is the graph-first eligible universe. When
it is empty, the server resolves the complete currently authorized population
for the selected index and data snapshot. NOT is always evaluated relative to
that resolved universe.

The request does not accept a query string, mutable analyzer alias, display field
path, physical segment identity, or caller-controlled unbounded work parameter.

## Coverage contract

The common coverage budget adds caller-lowered ceilings for:

- query-local lexical documents;
- lexical source bytes analyzed;
- exhaustive lexical fallback documents.

Server defaults remain 10,000 query-local documents, 64 MiB source bytes, and
50,000 fallback documents. Hard ceilings remain 50,000 documents, 256 MiB, and
200,000 fallback documents. Existing pending-revision, retained-memory, and wait
limits apply simultaneously.

`INDEX_ONLY` never performs query-local source analysis or exhaustive fallback.
`WAIT_FOR_INDEX` waits only for a compatible secure contiguous view.
`SNAPSHOT_COMPLETE` proves complete coverage using compatible base, retained
searchable delta, bounded wait, bounded query-local analysis, or bounded
currently authorized exhaustive fallback. It never silently returns an
`INDEX_ONLY` subset.

Mixed/fine-grained ACL execution may enumerate authorized sources first and
build query-local authorized statistics within all limits. Searching shared
mixed statistics and filtering results afterward is forbidden. Partial mixed-ACL
fallback remains unsupported.

## Result and evidence contract

`RetrievalResult.lexical_evidence` reports:

- stable logical lexical document identity;
- stable projection identity;
- logical index, immutable index version, and replica-local generation identity;
- resolved BM25 or BM25F algorithm;
- matched stable lexical field identities.

It never reports query text, normalized terms, source values, unrestricted
population sizes, corpus statistics, local paths, posting offsets, segment IDs,
or analyzer internals.

Common per-path evidence continues to report base, contiguous searchable,
durable, visible/statistics revisions, fallback, outstanding work, partial, and
truncation state. Lexical additions report only authorized query-local documents,
source bytes, and fallback documents actually processed.

## Explain contract

`ExplainRetrieval` accepts the same lexical specification and may report these
bounded operator kinds:

- lexical term and dictionary scan;
- posting intersection, union, and difference;
- phrase match;
- lexical score;
- lexical delta scan;
- existing candidate filter and Top-K.

Explain returns the resolved lexical ranking configuration and remains
side-effect-free. It performs no source analysis, provider invocation, index
mutation, or serving-pointer change.

## Compatibility and migration

This tranche is additive in the existing v1 packages. Vector requests and
responses retain their field numbers and semantics. Composed, hybrid, Search
Profile, GQL `SEARCH`, shared Phase 9 planning, and Phase 10 fusion remain
absent.

The daemon must make the native lexical read view functional before enabling
serving cutover. The legacy `SearchService` is then translated into the same
logical request and execution owner. Old lexical index writes stop only after a
qualified serving-pointer cutover; rollback remains available through Phase 8.

## Validation

The semantic-refactoring contract checker asserts:

- the lexical `RetrievalSpec` branch and request shape;
- stable index, projection, eligible-universe, document, and field identities;
- lexical coverage budget and work-evidence fields;
- absence of raw terms and public physical storage fields;
- lexical Explain operator and resolved-ranking fields;
- continued absence of composed, hybrid, Search Profile, and GQL execution.

Run:

```text
make format
make test
git diff --check
```
