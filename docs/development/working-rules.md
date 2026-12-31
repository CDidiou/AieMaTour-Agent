# Working rules

1. The target AieMaTour repository is read-only in V0.
2. The agent stores only observations needed for its current experiment.
3. The memory database is local and excluded from Git by default.
4. A scan is an observation at a point in time, not a claim that the repository has been fully understood.
5. New capabilities are added only when a concrete limitation has been observed and a small test can validate the change.
6. No autonomous source-code changes are permitted in V0.
7. Human review is required before expanding permissions or scope.

## Ontological design cues

The ontology is used as a design guide, not as terminology pasted onto ordinary code:

- preserve relations between observations rather than only accumulating isolated facts;
- distinguish traces from currently validated knowledge;
- revisit stored observations when the environment changes;
- assess a new capability by whether it improves coherent activity, not merely by whether it adds code.
