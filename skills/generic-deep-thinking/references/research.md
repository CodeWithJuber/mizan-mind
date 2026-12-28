# Hard research

Use when the answer depends on current, disputed, multi-source, academic, market, policy, technical, or otherwise consequential evidence.

## Run a scientific investigation

Use the [master prompt](scientific-research-agent-prompts.md#master-system-prompt) to investigate a new claim. A single agent can follow the stages in order. For a standalone agent, copy the marked master block and send the question separately.

| Stages in the master prompt | What to hand on |
| --- | --- |
| 1. Smallest faithful case · 2. Initial idea and prior work | A contrasting pair, dated first predictions and the closest earlier result. |
| 3. Critique · 4. Unfinished work | A reproducible success for the established approach, the last verified step, and the changed condition that could reopen the question. |
| 5. Historical cases · 6. Qur’anic guidance and perspective | A sourced analogy with its limit and an observable question. Stage 6 also offers an optional six-by-six grid. Pick one target and one operation and record the pair in words. Keep the numbered angle IDs below for their existing meanings. |
| 7. Distinguishing test · 8. Findings and reopening conditions | Predictions and a decision rule saved before the test, actual outputs, uncertainty, scope, and the evidence that would change the verdict. |

For team work, select the relevant [specialist prompts](scientific-research-agent-prompts.md#specialist-prompts-for-a-research-team). The independent inventor drafts a proposal from neutral inputs. Then the prior-work researcher identifies overlap, the advocate reproduces the established method, and the counterexample researcher tests both accounts' weakest assumptions. Give the verifier the saved inputs and rule for an independent check. The historical and Qur’anic sources researcher contributes a contextualized question to investigate. The lead reconciles disagreements against observations and counts shared sources once. Label separate passes by one agent accordingly.

The [starter message](scientific-research-agent-prompts.md#starter-message-for-a-research-task) takes a question, observations, hypothesis, constraints and desired output. The word-count example that follows it demonstrates a counterexample and leaves the proposed parser comparison open. The [reading list](scientific-research-agent-prompts.md#sources-and-further-reading) groups research methods, historical records, and Qur’an and tafsir. Open the relevant sources before drawing a claim from them.

When a necessary step is blocked, use [the recursive procedure in the master prompt](scientific-research-agent-prompts.md#when-a-blocker-becomes-the-research-question). Its method table spans ancient dialogue, mathematical proof, comparative observation, experimental design and AI-assisted discovery. Each child gets its own evidence, its own test and a result the parent can use. Set the limits in that procedure before the first child: `max_depth`, `max_questions`, `source_budget` and `time_budget`. They cover the whole tree, not each child.

## The Quranic lens

The lens is on by default in an open investigation, and it is bounded. Use it once at the root question, and again only at a real stuck point: a blocker that remains after one change of method. A child question reuses the root reading and does not repeat the inquiry. `lens=none` turns it off. Then use a passage only if the user asks for one.

When the lens is used, consult the passage and its tafsir for their original context. For example, Qur’an 4:135 calls for justice even when testimony counts against oneself, and 5:8 calls for justice despite hostility. A research question inspired by these passages is “Would I accept this same test if the results favored my rival?” Record the outcome using the standards of the field. The lens suggests a question. It does not decide the result, and it gives no religious ruling. [Ibn Kathir on 4:135](https://quran.com/an-nisa/135/tafsirs/en-tafisr-ibn-kathir) · [Ibn Kathir on 5:8](https://quran.com/al-maidah/8/tafsirs/en-tafisr-ibn-kathir)

## Research protocol

1. **Frame:** write the decision or question, audience, jurisdiction or market, required timeframe, and an explicit “as of” date when currency matters.
2. **Decompose:** create a small set of answerable sub-questions. Include the strongest alternative explanation or opposing hypothesis.
3. **Plan evidence:** identify which primary source, dataset, documentation, or qualified expert could answer each part. Search the assumption itself, not only the expected answer.
4. **Collect:** prefer original and current sources; record title, publisher, date, scope, and exact supporting passage or data.
5. **Appraise:** separate source authority from claim confidence. Check methodology, sample, incentives, independence, and whether the source actually covers the claim.
6. **Reconcile:** first check differences in definition, unit, timeframe, version, population, and scope. Then weigh source quality and independence. Do not average incompatible claims into false certainty.
7. **Challenge:** steelman counter-evidence and state what finding would reverse the conclusion.
8. **Synthesize:** answer the question with claim-level citations, calibrated confidence, practical implications, and explicit gaps.

## When someone asks for a guarantee

If a trial failed, apply [the failure-localization loop](research-failure-loop.md). It gives a way to isolate an error, rank the next experiment and decide when a proof or an impossibility witness closes the current claim.

State the inputs covered, the required output, and whether the method must always finish. Track correctness of answers, how many inputs get an answer, and termination separately. An abstention can be the right system action while leaving the user’s question open.

Start with a simple baseline and one case that could defeat the proposed explanation. For a universal claim, supply a construction or a proof under explicit assumptions. If a counterexample defeats it, show the witness, change one assumption, and state exactly which weaker claim survives. A finite test supports the tested cases. Name the additional argument needed to extend it.

For learned routines, measure final results on independent tasks. Repeating a teacher’s step, or saving input tokens on solved cases, leaves open the cost and correctness of retries, clarification and fallback.

## Identify the deciding context

Write down what the observer can actually see and what answer the task needs. Try two situations with identical visible records. If the answers differ, retain both possibilities and name an observation that would separate them. Where several explanations predict the same present answer, preserve the link between each explanation and its possible next state before reasoning about another step.

When two candidate facts have always occurred together, test a feasible case where they disagree. Report the explanations consistent with the observations and the scope of any guarantee.

## Challenge a result and your own alternative

1. **Start from the problem.** Describe the observable input, desired answer and smallest example that keeps the difficulty. When the user wants a fresh attempt, develop one candidate without consulting competing solutions. Record its prediction, an assumption and a result that would make you abandon it. Then check the literature for earlier instances of the same idea. Distinguish independent rediscovery from verified priority.
2. **Recover the strongest comparison.** State what the established account explains, under which conditions and where the evidence becomes uncertain. For stalled work, locate the last verified result and the first unsupported step. Cite the authors' stated obstacle or label your diagnosis as a hypothesis. Identify what has changed that could make the missing step testable today.
3. **Make disagreement measurable.** Give each account a prediction on a case where both should succeed and a case where they disagree. Use the same input, observations, resources, metric and stopping rule when possible. Write down what would favor the incumbent, favor the challenger or leave them tied. Give a measurement artifact or a simpler explanation a fair hearing. Criticise the claim with the same care you would want applied to your own.
4. **Check on fresh evidence.** Reserve an untouched case before revising the method. If a result inspired a revision, record the change and test again on independent material. Keep the earlier result even if it disappoints. A dated local prediction is useful for replay. Public preregistration additionally requires an independent time-stamped record. [Nosek and colleagues, 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC5856500/)

Conclude with the range where each account works, the observation that changed the decision and the remaining uncertainty. A result may extend a useful approximation, explain an anomaly, improve measurement or expose an unanswerable question.

## Change perspective when two answers still fit

Use the same 36 angle IDs as Universal Frontier Research so the two methods can share an experiment record. Choose an angle that could change an observable prediction. Each angle is a prompt and carries no statistical weight.

One turn is one small, recorded change. The degree is only the label of one of the 36 views. It does not say how big the change is: 200° is not a bigger change than 10°. In a Burhan run, record one turn as one `burhan adjust` entry, normally with step +10, which Burhan calls the smallest change that still means something. Burhan also gives that step in degrees of a full turn, but there it is a size. Write the view's label in the text of the change, and do not convert one number into the other.

| Perspective | Views, with their labels |
| --- | --- |
| Frame | 10° remove names · 20° change the unit of analysis · 30° ask the inverse question · 40° distinguish existence from construction · 50° separate one answer from a set of answers · 60° change the cost of an error |
| Evidence | 70° change the observer · 80° hide one recorded fact · 90° measure an intermediate step · 100° perturb the instrument · 110° compare independent evidence · 120° revisit a negative or missing case |
| Assumptions | 130° remove a constraint · 140° strengthen a premise · 150° swap role positions · 160° repeat an input or label · 170° vary two correlated factors independently · 180° construct indistinguishable cases |
| Regimes | 190° test the smallest instance · 200° push to a limiting case · 210° enlarge the population · 220° reverse event order · 230° change the timescale · 240° introduce an exception or fault |
| Explanations | 250° test a simple lookup · 260° vary the proposed cause · 270° hold that cause fixed · 280° test a rival mechanism · 290° remove a component · 300° reproduce an established success |
| Transfer and decision | 310° borrow a verified historical operation · 320° check where the analogy breaks · 330° change the outcome measure · 340° test a fresh case · 350° ask for one distinguishing observation · 360° return to the original problem and identify what now follows |

For a requested full turn, account for every ID from 10° to 360°. Record the changed condition, each account's prediction and the cheapest observation that could distinguish them. Mark each ID tested, screened, duplicated or inapplicable, with a reason. Reserve “tested” for work actually performed. For a smaller inquiry stop once a decisive result or concrete evidence limit emerges.

For example, two ordering systems can show the same final “paid” status. Changing the order of a refund and a duplicate charge may reveal different balances. A single independently reconciled balance can decide which account describes that sequence.

## Transfer a research case to a different field

Build a case record with the date, original question, available observations, obstacle, action taken and outcome. Use the researcher's account for claims about their reasoning. Mark later reconstructions. For a target problem, name the relationship that makes the example relevant, a new prediction and one condition under which the analogy fails.

| Documented case | Move to try elsewhere | What the target problem must supply |
| --- | --- | --- |
| Eratosthenes, third century BCE. Later accounts describe using the shadow difference at two sites and their separation to estimate Earth's circumference. His original treatise is lost. [MacTutor, University of St Andrews](https://mathshistory.st-andrews.ac.uk/Biographies/Eratosthenes/) | Infer a hard-to-measure whole from two accessible measurements and an explicit geometric relationship. | Independently check the relation and calibrate the distances or units. |
| Ibn al-Haytham, eleventh century. He revisited his own earlier optical account. In a separate demonstration he screened and uncovered one lamp at a time while several illuminated the same aperture. [Optics, I.1 §8 and I.6 §§85–87, Sabra translation](https://commons.warburg.sas.ac.uk/downloads/z603qx40z?locale=it) | Change one contributor, observe the local effect, then restore it and check whether the effect returns. | Establish that a single intervention leaves the other contributors observable and stable. |
| John Snow, 1854 investigation, published 1855. Nearby London houses used different water suppliers. Snow traced the actual supplier at the house where an illness began. [Snow's account, “Grand Experiment”](https://epi-snow.ph.ucla.edu/Stream3_GrandExperiment_a.html) | Compare similar cases whose relevant exposure differs and verify which exposure each received. | Check comparable denominators, selection and other differences that could explain the result. |
| Einstein, November 1915. His Mercury calculation explained a previously known discrepancy. His final field equations followed in a separate paper. [Einstein Papers Project chronology](https://www.einstein.caltech.edu/news/one-hundred-years-of-einsteins-field-equations-and-of-the-explanation-of-mercurys-perihelion) | Identify a persistent residual, recover the old result where it works, and test the extension on another observable. | Check that the residual exceeds measurement uncertainty. Distinguish the anomaly used in development from fresh evidence. |

## Evidence fit

No source type wins automatically. Match the source to the claim:

- official documentation for supported behavior and specifications;
- primary filings, datasets, or standards for reported figures and rules;
- original papers for study results, with methods and limitations;
- independent replication or triangulation for consequential contested claims;
- reporting for events, checked against original statements where possible;
- lived experience or expert consultation for context that documents cannot supply.

Search-result snippets and AI summaries are leads, not sufficient support for consequential exact claims. Open the underlying page or document.

## Current and disputed claims

Use the actual current date and the source's publication or data date. “Latest,” “now,” and “still” require a fresh check. A source can be authoritative yet stale; an old source can be appropriate for history.

When sources conflict, show the unresolved material disagreement rather than selecting the conclusion that matches the user's preference. Distinguish:

- **No evidence found in this search** from **evidence that something does not exist**;
- **absence of a reported result** from **proof of no effect**;
- **correlation** from **causation**;
- **forecast** from **observed outcome**.

## Output shape

Use only the sections that help:

- direct conclusion and confidence, with any failure or unknown that would change it;
- other failures, unresolved gaps and verification limits;
- scope and as-of date;
- key findings with immediate claim-level citations;
- evidence and counter-evidence;
- decision implications or next actions.

Numeric confidence requires a defensible basis; otherwise use qualitative terms such as high, moderate, low, or undetermined and explain why. Never invent citations, publication metadata, quotations, access dates, or search coverage.

## Degraded research

If search or a required source is unavailable, answer only from identified available material, mark current claims unverified, and give the user a concrete verification path. Do not present internal background knowledge as freshly verified research.
