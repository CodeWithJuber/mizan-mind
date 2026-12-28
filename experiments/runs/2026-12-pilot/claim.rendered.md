# Claim

Status: claimed


## What failed
K1: FAIL. we are wrong if lite is worse than no prompt on the hosted model at 900 tokens, with the whole interval below zero. {pass if E3 >= 0}

K2: FAIL. we are wrong if lite is worse than no prompt on the two local models together, with the whole interval below zero. {pass if E7 >= 0}

S1: FAIL. on the hosted model at 900 tokens, lite is better than no prompt: the lower end of the interval is above zero. {pass if E2 > 0}

S2: FAIL. on the two local models together, lite is better than no prompt: the lower end of the interval is above zero. {pass if E6 > 0}

S3: FAIL. on the two local models together, lite is better than `consistency`: the lower end of the interval is above zero. {pass if E8 > 0}



## Claim
The idea behind this run is wrong for these models and these questions. The lite prompt did not raise the number of
right answers in any condition, and both kill tests fired: see What failed. With room to finish, the hosted model
scored -1.1 points against no prompt. That is inside the margin of 5 (constant) points that was written down before. But that part
could hardly have shown a gain: 88 (exploratory) of 90 (exploratory) answers were right without a prompt. [tests: M1]

## Scope
A validation run: it tests a prompt that exists, and claims nothing new. One small hosted model, reached through a command
line that adds text of its own, and two small local models, granite4 and llama3.2 with about three billion parameters
each. Short generated puzzles with one right answer. 60 questions under the tight limit of 900 (constant) tokens, 30
of them under the roomy limit of 2700 (constant) tokens, twenty easier ones for the local models, 3 (constant) repeats each. The rule-by-rule part had 30 other questions,
each asked once per combination of rules. English only.
The full skill, long tasks, tools, sources and larger models were not tested.

## Layers

### Established
Voting over several answers and self-correction are known ways to spend more tokens. No source on these methods was opened in this run,
so none is cited.

### Measured
Roomy limit, hosted model: lite against no prompt gave -1.1 points, with an interval from -5.6 to 2.2.
The point estimate is inside the margin. The interval does not rule out a loss slightly above it. [tests: M1]

Tight limit, hosted model: `consistency` gave -38.9 points against no prompt, from -50.0 to -28.9. Each of
its calls gets a third of the limit. [tests: P1]

Rule by rule, 1320 answers at 1100 (constant) tokens: no single rule stood out after correction for 40 (constant) rules. The smallest adjusted p
was 0.20 in the run, which draws it at random, and 0.26 (exploratory) when every case is counted. This part could show which rules make answers longer or shorter, not which make them wiser. [tests: P2]

### Inference
S1 and K1. Under the tight limit lite gave -11.1 points against no prompt, from -17.2 to -5.0. With it 115 of
180 answers were cut off, without it 95. All 306 (exploratory) answers that were finished under this limit, in all six arms, were
right (306 (exploratory)). So the whole loss is unfinished answers. The prompt makes the hosted model write more before it answers: with room to
finish, 1072 (exploratory) tokens on average against 921 (exploratory). It does not show that the model reasons worse.

S2 and K2. On the two local models together lite gave -17.5 points against no prompt, from -29.2 to -5.0. Hardly any
answer was cut off there, so this loss is real errors.

S3. Against `consistency` lite gave -17.5 points on the local models, from -28.3 to -5.8. This is almost the same
finding again and not a second one. The first of the three votes has the same seed as the single answer, and 76 (exploratory) of the 120 (exploratory)
`consistency` answers of the local models are the same text, word for word.

The other arms had no test of their own. On the hosted model under the tight limit mini gave 0.6 (exploratory) points against no
prompt, a single sentence that asks for a check -17.2 (exploratory), and refine -46.7 (exploratory). Under the roomy limit consistency gave
-36.7 (exploratory) and refine -53.3 (exploratory).

Looked at after the run, so it explains and proves nothing. Rules as a whole: the one combination without any rule had 22 (exploratory) of
30 (exploratory) answers right, 73% (exploratory). The other combinations hold about half of the rules each and had 53% (exploratory). No single rule stands
out, but about half of them at once, with the line that introduces them, went with fewer finished answers.

Also after the run, on the local models: 44 (exploratory) of 120 (exploratory) answers were right without a prompt, 44 (exploratory) with `consistency` and 23 (exploratory) with lite.
With lite they said UNKNOWN to a question that has an answer 45 (exploratory) times, without it 19 (exploratory) times. Answer by answer,
26 (exploratory) that were right without a prompt were wrong with lite, and 5 (exploratory) went the other way. Of the 26 (exploratory), 12 (exploratory) became another wrong
answer, 10 (exploratory) became UNKNOWN and 4 (exploratory) had no answer in the form the grader reads. Only 8 (exploratory) went from a longer answer to one of 15 (constant) tokens or
fewer, so skipped working explains a part of the loss at most.

