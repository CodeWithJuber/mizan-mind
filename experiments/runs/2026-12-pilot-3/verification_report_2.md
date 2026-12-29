# Second verification report: third pilot, run 2026-12-pilot-3

This is the check of the rewritten claim. The checker is the same as for the first report, did not build the run, worked on a copy and fixed nothing. No new trial was run.

## Overall result

**PARTLY**, for the claim as it is worded now.

- The main text is right. Everything under "What failed", "Claim" and "Measured" is CONFIRMED.
- The numbers are right. All 280 values of the ledger that come from a file were computed again with my own code, the 78 new ones too. Every count and every point value is the same.
- The new text is much better than the first. Ten of the twelve faults are solved in full. The other two are solved in the main, with a rest that is named below.
- It is not CONFIRMED, because two sentences under "Given, not learned" are wrong, and some sentences under "Inference" and "Conjecture" say more than was shown or leave out something that matters. All of them can be put right with words. No number of the ledger and no verdict has to change.
- One of the two wrong sentences comes from my own first report. I had made that mistake first. See fault 1.

## What must still change

**1. "That takes about thirteen and about fourteen points, and thirteen to fifteen for the one sentence."**
The last part ties a number to the wrong words. The card gives "about 13 to 15 points" as the size at which the test of the one sentence *finds* something in four of five runs. It is not the size at which it can be *named as a cause*.

I worked this out again from the answers of the second run. The first two lines give the card's figures exactly, so the method is the same.

| Look | Found in 4 of 5 runs | Named as a cause in 4 of 5 runs |
| --- | --- | --- |
| shorter text | 10.8 | 13.2 |
| without the calls | 11.9 | 14.5 |
| llama3.2 alone, any text against no prompt (four pairs) | 12.9, 13.4, 14.4, 15.2 | 15.7, 16.4, 17.6, 18.6 |

So for the one sentence it takes about 16 to 19 points to be named. The claim makes the run look sharper than it is. My first report said the same wrong thing under its fault 7, and the claim followed it. That was my mistake. Also, 14.5 is written as "about fourteen". It should not be rounded down.

**2. "The four kinds were picked because these models could partly solve them in the earlier runs, so losses are larger here than over all ten kinds of those runs."**
As written this is not true for the main number. The long text loses 17.9 points here. Over all ten kinds the licence text lost 18.3 in the second run, and `lite` lost 18.8 there and 17.5 in the first run. Only `mini` lost less then (10.4, and 15.4 here).

What is true: on these four kinds a loss is larger than on all ten *in the same run*. In the second run the licence text lost 34.4 points on these four kinds and 18.3 on all ten. The sentence also hides something that a reader would want. On the same four kinds this plain text lost about half of what the licence text did (17.9 against 34.4, with 48 other questions then). No test compares the two. I missed this sentence in the first round.

**3. "stock 0.0 (0.0 to 0.0)" and "The long text did none"**
The card says that no difference found is not "no difference", and that the interval shows what is still possible. This interval has no width, because all 60 answers were right both times. It cannot show what is still possible. With no loss in 30 questions, a loss on up to about one question in ten would still fit. In the second run the licence text did cost stock answers: 23 of 24 were right without a prompt and 15 of 24 with it (by value 23 and 16, all the wrong ones on granite4). So "did none" is about this one text and these 30 questions. Say "none was seen", and say why the interval is empty. The bold line "The loss is on three of the four kinds" needs the same care ("was seen on"). My first report wrote "exactly 0" without this warning.

**4. "The long text did none, and mini did, in part only by the form of its last line (see below)."**
- It names mini alone. Mini without the calls has almost the same loss on stock: 43 of 60 right, against 39 with mini and 60 without a prompt. In points: -28.3 (-40.0 to -16.7) and -35.0 (-46.7 to -23.3). A reader will think that the calls do it. That was not shown.
- "In part only by the form" can be read in two ways. The part below does not give the figure either. Read by value, mini loses 21.7 points on stock (-30.0 to -13.3) and mini without the calls 11.7 (-21.7 to -3.3).

**5. "On hostile text the short text about other things did worst and the text on the subjects did not lose."**
"Did not lose" is again "no difference" stated as a fact. The figure is 3.3 points, and the interval goes from -11.7 to 18.3. Say that it had no fewer right answers (19 and 17), or give the interval.

**6. "It confirmed the numbers and all seven verdicts of the first text of this claim, and objected to twelve of its sentences. This text answers those objections."**
This leaves out the result, which was "partly". "This text answers those objections" is the authors' own view, written as a fact. After this second check the paragraph is out of date in any case.

**7. "The limit in M1 was raised from two to four percent on the day before the run, before the plan was frozen and before any real answer."**
True, but the one fact that a doubtful reader wants is missing. It was raised after the practice run, in the same step that put the practice numbers into the plan. One of the 210 practice answers had been cut off, and none of the 168 on the four kinds. This does not look like a trick. But a sentence that owns up to a change should say it.

