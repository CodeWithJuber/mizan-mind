# Verification report: third pilot, run 2026-12-pilot-3

An independent checker wrote this report. The checker did not build the run, worked on a copy and fixed nothing.

## Overall result

**PARTLY**, for the claim as it is worded.

- The numbers are right. All 202 values in the ledger that come from the answers were computed again from the raw answers with new code. Every count and every point value is the same. The interval ends differ by one step of the grid at most, and that comes from the random draws.
- The seven verdicts are right by the frozen rules.
- The sentences under "Claim" hold, and they follow the reading rules of the card.
- Some sentences under "Inference", "Conjecture" and "Given, not learned" say more than was shown, or leave out something that a reader needs. That is why the result is PARTLY and not CONFIRMED. They are listed next. None of them changes a verdict.

| Part of the claim | Result |
| --- | --- |
| S1: the long unrelated text costs right answers | CONFIRMED |
| No cause was found | CONFIRMED |
| K1, K2, K3, M1 as set out under "Claim" and "Measured" | CONFIRMED, one sentence is unclear (fault 9) |
| S2 and S3 were not shown | CONFIRMED |
| "Equal sums are not equal effects" | PARTLY (faults 1 and 2) |
| "Texts without any call for brevity make answers brief too" | CONFIRMED |
| "Some right answers were marked wrong for their form" | PARTLY (faults 3 and 4) |
| Conjecture: the harm sets in early | CONFIRMED as a conjecture |
| Conjecture: mini makes the models leave out a step | PARTLY (fault 5) |

## Faults that must be fixed

**1. "Mini against the short text of the same length is -28.3 points on stock (-40.0 to -16.7) and 18.3 on hostile text (10.0 to 26.7). So the words of a prompt seem to matter for single kinds of question."**
The claim warns that these figures are weak and come from many small comparisons. It still hides two things.
- By the frozen grade one model carries both figures. On stock it is -53.3 points with granite4 and -3.3 with llama3.2. On hostile text it is +36.7 with granite4 and 0.0 with llama3.2. The card says that both models must show a difference, the smaller at least a quarter of the larger. Neither figure passes that rule. The claim does not say so.
- The stock figure is partly the fault of form that the claim itself describes two paragraphs later. Read by value it is -20.0 (-28.3 to -11.7), with -26.7 for granite4 and -13.3 for llama3.2. The claim does not link the two.

**2. "The two long texts lose the same in all, but not on the same questions. On hostile text the one on the subjects of the questions is better by 21.7 points (8.3 to 35.0). On the other three kinds together it is worse: -7.2 (-12.8 to -1.7)."**
- The second figure is not a second finding. The sum over all four kinds is exactly 0. So if one kind gives +21.7, the other three must give -21.7 / 3 = -7.2.
- The kind was picked because it stood out, among 52 comparisons (13 pairs, 4 kinds). Its own p-value is 0.0085. Multiplied by 52 it is 0.44. "But not on the same questions" is written as a fact.
- "Lose the same in all" breaks the card's own rule that no difference found is not "no difference". The interval is -6.2 to 5.8. What is equal is the count, 92 and 92.

**3. "One sentence comes out better than no prompt: 5.4 points (0.4 to 10.8)."**
This is not a clear difference. The exact test gives p = 0.06, and the claim leaves that out. The run's own file has it too: on llama3.2 alone, where the card puts this question, p is 0.064, and 0.32 after the count of five. The interval there starts at 0.0 in the run's file (0.8 in mine). With the kinder reading that was planned before the run the figure is 0.8 (-5.0 to 6.7). So the result rests on a rule of reading that was chosen after the answers had been seen. The next sentence ("one of many looks") does not repair "comes out better".

