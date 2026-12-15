# Bounded predicate negation

`NotExpr` negates exactly one child predicate for each visible row in a proven
finite candidate set. `not`, `and`, and `or` can be nested. An empty child is
invalid. `NOT(property_equals)` includes a row whose property is absent, since
property equality did not match that row. GQL `!=` requires both operands to be
present; do not lower a `not_equals` operator to `NOT(property_equals)` if the
caller expects that inequality behavior. `IS NOT NULL` is unchanged.

## Capability and versioning

Call `GetQueryCapabilities` using the authorized read-only transaction, and
require `bounded_predicate_negation` to be present. This advertises a supported
strategy and its maximum ID-universe size, not acceptance of a particular
expression. Use `ExplainBoundedQuery` to validate a concrete structured plan,
and `ExecuteBoundedQuery` to run it. For textual GQL, check the same capability
before using unary `NOT`; it binds tighter than `AND`, then `OR`. Use parentheses
to negate a compound expression.

Send structured `NotExpr` **only** to `ExplainBoundedQuery` or
`ExecuteBoundedQuery`. Older protobuf readers can ignore the unknown arm of
`Expr` on the original endpoints and evaluate a different predicate. Older
servers do not implement the new methods. If discovery, explain, or execute
reports unavailable support (including during a mixed-version rollout), stop;
do not retry via an older RPC, drop the operand, or filter on the client.

## Scope and failure modes

The initial strategy requires a single node pattern with an exact, bounded
node-ID universe: explicit `NodePattern.node_ids` or a necessary positive
`node_id` equality predicate in each branch needed to establish the bound.
Equality, null, property existence and tag membership can be negated within
that universe. A label alone, a negated ID predicate, and a result limit are
not bounds on lookup work. There is no full-scan fallback. The daemon may
reject expressions without a supported plan, and runtime resource limits can
reject even a valid plan. Do not infer support from the protobuf descriptor
alone.

Reads inherit the transaction's domain, graph/query authorization, and pinned
snapshot. Limits apply after matching; page size is not a work limit. Resume
using the same transaction and query with its opaque page token. A continuation
is not authorization or a way to bypass the node/candidate limits.