**8. "Mini may make granite4 leave out a step. This was seen after the run."**
This is marked as a conjecture, and the counts are right. But the project's own second run points away from mini as the reason, and the claim does not say so. I counted the same slip there, with the same rule, in the 12 stock questions on granite4: 0 without a prompt, 3 with mini, 5 with `lite`, 7 with `open`, and 6 with the licence text, which holds no advice at all. So mini is not needed for this slip. A text that is no advice did it too, and more often. The conjecture, and the question under "Open" ("Whether mini makes models leave out steps"), should name this. I did not look at this in the first round.

## Unclear, or tied to the wrong words

These are smaller. They should be put right too, but alone they would not keep me from CONFIRMED.

- **"Such patterns are picked from many small comparisons, and some of them come from one model alone."** None of the patterns named in that paragraph comes from one model alone. The short text is as bad on hostile text with both models (-26.7 each). Mini loses on stock with both (-56.7 and -13.3). The figure that leans on one model is a different one: base rates, with -50.0 on granite4 and -10.0 on llama3.2. Say which one is meant.
- **"One sentence against no prompt is 5.4 (0.4 to 10.8) by the wider reading over both models. That is no clear gain: on llama3.2, where the card asks this, the p-value is 0.06 before and 0.32 after the adjustment for five looks."** The p-value belongs to another figure, 8.3 points (0.0 to 16.7) on llama3.2. It stands in the ledger but not in the claim. A reader will tie 0.06 to an interval that leaves out zero, and be puzzled.
- **"On llama3.2 they add about 23, 301 and 2421 tokens. For the first no clear cost was seen. The second gives -15.8 points against the first, from -22.9 to -9.2."** The -15.8 is for both models, but it stands right after "On llama3.2". There it is -18.3, and on granite4 -13.3.
- **"Wrong answers that are what one gets without taking them away, of a quarter of the 120 questions: on granite4 9 with mini, ..."** Right, but very hard to read. "Out of 30 stock questions" and "answers that forget to take the used things away" would be plain.
- **"in each kind out of a quarter of the 240 answers of a version"** Say 60.
- **"as the table shows, most of all on llama3.2"** The table does not split the models. The point is true: 323 of the 425 brief answers are from llama3.2.
- **Names.** "Mini" is used from S3 on and is never introduced as the short prompt of Mizan Mind. "The short text" and "the long one" are used from S2 on. That they are the first part and the whole of one text, of about 300 and 2,400 tokens, comes only under "Conjecture". The size of the text in the main sentence is nowhere near that sentence.
- **"It adds 50 answers"** One of the 50 was found by the first check, and the rule was changed for it. The script says so. The claim does not.
- **"The checker"** is explained in quotes, but the claim uses this name nowhere else.

## The twelve faults of the first report

| No. | Fault | Now |
| --- | --- | --- |
| 1 | mini against the short text by kind, carried by granite4 | Solved. The sentences are gone. What took their place has a new fault (4 above) |
| 2 | two long texts "lose the same", "but not on the same questions" | Solved. The sentences are gone. What took their place has a new fault (5 above) |
| 3 | "One sentence comes out better" | Solved. The p-values are there. The figure they belong to is missing |
| 4 | what the question asks for, and why answers were marked wrong | Solved. I checked each reason: 18 of the 20 answers of the two short prompts are whole sentences after ANSWER. With one sentence it is 8 times a box or a tag, and 5 times no ANSWER line |
| 5 | the left-out step laid to two of three calls | Solved in substance. The sentence with the counts is hard to read, and the second run is not named (8 above) |
| 6 | loss by kind, planned kinder reading and ANSWER line first were missing | Solved. All three are there. "Deviations and reruns: none" is right now. The stock figure needs a warning (3 above) |
| 7 | how large a cause can have been missed | Partly solved. Right for the two texts and the calls, wrong for the one sentence (1 above). The wrong part came from me |
| 8 | "neither is a prompt to give to these models" | Solved. "For puzzles like these" is there |
| 9 | "costs at most as much as the lower end allows" | Solved. A bit heavy to read, but right |
| 10 | "the same number of questions" | Solved |
| 11 | background that fits one question | Solved. It stands under "Claim" and under "Open" |
| 12 | the two failed expectations were not named under "Claim" | Solved. "Neither was shown" is clear |

In this table, numbers 5 and 7 are the two with a rest.

## The eight smaller points