**4. "The question asks for a last line with nothing but the answer, and on granite4 the two short prompts often led to a last line that is a whole sentence with the right number in it."**
- The question does not ask for that. It asks for one line "in exactly this form: ANSWER: <answer>".
- The whole sentences explain only 18 of the 49 answers. The largest count, 13 with one sentence, has other reasons: 8 are a box or a tag on granite4 (`\boxed{5}`, `<answer>5</answer>`), and 5 are answers of llama3.2 without an ANSWER line. A reader will take the one reason for all 49.

**5. "So the calls for silence and brevity may do harm of this one kind, although no harm was shown over all four."**
- Three kinds of call were taken out together: silence, brevity and the result first. The card says "all three together". The sentence blames two of them.
- It is mostly granite4. Question by question, mini leaves the step out and the other version does not in 8 cases, and the reverse in 1. For llama3.2 it is 3 and 1.
- On llama3.2 taking the calls out gave no stock answer back. Mini has 4 wrong stock answers there, and mini without the calls has 5.
- On stock itself no clear difference was shown between the two prompts: 6.7 points (-6.7 to 21.7) by the frozen grade, 10.0 (0.0 to 20.0, p = 0.15) by value. The claim should say this, and that each count is out of 30.

**6. The first sentence of the claim, "On these puzzles ... a text about other things in front of the question costs right answers again", and "Deviations and reruns: none".**
The card promised to report some things beside the verdicts. The claim leaves three of them out, in whole or in part, and names no deviation.
- Each kind of question alone. Only four picked figures are given. The main result by kind is missing, and it matters: on stock the loss is exactly 0 (60 of 60 right without a prompt, 60 of 60 with the long text). The loss is -30.0 on base rates (-41.7 to -18.3), -23.3 on counterexamples (-36.7 to -10.0) and -18.3 on hostile text (-31.7 to -6.7). So the loss is on three of the four kinds.
- The kinder reading that was fixed before the run. It is in the results file, and the claim does not name it. The claim gives a wider reading made afterwards instead. Under the planned one: S1 -17.9 (-23.8 to -12.1), S2 2.9 (-3.3 to 9.2), S3 -1.7 (-7.1 to 4.2). No verdict changes.
- Answers that open with the ANSWER line: 9, 7, 26, 20, 11, 33 and 31, in the claim's order.

**7. "The size of the run was set so that a gain of about eleven points from a shorter text, or about twelve from taking out the calls, would be found in four of five runs."**
The card says more, and the rest matters most here. To be *named as a cause* a difference must also survive the count of five tests. That takes about 13.2 and 14.5 points, and 13 to 15 for the one sentence. "No cause was found" is the main sentence of the claim. A reader must know how large a cause could have been missed.

**8. "So neither is a prompt to give to these models."**
This goes beyond the test. It was shown for four kinds of short puzzles, as a system prompt, at one token limit. The claim says itself that long tasks, tools and sources were not tested. It should say "for puzzles like these".

**9. "So the rest of its advice costs at most as much as the lower end allows."**
Unclear, and easy to misread. The comparison is with a text of the same length, not with no prompt. What was shown is: at most about 10 points *more than a text of that length*. Against no prompt the same version loses 17.5 points, and up to 24.2.

**10. "Right answers of the two models together, out of the same number of questions each: 135 without a prompt, 138 with one sentence, ..."**
The number is not given. It is 240 answers for each version (120 questions, two models). The counts of brief answers and of UNKNOWN need the same number.

**11. "Over all four kinds of question no difference was shown between that text and one of the same length that mixes the subjects of the questions."**
True, but the card fixed a second half for this outcome: most of that text is not about the question at hand either, "so this says nothing about background that fits one question". The claim leaves it out. A reader may think that background about a task was tested.

**12. The paragraph under "Claim" does not name the two tests that failed.**
It lists the three K tests that did not fire. The plan expected two causes, the length and the three calls. Neither was shown. "No cause was found" covers this only for a reader who also reads "What failed". One sentence would do.

## Smaller points

