# Phase 6 approximate vector acceleration API gap audit

Status: Tranche 6A audit complete; additive Tranche 6B source contract applied

Authority: MycelDB semantic-refactoring Technical Design Baseline 2.0 and
`mycel/docs/implementation/unreleased/semantic-refactoring/phase-6-approximate-vector-acceleration-implementation-plan.md`

## Verdict

The Phase 5 public retrieval, generation, maintenance and evidence contracts
already contain the identities and policies required to enable approximate
execution. Phase 6 requires one additive descriptor change before HNSW index
versions can be constructed: immutable HNSW construction parameters must be
part of `VectorIndexConfiguration` and therefore its structural fingerprint.

No replacement service, RPC, enum value, pagination contract, capability or
error-reason addition is required to begin Phase 6.

## Existing sufficient contracts

| Requirement | Existing contract | Verdict |
| --- | --- | --- |
| Permit HNSW for an immutable index version | `IndexAlgorithm.INDEX_ALGORITHM_HNSW`; `VectorIndexConfiguration.permitted_algorithms` | Sufficient |
| Distinguish physical algorithms by replica-local generation | `IndexGeneration.algorithm` | Sufficient |
| Publish the complete lifecycle | `BUILDING`, `CATCHING_UP`, `READY`, `SERVING`, `SUPERSEDED`, `FAILED` | Sufficient |
| Keep generations replica-local and path-free | `IndexGeneration` carries node identity, revisions, counts and digest but no local path/slot | Sufficient |
| Request exact, approximate or adaptive execution | `AccuracyPolicy.EXACT`, `APPROXIMATE`, `AUTO` | Sufficient |
| Report policy without conflating coverage and accuracy | independent requested/achieved `RetrievalPolicy` | Sufficient |
| Identify the generation and coverage watermarks used | `RetrievalPathEvidence.index_generation_id`, base/searchable/durable revisions and fallback | Sufficient |
| Report bounded work without raw vectors or population disclosure | `RetrievalExecutionStatistics` | Sufficient |
| Inspect, validate, rebuild, reconcile, watch and cancel physical work | `AdminRetrievalMaintenanceService` and `RetrievalMaintenanceTarget` | Sufficient |
| Preserve opaque continuation ownership | retrieval cursor/evidence contracts | Sufficient |
| Enforce homogeneous ANN population binding | `IndexSecurityPopulationBinding` on version and generation | Sufficient |

`INDEX_ONLY`, `WAIT_FOR_INDEX` and `SNAPSHOT_COMPLETE` remain coverage policies;
they do not require ANN-specific enum variants. An approximate response remains
approximate after authoritative candidate reranking or exact pending coverage.

## Required additive descriptor change

Tranche 6B adds the following source-level shape to
`mycel/admin/v1/index.proto` using the next available field number:

```proto
message HnswConstructionConfiguration {
  optional uint32 maximum_connections = 1;
  optional uint32 construction_effort = 2;
}

message VectorIndexConfiguration {
  string embedding_type_id = 1;
  bytes embedding_type_fingerprint = 2;
  mycel.common.v1.VectorMetric metric = 3;
  repeated IndexAlgorithm permitted_algorithms = 4;
  HnswConstructionConfiguration hnsw = 5;
}
```

Contract semantics:

- `maximum_connections` is HNSW `M`; accepted range is 4–64 and the initial
  default is 16.
- `construction_effort` is HNSW `efConstruction`; accepted range is 16–4,096,
  must be at least `maximum_connections`, and the initial default is 200.
- The message is valid only when HNSW is permitted. If HNSW is permitted and the
  message or fields are omitted, the authority resolves and stores explicit
  default values in the immutable returned version before computing its
  structural fingerprint.
- Changing either value creates a new index version. Runtime search effort,
  adaptive Flat/HNSW thresholds and hysteresis are replica-local policy and are
  not fields in this message.
- The fields expose no query text, vector bytes, local paths, graph adjacency,
  credentials or client-calculated fingerprint.

Generated daemon, Go SDK and Rust SDK bindings must be updated from this source
contract in public dependency order. Generated protobuf output must not be
hand-edited.

## Deliberately rejected additions

- No ANN-specific retrieval RPC or service.
- No `ANN_COMPLETE` coverage policy: coverage and approximate recall remain
  independent.
- No request field that lets callers claim achieved recall.
- No physical graph path, entry point, level, adjacency or quantization payload.
- No caller-selected local algorithm on rebuild; immutable version policy and
  replica-local reconciliation choose compatible generations.
- No per-request unbounded `efSearch`. Search effort is daemon-controlled and
  constrained by execution budgets and deadlines.
- No new capability: existing `index.read`, `index.manage`,
  `retrieval.execute`, `retrieval.explain`,
  `retrieval.maintenance.read` and `retrieval.maintenance.manage` remain exact.

## Error registry audit

Existing stable reasons are sufficient for the initial implementation:

- `RETRIEVAL_ACCURACY_UNSUPPORTED` while approximate execution is not
  constructible or advertised;
- `INDEX_COVERAGE_UNAVAILABLE` for absent/incompatible local ANN coverage;
- `SECURITY_POPULATION_UNSUPPORTED` for ANN-ineligible mixed/fine-grained
  populations without a permitted exact path;
- existing corruption, limit, deadline, revision and maintenance reasons for
  their respective failures.

A new reason may be proposed only if implementation proves that one expected
failure cannot be classified without message parsing. It must be added to the
registry before daemon use.

## Compatibility conclusion

The planned field is additive and does not renumber or repurpose any existing
field. Existing clients continue to omit HNSW construction configuration and
retain exact defaults. Servers must not advertise approximate support until the
HNSW configuration, generation lifecycle, authoritative reranking, security
fences and recovery dependencies all construct successfully.
