# Claim

Status: machine_checked


## What failed
M1: FAIL. the short version is safe on these models: mini loses no more than 5 points against no prompt. {pass if E13 >= -5}

S3: FAIL. a request for written working gets answers back: open is better than lite, with the whole interval above zero. {pass if E11 > 0}



## Claim
On these puzzles and with these two small local models the loss of the first run shows again: the lite prompt gives
-18.8 points of right answers against no prompt, from -25.4 to -12.5. A licence text of the same length, which gives no advice,
costs about as many: -18.3 points, from -24.6 to -12.5. So the words of lite are not needed to explain at least half of its loss. One
unrelated text in the same place does that. What it is about this text was not separated: its length, that it has nothing to do with
the question, or that there is a system prompt at all. This does not show that the words of lite are harmless (see Inference). [tests: S1, S2, K1, K2]

## Scope
A validation run: it tests a prompt that exists, and claims no new idea. Two small local models, granite4 and llama3.2 with
about three billion parameters each, at one token limit (900 (constant)) and temperature 0.7 (constant). 120 (exploratory) fresh puzzles with one right answer, of the same ten
kinds as in the first run, each asked once per version and model, 1200 answers in all, 3 (exploratory) of them cut off at the limit. The prompt is given as a
system prompt. English only.

Larger models, hosted models, long tasks, tools, sources and the full skill were not tested.

## Layers

### Established
Some papers report that longer input alone lowers the results of several models (arXiv:2510.05381, arXiv:2402.14848), and that
asking for short answers makes reasoning worse (arXiv:2504.09586). For the harm of an answer that comes before the reasoning the
support is thinner: one paper studies an answer that is already there (arXiv:2405.20902), another a single puzzle (arXiv:2603.13351).
Only the abstracts of these five papers were read.

### Measured
Lite against the licence text, in right answers: -0.4 points, from -6.25 to 5.8. No clear difference was found. The interval still leaves room for
the words of lite to cost or to give back several points. [tests: K2]

The licence text loses more than half of what lite loses. Its points less half the points of lite are -9.0. The frozen test looks only at that number.
Its interval, computed afterwards, runs from -14.2 (exploratory) to -4.2 (exploratory). [tests: K1]

The short version, mini, does better than lite by 8.3 points, from 2.5 to 14.2. [tests: P1]

### Inference
What the card said before the run about this outcome: length is enough to explain at least half, and the advice is to shorten
the prompt for small models before its words are discussed. That rule was written without a short text to compare with, and it says more than the run
can show. What was seen is: mini was better than lite on granite4, not on llama3.2, and worse than no prompt over both models together.

M1. The short version is not safe on these models. Mini gives -10.4 points against no prompt, from -17.1 to -3.8, and the
line was a loss of 5 (constant). So no version of the prompt that was tried here is one to give them.

S3. That a request for written working gets answers back was not shown. Open gives 5.8 points against lite, from -0.4 to 12.5. The
interval just includes zero, so a gain is neither shown nor ruled out. A kinder reading of the form of the answers, which the checker tried
after seeing them, would tip this test. The frozen verdict stands. Even so open stays below no prompt, by -12.9 points, from -18.3 to -7.5. Looked at
afterwards, its effect seems to depend on the kind of question. Right answers with open and with lite: base rates 12 (exploratory) and 3 (exploratory), counterexamples 14 (exploratory) and 8 (exploratory),
stock 14 (exploratory) and 17 (exploratory).

**On granite4 the words of lite do have an effect of their own: they make answers brief.** Of 120 (exploratory) answers there, 84 (exploratory) had 15 (constant) tokens or fewer with lite and
43 (exploratory) with the licence text: 34.2 (exploratory) points more, from 25.8 (exploratory) to 42.5 (exploratory). On llama3.2 no such difference was found (78 (exploratory) and 84 (exploratory): -5.0 (exploratory) points, from -13.3 (exploratory) to
3.3 (exploratory)). This had no test of its own. So equal losses need not have the same cause. Both models together, of 240 (exploratory) answers each: 94 brief ones without a prompt,
131 with mini, 162 with lite, 127 with the licence text, 124 with open. The request in open was followed in part: the card foresaw a request that is
followed and one that is not, and not this case in between.