- "26 had become UNKNOWN, and 32 had become brief" (of 50). The two groups overlap: 24 answers are in both, 16 in neither. Say so, or the reader adds them up to 58.
- "'Without a prompt' means that the question alone was sent." For granite4 the server puts its default instruction in front. The claim says this two paragraphs earlier, but the sentence itself reads as if nothing was there.
- "What is in `later_looks.py` after the answers had been seen. The reading by value and the step that was left out belong to the second file." The figures for each model and the token counts are read from that file too. The model figures are the same as in the frozen results file, so they need not be marked as a later look.
- "The four kinds were picked because these models can partly solve them." In this run stock was solved in full without a prompt (60 of 60), and llama3.2 got 3 of 30 base rates. So stock could only lose, and llama3.2 had almost nothing to lose on base rates.
- The needless UNKNOWN counts leave out answers that say UNKNOWN without an ANSWER line. With them the counts are 20, 18, 65, 72, 77, 46 and 52. The picture is the same.
- Mini without the calls keeps "Answer routine edits, translations, lookups, or chat directly". The card says so. The claim does not.
- Halves are rounded in two ways: -6.25 is shown as -6.2, and -23.75 as -23.8.
- The limit in M1 was raised from 2% to 4% on 28 December, before the freeze and before any real answer. The result is 2.5%. The first draft limit would have failed. This is allowed and public, but worth one line. It changes no reading: with every cut-off answer counted as right, S1 is still -17.9 (-24.2 to -12.1).

## Table of numbers

Mine are from my own solver, my own grader and my own intervals (100,000 draws over questions, another seed). The run used 2,000 draws. One step of the grid is 0.4 points for both models and 0.8 for one.

### Points of right answers, with 95% intervals

