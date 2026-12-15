# Phase 10 Buf breaking-change report

Status: No breaking findings

Baseline: `.git#branch=refactor_retrieval_phase9`

Command:

```text
make breaking BREAKING_AGAINST='.git#branch=refactor_retrieval_phase9'
```

Result: passed with no findings.

Phase 10 is additive: it adds `AdminSearchProfileService`, composed retrieval,
Search Profile execute/explain RPCs, typed profile-vector metadata, profile
runtime parameters, graph/projection/fusion evidence and additional diagnostics.
No Phase 9 field, enum value, message, RPC or service is removed or changed
incompatibly.
