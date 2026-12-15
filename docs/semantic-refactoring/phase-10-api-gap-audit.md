# Phase 10 Search Profile and composed retrieval API gap audit

Status: Accepted for the Phase 10 public-contract tranche

Authority: MycelDB Technical Design Baseline 2.1, ADR-SR-010/012, the Phase 10
implementation plan, and the approved Phase 9 exit review

## Verdict

Phase 10 adds the previously reserved `AdminSearchProfileService`, composed
retrieval, `ExecuteSearchProfile`, `ExplainSearchProfile`, typed profile
parameters, graph roles, result projection, weighted reciprocal-rank fusion and
bounded per-path evidence. The tranche is additive relative to Phase 9.

The daemon must not register the new services or RPCs until lifecycle,
validation, authorization, execution, Explain, pagination and structured error
handling are functional.

## Search Profile catalog

A Search Profile is a domain-scoped stable root with immutable versions. Version
structure contains:

- typed parameter definitions, including exact embedding-type identity for
  typed vectors;
- named lexical/vector discovery and refinement paths;
- required versus explicitly degradable path policy;
- graph constraint, discovery, expansion and refinement roles;
- common result projection and deduplication;
- weighted reciprocal-rank fusion;
- independent freshness, coverage, accuracy and partial-result policy;
- provider-budget and execution/coverage ceilings;
- exact resolved dependencies and structural fingerprints.

Creation produces a `PREPARING` immutable version. Validation returns bounded
revision/fingerprint-bound evidence. Activation atomically rechecks that
evidence and dependency state, advances the active pointer and deprecates the
predecessor. Validation evidence is not execution authorization.

## Composed retrieval

`RetrievalSpec.composed` executes named lexical/vector paths through the shared
planner. Every path has one exclusive input, a stable path ID and required or
explicitly degradable failure policy. Typed vectors perform no provider call.
All paths share one snapshot and current security context.

Graph constraints are mandatory. Discovery may add candidates. Expansion and
refinement never inherit source scores. Projection maps authorized path results
to one logical entity identity before within-path deduplication and fusion.

## Fusion and evidence

Initial fusion is weighted reciprocal rank:

```text
score(entity) = sum(weight(path) / (k + rank(path, entity)))
```

Ranks begin at one, absent paths contribute zero and `k` defaults to 60. Raw
BM25 and vector scores are retained only as path evidence and are not directly
summed. Final ties use stable logical entity identity.

Results add bounded path evidence: path ID, original rank, raw score, RRF
contribution, authorized source identity, lexical/vector evidence, and graph
provenance. Query text, raw vectors, source values, normalized terms,
credentials, provider bodies and unrestricted counts remain forbidden.

## Search Profile execution

`ExecuteSearchProfile` and `ExplainSearchProfile` take structural profile and
optional immutable version IDs plus typed runtime parameter values. Omitting the
version resolves and pins the active immutable version before plan-cache lookup.
Profile execution composes immutable limits with caller-lowered limits.

The accepted Mycel GQL form is:

```text
SEARCH <alias> USING PROFILE '<profile-id>'
  [VERSION '<profile-version-id>']
  PARAMETERS {name: $parameter, ...}
  AS <hit>
```

`SCORE`, `RANK`, `EVIDENCE`, read-write rejection, relevance ordering, cursor
binding and side-effect-free Explain retain the Phase 9 contracts. Query
retrieval evidence now carries the same bounded per-path/fusion provenance and
resolved profile identity as profile RPC results, and query diagnostics expose
the neutral physical operator sequence used for plan-equivalence checks.

## Compatibility and validation

The compatibility handshake advances the GQL retrieval extension and planner /
resource policy versions when daemon support lands. Version-pinned clients fail
closed while the feature is absent.

Run:

```text
make format
make test
make breaking BREAKING_AGAINST='.git#branch=refactor_retrieval_phase9'
git diff --check
```
