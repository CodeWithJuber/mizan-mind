# Problem card

Type: empirical
Mode: validation

## Question
Why do two small local models give fewer right answers with the lite prompt of Mizan Mind than with no prompt: is the plain
length of the prompt enough to explain it, and does a request for written working get answers back?

## In plain words
In the first run two small models got worse when they were given the thinking rules. We do not know why. So we ask fresh
puzzles in five ways: with nothing, with the rules, with a legal text that is just as long but gives no advice, with
the same rules but with a request to write out the working in place of the calls to be silent and brief, and with the
short version of the rules. If the legal text does about as much harm, length is enough to explain the loss.

## Intention
The person who owns the method asked for this second run, so that the prompt gets corrected where it is at fault, and is
neither defended nor dropped on a guess.

## Gap measure
Pass rate on the same questions, one version minus another, in points. The answers of both models to one question count as
one observation. In the first run lite stood 17.5 points below no prompt, with an interval from 29.2 to 5.0 below.

What practice showed, on practice seeds that are not used here:

- Twenty questions, each asked once per version on both models, so 40 answers for each version. Right answers: no prompt 20, `mini`
  14, `open` 12, `neutral` 11, `lite` 9. That is too few to conclude anything, and enough to show where to look.
- No answer was cut off at 900 tokens. The longest had 778. The longest prompt has 2,621 tokens, so with the answer it needs
  3,521 of the 6,144 tokens of context.
- The first wording of `open` only allowed written working. It changed nothing: half of its answers had three tokens or fewer, and 19 of
  40 were the same text as with `lite`. So it was turned into a request. The change was judged by the length of the answers and not by
  the score.
- The request is followed only in part. Answers of 15 tokens or fewer: `lite` 27 of 40, `open` 21, no prompt 19. It was not
  reworded a second time. Instead the evaluation measures the share of such brief answers (`brief`).
- Wrong answers with `neutral` are real mistakes in sums or a needless UNKNOWN, not slips of form.

## Strongest baseline
No prompt is the control for `lite`, `neutral` and `mini`. `neutral` is the control for length: within one percent of the
tokens of `lite` on both models, and no advice about thinking or answering. `lite` is the control for `open`: every line is the
same except in seven places. They asked for silence, brevity or an early answer, and now one asks for written working and the
others agree with it. The exact changes are in `experiments/arms.py` (`OPEN_CHANGES`).

## Hypothesis
The loss is real and shows again, and plain length explains at least half of it. The first draft of this plan (commit
`627bc9d`) expected the calls for silence to be the main cause. Practice pointed the other way, so this was changed before any
real question existed. Others have found both effects, so neither idea is new:

- Longer input alone lowers the results of several models, even when all that matters is found (arXiv:2510.05381, arXiv:2402.14848).
- Asking for short answers makes reasoning worse and less stable (arXiv:2504.09586). An answer that comes before the
  reasoning harms it (arXiv:2405.20902). In one system prompt, instructions that put the conclusion first undid a
  reasoning method that worked on its own (arXiv:2603.13351).

Only the abstracts of these five papers were read.

## Tests
"Points" are the first version minus the second. The interval is a 95% bootstrap over questions. Ledger ids, each as
points, lower end, upper end: E1, E2, E3 lite against no prompt (`loss`); E4, E5, E6 neutral against no prompt (`length`);
E7, E8, E9 lite against neutral (`content`); E10, E11, E12 open against lite (`working`); E13, E14, E15 mini against no
prompt (`short`); E16, E17, E18 mini against lite (`shorter`). E19 is the points of neutral less half the points of lite,
both against no prompt (`length_minus_half_loss`).
- S1: the loss shows again: lite is worse than no prompt, with the whole interval below zero. {pass if E3 < 0}
- S2: length alone does harm: neutral is worse than no prompt, with the whole interval below zero. {pass if E6 < 0}
- S3: a request for written working gets answers back: open is better than lite, with the whole interval above zero. {pass if E11 > 0}
- K1: we are wrong that length explains at least half of the loss if neutral loses less than half as many points as lite. {pass if E19 <= 0}
- K2: we are wrong that length is the main cause if the words of lite clearly add harm: lite is worse than neutral, with the whole interval below zero. {pass if E9 >= 0}
- M1: the short version is safe on these models: mini loses no more than 5 points against no prompt. {pass if E13 >= -5}
- P1: the short version loses less than lite: mini is better than lite, with the whole interval above zero. {pass if E17 > 0}

## How the results will be read
Written down before they exist.

- S1 fails: the first loss was partly luck. Then nothing is said about its cause.
- S1, S2, K1 and K2 pass: length is enough to explain at least half. The advice is then to shorten the prompt for small models before
  its words are discussed. If M1 passes too, `mini` is the version to give them.
- K2 fires: the words add harm beyond the length. The next run looks for which ones.
- S3 passes: the request for written working is proposed for lite, and tested again before anyone is told that it helps.
- S3 fails, and `open` has about as many brief answers as `lite`: the request was not followed. Then the run says that such a request inside a
  long prompt does not work on these models. It says nothing about whether written working would help.
- S2 and S3 both fail: the cause is still open, and the claim says so.
- K1 and M1 go by the points themselves and not by their intervals, so luck can tip them when the points lie near the line. The
  claim gives the intervals beside them.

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
in the first run, so this run tests fresh questions and not a new kind of task. `open` does two things at once: it drops the
calls for silence and it asks for written working. A gain belongs to both together. `mini` is shorter than `lite` and also says
other things, so a difference between them is not proof about length. granite4 has a default instruction in its template that any
system prompt replaces, so on that model every version with a prompt shares one more difference from no prompt.

## Budget
1,200 answers: 120 questions, five versions, two models. One question took 156 seconds for all ten answers in practice, so
about 5.2 hours on four processor cores. With the spread seen in practice, a difference of 8 to 9 points is found in four of five
cases. The first run found 17.5. A run that stops goes on with the same command. No money is spent: both models run on this computer.
