# Problem card

Type: empirical
Mode: validation

## Question
Why do two small local models give fewer right answers with the lite prompt of Mizan Mind than with no prompt: because the
prompt is long, because it asks for silence, brevity and an early answer, or because of something else in it?

## In plain words
In the first run two small models got worse when they were given the thinking rules. We do not know why. So we ask fresh
puzzles in four ways: with nothing, with the rules, with a legal text that is just as long but gives no advice, and with
the same rules after the calls to be silent and brief were taken out. If the legal text does as much harm, length is
enough to explain the loss. If the changed rules get answers back, those calls cost them.

## Intention
The person who owns the method asked for this second run, so that the prompt gets corrected where it is at fault, and is
neither defended nor dropped on a guess.

## Gap measure
Pass rate on the same questions, one version minus another, in points. The answers of both models to one question count as
one observation. In the first run lite stood 17.5 points below no prompt, with an interval from 29.2 to 5.0 below.

What practice showed, on practice seeds that are not used here:

TODO: the practice run is under way. Its figures come here before the freeze.

## Strongest baseline
No prompt is the control for `lite` and for `neutral`. `neutral` is the control for length: within one percent of the tokens
of `lite` on both models, and no advice about thinking or answering. `lite` is the control for `open`: every line is the
same except for seven places that ask for silence, brevity or an early answer. The exact changes are in
`experiments/arms.py` (`OPEN_CHANGES`).

## Hypothesis
The loss is real and shows again. A part of it comes from the calls for silence, brevity and an early answer. Length alone
does not explain it. Others have found both effects, so neither idea is new:

- Longer input alone lowers the results of several models, even when all that matters is found (arXiv:2510.05381, arXiv:2402.14848).
- Asking for short answers makes reasoning worse and less stable (arXiv:2504.09586). An answer that comes before the
  reasoning harms it (arXiv:2405.20902). In one system prompt, instructions that put the conclusion first undid a
  reasoning method that worked on its own (arXiv:2603.13351).

Only the abstracts of these five papers were read.

## Tests
"Points" are the first version minus the second. The interval is a 95% bootstrap over questions. Ledger ids:
E1, E2, E3 are the points, lower end and upper end of lite against no prompt (`loss`); E4, E5, E6 of neutral against no
prompt (`length`); E7, E8, E9 of lite against neutral (`content`); E10, E11, E12 of open against lite (`silence`); E13, E14,
E15 of open against no prompt (`repaired`).
- S1: the loss shows again: lite is worse than no prompt, with the whole interval below zero. {pass if E3 < 0}
- S2: the calls for silence cost answers: open is better than lite, with the whole interval above zero. {pass if E11 > 0}
- S3: length alone does not explain the loss: lite is worse than neutral, with the whole interval below zero. {pass if E9 < 0}
- K1: we are wrong about the silence if open is no better than lite, by the points themselves. {pass if E10 > 0}
- K2: we are wrong about the length if neutral loses at least as much as lite, by the points themselves. {pass if E7 < 0}
- M1: open is good enough to use as it is: it loses no more than 5 points against no prompt. {pass if E13 >= -5}
- P1: length costs something: neutral is below no prompt, by the points themselves. {pass if E4 < 0}

How the results will be read, written down before they exist:

- S1 fails: the first loss was partly luck. Then nothing is said about its cause.
- S2 passes: the next lite drops those seven calls, and is tested again before anyone is told that it helps.
- S3 fails and P1 passes with a loss close to that of lite: shorten the prompt first, whatever its words.
- S2 and S3 both fail: the run was too small, or the cause is something that it did not separate, such as the wording about
  unknowns. The claim then says that the cause is still open.
- S2 and S3 are two chances to be right about a cause. Each is wrong by luck in about 2.5% of cases, both together in about 5%.

## Data and seeds
`data/questions.jsonl`: 120 questions of level 1, 12 of each of the ten kinds, made by `experiments/corpus.py` from a random
seed that is shown to nobody and not kept. Sealed until the evaluation. Each question is asked once per version and model.
All versions of a question get the same seed for the model. More questions with one answer each tell more than fewer
questions with repeats: in the first run half of the spread lay between questions.
`data/practice.jsonl` is for the rehearsal only.

## Frozen files
- evaluate.py
- pinned.json

## Evaluation command
python3 evaluate.py data/questions.jsonl results

## Given, not learned
The questions are short puzzles with one right answer, written by the same project as the prompt. The same ten kinds were used
in the first run, so this run tests fresh questions and not a new kind of task. `open` does two things at once: it removes the
calls for silence, and it says in one sentence that working may be written out. A gain belongs to both together. granite4 has a default
instruction in its template that any system prompt replaces, so on that model `neutral`, `lite` and `open` share one more
difference from no prompt.

## Budget
TODO: from the timed practice run. First estimate: 960 answers in about four hours. No money is spent: both models run on this computer.
