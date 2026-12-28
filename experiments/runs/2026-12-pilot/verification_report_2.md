# Second verification of the pilot run, after the claim was rewritten

Overall result: **PARTLY**. All new numbers are right and most faults are settled. Three sentences are still wrong or say too much. One of them rests on
a sentence of my own first report that was too strong.

No model was run for this. I used my own code on the stored answers. `results.json` and the card are unchanged, and running `after_the_run.py` again gives the same file.
Line numbers are those of `claim.md`.

## The new numbers

| Number | Claimed | Mine |
| --- | --- | --- |
| Right without a prompt, roomy limit | 88 of 90 | 88 of 90 |
| Mean tokens, roomy limit, lite and no prompt | 1072 and 921 | 1072.0 and 921.3 |
| Same text in vote and single answer | 76 of 120 | 76 of 120 |
| mini, one check sentence, refine at 900 tokens | 0.6, -17.2, -46.7 | 0.56, -17.22, -46.67 |
| consistency, refine at 2,700 tokens | -36.7, -53.3 | -36.67, -53.33 |
| Combination without rules | 22 of 30, 73% | 22 of 30, 73.3% |
| The 43 others | 53% | 680 of 1,290, 52.7%, each with 19 to 22 of 40 rules |
| Lost and won pairs, local models | 26 and 5 | 26 and 5 |
| Lost to UNKNOWN | 10 | 10 |
| Lost to another answer, and without a readable one | 12 and 4 | 12 and 4 under the recorded grading |
| Lost and went from longer to short | 8 | 8 |

**12 and 4, or 13 and 3?** The run is right under the recorded grading. The difference is one answer of granite4 with lite (base rate 001, repeat 2). Its whole text is
"The answer is 32." and the key is 28. The recorded reader takes a reply without an ANSWER line only when it has three words or fewer. Mine took four.
It is wrong either way. In my first report the table used the recorded count and the pairs used mine, so the two did not fit together. That was my slip.

A note on the 4: two of them end in UNKNOWN, and UNKNOWN is the right answer there. They missed the form, not the answer. The same slip happened twice without a prompt, so the
difference of 21 right answers stays 21 when all are counted.

## The 12 faults of the first report

| Fault | Now | Why |
| --- | --- | --- |
| 1. Cause without control, rivals not named | Settled | Lines 80 to 85 call the cause open and name four. Lines 76 to 77 limit skipped working to a part. Two new faults came in here, see below. |
| 2. Roomy run could only show harm | Settled | Lines 26 to 27. |
| 3. Other arms left out | Settled | Lines 65 to 67. They have no intervals. Mini is 0.6 from -6.1 to 7.2, so it is a tie, not a gain. |
| 4. Arm without rules left out | Settled | Lines 69 to 71. No interval is given. Mine is -20.6 points, from -34.0 to -8.4, from one combination. |
| 5. Served model name not stored | Settled in the claim, harness fault remains | Lines 91 to 92 say so plainly. |
| 6. "No prompt" has a system text | Open in part | Lines 103 to 104 name the text, but say it is not "ours". It is. See below. |
| 7. Quotation cut short | Settled | Line 83 now matches the prompt. |
| 8. "At no cost" | Settled | The sentence is gone. |
| 9. S2 and S3 given as two findings | Settled | Lines 61 to 63. |
| 10. Votes and drafts not stored | Outside the claim, not stated | `experiments/harness.py` line 163. The claim should say that the votes cannot be checked. |
| 11. Rule p drawn at random | Outside the claim, not stated | `experiments/analyse.py` line 35. Lines 49 to 50 still give 0.20. The exact value is 0.26. The verdict is the same. |
| 12. Practice counts without a file | Outside the claim, stated | Line 106. |

The table of claims in the first report also marked "That favours the prompt" as not confirmed. That is settled: line 101 now says no advantage showed. I agree. The largest gain in the three kinds is one answer
(hostile text at 2,700 tokens, 8 against 7 of 9).

## New faults

1. **Lines 87 to 88: "It lost no right answers. That leans towards the wording and away from the length."** This is too strong. The totals are equal (7 and 7 of 20), but
   answer by answer the neutral text lost two right answers and won two others. Lite lost the same two and won one. Lite itself was only one answer behind (6 of 20),
   so the trial did not show the loss it is used to explain. On right answers nothing leans either way. The hints for the wording are weak: needless UNKNOWN 6 with lite, 3 with the neutral text, 4 with no prompt; short answers 12, 8 and 7.
   The neutral text was also answered with fewer tokens than no prompt (95 against 125), which is a hint for length. My first report said that the
   text "cost no right answers" and that this "leans towards the wording". I take that back.
2. **Lines 103 to 104: "'No prompt' means no text of ours. The hosted model then gets the line ..."** The line is the run's own: its code writes it and passes it on as the
   system text (`experiments/*_cli.py` line 73). Correct would be: no text of the method.
3. **Line 85: "that it takes the place of the model's default system text".** This is listed as a possible cause for "the small models". It can hold for granite4 only.
   The template of llama3.2 has no default instruction that lite replaces, and llama3.2 still fell from 20 to 11 of 60.

Smaller points:

4. Line 50: "This part shows which rules make answers longer or shorter". No rule stood out, so it shows none. "Could show" would be right.
5. Line 76: "had no readable answer". One of the four is "The answer is 32.", and two end in the right UNKNOWN. "No answer in the form the grader reads" would be right.
6. Lines 31 to 33: the scope lists 60, 30 and 20 questions with 3 repeats each. The rule-by-rule run used 30 other questions with one repeat, and that is not said. This was so before. I missed it in the first report.

## Sentence by sentence

| Part | Verdict |
| --- | --- |
| Claim, lines 24 to 27 | CONFIRMED |
| Scope, lines 30 to 34 | PARTLY, point 6 |
| Established, lines 39 to 40 | CONFIRMED as worded, no source is claimed |
| Measured, lines 43 to 47 | CONFIRMED |
| Measured, lines 49 to 50 | PARTLY, point 4 and the p of 0.20 |
| S1 and K1, lines 53 to 56 | CONFIRMED |
| S2 and K2, lines 58 to 59 | CONFIRMED |
| S3, lines 61 to 63 | CONFIRMED |
| Other arms, lines 65 to 67 | CONFIRMED |
| Rules as a whole, lines 69 to 71 | CONFIRMED. All finished answers there were right (702 of 702), so "fewer finished" is exact. |
| Local pairs, lines 73 to 77 | CONFIRMED, wording of point 5. In 10 of the 26 lost pairs lite wrote more than 15 tokens. In 3 of those it wrote less than half as much as without a prompt. "A part at most" still holds. |
| Four causes, lines 80 to 85 | PARTLY, fault 3 |
| The checker's trial, lines 87 to 88 | NOT CONFIRMED, fault 1 |
| Open, lines 91 to 97 | CONFIRMED |
| Given, lines 100 to 101 and 106 | CONFIRMED |
| Given, lines 103 to 104 | NOT CONFIRMED for "no text of ours", the rest is right |
| What a stronger claim would need, lines 112 to 114 | CONFIRMED |

## Closing

The numbers can be trusted, and the main conclusion stands: lite did not help, and it hurt under the tight limit and on the two small models. The rewritten claim is more careful than the
first one. It is not yet clean, because it uses a trial of 20 answers to lean towards a cause that the trial does not support. The single biggest weakness is unchanged: no
arm separates what the lite prompt says from how long it is.
