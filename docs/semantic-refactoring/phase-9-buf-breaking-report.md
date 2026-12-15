# Phase 9 QueryService Buf breaking report

Status: Accepted for the explicitly approved Phase 9 QueryService cutover

Baseline: local Git branch `refactor_retrieval_phase8`

Command:

```text
make breaking BREAKING_AGAINST='.git#branch=refactor_retrieval_phase8'
```

Buf reported the following intentional breaking changes:

```text
api/proto/mycel/client/v1/query.proto:1:1:Previously present message "SemanticSearchExpr" was deleted from file.
api/proto/mycel/client/v1/query.proto:60:3:Field "2" with name "value" on message "ParamsEntry" changed type from "google.protobuf.Value" to "mycel.client.v1.QueryParameterValue".
api/proto/mycel/client/v1/query.proto:87:3:Field "2" with name "value" on message "ParamsEntry" changed type from "google.protobuf.Value" to "mycel.client.v1.QueryParameterValue".
api/proto/mycel/client/v1/query.proto:99:3:Field "2" with name "value" on message "ParamsEntry" changed type from "google.protobuf.Value" to "mycel.client.v1.QueryParameterValue".
api/proto/mycel/client/v1/query.proto:366:1:Previously present field "11" with name "semantic" on message "Expr" was deleted.
```

The three generated `ParamsEntry` findings correspond to `ExecuteGQLRequest`,
`ExplainGQLRequest`, and `ExecuteGQLScriptRequest`.

## Approval basis

Technical Design Baseline 2.1, ADR-SR-012, the Phase 9 roadmap, and the approved
Phase 8 exit review require this cutover:

- untyped GQL parameter maps are replaced by a typed scalar/structured or exact
  Float32-vector union;
- the transitional `SemanticSearchExpr` and `SEMANTIC_SIMILAR` path are removed;
- retrieval moves to structural `SEARCH` clauses and the common retrieval
  planner/executor;
- field number 11 and name `semantic` remain reserved and cannot be reused.

This report approves only the listed Phase 9 breaks. It does not approve removal
or incompatible change of any other v1 symbol.
