# Independent verification of the pilot run

Overall result: **PARTLY**. Every number in the claim that I could recompute is right. Both kill tests did fire. The main
conclusion holds. But two supporting sentences have no evidence behind them, a cause is offered without a control, and results that bear on the
reading are left out.

I worked in a copy. I wrote my own grader, solver and statistics and did not import the run's own. Nothing was fixed.
The hosted model is called "the small hosted model" here.

## How I checked

- I regraded all 3,120 stored answers from their text. My grade never differed from the recorded one (0 of 3,120).
- Ten finished answers of the local models have no answer that my parser can read. Five of them say UNKNOWN in words and UNKNOWN is
  right: two without a prompt, two with lite, one with `consistency`. Counting them as right leaves lite against no prompt at -17.5
  and moves lite against `consistency` by less than one point.
- I solved all 110 questions with a second program that reads only the question text. All 110 keys agree. For the race
  questions it also showed that only one answer is possible. I worked out the 20 local questions by hand as well, two of each
  kind. My program first called six race questions ambiguous. That was my own fault (it dropped the last clue), not the run's.
- Intervals: 20,000 redraws of questions with my own seed. The recorded ones use 2,000.

## The numbers

Right answers per arm, mine and recorded (they are the same):

| Arm | Hosted, 900 tokens | Hosted, 2,700 tokens | granite4 | llama3.2 |
| --- | --- | --- | --- | --- |
| no prompt | 85 of 180 (47.2%) | 88 of 90 (97.8%) | 24 of 60 | 20 of 60 |
| lite | 65 of 180 (36.1%) | 87 of 90 (96.7%) | 12 of 60 | 11 of 60 |
| `consistency` | 15 of 180 (8.3%) | 55 of 90 (61.1%) | 23 of 60 | 21 of 60 |
| mini | 86 of 180 (47.8%) | not run | not run | not run |
| verify | 54 of 180 (30.0%) | not run | not run | not run |
| `refine` | 1 of 180 (0.6%) | 40 of 90 (44.4%) | not run | not run |

Rule by rule: 702 of 1,320 right (53.2%).

| Comparison | Claimed | Mine |
| --- | --- | --- |
| Hosted, 900: lite minus none (S1, K1) | -11.1, from -17.2 to -5.0 | -11.1, from -17.8 to -5.0 |
| Hosted, 2,700: lite minus none (M1) | -1.1, from -5.6 to 2.2 | -1.1, from -5.6 to 2.2 |
| Hosted, 900: `consistency` minus none (P1) | -38.9, from -50.0 to -28.9 | -38.9, from -49.4 to -28.3 |
| Local, pooled: lite minus none (S2, K2) | -17.5, from -29.2 to -5.0 | -17.5, from -29.2 to -5.0 |
| Local, pooled: lite minus `consistency` (S3) | -17.5, from -28.3 to -5.8 | -17.5, from -29.2 to -5.8 |
| Smallest adjusted p of 40 rules (P2) | 0.20 | 0.26 when counted exactly, 0.28 with random flips |

All eight verdicts come out the same with my numbers.

Numbers from `after_the_run.json` that the claim cites. All agree: 306 finished and 306 right; 44, 44 and 23 of 120 right; needless
UNKNOWN 45 and 19; short answers 78 (4 right) and 48 (9 right); longer answers 19 of 42 and 35 of 72 right. The largest single
call used 3,057 tokens of 6,144, and no answer overflowed.

## Each claim

| Sentence or test | Verdict | Why |
| --- | --- | --- |
| "The idea behind this run is wrong for these models and these questions" | CONFIRMED | By the run's own plan. K1 and K2 both fired. |
| "The lite prompt did not raise the number of right answers in any condition" | CONFIRMED | 65 against 85, 87 against 88, 12 against 24, 11 against 20. But the roomy condition could not show a gain: 88 of 90 were right without a prompt. The card says so. The claim does not. |
| "With room to finish ... -1.1 points ... inside the margin of 5" (M1) | CONFIRMED | The margin stood in the frozen card. Two of the three lite misses were still cut off at 2,700 tokens. |
| `consistency` -38.9 (P1) | CONFIRMED | At 2,700 tokens it is still -36.7, with 35 of 90 cut off. The claim does not say so. |
| "no rule stood out" (P2) | PARTLY | True after correction. Left out: the 43 arms with rules average 52.7% and the one arm without rules has 73.3% (22 of 30). That is -20.6 points, from -34.0 to -8.4. I looked at this after seeing the data. The claim also drops the card's warning that this run shows length, not wisdom. |
| "So the whole loss is unfinished answers" | CONFIRMED | Every finished answer was right, so the pass count is the finish count. |
| "the prompt makes the hosted model write more before it answers" | CONFIRMED | The claim gives no number for it. In the roomy run lite wrote 151 tokens more per answer, from 85 to 217. The visible text is equally long, about 200 characters. |
| "Hardly any answer was cut off there" | CONFIRMED | 1 of 120 without a prompt, 0 with lite, 5 with `consistency`. |
| "so this loss is real errors" | CONFIRMED | None of the lost answers was cut off. See the next section for what they became. |
| "They also skipped the working more often" | CONFIRMED | 78 against 48 short answers. The cut at 15 tokens does not matter: at 10 and 20 the lite count is the same. |
| "about the same share" of the longer answers | CONFIRMED | 45% and 49%. With a cut at 80 tokens it is 50% and 63%, so this depends on the cut. |
| Conjecture: two sentences of the prompt cause it | PARTLY | It is labelled as a conjecture. It has no control. Paired answers show that skipped working covers about 8 of 26 lost answers. One quotation is cut short and "at no cost" does not fit the hosted result. |
| "Its name did" stay the same (A1) | NOT CONFIRMED | The harness stores the name it asked for, not the name that answered. |
| "That favours the prompt" | NOT CONFIRMED | On the missing number lite got 10 of 18 and no prompt 18 of 18 at 900 tokens. On the local models it is 8 against 9. No advantage shows. |

