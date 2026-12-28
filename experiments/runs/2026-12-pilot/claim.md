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
scored {{E4:.1f}} points against no prompt. That is inside the margin of {{C4}} points that was written down before. But that part
could hardly have shown a gain: {{X32}} of {{X33}} answers were right without a prompt. [tests: M1]

## Scope
A validation run: it tests a prompt that exists, and claims nothing new. One small hosted model, reached through a command
line that adds text of its own, and two small local models, granite4 and llama3.2 with about three billion parameters
each. Short generated puzzles with one right answer. {{E21}} questions under the tight limit of {{C1}} tokens, {{E22}}
of them under the roomy limit of {{C2}} tokens, twenty easier ones for the local models, {{C5}} repeats each. The rule-by-rule part had {{E25}} other questions,
each asked once per combination of rules. English only.
The full skill, long tasks, tools, sources and larger models were not tested.

## Layers

### Established
Voting over several answers and self-correction are known ways to spend more tokens. No source on these methods was opened in this run,
so none is cited.

### Measured
Roomy limit, hosted model: lite against no prompt gave {{E4:.1f}} points, with an interval from {{E11:.1f}} to {{E12:.1f}}.
The point estimate is inside the margin. The interval does not rule out a loss slightly above it. [tests: M1]

Tight limit, hosted model: `consistency` gave {{E9:.1f}} points against no prompt, from {{E13:.1f}} to {{E14:.1f}}. Each of
its calls gets a third of the limit. [tests: P1]

Rule by rule, {{E20}} answers at {{C3}} tokens: no single rule stood out after correction for {{C6}} rules. The smallest adjusted p
was {{E10:.2f}} in the run, which draws it at random, and {{X41:.2f}} when every case is counted. This part could show which rules make answers longer or shorter, not which make them wiser. [tests: P2]

### Inference
S1 and K1. Under the tight limit lite gave {{E1:.1f}} points against no prompt, from {{E2:.1f}} to {{E3:.1f}}. With it {{E18}} of
{{E19}} answers were cut off, without it {{E17}}. All {{X1}} answers that were finished under this limit, in all six arms, were
right ({{X2}}). So the whole loss is unfinished answers. The prompt makes the hosted model write more before it answers: with room to
finish, {{X35:.0f}} tokens on average against {{X34:.0f}}. It does not show that the model reasons worse.

S2 and K2. On the two local models together lite gave {{E5:.1f}} points against no prompt, from {{E6:.1f}} to {{E7:.1f}}. Hardly any
answer was cut off there, so this loss is real errors.

S3. Against `consistency` lite gave {{E15:.1f}} points on the local models, from {{E8:.1f}} to {{E16:.1f}}. This is almost the same
finding again and not a second one. The first of the three votes has the same seed as the single answer, and {{X27}} of the {{X5}}
`consistency` answers of the local models are the same text, word for word.

The other arms had no test of their own. On the hosted model under the tight limit mini gave {{X36:.1f}} points against no
prompt, a single sentence that asks for a check {{X37:.1f}}, and refine {{X38:.1f}}. Under the roomy limit consistency gave
{{X39:.1f}} and refine {{X40:.1f}}.

Looked at after the run, so it explains and proves nothing. Rules as a whole: the one combination without any rule had {{X28}} of
{{X29}} answers right, {{X30:.0f}}%. The other combinations hold about half of the rules each and had {{X31:.0f}}%. No single rule stands
out, but about half of them at once, with the line that introduces them, went with fewer finished answers.

Also after the run, on the local models: {{X6}} of {{X5}} answers were right without a prompt, {{X8}} with `consistency` and {{X7}} with lite.
With lite they said UNKNOWN to a question that has an answer {{X4}} times, without it {{X3}} times. Answer by answer,
{{X21}} that were right without a prompt were wrong with lite, and {{X22}} went the other way. Of the {{X21}}, {{X25}} became another wrong
answer, {{X24}} became UNKNOWN and {{X26}} had no answer in the form the grader reads. Only {{X23}} went from a longer answer to one of {{C7}} tokens or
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