Each model alone, looked at after the run, in points against no prompt:

- granite4: lite -25.0 (exploratory) (-33.3 (exploratory) to -16.7 (exploratory)), licence text -20.0 (exploratory) (-29.2 (exploratory) to -11.7 (exploratory)), mini -8.3 (exploratory) (-18.3 (exploratory) to 1.7 (exploratory)). Lite
  against the licence text is -5.0 (exploratory), from -13.3 (exploratory) to 2.5 (exploratory). Mini against lite is 16.7 (exploratory), from 7.5 (exploratory) to 26.7 (exploratory).
- llama3.2: lite -12.5 (exploratory) (-21.7 (exploratory) to -3.3 (exploratory)), licence text -16.7 (exploratory) (-25.0 (exploratory) to -8.3 (exploratory)), mini -12.5 (exploratory) (-20.8 (exploratory) to -4.2 (exploratory)). Lite
  against the licence text is 4.2 (exploratory), from -3.3 (exploratory) to 12.5 (exploratory). Mini against lite is 0.0 (exploratory), from -7.5 (exploratory) to 7.5 (exploratory).

So the near zero between lite and the licence text is the average of two differences with opposite signs, neither of them clear. The better result
of mini (P1) comes from granite4. On llama3.2 no difference between the short prompt and the long one was found. That mini is worse than no prompt is not
clear on granite4 alone.

A harm that grows in step with the length does not fit well when both models are taken together. Mini adds about an eighth of the tokens that lite adds, and
its points are more than half of those of lite. The "more than half" is less sure than it sounds: mini less half of lite is -1.0 (exploratory) points, from -6.5 (exploratory) to 4.4 (exploratory). At least three
readings are left. The harm of length sets in early and then levels off. Any text in this place harms. Or mini harms with its words: it carries the same
calls as lite to work silently and to lead with the result.

Answer by answer, also after the run. Of the 105 (exploratory) answers that were right without a prompt, 56 (exploratory) were not right with lite, and 11 (exploratory) went the other way, a net loss of
45 (exploratory). With the licence text it was 55 (exploratory) and 11 (exploratory), a net loss of 44 (exploratory). Much of this coming and going is chance: in the first run about 30% (exploratory) of the right answers without a
prompt were wrong when the same question was asked again (from only 20 (exploratory) questions, so between 19% (exploratory) and 45% (exploratory)). So only the net loss counts as harm. Four of the ten kinds of question carry most of it, 37 (exploratory) with lite and
33 (exploratory) with the licence text: base rates, counterexamples, hostile text and stock. In most other kinds few answers were right to begin with.

The first run named the wording of lite about unknowns as a possible cause. This run speaks against it as the main one. UNKNOWN to a question that has an
answer came 39 (exploratory) times without a prompt, 101 (exploratory) times with lite and 89 (exploratory) times with the licence text, which says nothing about unknowns.

### Conjecture
For llama3.2 it may be enough that any text at all stands in front of the question, or that mini and lite share the words that harm. For granite4 the loss
seems to grow with the length. These are guesses from one run, made after looking. The checker asked ten new questions with a licence text cut to
about the length of mini. It did about as badly as the whole one. That is far too small to settle it, and is in the first report.

A request for written working may help granite4: open against lite gave 10.0 (exploratory) points there, from 0.8 (exploratory) to 19.2 (exploratory), and 1.7 (exploratory) on llama3.2, from -5.8 (exploratory) to
10.0 (exploratory). It is one of several looks at each model alone, so it is a reason to test it and not a result.

### Open
A1: whether the two local models are the same builds as in the first run. This run pins their digests. The first run kept only their names.