## Where the local loss sits

Local answers, 120 per arm:

| Outcome | No prompt | Lite |
| --- | --- | --- |
| Right | 44 | 23 |
| UNKNOWN to a question that has an answer | 19 | 45 |
| Another wrong answer | 53 | 46 |
| No readable answer | 4 | 6 |

Read as totals this looks as if lite only made the models say UNKNOWN. That would be a wrong reading. I paired the answers by model,
question and repeat. 26 answers were right without a prompt and wrong with lite. 13 of them became another wrong answer, 10 became UNKNOWN and 3 had no readable answer.
Five went the other way. In the totals this is hidden, because 17 answers that were wrong anyway turned into UNKNOWN.

The pairs also test the conjecture that the model skips its working. Of the 26 lost answers only 8 went from longer to short. 8 were
short on both sides. 10 were long with lite too, so the model did write something and still went wrong. Skipped working can explain about 8 of 26, not most of
the loss. Lite has 30 more short answers in total, and 27 of those are UNKNOWN (44 against 17).

Losses also sit in few kinds. At 900 tokens 15 of the 20 lost hosted answers come from two kinds: missing number (18 to 10)
and night shift (8 to 1). Four kinds could show nothing there: two were always cut off and two were always right in both arms.
On the local models most of the loss is in base rate (7 to 0), moved objects (6 to 0) and stock (11 to 7).

## Rival explanations the claim leaves out

1. The wording about unknowns. The lite prompt tells the model to separate "unknowns", to say "exactly what is missing", and that
   a claim with a missing input "stays open". It also asks for the shortest answer the stakes allow. Each question adds that
   UNKNOWN is allowed. That could cause needless UNKNOWN by itself, with no link to silence.
2. Length. Lite adds about 2,420 tokens to a question of about 130 for the local models. No arm had a neutral text of that length.
   My replication below tried one.
3. The control had a system text too. The hosted arm without a prompt gets "You are a helpful assistant." The template
   of granite4 adds its own default line when no system text is given. Lite replaces both.
4. Any request to check costs tokens on the hosted model. One sentence that asks for a check (`verify`) lost 17.2 points, more than
   lite. Mini also says "silently" and lost nothing (+0.6). The claim mentions neither.

## The eight checks

| Check | Result | Reason |
| --- | --- | --- |
| Clean rerun | CANNOT CHECK | The hosted model was off limits. The raw log folders, the served model name and the digests of the local models are not in the folder. |
| Independent replication | CANNOT CHECK at this size | Fresh questions gave the same direction and a smaller loss: -5.0 points, from -25 to 10. See below. |
| Robustness | PASS | The two losses stay below zero when repeats are redrawn too (-19.4 to -3.3 and -31.7 to -3.3) and when the ten kinds are the unit (-22.2 to -1.7 and -32.5 to -3.3). For granite4 alone the interval touches zero (-40.0 to 0.0, p 0.10). |
| Leakage | PASS | The answered files have the hashes of the sealed files. No prompt or skill file holds question text. One weakness: the seal is a plain compressed file that anyone who can read the folder could open, and the list of 105 files made at the freeze holds a hash for one of them only. |
| Rival explanations | FAIL | Four rivals are missing from the claim. No arm separates them. |
| Scope | PASS | Models, sizes, language and question type are stated. The pooled local result rests on 20 questions, which is stated. |
| Statement fidelity | FAIL | "Its name did", "That favours the prompt", "at no cost" and the cut quotation. |
| Could a person explain it | PASS for the hosted model, CANNOT CHECK for the local ones | Hosted: more hidden writing, same limit, fewer finished. Local: that UNKNOWN rises is clear, why it rises is open. |

## Fairness and timeline

- The question text is the same in every arm. The number of input tokens differs from no prompt by the same amount for every question
  on the local models (2,417 and 2,434).
- Limit, context, temperature and question file are the same within each part. The hosted model ignores the temperature, but
  the rows still record 0.7.
