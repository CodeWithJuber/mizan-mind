# Fifth verification of the pilot run

Overall result: **PARTLY**. The numbers and the conclusion hold, including that the idea was wrong here. Two short phrases do not hold as worded. One is new in this version. The other
is old, and I missed it in four rounds. Neither touches a result.

No model was run. Line numbers are those of `claim.md`.

## The three changes

| Change | Verdict | Evidence |
| --- | --- | --- |
| Which text of a three-call arm was kept (lines 109 to 110) | CONFIRMED | Matches `experiments/harness.py` lines 78 to 87. 207 of 390 rows had no vote and hold the first answer. |
| "76 of the 120 `consistency` answers in the folder" (lines 63 to 64) | NOT CONFIRMED as worded | 76 and 120 are right for the local models. The folder holds 390 such answers: 120 local and 270 hosted. |
| "of about the same length" (line 88) | CONFIRMED | About 2,365 tokens against 2,425. |

Nothing else changed. The word count differs from the fourth check by 16, which is what these three changes add. The rendered text equals `claim.md` with its 95 numbers filled in from
their sources. The results, the card, the evaluation, the pin list and the after-the-run files have the same hashes or bytes as before.

## What does not hold as worded

1. **Line 64: "in the folder".** The paragraph starts with the local models, so a kind reader will understand it. Taken as written, the count is wrong.
   Right would be: "76 of the 120 `consistency` answers of the local models".
2. **Line 40: "No source was opened in this run".** The run's own log and `lens.md` name sources for two entries: two translations and a commentary, for the
   guiding question and for the stuck point. The sentence is meant for voting and self-correction. Right would be: "No source on these methods was opened in this run".

Loose, but not counted as wrong: line 75 gives 45 needless UNKNOWN with lite. That follows the recorded grading, like all counts here. One more answer ends in the word
UNKNOWN in a form the grader does not read. It is among the four of line 77.

For this round I held every sentence, old and new, against the files once more. With these two phrases put right I have no objection left.
One statement cannot be checked from the folder: that the practice counts come from earlier practice runs (line 107). The claim says that their answers are missing.

## What was checked over the five rounds

- All 3,120 stored answers were regraded from their text with my own grader. No grade differed.
- All 110 answer keys were solved again with my own program, the 20 local ones by hand too. All are right.
- Every pass rate, difference, interval, count and p in the claim was computed again with my own code. All eight verdicts are the same. The exact smallest adjusted p is 0.262.
- The two losses stay below zero when questions, repeats or kinds of question are redrawn. For granite4 alone the interval touches zero.
- The questions were sealed before practice ended and opened after the freeze. The log chain was whole when I tested it in the first round.
- A small fresh trial (20 answers per arm) had the same direction, -5.0 points from -25 to 10. It is too small to confirm the size of the loss.
- The hosted part was not run again. That was outside my limits.
- The claim was read word by word in each round. The first text had 12 faults in and around it, and all that concern the claim are settled.
  Three of the later corrections went back to wordings of my own that were wrong. I named each of them in its report.

## Faults of the harness and the card that stay

Stated in the claim:

- The name of the model that answered is not stored.
- Only one text of each three-call answer is stored.
- `consistency` shares its first seed with the single answer on the local models.
- The p of a rule is drawn at random in the evaluation.
- The hosted arm without a prompt gets one line of system text, and granite4 adds a default line.
- The hosted rows name a temperature that was never sent.
- The practice counts on the card have no file.

Not stated in the claim:

- The seal is a plain compressed file, and the list made at the freeze has a hash for one of 105 files.

## Closing

The numbers can be trusted and the reading follows from them: lite did not help, and it hurt under the tight limit and on the two small models. The single biggest weakness is
that no arm separates what the lite prompt says from how long it is. The claim says so itself.
