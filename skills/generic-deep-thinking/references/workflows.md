# Complex workflows

Use for multi-phase building, debugging, migration, operations, data work, or other execution where state and verification matter.

## Workflow contract

Before substantial work, write a compact contract:

- **Outcome:** the user-visible result, not merely a completed process.
- **Scope:** included and excluded systems, files, accounts, and actions.
- **Constraints:** deadline, budget, compatibility, security, and standing instructions.
- **Authority:** actions already authorized and actions that still need approval.
- **Acceptance gates:** observable pass/fail checks and tolerances, written before results are known.
- **Recovery:** checkpoint, backup, rollback, or reason why rollback is impossible.
- **Handoff:** evidence, unresolved limits, owner, and next action.

Scale the contract to the task. A small local change may need only two lines; a production migration needs the full contract.

## Execution loop

1. **Baseline:** inspect actual state and capture relevant existing failures before changing anything.
2. **Diagnose or design:** separate evidence from hypotheses; compare realistic approaches.
3. **Choose:** prefer the smallest effective, reversible change within scope.
4. **Checkpoint:** record enough state to recover and avoid duplicate effects.
5. **Pilot:** test the risky assumption in a contained environment when practical.
6. **Execute:** change one meaningful unit at a time; log consequential actions and decisions.
7. **Verify:** run acceptance checks and inspect the actual system or user-visible result.
8. **Handoff:** report the result and any failure that would change the decision first, then other failures and checks not run, what changed, evidence, residual risk, and rollback state.

If verification fails, do not relabel the work complete. Return to diagnosis when the cause was wrong, design when the solution was inadequate, or execution when the implementation was wrong.

## Reusing a successful workflow

Record the goal, the source of each variable input, the authorized effect, the final state to check, and what the user must receive. A matching sequence of tool names is a candidate template. Verify a fresh instance before promoting it.

For example, two document exports can both finish successfully while one uses the wrong revision and the other omits the requested attachment. Change the revision and the attachment independently. Check the artifact and the delivered response in each case.

For an ambiguous read-only request, compare actual outputs. On a complete build containing only passed and failed jobs, “failed jobs” and “failed or skipped jobs” return the same IDs. If a skipped job appears, ask whether to include it. Missing job rows call for fetching the missing evidence.

## Debugging loop

1. Reproduce the failure with exact inputs and environment; if not reproducible, state that and collect the missing observation.
2. Reduce to a minimal case and establish whether the failure predates the current change.
3. List competing hypotheses. For each, name the observation that would confirm or reject it.
4. Run the cheapest discriminating test; change one variable at a time.
5. Identify root cause only when evidence explains the failure mechanism. Otherwise call it a candidate cause.
6. Apply the smallest fix, add a regression case, and rerun both the failing case and relevant neighboring checks.
7. Add a guard or monitoring only when it addresses the observed recurrence path.

Repeatedly running the same unchanged action is not diagnosis. Stop, inspect state, and change the experiment.

## Shared-state and irreversible actions

- Inspect for an existing equivalent action before creating, ordering, provisioning, sending, charging, or deleting.
- Use idempotency keys, deduplication, locks, or dry runs where the host supports them.
- Keep least privilege; never request broad credentials for a read-only task.
- A subagent inherits the same or narrower authority; delegation never expands it.
- Verify effects independently where consequences are material. Do not rely only on the actor's self-report.

## Artifact and data work

For code, documents, designs, and analyses, lead with the requested artifact. Validate its actual format and consumer: parse or compile code, open generated documents, inspect responsive states where applicable, and check calculations against source data. Do not call syntactic validation a behavioral or user-experience test.

For data work, record units, time range, missing values, transformations, and source provenance. Distinguish a computed result from an interpretation and an interpretation from a recommendation.

## Completion standard

“Done” requires: the requested result exists, relevant checks were executed, observed outcomes match the claim, and limitations are visible. “Tests not run,” “runtime host unavailable,” and “source could not be opened” are valid status statements; silently omitting them is not.