- `consistency` is not independent of no prompt on the local models. Its first call has the same seed as the single call. 76 of its 120
  final answers are the same text, word for word. So S3 is nearly S2 again, not a second finding.
- For `consistency` and `refine` only the last text is stored. The votes and drafts cannot be regraded.
- The questions were sealed at 02:48:10, practice ended at 03:01:29, the card was frozen at 03:04:38, and the seal was opened at 03:06:06.
  The log shows no earlier opening and its hash chain is whole. The files were open for 2 hours and 12 minutes, during the one evaluation.
- The card named the likely result before the test: S1 fails and K1 may fire. That is honest, and it came from practice.
- The practice counts in the card (438 of 440, 13 of 20 and so on) have no file in the folder. CANNOT CHECK. The one practice file there is
  from a much smaller trial (6 answers per arm).
- All 26 pinned files still match their hashes. The frozen card, evaluation and pin list are unchanged.

## My replication

Twenty fresh questions of level 1 from a new secret seed. My solver agrees with all 20 keys. The first ten, one of each kind, went to granite4 and the
other ten to llama3.2. One answer per question and arm, temperature 0.7, limit 900, context 6,144, the same seed in each arm. I used my own script.
A third arm, "long", got a licence text of about the same length as lite, with no advice on how to answer.

Predictions, written before the first answer was made:

- a. Lite has fewer right answers than no prompt. My guess was 15 points fewer. 80% sure of the direction.
- b. Lite says UNKNOWN to answerable questions more often. 85% sure.
- c. Lite writes fewer tokens. 85% sure.
- d. If the wording causes the loss, "long" stays within 10 points of no prompt and writes about as much. If length causes it, "long" loses at least half of what
  lite loses. I put 40% on the second.

| 20 answers per arm | No prompt | Lite | Long |
| --- | --- | --- | --- |
| Right | 7 | 6 | 7 |
| Needless UNKNOWN | 4 | 6 | 3 |
| 15 tokens or fewer | 7 | 12 | 8 |
| Mean tokens written | 124.6 | 75.5 | 95.2 |

Lite minus no prompt: -5.0 points, from -25 to 10. Long minus no prompt: 0.0, from -20 to 20. Directions a, b and c came out as predicted. The loss is smaller than I guessed
and its interval includes zero, so this neither confirms nor contradicts the -17.5. On d, the neutral text of the same length cost no right answers and did
not raise UNKNOWN, though it was answered with fewer tokens than no prompt. That leans towards the wording and away from length. Twenty answers cannot settle it.
The replication took 18 minutes of model time, more than the 10 I was given.

## Faults, most serious first

1. `claim.md` lines 67 to 69: a cause is offered with no control for length or for the wording about unknowns. It is labelled as a conjecture, but the
   rivals are not named. Paired answers show that skipped working covers about 8 of the 26 lost answers.
2. `claim.md` lines 24 to 26: the roomy run could only show harm (88 of 90 right without a prompt). The card says so, the claim does not.
3. `claim.md`, Measured and Inference: no word on the results of mini (+0.6), verify (-17.2) and `refine` (-46.7) at 900 tokens, or on `consistency` (-36.7) and
   `refine` (-53.3) at 2,700. The card promised good and bad results alike. They are in `results.json`.
4. `claim.md` lines 48 to 49: the gap between the arms with rules and the arm without any (-20.6 points) is not mentioned.
5. `claim.md` line 73, `experiments/*_cli.py` line 80, `experiments/harness.py` line 158: only the requested model name is stored. "Its name did" has no evidence.
6. `experiments/*_cli.py` line 73: no prompt is sent as "You are a helpful assistant." `experiments/arms.py` line 17 and the card line 41 say there is none.
7. `claim.md` line 67: the prompt says "Give a concise answer, rationale, evidence, or artifact instead." The quotation stops after "answer", which hides that
   a rationale is allowed.
8. `claim.md` line 68: "at no cost" clashes with line 54. The hosted model wrote 151 tokens more with room to finish, and under the tight limit it lost 11 points.
9. `experiments/harness.py` lines 34 to 36 and 69: shared seeds make `consistency` repeat the single answer. The claim gives S2 and S3 as if they were two findings.
10. `experiments/harness.py` line 163: only the last text of a three-call arm is kept.
11. `experiments/analyse.py` line 35: the p of a rule is drawn at random. 0.20 is 0.26 when counted exactly. No verdict changes.
12. `card.md` lines 25 to 30: practice counts without a file.

## Closing

The numbers can be trusted. I rebuilt every one of them from the raw answers, the answer key is right, and the two kill tests fire under every
way of redrawing that I tried. The main conclusion follows: lite did not help here, and it hurt under the tight limit and on the two small models. The
reading of the hosted loss as unfinished answers also follows. On the local models the loss is real errors, as the claim says.
Why it happens is not shown, and skipped working covers only a part of it. My small fresh run points the same way but is too small to confirm the size. The single biggest weakness is that no arm separates what the lite prompt says from
how long it is, so the run shows that lite hurts small models but not why.