| Point | Now |
| --- | --- |
| UNKNOWN and brief overlap | Solved: "24 of them both at once" |
| "Without a prompt" on granite4 | Solved |
| what belongs to `later_looks.py` | Partly. The three later looks are named. It is still not said that the figures for each model are the same as in the frozen results file, and they are still marked "exploratory" |
| "can partly solve" and stock | Solved, but see fault 2 above |
| UNKNOWN said without an ANSWER line | Not solved. The table row still counts only answers in the ANSWER form. With the others it is 20, 18, 65, 72, 77, 46 and 52. The picture is the same |
| mini without the calls keeps a line that asks for direct answers | Solved |
| halves rounded in two ways | I take this back. The rule is to round a half to the even digit, and it is applied the same way everywhere |
| M1 limit raised | Partly. See fault 7 above |

Two more remarks of the first report are now in the claim: that none of the 425 brief answers is right, and that the short text and the text on the subjects have one left-out step each on granite4.

## Compared with the reading rules of the card

| Rule | Result |
| --- | --- |
| A cause is named only if it survives the count of five | Kept. No cause is named |
| Both models must show it | Kept for causes. The base-rate loss would not pass this rule (-50.0 and -10.0). No cause rests on it, and the claim says that llama3.2 had little to lose there. The two figures would help |
| A clear difference in an unexpected direction is reported | Kept. There was none, and the claim says so |
| No difference found is not "no difference" | Broken in two places: "The long text did none" and "the text on the subjects did not lose". Kept everywhere else |
| What each outcome means | Kept, now with both halves for K2 |
| What is reported beside the verdicts | Kept. All five things are there |

## New numbers, recomputed

Mine come from the raw answers with my own solver, grader and intervals (100,000 draws). The run used 2,000 draws. In all, 35 of 116 interval ends differ, by one step of the grid each. One step is 0.4 points for both models over all kinds, 0.8 for one model, and 1.7 for one kind.

| Ids | What | Claimed | Mine |
| --- | --- | --- | --- |
| E67 to E73 | opens with the ANSWER line | 9, 7, 26, 20, 11, 33, 31 | same |
| K_loss | planned kinder reading: long text against no prompt | -17.9 (-23.8 to -12.1) | -17.9 (-23.8 to -12.1) |
| K_length | the same: short against long | 2.9 (-3.3 to 9.2) | 2.9 (-2.9 to 9.2) |
| K_silence | the same: mini without the calls against mini | -1.7 (-7.1 to 4.2) | -1.7 (-7.1 to 4.2) |
| K_presence | the same: one sentence against no prompt | 0.8 (-5.0 to 6.7) | 0.8 (-5.0 to 6.7) |
| X_loss_base_rate | long text against no prompt, base rates | -30.0 (-41.7 to -18.3) | -30.0 (-41.7 to -18.3), p = 0.0002 |
| X_loss_counterexample | the same, counterexamples | -23.3 (-36.7 to -10.0) | -23.3 (-36.7 to -10.0), p = 0.005 |
| X_loss_hostile_text | the same, hostile text | -18.3 (-31.7 to -5.0) | -18.3 (-31.7 to -6.7), p = 0.017 |
| X_loss_stock | the same, stock | 0.0 (0.0 to 0.0) | 0.0, no width |
| X_..._base_rate | right answers of 60, base rates | 25, 34, 17, 7, 5, 16, 12 | same |
| X_..._counterexample | right answers of 60, counterexamples | 33, 29, 26, 19, 13, 31, 26 | same |
| X_..._hostile_text | right answers of 60, hostile text | 17, 18, 1, 6, 19, 12, 12 | same |
| X_..._stock | right answers of 60, stock | 60, 57, 56, 60, 55, 39, 43 | same |
| X_each | answers for each version | 240 | 240 |
| X_subject_..., X_words_... | the figures by kind of the first text, no longer used | as before | same |
| Y_brief, Y_brief_right | brief answers, right ones among them | 425, 0 | 425, 0 |
| Y_shown, Y_shown_none, Y_shown_long | pairs in which neither is brief, right without and with the text | 144, 103, 92 | 144, 103, 92 |
| Y_both | lost answers that are brief and UNKNOWN | 24 | 24 |
| Y_stock | mini without the calls against mini, stock | 6.7 (-6.7 to 21.7) | 6.7 (-6.7 to 21.7) |
| Y_stock_value | the same, by value | 10.0 (0.0 to 21.7) | 10.0 (0.0 to 20.0), p = 0.15 |
| Y_wrong_mini, Y_wrong_mini_open | llama3.2, wrong stock values | 4, 5 | 4, 5 |
| V_presence_p, V_presence_holm | one sentence on llama3.2 by value | 0.064, 0.320 | 0.064, 0.320 |
| V_form_all, V_form_mini_open | right by value only | 50, 12 | 50, 12 |
| V_mini_open_loss | by value, changed by the new rule | -13.8 (-19.6 to -7.5) | -13.8 (-20.0 to -7.5) |
| V_silence | by value, changed by the new rule | -0.4 (-5.8 to 4.6) | -0.4 (-5.8 to 5.0) |
| G_skip_unrelated_short, G_skip_related | left-out step on granite4 | 1, 1 | 1, 1 |