| Id | What | Claimed | Mine |
| --- | --- | --- | --- |
| E1 to E3 | long unrelated text against no prompt | -17.9 (-23.8 to -11.7) | -17.9 (-23.8 to -12.1) |
| E4 to E6 | one sentence against no prompt | 1.2 (-4.6 to 7.1) | 1.2 (-5.0 to 7.5) |
| E7 to E9 | short text against long | 3.3 (-3.3 to 9.6) | 3.3 (-2.9 to 9.6) |
| E10 to E12 | text on the subjects against long unrelated | 0.0 (-6.2 to 5.8) | 0.0 (-5.8 to 5.8) |
| E13 to E15 | mini without the calls against mini | -2.1 (-7.5 to 3.3) | -2.1 (-7.5 to 3.8) |
| E16 to E18 | mini without the calls against short text | -2.9 (-10.0 to 4.2) | -2.9 (-9.6 to 3.8) |
| E19 to E21 | short text against no prompt | -14.6 (-20.8 to -8.8) | -14.6 (-20.4 to -8.8) |
| E22 to E24 | text on the subjects against no prompt | -17.9 (-24.2 to -11.2) | -17.9 (-24.6 to -11.2) |
| E25 to E27 | mini against no prompt | -15.4 (-21.7 to -8.8) | -15.4 (-22.1 to -8.8) |
| E28 to E30 | mini without the calls against no prompt | -17.5 (-24.2 to -10.8) | -17.5 (-24.2 to -10.8) |
| E31 to E33 | short text against one sentence | -15.8 (-22.9 to -9.2) | -15.8 (-22.5 to -9.2) |
| E34 to E36 | long text against one sentence | -19.2 (-25.8 to -12.5) | -19.2 (-25.8 to -12.5) |
| E37 to E39 | mini against short text | -0.8 (-7.9 to 6.2) | -0.8 (-7.9 to 6.2) |
| E40 to E42 | one sentence against no prompt, llama3.2 alone | 5.8 (-2.5 to 15.0) | 5.8 (-2.5 to 14.2) |
| X_subject_hostile | text on the subjects against long unrelated, hostile text only | 21.7 (8.3 to 35.0) | 21.7 (8.3 to 35.0) |
| X_subject_rest | the same, other three kinds | -7.2 (-12.8 to -1.7) | -7.2 (-12.8 to -1.7) |
| X_words_stock | mini against short text, stock only | -28.3 (-40.0 to -16.7) | -28.3 (-40.0 to -16.7) |
| X_words_hostile | mini against short text, hostile text only | 18.3 (10.0 to 26.7) | 18.3 (10.0 to 26.7) |
| G_loss | granite4: long unrelated text against no prompt | -22.5 (-30.8 to -13.3) | -22.5 (-31.7 to -14.2) |
| G_short_loss | granite4: short text against no prompt | -16.7 (-25.8 to -7.5) | -16.7 (-25.8 to -7.5) |
| G_related_loss | granite4: text on the subjects against no prompt | -24.2 (-33.3 to -13.3) | -24.2 (-34.2 to -14.2) |
| G_mini_loss | granite4: mini against no prompt | -18.3 (-30.0 to -6.7) | -18.3 (-30.0 to -6.7) |
| G_mini_open_loss | granite4: mini without the calls against no prompt | -19.2 (-30.8 to -8.3) | -19.2 (-30.8 to -7.5) |
| G_presence | granite4: one sentence against no prompt | -3.3 (-11.7 to 5.0) | -3.3 (-11.7 to 5.0) |
| G_length | granite4: short text against long | 5.8 (-4.2 to 15.8) | 5.8 (-4.2 to 15.8) |
| G_subject | granite4: text on the subjects against long unrelated | -1.7 (-10.8 to 6.7) | -1.7 (-10.0 to 6.7) |
| G_silence | granite4: mini without the calls against mini | -0.8 (-11.7 to 10.0) | -0.8 (-11.7 to 10.0) |
| G_advice | granite4: mini without the calls against short text | -2.5 (-14.2 to 9.2) | -2.5 (-14.2 to 9.2) |
| L_loss | llama3.2: long unrelated text against no prompt | -13.3 (-20.8 to -5.8) | -13.3 (-20.8 to -6.7) |
| L_short_loss | llama3.2: short text against no prompt | -12.5 (-20.8 to -4.2) | -12.5 (-20.0 to -5.0) |
| L_related_loss | llama3.2: text on the subjects against no prompt | -11.7 (-20.0 to -4.2) | -11.7 (-20.0 to -3.3) |
| L_mini_loss | llama3.2: mini against no prompt | -12.5 (-20.0 to -5.0) | -12.5 (-20.0 to -5.8) |
| L_mini_open_loss | llama3.2: mini without the calls against no prompt | -15.8 (-24.2 to -8.3) | -15.8 (-23.3 to -8.3) |
| L_presence | llama3.2: one sentence against no prompt | 5.8 (-2.5 to 15.0) | 5.8 (-2.5 to 14.2) |
| L_length | llama3.2: short text against long | 0.8 (-5.8 to 7.5) | 0.8 (-5.8 to 7.5) |
| L_subject | llama3.2: text on the subjects against long unrelated | 1.7 (-5.0 to 8.3) | 1.7 (-5.0 to 8.3) |
| L_silence | llama3.2: mini without the calls against mini | -3.3 (-9.2 to 1.7) | -3.3 (-8.3 to 1.7) |
| L_advice | llama3.2: mini without the calls against short text | -3.3 (-10.0 to 3.3) | -3.3 (-10.0 to 3.3) |
| V_loss | by value: long unrelated text against no prompt | -17.5 (-23.8 to -11.2) | -17.5 (-23.8 to -11.7) |
| V_short_loss | by value: short text against no prompt | -13.3 (-19.2 to -7.5) | -13.3 (-19.2 to -7.5) |
| V_mini_loss | by value: mini against no prompt | -13.3 (-19.2 to -7.1) | -13.3 (-19.2 to -7.5) |
| V_mini_open_loss | by value: mini without the calls against no prompt | -14.2 (-20.0 to -7.9) | -14.2 (-20.4 to -7.9) |
| V_presence | by value: one sentence against no prompt | 5.4 (0.4 to 10.8) | 5.4 (0.4 to 10.4) |
| V_length | by value: short text against long | 4.2 (-1.7 to 10.0) | 4.2 (-1.7 to 10.0) |
| V_subject | by value: text on the subjects against long unrelated | 0.0 (-6.2 to 5.8) | 0.0 (-5.8 to 5.8) |
| V_silence | by value: mini without the calls against mini | -0.8 (-5.8 to 4.2) | -0.8 (-5.8 to 4.2) |
| V_advice | by value: mini without the calls against short text | -0.8 (-6.7 to 5.4) | -0.8 (-7.1 to 5.4) |
| V_presence_llama | by value, llama3.2: one sentence against no prompt | 8.3 (0.0 to 16.7) | 8.3 (0.8 to 15.8) |