What it is about a text in front of the question that harms: its length, that it is unrelated, or that it is there at all. Three
comparisons are missing. The licence text cut to the length of mini, and to one or two lengths in between, tells length from the mere presence of a text.
A text of the same length that belongs to the task and gives no advice, or plain filler, tells whether it matters that the text is unrelated. And mini without its calls for silence
shows whether those harm.

Whether the prompt helps or harms larger models and longer work. This run says nothing about it.

## Given, not learned
The hypothesis and the tests were turned round after practice and before any real question existed. The first draft (commit `627bc9d`) expected that a
part of the loss comes from the calls for silence, and that length alone does not explain it. The frozen card says that the draft held those calls for the
main cause. That is not what the draft says. By the draft's own reading rules this result would have left the cause open. The practice answers behind the change are not in this folder,
so nobody can check them here.

Seven tests are read, each at its own line, without a correction for their number. S1 and S2 are far from the line. P1 is nearer.

The questions come from the same project as the prompt, and their ten kinds were used in the first run. A gain or loss here is about fresh questions of a known kind.

Every question tells the model to answer UNKNOWN when the text is not enough, in all five versions.

The grader wants the answer in the form that was asked for. The checker found one right answer that it marked wrong for extra words, and no verdict changes with it.

"The checker" is a separate AI agent that worked on a copy with its own code. Its reports lie beside this claim (`verification_report*.md`). The text of the claim was
revised after each check that ended in "partly". The numbers and verdicts were confirmed each time. No person has checked this run yet.

Open does two things at once: it drops the calls for silence and brevity, and it asks for written working.

Mini is shorter than lite and says some of the same things and some others, so the difference between them is no proof about length.

granite4 has a default instruction in its template that any system prompt replaces. So on that model every version with a prompt shares one more
difference from no prompt. llama3.2 lost answers too.

## Deviations and reruns
none

## What a stronger claim would need
The three missing comparisons named under Open. Several answers to each question, so that chance can be told from harm. Questions written by people outside
the project, more models and larger ones, tasks that take many steps, and a second run of the same plan by someone else.

## Provenance

Every number above was read from these sources by `burhan render`.