"No verdict changes with either reading" is right. I tried all six tests that rest on right answers with both readings, and again with every cut-off answer counted as right. The verdicts stay in all three.

The three kinds with a loss also hold when I adjust for four looks (p = 0.001, 0.015 and 0.034), and when read by value.

The rendered claim is the claim text with the ledger values filled in, word for word.

## The changed rule in `later_looks.py`

- It is the same for all versions. The rule looks at the answer text only. It never sees the version or the model.
- Of the 1,680 answers, two have an ANSWER line that holds only stars. The new rule touches just these two.
- The one that it adds is right: granite4, mini without the calls, `counterexample-009`. It ends with "**Answer:**" and "NONE" on the next line, and NONE is right.
- The other one is granite4, long text, `counterexample-002`. The next line says UNKNOWN, and the right value stands in an explanation after it. The rule does not count it. That is correct.
- I compared the old and the new rule on every answer. Only that one answer changes. Nothing false came in, and the counts of the left-out step stay the same.
- I ran the script again in a throwaway copy. It wrote the same file, byte for byte.

## What did not change

I checked this by hash, against the published plan, against the commit that first held the answers, and against the stored record of the evaluation.

- Card, evaluation and pinned list are the same as in the frozen plan. All 28 pinned files match.
- Questions, answers, `results.json`, `after_the_run.py` and `after_the_run.json` are the same as before.
- No old ledger value has a new source. 78 values are new, none was taken away.
- The log is one unbroken chain of hashes (480 lines). It records the first check as "partly".

## The eight checks

| Check | Result |
| --- | --- |
| Clean rerun | CANNOT CHECK in full, as in the first report. All numbers were made again from the stored answers |
| Independent replication | CANNOT CHECK. No new trial this time |
| Robustness | PASS |
| Leakage | PASS. Nothing changed since the first report |
| Rival explanations | PASS for the claim, which names no cause. The conjecture about mini leaves out a rival that the second run shows (fault 8) |
| Scope | PASS for the main sentence. The stock sentence is too strong (fault 3) |
| Statement against card | FAIL in few places: faults 1, 3 and 5 |
| Could a person explain why it holds? | CANNOT CHECK. The claim says itself that the harm is not explained |

The papers under "Established" were not looked up, as before.

## Closing judgement

The numbers can be trusted, and the main sentence follows from them. This plain text costs these two models right answers on these puzzles, and no cause was shown. What is still wrong is small in size but not in kind: one number is tied to the wrong words, and one comparison with the earlier runs is false as written. The rest is a few sentences that turn "none was seen" into "none". The biggest weakness of the run stays the same. One text stands for each length and subject. The second run shows how much that can matter. There another text cost stock answers. With this one none was lost.

## Remarks on the text for the readme (not part of the result)

I computed every line of its tables again: both tables for each model, both tables of pairs, and the table by kind. All agree, with interval ends within one step of the grid. The part "Checked separately" is not written yet, so I cannot judge it.

Sentences that go further than the claim, or are wrong:

1. **"so the losses are larger than those of the earlier pilots, which asked ten."** Wrong as written, and easy to see. The second pilot stands right below it with -18.3 and -18.8, and the main loss here is -17.9. See fault 2.
2. **"To be named as a cause a difference had to reach about 13 to 15 points, so a smaller one can have been missed."** Wrong in two ways. These are the sizes that are found in four of five runs, not a line that a measured difference has to pass. With the spread of this run a measured difference of about 8 points would have been enough for the shorter text. And for the one sentence the size is about 16 to 19. See fault 1.
3. **"For puzzles like these, give models this small no version of the prompt."** The claim speaks of these two models, and of mini with and without the calls. "Models this small" and "no version" are wider. This run tested no other version.
4. **"The plan was pushed before the first answer existed."** 210 practice answers existed the day before. Say "before the first real answer".
5. **"Not one of these 425 brief answers is right."** The numbers listed before it add up to 357. The 68 of `mini_open` are left out.
6. **"stock 0.0. Stock was solved in full without a prompt."** The same warning is needed as in fault 3.
7. **"An unrelated text costs these two small models right answers again"** The claim says "on these puzzles". The headline should too.
8. **"third pilot, what it is about a text that costs small models answers"** The heading promises an answer that the run does not give.

Left out, and a reader would need it:

- granite4 has a default instruction that any prompt replaces. Without this nobody can see why K1 rests on `llama3.2:3b` alone.
- One text stands for each length and subject. The readme says this only for the three sizes.
- "Five of seven tests passed" sounds like success. Three of the five only mean that no clear difference was found. The two that failed were the two reasons that the plan expected.
