# Phase 7 API gap audit

Status: Accepted for the Phase 7 additive contract tranche; execution deferral superseded by the Phase 8 contract

Authority: MycelDB Technical Design Baseline 2.1, the semantic retrieval/storage
refactoring Phase 7 plan, and the Phase 6 closure decision

## Verdict

The existing service set is sufficient for Phase 7. No new gRPC service, RPC,
capability family, error-detail family or retrieval execution branch is needed.

Phase 7 requires additive reusable lexical messages and immutable lexical index
configuration:

- structured TERM, AND, OR, NOT, PHRASE, FIELD and KEYWORD expressions;
- BM25 and BM25F ranking configuration;
- stable lexical field identities;
- stable logical lexical document projection membership;
- immutable index-time and search-time analyzer-version bindings;
- lexical index-version configuration and native lexical generation algorithm
  identity.

`mycel.client.v1.RetrievalSpec` remains vector-only. The lexical execution branch
lands in Phase 8 only after snapshot-complete lexical read views and the serving
cutover are functional.

## Existing sufficient contracts

- `AdminAnalyzerService` owns analyzer definitions and immutable versions.
- `AdminIndexService` owns logical indexes, immutable versions, security
  population binding, partitions and replica-local generation evidence.
- `RetrievalService` already owns the eventual common execute/explain surface.
- Common retrieval evidence already declares lexical access-path kind and a
  statistics revision.
- Existing index/read/manage and retrieval execute/explain capabilities remain
  sufficient; configuration is covered by index management.
- Existing structured validation, failed-precondition, resource-limit and
  corruption details remain sufficient.

## Additive contract

### Structured expressions

`mycel.common.v1.LexicalExpression` uses one `expression` oneof with these
branches:

- `term`
- `and_expression`
- `or_expression`
- `not_expression`
- `phrase`
- `field`
- `keyword`

The contract is syntax-independent. It does not expose the current legacy query
parser as the engine contract.

NOT is evaluated relative to the authorized eligible universe supplied by the
future execution request. FIELD references a stable `lexical_field_id`, never a
display path. PHRASE never crosses lexical-field boundaries. KEYWORD uses the
immutable field/analyzer normalization contract; callers cannot select an
ad-hoc case or normalization policy per request.

### Ranking

`LexicalRankingConfiguration` supports BM25 and BM25F with:

- optional `k1`, which must resolve greater than zero;
- optional `b`, which must resolve within `[0, 1]`;
- stable lexical field identities;
- nonnegative BM25F field weights;
- optional per-field `b` within `[0, 1]`.

Omitted values resolve to explicit server defaults. Compatible query-time
ranking changes do not rebuild an index when required field/statistics features
exist.

### Logical lexical membership

`IndexMembershipDefinition.lexical_projections` defines stable logical lexical
documents. Each projection declares:

- immutable `projection_id`;
- owning `EntityKind`;
- one or more `LexicalFieldConfiguration` entries.

Each lexical field declares:

- stable `lexical_field_id` used by expressions and ranking;
- catalog-issued stable `source_field_id`, including an accepted stable
  permissive wildcard projection identity where applicable;
- exact index analyzer version;
- exact search analyzer version;
- whether positions and offsets are emitted.

Multiple lexical fields may reference the same source field to support distinct
representations without conflating field identity.

### Index version and generation

`IndexVersion.lexical_configuration` and
`CreateIndexVersionRequest.lexical_configuration` carry the lexical-specific
immutable structure. `INDEX_ALGORITHM_LEXICAL_NATIVE` identifies target native
lexical generations without exposing a physical codec, file, segment, slot,
offset or path.

The server validates kind/configuration exclusivity:

- vector versions use vector membership/configuration;
- lexical versions use lexical projection membership/configuration;
- a request cannot create an ambiguous mixed vector/lexical version.

## Explicitly deferred to Phase 8

Phase 7 does not add:

- `LexicalRetrievalSpec` to `RetrievalSpec`;
- lexical result evidence or matched-term payloads;
- lexical execute/explain helpers;
- snapshot-complete lexical coverage budgets beyond the already accepted common
  policy/evidence contracts;
- legacy `SearchService` translation or cutover.

These require the complete Phase 8 serving implementation and are rejected if
advertised early.

## Rejected alternatives

- A new lexical-only service parallel to `RetrievalService`.
- Public engine query strings as the canonical contract.
- Display field paths as durable identity.
- Caller-supplied analyzer implementations or mutable analyzer aliases.
- Per-request keyword normalization/case flags.
- Public physical dictionary, posting, block, segment, file, offset or mmap
  details.
- Caller-controlled unbounded term expansion, postings work or worker counts.
- Adding lexical execution before read-view, security, statistics and coverage
  correctness exists.

## Validation

The semantic-refactoring contract checker asserts:

- the expression oneof and all seven branches;
- stable lexical field identity on FIELD and KEYWORD;
- BM25/BM25F ranking symbols and configuration fields;
- lexical projection membership and analyzer-version bindings;
- lexical index configuration on immutable index versions/create requests;
- native lexical generation algorithm identity;
- absence of a lexical `RetrievalSpec` branch during Phase 7;
- absence of public physical fields.

Run:

```text
make format
make test
git diff --check
```