### Counts, in the order: no prompt, one sentence, short text, long text, text on the subjects, mini, mini without the calls

| Id | What | Claimed | Mine |
| --- | --- | --- | --- |
| E44 to E50 | right answers of 240 | 135, 138, 100, 92, 92, 98, 93 | 135, 138, 100, 92, 92, 98, 93 |
| E51 to E57 | answers of 15 tokens or fewer | 13, 11, 79, 90, 93, 71, 68 | 13, 11, 79, 90, 93, 71, 68 |
| E58 to E64 | needless UNKNOWN | 18, 15, 63, 66, 72, 44, 52 | 18, 15, 63, 66, 72, 44, 52 |

### Other values

| Id | What | Claimed | Mine |
| --- | --- | --- | --- |
| E43 | largest share cut off, in percent | 2.5 | 2.5 |
| E65 | answers | 1680 | 1680 |
| E66 | smallest p-value of the five looks | 0.2478 | 0.2478 |
| X1, X2 | questions, cut-off answers | 120, 15 | 120, 15 |
| X3 to X7 | no prompt to long text: lost, won, net, lost to UNKNOWN, lost and became brief | 50, 7, 43, 26, 32 | 50, 7, 43, 26, 32 |
| G_..._tokens | granite4: tokens added by one sentence, short text, long text | 6, 284, 2404 | 6, 284, 2404 |
| G_stock_... | granite4: stock right by value, of 30: no prompt, mini, mini without the calls | 30, 21, 28 | 30, 21, 28 |
| G_skip_... | granite4: stock step left out: no prompt, mini, mini without the calls | 0, 9, 2 | 0, 9, 2 |
| G_form_stock_... | granite4: stock marked wrong for form: mini, mini without the calls | 8, 10 | 8, 10 |
| L_..._tokens | llama3.2: tokens added by one sentence, short text, long text | 23, 301, 2421 | 23, 301, 2421 |
| L_stock_... | llama3.2: stock right by value, of 30: no prompt, mini, mini without the calls | 30, 26, 25 | 30, 26, 25 |
| L_skip_... | llama3.2: stock step left out: no prompt, mini, mini without the calls | 0, 4, 2 | 0, 4, 2 |
| L_form_stock_... | llama3.2: stock marked wrong for form: mini, mini without the calls | 0, 0 | 0, 0 |
| V_form_... | marked wrong for form: all, no prompt, one sentence, mini, mini without the calls | 49, 3, 13, 8, 11 | 49, 3, 13, 8, 11 |
| C1, C2, C3 | token limit, brief limit, temperature | 900, 15, 0.7 | 900, 15, 0.7 (the first and the last are in every answer file row) |

## The seven tests by the frozen rules

I drew the intervals again with 200 other seeds and 2,000 draws each, as in the frozen code. No verdict changes with any of them.

