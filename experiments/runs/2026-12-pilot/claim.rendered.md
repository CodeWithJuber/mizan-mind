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
scored -1.1 points against no prompt. That is inside the margin of 5 (constant) points that was written down before. [tests: M1]

## Scope
A validation run: it tests a prompt that exists, and claims nothing new. One small hosted model, reached through a command
line that adds text of its own, and two small local models, granite4 and llama3.2 with about three billion parameters
each. Short generated puzzles with one right answer. 60 questions under the tight limit of 900 (constant) tokens, 30
of them under the roomy limit of 2700 (constant) tokens, twenty easier ones for the local models, 3 (constant) repeats each. English only.
The full skill, long tasks, tools, sources and larger models were not tested.

## Layers

### Established
Voting over several answers and self-correction are known ways to spend more tokens. No source was opened in this run,
so none is cited.

### Measured
Roomy limit, hosted model: lite against no prompt gave -1.1 points, with an interval from -5.6 to 2.2.
The point estimate is inside the margin. The interval does not rule out a loss slightly above it. [tests: M1]

Tight limit, hosted model: `consistency` gave -38.9 points against no prompt, from -50.0 to -28.9. Each of
its calls gets a third of the limit. [tests: P1]

Rule by rule, 1320 answers at 1100 (constant) tokens: no rule stood out after correction for 40 (constant) rules. The smallest adjusted p
was 0.20. [tests: P2]

### Inference
S1 and K1. Under the tight limit lite gave -11.1 points against no prompt, from -17.2 to -5.0. With it 115 of
180 answers were cut off, without it 95. All 306 (exploratory) answers that were finished under this limit, in all six arms, were
right (306 (exploratory)). So the whole loss is unfinished answers. This says that the prompt makes the hosted model write more before
it answers. It does not say that the model reasons worse.

S2, K2 and S3. On the two local models together lite gave -17.5 points against no prompt, from -29.2 to -5.0, and
-17.5 against `consistency`, from -28.3 to -5.8. Hardly any answer was cut off there, so this loss is real errors.

Looked at after the run, so it explains and proves nothing: of 120 (exploratory) answers from the local models, 44 (exploratory) were right
without a prompt, 44 (exploratory) with `consistency` and 23 (exploratory) with lite. With lite they said UNKNOWN to a question that has an answer
45 (exploratory) times, without it 19 (exploratory) times. They also skipped the working more often. Answers of 15 (constant) tokens or fewer, hardly
more than the answer line: 78 (exploratory) with lite, 4 (exploratory) of them right, and 48 (exploratory) without, 9 (exploratory) right. Of the longer answers
19 (exploratory) of 42 (exploratory) were right with lite and 35 (exploratory) of 72 (exploratory) without, which is about the same share.

### Conjecture
The prompt says "Apply the method silently; do not narrate internal stages" and "Give a concise answer". A model that
thinks out of sight can follow that at no cost. A small model without hidden thinking has nowhere else to do the working, so it
skips it and guesses, or says UNKNOWN. A version that lets such a model write its working first would then lose less.
That needs fresh questions and a frozen plan of its own.

### Open
A1: whether the hosted model stayed the same model for the whole run. Its name did, and nothing more can be seen from
outside.

Whether lite helps larger models, longer tasks, or work where a wrong but confident answer costs more than no answer. These
puzzles count both as a miss.

Whether the full skill does better than the lite prompt. It was not an arm of this run.

## Given, not learned
The questions come from the same project as the prompt. The kinds include a missing number, a hostile instruction and a wrong
summary, which are things the rules speak about. That favours the prompt, and it lost all the same. The answer format was
explained to every arm.

## Deviations and reruns
none

## What a stronger claim would need
Questions written by people outside the project, larger models, tasks that take many steps, a hosted model whose hidden
thinking can be switched off or measured, and the full skill as an arm.

## Provenance

Every number above was read from these sources by `burhan render`.