### Conjecture
Why lite hurts the small models is open. At least four causes are possible, and no arm of this run separates them:

- its wording about unknowns, next to a question that allows UNKNOWN;
- its calls for silence and brevity ("Apply the method silently", "Give a concise answer, rationale, evidence, or artifact instead");
- its length, far more text than the question itself;
- for granite4 only, that it takes the place of a default instruction. llama3.2 has none to replace and lost answers too.

The separate checker ran a small trial with a neutral text of about the same length. It is too small to separate the causes: lite itself
ended only one answer behind. The trial is in `verification_report.md`, and `verification_report_2.md` corrects how it was read there.

### Open
A1: whether the hosted model stayed the same model for the whole run. Only the name that was asked for is stored, not the name
that answered, so a change would not have been seen.

Whether lite helps larger models, longer tasks, or work where a wrong but confident answer costs more than no answer. These
puzzles count both as a miss.

Whether the full skill does better than the lite prompt. It was not an arm of this run.

## Given, not learned
The questions come from the same project as the prompt. The kinds include a missing number, a hostile instruction and a wrong
summary, which are things the rules speak about. That could have favoured the prompt. No advantage showed.

"No prompt" means no text of the method. The hosted model then gets the line "You are a helpful assistant.", and the template
of granite4 adds a default line of its own. The answer format was explained to every arm.

The practice counts on the card come from earlier practice runs, whose answers are not in this folder.

Of the arms with three calls only one text was kept: for consistency the answer that won the vote, or the first answer when no vote
could be read; for refine the final answer. The other votes and the drafts cannot be checked from this folder. The rows of the hosted model name a temperature that was never sent to it.

## Deviations and reruns
none

## What a stronger claim would need
Questions written by people outside the project, larger models, tasks that take many steps, a hosted model whose hidden
thinking can be switched off or measured, and the full skill as an arm. To find the cause: an arm with a neutral text of the same
length, and one with the wording about unknowns taken out.

## Provenance

Every number above was read from these sources by `burhan render`.

