# Phase 12 Buf breaking-change report

Status: Expected intentional findings accepted for the pre-production Phase 12 cutover

Baseline: `.git#branch=refactor_retrieval_phase11`

Command:

```text
make breaking BREAKING_AGAINST='.git#branch=refactor_retrieval_phase11'
```

Result: failed with the expected breaking findings below.

```text
Previously present file "mycel/admin/v1/intelligence_access.proto" was deleted.
Previously present file "mycel/admin/v1/lexical_maintenance.proto" was deleted.
Previously present file "mycel/admin/v1/semantic.proto" was deleted.
Previously present file "mycel/admin/v1/semantic_maintenance.proto" was deleted.
Previously present file "mycel/admin/v1/semantic_migration.proto" was deleted.
Previously present file "mycel/client/v1/search.proto" was deleted.
Previously present file "mycel/client/v1/semantic.proto" was deleted.
Previously present file "mycel/common/v1/intelligence_access.proto" was deleted.
Field 14 "auth_type_values" on ModelEndpoint changed enum type from
mycel.common.v1.IntelligenceAccessCredentialAuthType to
mycel.common.v1.InferenceCredentialAuthType.
Previously present enum "DomainSemanticMode" was deleted.
Previously present field 7 "semantic_mode" on CreateDomainRequest was deleted.
Previously present field 14 "semantic_mode" on Domain was deleted.
```

The field numbers and names removed from retained domain messages are reserved.
Every deleted top-level declaration is recorded in
`api/proto/REMOVED_SYMBOLS.md`. No unrelated target retrieval, catalog,
inference, graph, query, operation, error or storage contract changed.