| Id | Value | Source | What it is |
| --- | --- | --- | --- |
| E4 | -1.111 | results.json#roomy.points (sha256 4b7d764157b7) | evaluation 1 |
| C4 | 5 | constant | constant |
| E21 | 60 | results.json#reports.hosted_tight.questions (sha256 4b7d764157b7) | evaluation 1 |
| C1 | 900 | constant | constant |
| E22 | 30 | results.json#reports.hosted_roomy.questions (sha256 4b7d764157b7) | evaluation 1 |
| C2 | 2700 | constant | constant |
| C5 | 3 | constant | constant |
| E11 | -5.556 | results.json#roomy.low (sha256 4b7d764157b7) | evaluation 1 |
| E12 | 2.222 | results.json#roomy.high (sha256 4b7d764157b7) | evaluation 1 |
| E9 | -38.89 | results.json#tight_consistency.points (sha256 4b7d764157b7) | evaluation 1 |
| E13 | -50 | results.json#tight_consistency.low (sha256 4b7d764157b7) | evaluation 1 |
| E14 | -28.89 | results.json#tight_consistency.high (sha256 4b7d764157b7) | evaluation 1 |
| E20 | 1320 | results.json#reports.rules.answers (sha256 4b7d764157b7) | evaluation 1 |
| C3 | 1100 | constant | constant |
| C6 | 40 | constant | constant |
| E10 | 0.204 | results.json#smallest_rule_p_holm (sha256 4b7d764157b7) | evaluation 1 |
| E1 | -11.11 | results.json#tight.points (sha256 4b7d764157b7) | evaluation 1 |
| E2 | -17.22 | results.json#tight.low (sha256 4b7d764157b7) | evaluation 1 |
| E3 | -5 | results.json#tight.high (sha256 4b7d764157b7) | evaluation 1 |
| E18 | 115 | results.json#reports.hosted_tight.arms.lite.cut_off (sha256 4b7d764157b7) | evaluation 1 |
| E19 | 180 | results.json#reports.hosted_tight.arms.lite.answers (sha256 4b7d764157b7) | evaluation 1 |
| E17 | 95 | results.json#reports.hosted_tight.arms.baseline.cut_off (sha256 4b7d764157b7) | evaluation 1 |
| X1 | 306 | after_the_run.json#tight_all_arms.finished (sha256 1eaa73a8a60e) | exploratory |
| X2 | 306 | after_the_run.json#tight_all_arms.right_among_finished (sha256 1eaa73a8a60e) | exploratory |
| E5 | -17.5 | results.json#local.points (sha256 4b7d764157b7) | evaluation 1 |
| E6 | -29.17 | results.json#local.low (sha256 4b7d764157b7) | evaluation 1 |
| E7 | -5 | results.json#local.high (sha256 4b7d764157b7) | evaluation 1 |
| E15 | -17.5 | results.json#local_strong.points (sha256 4b7d764157b7) | evaluation 1 |
| E8 | -28.33 | results.json#local_strong.low (sha256 4b7d764157b7) | evaluation 1 |
| E16 | -5.833 | results.json#local_strong.high (sha256 4b7d764157b7) | evaluation 1 |
| X5 | 120 | after_the_run.json#local.lite.answers (sha256 1eaa73a8a60e) | exploratory |
| X6 | 44 | after_the_run.json#local.baseline.right (sha256 1eaa73a8a60e) | exploratory |
| X8 | 44 | after_the_run.json#local.consistency.right (sha256 1eaa73a8a60e) | exploratory |
| X7 | 23 | after_the_run.json#local.lite.right (sha256 1eaa73a8a60e) | exploratory |
| X4 | 45 | after_the_run.json#local.lite.needless_unknown (sha256 1eaa73a8a60e) | exploratory |
| X3 | 19 | after_the_run.json#local.baseline.needless_unknown (sha256 1eaa73a8a60e) | exploratory |
| C7 | 15 | constant | constant |
| X14 | 78 | after_the_run.json#local.lite.short (sha256 1eaa73a8a60e) | exploratory |
| X16 | 4 | after_the_run.json#local.lite.short_right (sha256 1eaa73a8a60e) | exploratory |
| X13 | 48 | after_the_run.json#local.baseline.short (sha256 1eaa73a8a60e) | exploratory |
| X15 | 9 | after_the_run.json#local.baseline.short_right (sha256 1eaa73a8a60e) | exploratory |
| X20 | 19 | after_the_run.json#local.lite.longer_right (sha256 1eaa73a8a60e) | exploratory |
| X18 | 42 | after_the_run.json#local.lite.longer (sha256 1eaa73a8a60e) | exploratory |
| X19 | 35 | after_the_run.json#local.baseline.longer_right (sha256 1eaa73a8a60e) | exploratory |
| X17 | 72 | after_the_run.json#local.baseline.longer (sha256 1eaa73a8a60e) | exploratory |