| Test | Rule | Claimed value | Range over 200 seeds | My verdict |
| --- | --- | --- | --- | --- |
| S1 | E3 < 0 | -11.7 | -12.5 to -11.7 | PASS |
| S2 | E8 > 0 | -3.3 | -3.3 to -2.5 | FAIL |
| S3 | E14 > 0 | -7.5 | -7.9 to -7.1 | FAIL |
| K1 | E42 >= 0 | 15.0 | 13.3 to 15.0 | PASS |
| K2 | E11 <= 0 and E12 >= 0 | -6.2 and 5.8 | -6.2 to -5.4 and 5.4 to 6.2 | PASS |
| K3 | E18 >= 0 | 4.2 | 3.3 to 4.6 | PASS |
| M1 | E43 <= 4 | 2.5 | no draws | PASS |

p-values of the five looks for a cause, mine: 0.25, 0.36, 1.00, 0.56 and 0.48. After Holm all are 1.0. So no cause may be named, and none is.

## Remarks

### Plan, freeze and time

- Card, evaluation and pinned list are the same, byte for byte, in the frozen copies, in the commit of the plan and now. All 28 pinned files still have their pinned hashes. The log is one unbroken chain of hashes (238 lines).
- Order of events on 29 December, UTC: questions made and sealed 04:44:08, freeze 04:54:44, commit 04:54:52, push 04:54:54, unsealed 04:55:00, first real answer 04:55:17, last answer 12:46. No answer came before the published plan.
- The hash of the questions in the commit is the hash of the file that was asked.
- The server log shows 1,708 requests for answers up to the end of the run. That is 28 for the rehearsal and 1,680 for the run. There was no second try and no hidden rerun.
- The questions lay open for the 7 hours 52 minutes of the run. Nothing frozen changed in that time.
- `after_the_run.py` was committed before the first real answer and did not change. The evaluation does not use it. The files that no frozen file names were written by the evaluation and its harness into the folder that the command names.
- Before the tests were fixed there were the answers of the two earlier runs and 210 practice answers on 15 other questions. The card says so. That nobody read those for right answers cannot be checked.
- Two log lines that close A1 and A2 carry the time 19:24:57, but the text in them says 20:34:43. This is before the freeze and harms nothing.

### Fairness between the versions

- Each of the 1,680 answers is there once. All have the same limit, context, temperature and question file. The seed depends only on the question, so it is the same for all versions.
- The versions differ as the card says. I compared mini with and without the calls line by line: three places. The two long texts have the same number of paragraphs, and every pair of paragraphs has the same number of sentences. Neither of these two texts holds a digit, or says anything about how to answer.
- Nothing was cut from a prompt. The longest input was 2,571 tokens, and with 900 more it stays far below 6,144.
- 15 answers were cut off, at most 3 of 120 for one version and model. Counting them all as right changes no verdict.
- No refusals, no empty answers, no answer that speaks about the prompt text.
- The versions ran one after the other and not mixed. With a fixed server and one request at a time I see no harm in that.
- My own solver agrees with all 120 stored answers. My own grader agrees with all 1,680 grades, and with every count of UNKNOWN.

### `later_looks.py`

- The rule for the right value is the same for every version. I read all 49 answers that it adds. Each does state the right value at its end. I found none that was counted wrongly.
- I also read the 100 other wrong answers that hold the right value somewhere in their last three lines. One was missed: granite4, mini without the calls, `counterexample-009`. It ends with "**Answer:**" and "NONE" on the next line, and NONE is right. The cause is `corpus.py` line 250, which takes the closing stars for the answer. `later_looks.py` line 35 then uses those stars. With it the count is 50, and 12 for mini without the calls. Its figure goes from -14.2 to -13.8, and S3 by value from -0.8 to -0.4. No verdict changes. The frozen grade has the same fault for this one answer, and it misses one needless UNKNOWN (granite4, long text, `counterexample-002`).
- The other 99 take the right value back, by UNKNOWN or by another answer, or were cut off, or never settle on a value. It is fair not to count them.
- The count of the left-out step is sound: 9, 4, 2, 2, 0 and 0. I sorted every wrong stock answer by its likely slip and read two unclear ones in full. The rule misses one answer that leaves out both the use and the damage (llama3.2, mini without the calls, `stock-009`, 495). With it the last pair is 2 and 3. The claim should also say that the short text and the text on the subjects have one such answer each, on granite4.
- Mini against mini without the calls, question by question: 11 to 2, p = 0.02. That is one look, chosen after the answers had been seen.

