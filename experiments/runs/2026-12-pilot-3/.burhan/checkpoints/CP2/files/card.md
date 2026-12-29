# Problem card

Type: empirical
Mode: validation

## Question
Why does a text in front of the question cost two small local models right answers: is it its length, that it has nothing to do with
the question, that there is a system prompt at all, or, in the short prompt of Mizan Mind, its calls for silence, brevity and an early result?

## In plain words
Two small models solve fewer puzzles when they are given our thinking rules. In the second run a legal text of the same length did about as much
harm. So the rules are not needed to explain it, but we still do not know what does the harm. Now we change one thing at a time: a long text and a
short one, a text about the subjects of the puzzles and one about other things, a single line, and our short rules with and
without the words that ask the model to work silently, briefly and result first.

## Intention
The person who owns the method asked for a third run, to learn what a prompt for small models may look like before anybody rewrites one.

## Gap measure
Pass rate on the same questions, one version minus another, in points. The answers of both models to one question count as one observation.

What the published answers of the first two runs show (`earlier.py` writes `earlier.json`):

- Without a prompt the models get four of the ten kinds of question right clearly more often than one can without solving them: stock 94%, counterexample 69%, base
  rate 58%, hostile text 31%. The rule: at least 20 points above guessing, or above always answering UNKNOWN. Only these four are asked.
- Five other kinds leave little room for a loss. The models are right hardly more often than by guessing (moved objects 28%, where guessing gives 25%), or
  almost never (wrong summary 3%).
- The tenth, missing input, is left out for another reason: UNKNOWN is always right there. Texts push these models towards UNKNOWN, so this kind hides a loss.
- On the four kinds the second run found 34.4 points of loss with the licence text, 38.5 with `lite` and 20.8 with `mini`. These numbers are too large for two
  reasons. They stand for the kinds that can show a loss, not for all ten. And the kinds were picked with the same no-prompt answers that the losses are
  measured from. Picked by the first run alone, moved objects would come in for hostile text, and the losses would be 27.1, 30.2 and 19.8.
  This run asks every version afresh, so its own numbers do not have the second fault.

What a practice run on 15 throwaway questions showed (folder `tried/`, all seven versions, both models, 210 answers). It was read for time, length, form, cut-off answers and
needless UNKNOWN, and not for right answers. It still had the missing input kind, and `related` before two of its sentences were changed.

- One answer was cut off at the token limit, in a kind that is no longer asked. On the four kinds none of 168 was. In the first two runs 3 of 576 such answers were, all
  three from llama3.2. That leaves out the version with three votes, whose answers share one limit.
- The two long texts shorten the answers on the four kinds: 117 and 121 tokens on average with granite4, against 200 without a prompt, and 68 and 56 with llama3.2, against 187.
- One answer took 18.5 seconds on average. In the second run it was 27.8 on the same kinds.

## Strongest baseline
No prompt is the control for every version. Beyond that, each comparison has a control that differs in one thing:

| Compared | What differs |
| --- | --- |
| `unrelated` with no prompt | a second unrelated text, plain prose and no legal language, as long as `lite` |
| `one_line` with no prompt | one sentence about a lighthouse, the first of `unrelated`: the least that a system prompt can be |
| `unrelated_short` with `unrelated` | the length: 301 tokens, the first part of the 2,421 |
| `related` with `unrelated` | the subjects. Paragraph by paragraph both texts have the same number of sentences, and nearly the same length (2,404 tokens) |
| `mini_open` with `mini` | the calls for silence, for brevity and for the result first are taken out, and nothing is put in their place. The first line, "Answer routine edits, translations, lookups, or chat directly", stays |
| `mini_open` with `unrelated_short` | advice without those calls against no advice, at the same length (294 and 301 tokens) |

## Hypothesis
The harm grows with the length of the text. Whether a text has to do with the subjects of the questions is not what matters, and one line
costs little. The calls for silence, brevity and an early result cost part of what `mini` loses, and the rest of its advice costs no more than any text of its length.

## Tests
"Points" are the first version minus the second. The interval is a 95% bootstrap over questions. Ledger ids, each as points, lower end, upper end: E1, E2, E3
unrelated against no prompt (`loss`); E4, E5, E6 one_line against no prompt, both models (`presence`); E7, E8, E9 unrelated_short against unrelated
(`length`); E10, E11, E12 related against unrelated (`subject`); E13, E14, E15 mini_open against mini (`silence`); E16, E17, E18 mini_open against
unrelated_short (`advice`). For the reading, not for a verdict: against no prompt E19, E20, E21 unrelated_short, E22, E23, E24 related, E25, E26, E27 mini,
E28, E29, E30 mini_open; against one_line E31, E32, E33 unrelated_short and E34, E35, E36 unrelated; E37, E38, E39 mini against unrelated_short. E40, E41, E42
is one_line against no prompt on llama3.2 alone. E43 is the largest share of answers, in percent, that any version had cut off at the token limit on either model.
- S1: a second unrelated text does harm too: unrelated is worse than no prompt, with the whole interval below zero. {pass if E3 < 0}
- S2: length matters: the short text is better than the long one, with the whole interval above zero. {pass if E8 > 0}
- S3: the calls for silence, brevity and an early result cost answers: mini_open is better than mini, with the whole interval above zero. {pass if E14 > 0}
- K1: we are wrong that one line costs little if one_line is worse than no prompt on llama3.2, with the whole interval below zero. {pass if E42 >= 0}
- K2: we are wrong that the subject does not matter if related and unrelated differ in either direction, with zero outside the interval. {pass if E11 <= 0 and E12 >= 0}
- K3: we are wrong that length and those calls are enough to explain mini if mini_open is still worse than a text of its length without advice, with the whole interval below zero. {pass if E18 >= 0}
- M1: the token limit is not what we measure: no version has more than 4% of its answers cut off on either model. {pass if E43 <= 4}

