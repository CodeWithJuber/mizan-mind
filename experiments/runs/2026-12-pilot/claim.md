# Claim

Status: claimed
<!-- draft | claimed | machine_checked | independently_checked | human_explained | peer_reviewed | accepted
Do not type a status: `burhan promote LEVEL` checks its proof and writes the line above.
Measured numbers are never typed. Add them to evidence.json and write {{E1}} or {{E1:.1f}} here.
Write only under the headings below. Text above them or under another heading is refused. -->

## What failed
K1: FAIL. we are wrong if lite is worse than no prompt on the hosted model at 900 tokens, with the whole interval below zero. {pass if E3 >= 0}

K2: FAIL. we are wrong if lite is worse than no prompt on the two local models together, with the whole interval below zero. {pass if E7 >= 0}

S1: FAIL. on the hosted model at 900 tokens, lite is better than no prompt: the lower end of the interval is above zero. {pass if E2 > 0}

S2: FAIL. on the two local models together, lite is better than no prompt: the lower end of the interval is above zero. {pass if E6 > 0}

S3: FAIL. on the two local models together, lite is better than `consistency`: the lower end of the interval is above zero. {pass if E8 > 0}

<!-- `burhan failures` writes one line here for every failed test and fired kill test, and nothing else
belongs here. Say why a test failed, with its numbers, under Inference. -->

## Claim
The idea behind this run is wrong for these models and these questions. The lite prompt did not raise the number of
right answers in any condition, and both kill tests fired: see What failed. With room to finish, the hosted model
scored {{E4:.1f}} points against no prompt. That is inside the margin of {{C4}} points that was written down before. [tests: M1]

## Scope
A validation run: it tests a prompt that exists, and claims nothing new. One small hosted model, reached through a command
line that adds text of its own, and two small local models, granite4 and llama3.2 with about three billion parameters
each. Short generated puzzles with one right answer. {{E21}} questions under the tight limit of {{C1}} tokens, {{E22}}
of them under the roomy limit of {{C2}} tokens, twenty easier ones for the local models, {{C5}} repeats each. English only.
The full skill, long tasks, tools, sources and larger models were not tested.

## Layers

### Established
Voting over several answers and self-correction are known ways to spend more tokens. No source was opened in this run,
so none is cited.

### Measured
Roomy limit, hosted model: lite against no prompt gave {{E4:.1f}} points, with an interval from {{E11:.1f}} to {{E12:.1f}}.
The point estimate is inside the margin. The interval does not rule out a loss slightly above it. [tests: M1]

Tight limit, hosted model: `consistency` gave {{E9:.1f}} points against no prompt, from {{E13:.1f}} to {{E14:.1f}}. Each of
its calls gets a third of the limit. [tests: P1]

Rule by rule, {{E20}} answers at {{C3}} tokens: no rule stood out after correction for {{C6}} rules. The smallest adjusted p
was {{E10:.2f}}. [tests: P2]

### Inference
S1 and K1. Under the tight limit lite gave {{E1:.1f}} points against no prompt, from {{E2:.1f}} to {{E3:.1f}}. With it {{E18}} of
{{E19}} answers were cut off, without it {{E17}}. All {{X1}} answers that were finished under this limit, in all six arms, were
right ({{X2}}). So the whole loss is unfinished answers. This says that the prompt makes the hosted model write more before
it answers. It does not say that the model reasons worse.

S2, K2 and S3. On the two local models together lite gave {{E5:.1f}} points against no prompt, from {{E6:.1f}} to {{E7:.1f}}, and
{{E15:.1f}} against `consistency`, from {{E8:.1f}} to {{E16:.1f}}. Hardly any answer was cut off there, so this loss is real errors.

Looked at after the run, so it explains and proves nothing: of {{X5}} answers from the local models, {{X6}} were right
without a prompt, {{X8}} with `consistency` and {{X7}} with lite. With lite they said UNKNOWN to a question that has an answer
{{X4}} times, without it {{X3}} times. They also skipped the working more often. Answers of {{C7}} tokens or fewer, hardly
more than the answer line: {{X14}} with lite, {{X16}} of them right, and {{X13}} without, {{X15}} right. Of the longer answers
{{X20}} of {{X18}} were right with lite and {{X19}} of {{X17}} without, which is about the same share.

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