| Id | Value | Source | What it is |
| --- | --- | --- | --- |
| E1 | -18.75 | results.json#loss.points (sha256 ff64291fe2a8) | evaluation 1 |
| E2 | -25.42 | results.json#loss.low (sha256 ff64291fe2a8) | evaluation 1 |
| E3 | -12.5 | results.json#loss.high (sha256 ff64291fe2a8) | evaluation 1 |
| E4 | -18.33 | results.json#length.points (sha256 ff64291fe2a8) | evaluation 1 |
| E5 | -24.58 | results.json#length.low (sha256 ff64291fe2a8) | evaluation 1 |
| E6 | -12.5 | results.json#length.high (sha256 ff64291fe2a8) | evaluation 1 |
| C1 | 900 | constant | constant |
| C4 | 0.7 | constant | constant |
| X25 | 120 | after_the_run.json#questions (sha256 beb267d5810e) | exploratory |
| E31 | 1200 | results.json#answers (sha256 ff64291fe2a8) | evaluation 1 |
| X57 | 3 | after_the_run.json#cut_off (sha256 beb267d5810e) | exploratory |
| E7 | -0.4167 | results.json#content.points (sha256 ff64291fe2a8) | evaluation 1 |
| E8 | -6.25 | results.json#content.low (sha256 ff64291fe2a8) | evaluation 1 |
| E9 | 5.833 | results.json#content.high (sha256 ff64291fe2a8) | evaluation 1 |
| E19 | -8.958 | results.json#length_minus_half_loss (sha256 ff64291fe2a8) | evaluation 1 |
| X19 | -14.17 | after_the_run.json#neutral_beyond_half_of_lite.low (sha256 beb267d5810e) | exploratory |
| X20 | -4.167 | after_the_run.json#neutral_beyond_half_of_lite.high (sha256 beb267d5810e) | exploratory |
| E16 | 8.333 | results.json#shorter.points (sha256 ff64291fe2a8) | evaluation 1 |
| E17 | 2.5 | results.json#shorter.low (sha256 ff64291fe2a8) | evaluation 1 |
| E18 | 14.17 | results.json#shorter.high (sha256 ff64291fe2a8) | evaluation 1 |
| E13 | -10.42 | results.json#short.points (sha256 ff64291fe2a8) | evaluation 1 |
| E14 | -17.08 | results.json#short.low (sha256 ff64291fe2a8) | evaluation 1 |
| E15 | -3.75 | results.json#short.high (sha256 ff64291fe2a8) | evaluation 1 |
| C3 | 5 | constant | constant |
| E10 | 5.833 | results.json#working.points (sha256 ff64291fe2a8) | evaluation 1 |
| E11 | -0.4167 | results.json#working.low (sha256 ff64291fe2a8) | evaluation 1 |
| E12 | 12.5 | results.json#working.high (sha256 ff64291fe2a8) | evaluation 1 |
| E23 | -12.92 | results.json#repaired.points (sha256 ff64291fe2a8) | evaluation 1 |
| E24 | -18.33 | results.json#repaired.low (sha256 ff64291fe2a8) | evaluation 1 |
| E25 | -7.5 | results.json#repaired.high (sha256 ff64291fe2a8) | evaluation 1 |
| X85 | 12 | after_the_run.json#arms.open.right_by_kind.base_rate (sha256 beb267d5810e) | exploratory |
| X86 | 3 | after_the_run.json#arms.lite.right_by_kind.base_rate (sha256 beb267d5810e) | exploratory |
| X87 | 14 | after_the_run.json#arms.open.right_by_kind.counterexample (sha256 beb267d5810e) | exploratory |
| X88 | 8 | after_the_run.json#arms.lite.right_by_kind.counterexample (sha256 beb267d5810e) | exploratory |
| X89 | 14 | after_the_run.json#arms.open.right_by_kind.stock (sha256 beb267d5810e) | exploratory |
| X90 | 17 | after_the_run.json#arms.lite.right_by_kind.stock (sha256 beb267d5810e) | exploratory |
| X45 | 84 | after_the_run.json#by_model.granite4.arms.lite.brief (sha256 beb267d5810e) | exploratory |
| C2 | 15 | constant | constant |
| X46 | 43 | after_the_run.json#by_model.granite4.arms.neutral.brief (sha256 beb267d5810e) | exploratory |
| X73 | 34.17 | after_the_run.json#by_model.granite4.brief_points_lite_against_neutral.points (sha256 beb267d5810e) | exploratory |
| X74 | 25.83 | after_the_run.json#by_model.granite4.brief_points_lite_against_neutral.low (sha256 beb267d5810e) | exploratory |
| X75 | 42.5 | after_the_run.json#by_model.granite4.brief_points_lite_against_neutral.high (sha256 beb267d5810e) | exploratory |
| X47 | 78 | after_the_run.json#by_model.llama3_2.arms.lite.brief (sha256 beb267d5810e) | exploratory |
| X48 | 84 | after_the_run.json#by_model.llama3_2.arms.neutral.brief (sha256 beb267d5810e) | exploratory |
| X76 | -5 | after_the_run.json#by_model.llama3_2.brief_points_lite_against_neutral.points (sha256 beb267d5810e) | exploratory |
| X77 | -13.33 | after_the_run.json#by_model.llama3_2.brief_points_lite_against_neutral.low (sha256 beb267d5810e) | exploratory |
| X78 | 3.333 | after_the_run.json#by_model.llama3_2.brief_points_lite_against_neutral.high (sha256 beb267d5810e) | exploratory |
| X6 | 240 | after_the_run.json#arms.lite.answers (sha256 beb267d5810e) | exploratory |
| E26 | 94 | results.json#brief_answers.baseline (sha256 ff64291fe2a8) | evaluation 1 |
| E30 | 131 | results.json#brief_answers.mini (sha256 ff64291fe2a8) | evaluation 1 |
| E27 | 162 | results.json#brief_answers.lite (sha256 ff64291fe2a8) | evaluation 1 |
| E28 | 127 | results.json#brief_answers.neutral (sha256 ff64291fe2a8) | evaluation 1 |
| E29 | 124 | results.json#brief_answers.open (sha256 ff64291fe2a8) | evaluation 1 |
| X26 | -25 | after_the_run.json#by_model.granite4.points.lite_against_none.points (sha256 beb267d5810e) | exploratory |
| X61 | -33.33 | after_the_run.json#by_model.granite4.points.lite_against_none.low (sha256 beb267d5810e) | exploratory |
| X62 | -16.67 | after_the_run.json#by_model.granite4.points.lite_against_none.high (sha256 beb267d5810e) | exploratory |
| X27 | -20 | after_the_run.json#by_model.granite4.points.neutral_against_none.points (sha256 beb267d5810e) | exploratory |
| X63 | -29.17 | after_the_run.json#by_model.granite4.points.neutral_against_none.low (sha256 beb267d5810e) | exploratory |
| X64 | -11.67 | after_the_run.json#by_model.granite4.points.neutral_against_none.high (sha256 beb267d5810e) | exploratory |
| X28 | -8.333 | after_the_run.json#by_model.granite4.points.mini_against_none.points (sha256 beb267d5810e) | exploratory |
| X65 | -18.33 | after_the_run.json#by_model.granite4.points.mini_against_none.low (sha256 beb267d5810e) | exploratory |
| X66 | 1.667 | after_the_run.json#by_model.granite4.points.mini_against_none.high (sha256 beb267d5810e) | exploratory |
| X49 | -5 | after_the_run.json#by_model.granite4.points.lite_against_neutral.points (sha256 beb267d5810e) | exploratory |
| X50 | -13.33 | after_the_run.json#by_model.granite4.points.lite_against_neutral.low (sha256 beb267d5810e) | exploratory |
| X51 | 2.5 | after_the_run.json#by_model.granite4.points.lite_against_neutral.high (sha256 beb267d5810e) | exploratory |
| X32 | 16.67 | after_the_run.json#by_model.granite4.points.mini_against_lite.points (sha256 beb267d5810e) | exploratory |
| X33 | 7.5 | after_the_run.json#by_model.granite4.points.mini_against_lite.low (sha256 beb267d5810e) | exploratory |
| X34 | 26.67 | after_the_run.json#by_model.granite4.points.mini_against_lite.high (sha256 beb267d5810e) | exploratory |
| X29 | -12.5 | after_the_run.json#by_model.llama3_2.points.lite_against_none.points (sha256 beb267d5810e) | exploratory |
| X67 | -21.67 | after_the_run.json#by_model.llama3_2.points.lite_against_none.low (sha256 beb267d5810e) | exploratory |
| X68 | -3.333 | after_the_run.json#by_model.llama3_2.points.lite_against_none.high (sha256 beb267d5810e) | exploratory |
| X30 | -16.67 | after_the_run.json#by_model.llama3_2.points.neutral_against_none.points (sha256 beb267d5810e) | exploratory |
| X69 | -25 | after_the_run.json#by_model.llama3_2.points.neutral_against_none.low (sha256 beb267d5810e) | exploratory |
| X70 | -8.333 | after_the_run.json#by_model.llama3_2.points.neutral_against_none.high (sha256 beb267d5810e) | exploratory |
| X31 | -12.5 | after_the_run.json#by_model.llama3_2.points.mini_against_none.points (sha256 beb267d5810e) | exploratory |
| X71 | -20.83 | after_the_run.json#by_model.llama3_2.points.mini_against_none.low (sha256 beb267d5810e) | exploratory |
| X72 | -4.167 | after_the_run.json#by_model.llama3_2.points.mini_against_none.high (sha256 beb267d5810e) | exploratory |
| X52 | 4.167 | after_the_run.json#by_model.llama3_2.points.lite_against_neutral.points (sha256 beb267d5810e) | exploratory |
| X53 | -3.333 | after_the_run.json#by_model.llama3_2.points.lite_against_neutral.low (sha256 beb267d5810e) | exploratory |
| X54 | 12.5 | after_the_run.json#by_model.llama3_2.points.lite_against_neutral.high (sha256 beb267d5810e) | exploratory |
| X35 | 0 | after_the_run.json#by_model.llama3_2.points.mini_against_lite.points (sha256 beb267d5810e) | exploratory |
| X36 | -7.5 | after_the_run.json#by_model.llama3_2.points.mini_against_lite.low (sha256 beb267d5810e) | exploratory |
| X37 | 7.5 | after_the_run.json#by_model.llama3_2.points.mini_against_lite.high (sha256 beb267d5810e) | exploratory |
| X82 | -1.042 | after_the_run.json#mini_beyond_half_of_lite.points (sha256 beb267d5810e) | exploratory |
| X83 | -6.458 | after_the_run.json#mini_beyond_half_of_lite.low (sha256 beb267d5810e) | exploratory |
| X84 | 4.375 | after_the_run.json#mini_beyond_half_of_lite.high (sha256 beb267d5810e) | exploratory |
| X1 | 105 | after_the_run.json#arms.baseline.right (sha256 beb267d5810e) | exploratory |
| X10 | 56 | after_the_run.json#moved.lite.lost (sha256 beb267d5810e) | exploratory |
| X11 | 11 | after_the_run.json#moved.lite.won (sha256 beb267d5810e) | exploratory |
| X55 | 45 | after_the_run.json#net_lost.lite (sha256 beb267d5810e) | exploratory |
| X12 | 55 | after_the_run.json#moved.neutral.lost (sha256 beb267d5810e) | exploratory |
| X13 | 11 | after_the_run.json#moved.neutral.won (sha256 beb267d5810e) | exploratory |
| X56 | 44 | after_the_run.json#net_lost.neutral (sha256 beb267d5810e) | exploratory |
| X58 | 29.55 | after_the_run.json#first_run.wrong_again_percent (sha256 beb267d5810e) | exploratory |
| X79 | 20 | after_the_run.json#first_run.questions (sha256 beb267d5810e) | exploratory |
| X80 | 19.3 | after_the_run.json#first_run.low (sha256 beb267d5810e) | exploratory |
| X81 | 45.45 | after_the_run.json#first_run.high (sha256 beb267d5810e) | exploratory |
| X59 | 37 | after_the_run.json#net_lost_in_four_kinds.lite (sha256 beb267d5810e) | exploratory |
| X60 | 33 | after_the_run.json#net_lost_in_four_kinds.neutral (sha256 beb267d5810e) | exploratory |
| X7 | 39 | after_the_run.json#arms.baseline.needless_unknown (sha256 beb267d5810e) | exploratory |
| X8 | 101 | after_the_run.json#arms.lite.needless_unknown (sha256 beb267d5810e) | exploratory |
| X9 | 89 | after_the_run.json#arms.neutral.needless_unknown (sha256 beb267d5810e) | exploratory |
| X38 | 10 | after_the_run.json#by_model.granite4.points.open_against_lite.points (sha256 beb267d5810e) | exploratory |
| X39 | 0.8333 | after_the_run.json#by_model.granite4.points.open_against_lite.low (sha256 beb267d5810e) | exploratory |
| X40 | 19.17 | after_the_run.json#by_model.granite4.points.open_against_lite.high (sha256 beb267d5810e) | exploratory |
| X41 | 1.667 | after_the_run.json#by_model.llama3_2.points.open_against_lite.points (sha256 beb267d5810e) | exploratory |
| X42 | -5.833 | after_the_run.json#by_model.llama3_2.points.open_against_lite.low (sha256 beb267d5810e) | exploratory |
| X43 | 10 | after_the_run.json#by_model.llama3_2.points.open_against_lite.high (sha256 beb267d5810e) | exploratory |