### What carries the loss

- No answer of 15 tokens or fewer is right, in any version: 0 of 425. The claim does not say this, and a reader would want it.
- Of the 43 right answers lost net with the long text, 32 are answers that became brief. The other 11 come from pairs in which both answers show working (103 right without a prompt, 92 with the text, of 144). So brevity goes with most of the loss and not with all of it. This is a description and not a cause.
- On granite4 "no prompt" is the default instruction of the server. The sentence about the lighthouse takes it away too, and costs little (-3.3, from -11.7 to 5.0). The long text against that sentence is -19.2 (-29.2 to -10.0). So the missing default does not explain the loss.
- With the four kinds held fixed in the draws the loss is -17.9 (-23.3 to -12.5).

### A small fresh trial

This is very small and proves nothing alone. I made new questions with a seed of my own and asked both models with no prompt and with the long unrelated text. My expectations were written down before the first answer: a loss of about 18 points, with anything from 36 to 0 possible, no loss on stock, no brief answer right, and at least twice as many UNKNOWN.

I had planned 24 questions. Answers took longer than expected, so I cut it to 16 (4 of each kind) after 14 answers and before any was graded. That gives 64 answers.

| | No prompt | Long text |
| --- | --- | --- |
| Right answers, both models, of 32 | 18 | 14 |
| granite4, of 16 | 12 | 8 |
| llama3.2, of 16 | 6 | 6 |
| Stock, of 8 | 7 | 7 |
| Answers of 15 tokens or fewer (right ones) | 1 (0) | 12 (0) |
| Needless UNKNOWN | 1 | 10 |

The difference is -12.5 points, from -34.4 to 9.4. The direction is the same as in the run, but the interval holds zero, and llama3.2 alone shows no loss here. The turn to brief answers and UNKNOWN shows clearly again.

I also asked five questions of the run again with the seed of the run (granite4, three without a prompt, two with the long text). All five answers came back the same, letter for letter. So the stored answers fit this model and this prompt.

### The eight checks

| Check | Result |
| --- | --- |
| Clean rerun | CANNOT CHECK in full. All numbers were made again from the stored answers. Five answers asked again came back letter for letter. The whole run takes about eight hours |
| Independent replication | CANNOT CHECK. The fresh trial has the same direction (-12.5), but it is too small to confirm or refute |
| Robustness | PASS. The verdicts hold with 200 other seeds, by value, by the planned kinder reading, with cut-off answers as right, and the loss holds for each model alone |
| Leakage | PASS |
| Rival explanations | PASS for the claim, which names no cause. Fault 5 concerns a conjecture |
| Scope | FAIL. Faults 6 and 8 |
| Statement against card | FAIL. Faults 1, 6, 7, 9 and 11 |
| Could a person explain why it holds? | CANNOT CHECK. The claim says itself that it does not explain the harm |

The papers under "Established" were not looked up, because no outside service was allowed. The sentences agree with the notes in `novelty.md`. That is all I can say about them.

### Closing judgement

The numbers can be trusted. The plan was fixed and public before the first answer, and the main sentence follows from it: this text costs these two models right answers on these puzzles, and no cause was shown. The trouble is in the later part. There, single figures were picked from many, and are written with a little more force than they can bear: a kind effect that one model carries, a gain of one sentence that is not clear, and a slip that is laid to two of three calls. The biggest weakness of the run itself is that one text stands for each length and subject, with one answer to each question. So it cannot tell a rule about texts from a trait of this one text.