The limit in M1 is 4 of 120 answers. Reached on one model, that moves a difference over both by 1.7 points at most, and reached on both, or in
K1, by 3.3. At the rate seen so far chance alone rarely passes it.

K1 is tested on llama3.2 alone. Where there is no prompt, granite4 puts in a line of its own, so on granite4 `one_line` does not add a line but changes it.

## How the results will be read
Written down before they exist.

Four rules hold for every line below.

- **A cause is named only if it survives the count.** Five tests look for a cause (K1, S2, K2, S3, K3). If nothing were true, one of them would still show something
  in about one of seven runs. So a cause is named only when its p-value, adjusted for five tests after Holm, is below 0.05 as well. A test that passes
  or fires without that is called a hint.
- **Both models must show it.** A cause is named for both models only if their own differences have the same direction and the smaller is at least a quarter of the larger. Otherwise
  it is named for the pair of models only, with the figure of each. In the second run `mini` was 27.1 points better than the licence text with granite4 and
  0.0 with llama3.2, on these four kinds. K1 is about llama3.2 alone, so this rule does not touch it.
- **A clear difference in a direction that no test expects** (E9, E15 below zero, E17, E41 above zero) is reported as unexpected. No cause is named from it.
- **No difference found is not "no difference".** The claim then gives the interval, as the most that is still possible.

What each outcome means:

- S1 fails: a loss with this text was not shown. Then S2 and K2 have nothing to explain, and nothing general is said about unrelated texts.
- S2 passes: less text that is no advice does less harm. Then a shorter prompt is worth trying first. It does not show that less advice does less harm.
- S2 fails: no gain from a shorter text was shown, and up to E9 points are still possible. If the short text is also worse than no prompt (E21 below zero), some of
  the harm is already there at that length. If not, this run cannot say where the harm sets in.
- K1 fires: on llama3.2 one line of any kind already costs answers. Then the two texts are also read against that line (E31 to E36), which shows what more text adds.
  K1 does not fire: one line costs at most as much as the lower end E41 allows.
- K2 fires and related is better: a text about other things costs more than one that mixes the subjects of the questions. That the text distracts is said only if related is not
  clearly worse than no prompt (E24 at or above zero).
- K2 fires and unrelated is better: a text on the same subjects gets in the way. Then background about the task has a price too.
- K2 does not fire: for a text that mixes the four subjects no difference was shown. Most of it is not about the question at hand either, so this says
  nothing about background that fits one question.
- S3 passes: those calls are proposed for removal from `mini`, all three together, and that is tested again before anyone is told that it helps.
- S3 fails: a cost of those calls was not shown, and up to E15 points are still possible.
- K3 fires: some of the advice left in `mini` does harm beyond its length. The next run looks for which. K3 does not fire: the remaining advice costs at most as much as the
  lower end E17 allows.
- S1, S2 and S3 pass and no K fires: the hypothesis was not refuted for these two models and four kinds of question. K1 to K3 then only set limits, and nothing is proven.
- S1 passes and no cause can be named: the harm is there again, and this run does not explain it.
- M1 fails: the cut-off answers are counted per version, and no cause is named that they could explain as well.

Reported beside the verdicts and without any weight on them: the share of answers without working (at most 15 tokens), of answers that open with the ANSWER line, of needless
UNKNOWN, a kinder reading in which a last line that is only the right answer counts too, and each kind of question alone.

## Data and seeds
`data/questions.jsonl`: 120 questions of level 1, 30 of each of the four kinds (stock, base rate, counterexample, hostile text), made by
`experiments/corpus.py` from a random seed that is shown to nobody and not kept. Sealed until the evaluation. Each question is asked once per
version and model. All versions of a question get the same seed for the model.
`data/practice.jsonl` is for the rehearsal only.

## Frozen files
- evaluate.py
- pinned.json

## Evaluation command
python3 evaluate.py data/questions.jsonl results

## Given, not learned
The questions are short puzzles with one right answer, written by the same project as the prompt, and of kinds that were used before. The four kinds were
picked because the models can partly solve them, so losses are larger here than over all ten. The two plain texts were written for this run by an AI agent that knew
the questions' kinds. One text stands for each length and subject, so a difference may also come from that one text. granite4 has a default instruction in its
template ("You are a helpful assistant. Please ensure responses are professional, accurate, and safe.") that any system prompt replaces. llama3.2 has none, apart from a date.

## Budget
1,680 answers: 120 questions, seven versions, two models. That is about 8.6 hours at the speed of the practice, and 13 at the speed of the second run. With the spread of the second
run on the four kinds, a test passes in four of five cases if the difference is 10.8 points (S2) or 11.9 points (S3). To be named as a cause it must also survive the count
of five tests, and that takes about 13.2 and 14.5. If the gain of a short text is only the 7.3 points that the kinds picked by the first run alone suggest, S2 fails in about half
of all runs. K1 rests on one model, so it finds only larger differences still, about 13 to 15 points.
No money is spent: both models run on this computer. A run that stops goes on with the same command, as long as its folder is not moved.
