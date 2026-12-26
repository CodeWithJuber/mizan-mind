# How Mizan Mind weighs a request

The assistant reads a portable set of instructions. Its host provides the model, files, authority and tools. For an interactive walkthrough, download [the offline explorer](explorer.html) and open it in a browser. It uses the router's recorded plans for the public examples and makes no network requests.

## 1. Where the method runs

![The skill and its references produce prompts, adapters and copies. The host provides the user request, model, tools and permissions.](../assets/guide/architecture.svg)

The build checks the skill and generates the mini and lite prompts and host adapters. At runtime, the assistant inspects the result of each authorized action. If permission is missing, it explains the limit and completes the work still in scope.

The optional Python tools take explicit observations. They neither execute the proposed action nor authenticate the caller's reports. The host can use the skill without Python.

## 2. Choose the lightest sufficient mode

![Routine edits get direct answers. Quick handles simple decisions, Guided handles uncertainty, Workflow handles dependencies and Research checks disputed claims.](../assets/guide/routing.svg)

Start with stakes, uncertainty and authority. If a workflow depends on a disputed claim, keep its permission and outcome checks while investigating the claim. When the task fits no known pattern, start with Guided.

Brief wording changes presentation. A missing observation leaves the affected claim open in every mode. Reassess when the situation changes. See [routing](../skills/generic-deep-thinking/references/routing.md).

## 3. Seven steps and two transfer rules

![Aim, understand, verify, weigh, decide, act, then tell and review. New evidence sends the claim back to verification.](../assets/guide/seven-steps.svg)

Try the decision on a small case first. Before reusing a result, check for a shared cause and matching context under R39–R40. Test the new case if both fit. Otherwise flag the analogy as weak.

The [40 rules](../skills/generic-deep-thinking/references/rules-40.md) are available on demand. An answer can stay short even when careful verification was necessary.

## 4. From a source to an experiment

![Follow the evidence. Trace each claim back to its source.](../assets/guide/evidence.webp)

The [Basis](../skills/generic-deep-thinking/references/basis.md) records the source, its context and the rule it inspired. For example, [An-Nisa 4:135 with Ibn Kathir](https://quran.com/an-nisa/135/tafsirs/en-tafisr-ibn-kathir) concerns justice in testimony, even against oneself. Keeping a failed experiment visible is an application of that principle. The experiment supplies the technical evidence.

![Read the source in context, examine the analogy and test the technical claim with independent evidence.](../assets/guide/principle.svg)

State the original meaning first. If the comparison is weak, explain the gap. If it fits, turn it into a testable question. In either case, report what the domain evidence establishes, where it applies and what remains untested.

## 5. Inspect the report itself

![Check the source, reliability, accuracy, stronger contrary evidence and hidden defects. A failed check blocks the claim. A missing check leaves it incomplete.](../assets/guide/source-checks.svg)

Investigate a failed check before relying on the report. Once all five observations are recorded, ask a human or an independent reviewer to assess the evidence.

Repeated articles citing the same source count once. A completed record cannot tell whether its contents are true.

## 6. Research with six specialist roles

![Six roles predict a result, recover prior work, reproduce a baseline, seek counterexamples, examine historical and Qur’anic analogies and verify a fresh test.](../assets/guide/specialists.svg)

In stage 1, predict the smallest faithful case before looking up previous results. Stages 2–4 recover prior work and failures, reproduce the baseline and challenge both methods. Stages 5–6 examine source analogies. In stage 7, choose a test where predictions differ and let the verifier check it before seeing the proposed result. At stage 8, the lead reports the verdict and what would reopen it. A tie calls for another distinguishing test.

These are role briefs. A single model can take separate passes. Only a separate check supports a claim of independent replication. If no new test exists, leave the tie open. See the [scientific procedure](../skills/generic-deep-thinking/references/scientific-research-agent-prompts.md).

## 7. Turn a blocker into a smaller question

![Return to the question. Solve the smaller problem, then retest.](../assets/guide/research.webp)

![Save the original test, investigate the smaller question and return the observation to its immediate parent. Retest each level up to the original claim.](../assets/guide/retest.svg)

Run the saved test directly if nothing is missing. Otherwise give the smaller question its own test. Repeat for deeper blockers and return both supporting and contrary findings one level at a time. If a question and test repeat, seek new evidence or change the test. When neither is available, pause and record what would let the work resume.

In the supply example, three units arrive on day one, one is consumed and day two requires two. Enough storage and no overnight loss would satisfy the arithmetic. The actual field outcome needs capacity and retention observations. The discussion in [the research guide](../skills/generic-deep-thinking/references/research.md) separates an analogy from a measured result.

## 8. Change perspective when explanations tie

![Six groups of six prompts cover the frame, evidence, assumptions, conditions, explanations and transfer to other cases.](../assets/guide/angles.svg)

Choose a perspective that would change a prediction. Test the difference and revisit the original claim. Skip duplicate or unavailable observations and try another perspective. If none remain, report why the explanations are still tied.

The [36 prompts](../skills/generic-deep-thinking/references/research.md#change-perspective-when-two-answers-still-fit) are identifiers. They carry no probability or confidence score.

## 9. Who helped whom?

![Mina helps Ali and Ali helps Mina have identical word counts but opposite helpers. In Ali is helped by Mina, the first name is Ali and the helper is Mina.](../assets/guide/helper.svg)

The first two sentences use the same words, yet the helper changes. Picking the first name works for both. The passive sentence breaks that shortcut, so the next test should check grammatical roles. A new parser requires fresh cases before any accuracy claim.

## 10. Verify outcomes after an ambiguous retry

![Reconcile an existing order. Hold if the state is unknown. If the order is absent, retry once only with authorization and duplicate protection. Verify delivery and billing.](../assets/guide/retry.svg)

If either authorization or duplicate protection is missing, hold the retry. After reconciliation or a permitted retry, check the actual service and billing records. Report success only if the records confirm exactly one expected outcome. Otherwise stop and investigate.

The repository example is a simulation. No orders or live tools are involved.