| Id | Value | Source | What it is |
| --- | --- | --- | --- |
| E4 | -1.111 | results.json#roomy.points (sha256 4b7d764157b7) | evaluation 1 |
| C4 | 5 | constant | constant |
| X32 | 88 | after_the_run.json#hosted_roomy.baseline.right (sha256 3fe5bbbf6195) | exploratory |
| X33 | 90 | after_the_run.json#hosted_roomy.baseline.answers (sha256 3fe5bbbf6195) | exploratory |
| E21 | 60 | results.json#reports.hosted_tight.questions (sha256 4b7d764157b7) | evaluation 1 |
| C1 | 900 | constant | constant |
| E22 | 30 | results.json#reports.hosted_roomy.questions (sha256 4b7d764157b7) | evaluation 1 |
| C2 | 2700 | constant | constant |
| C5 | 3 | constant | constant |
| E25 | 30 | results.json#reports.rules.questions (sha256 4b7d764157b7) | evaluation 1 |
| E11 | -5.556 | results.json#roomy.low (sha256 4b7d764157b7) | evaluation 1 |
| E12 | 2.222 | results.json#roomy.high (sha256 4b7d764157b7) | evaluation 1 |
| E9 | -38.89 | results.json#tight_consistency.points (sha256 4b7d764157b7) | evaluation 1 |
| E13 | -50 | results.json#tight_consistency.low (sha256 4b7d764157b7) | evaluation 1 |
| E14 | -28.89 | results.json#tight_consistency.high (sha256 4b7d764157b7) | evaluation 1 |
| E20 | 1320 | results.json#reports.rules.answers (sha256 4b7d764157b7) | evaluation 1 |
| C3 | 1100 | constant | constant |
| C6 | 40 | constant | constant |
| E10 | 0.204 | results.json#smallest_rule_p_holm (sha256 4b7d764157b7) | evaluation 1 |
| X41 | 0.2621 | after_the_run.json#exact_smallest_rule_p_holm (sha256 3fe5bbbf6195) | exploratory |
| E1 | -11.11 | results.json#tight.points (sha256 4b7d764157b7) | evaluation 1 |
| E2 | -17.22 | results.json#tight.low (sha256 4b7d764157b7) | evaluation 1 |
| E3 | -5 | results.json#tight.high (sha256 4b7d764157b7) | evaluation 1 |
| E18 | 115 | results.json#reports.hosted_tight.arms.lite.cut_off (sha256 4b7d764157b7) | evaluation 1 |
| E19 | 180 | results.json#reports.hosted_tight.arms.lite.answers (sha256 4b7d764157b7) | evaluation 1 |
| E17 | 95 | results.json#reports.hosted_tight.arms.baseline.cut_off (sha256 4b7d764157b7) | evaluation 1 |
| X1 | 306 | after_the_run.json#tight_all_arms.finished (sha256 3fe5bbbf6195) | exploratory |
| X2 | 306 | after_the_run.json#tight_all_arms.right_among_finished (sha256 3fe5bbbf6195) | exploratory |
| X35 | 1072 | after_the_run.json#hosted_roomy.lite.mean_output_tokens (sha256 3fe5bbbf6195) | exploratory |
| X34 | 921.3 | after_the_run.json#hosted_roomy.baseline.mean_output_tokens (sha256 3fe5bbbf6195) | exploratory |
| E5 | -17.5 | results.json#local.points (sha256 4b7d764157b7) | evaluation 1 |
| E6 | -29.17 | results.json#local.low (sha256 4b7d764157b7) | evaluation 1 |
| E7 | -5 | results.json#local.high (sha256 4b7d764157b7) | evaluation 1 |
| E15 | -17.5 | results.json#local_strong.points (sha256 4b7d764157b7) | evaluation 1 |
| E8 | -28.33 | results.json#local_strong.low (sha256 4b7d764157b7) | evaluation 1 |
| E16 | -5.833 | results.json#local_strong.high (sha256 4b7d764157b7) | evaluation 1 |
| X27 | 76 | after_the_run.json#local_pairs.vote_has_the_text_of_the_single_answer (sha256 3fe5bbbf6195) | exploratory |
| X5 | 120 | after_the_run.json#local.lite.answers (sha256 3fe5bbbf6195) | exploratory |
| X36 | 0.5556 | after_the_run.json#points.tight.mini (sha256 3fe5bbbf6195) | exploratory |
| X37 | -17.22 | after_the_run.json#points.tight.verify (sha256 3fe5bbbf6195) | exploratory |
| X38 | -46.67 | after_the_run.json#points.tight.refine (sha256 3fe5bbbf6195) | exploratory |
| X39 | -36.67 | after_the_run.json#points.roomy.consistency (sha256 3fe5bbbf6195) | exploratory |
| X40 | -53.33 | after_the_run.json#points.roomy.refine (sha256 3fe5bbbf6195) | exploratory |
| X28 | 22 | after_the_run.json#without_rules.right_without (sha256 3fe5bbbf6195) | exploratory |
| X29 | 30 | after_the_run.json#without_rules.answers_without (sha256 3fe5bbbf6195) | exploratory |
| X30 | 73.33 | after_the_run.json#without_rules.percent_without (sha256 3fe5bbbf6195) | exploratory |
| X31 | 52.71 | after_the_run.json#without_rules.percent_with (sha256 3fe5bbbf6195) | exploratory |
| X6 | 44 | after_the_run.json#local.baseline.right (sha256 3fe5bbbf6195) | exploratory |
| X8 | 44 | after_the_run.json#local.consistency.right (sha256 3fe5bbbf6195) | exploratory |
| X7 | 23 | after_the_run.json#local.lite.right (sha256 3fe5bbbf6195) | exploratory |
| X4 | 45 | after_the_run.json#local.lite.needless_unknown (sha256 3fe5bbbf6195) | exploratory |
| X3 | 19 | after_the_run.json#local.baseline.needless_unknown (sha256 3fe5bbbf6195) | exploratory |
| X21 | 26 | after_the_run.json#local_pairs.lost (sha256 3fe5bbbf6195) | exploratory |
| X22 | 5 | after_the_run.json#local_pairs.won (sha256 3fe5bbbf6195) | exploratory |
| X25 | 12 | after_the_run.json#local_pairs.lost_to_another_answer (sha256 3fe5bbbf6195) | exploratory |
| X24 | 10 | after_the_run.json#local_pairs.lost_to_unknown (sha256 3fe5bbbf6195) | exploratory |
| X26 | 4 | after_the_run.json#local_pairs.lost_without_answer (sha256 3fe5bbbf6195) | exploratory |
| X23 | 8 | after_the_run.json#local_pairs.lost_and_became_short (sha256 3fe5bbbf6195) | exploratory |
| C7 | 15 | constant | constant |
