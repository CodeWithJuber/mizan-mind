# Third verification of the pilot run

Overall result: **PARTLY**. All numbers are right and the six points of my second report are dealt with. Two of the new sentences do not hold as worded. Both are small, and the
first comes from a mistake of mine. The main conclusion is not touched by them.

No model was run. Line numbers are those of `claim.md`.

## Changed and new sentences

| Sentence | Verdict | Why |
| --- | --- | --- |
| Scope: 30 other questions, each asked once per combination | CONFIRMED | 30 questions, 44 combinations, one repeat, 1,320 answers. The file is another one than that of the 60. |
| Smallest adjusted p 0.20 drawn at random, 0.26 when every case is counted | CONFIRMED | My own count gives 0.262108. `after_the_run.json` has 0.262108. Rule R5 has the smallest p in both. |
| "This part could show which rules ..." | CONFIRMED | |
| "had no answer in the form the grader reads" | CONFIRMED | 4 of the 26. |
| Default instruction, granite4 only; llama3.2 has none and lost answers too | CONFIRMED | Checked in both templates. llama3.2 fell from 20 to 11 of 60. |
| The trial "is too small to separate the causes" | CONFIRMED | |
| "lite itself lost only one answer there" (lines 88 to 89) | NOT CONFIRMED as worded | See fault 2. |
| "'No prompt' means no text of the method" and the line the hosted model gets | CONFIRMED | |
| "Of the arms with three calls only the last text was kept" (line 109) | NOT CONFIRMED | See fault 1. |
| "Their votes and drafts cannot be checked from this folder" | CONFIRMED | |

## What is still wrong

1. **Line 109: "only the last text was kept".** This is true for `refine`. It is false for `consistency`. There the code keeps the first answer that agrees with the
   majority, and the first of the three when no vote is readable (`experiments/harness.py` lines 80 to 82). The claim itself shows this in lines 62 to 64: 76 of 120 kept texts are the same as the single
   answer, which has the seed of the first vote. I wrote "only the last text" in my first and second report. That was wrong and I take it back.
   Right would be: only one text was kept, the answer that won the vote or the final answer of refine.
2. **Lines 88 to 89: "lite itself lost only one answer there".** Lite ended one answer behind, 6 against 7 of 20. Answer by answer it lost two and won one. The claim counts
   "lost" answer by answer a few lines above, so the word misleads here. Right would be: lite itself ended only one answer behind.

Not wrong, but better: line 89 points to my first report only. The reading of the trial there is one that I took back in the second report. The line should name `verification_report_2.md` too.

## The rest of the claim

I compared the text with the one I had in my second check. Outside the places above nothing changed in meaning. I filled in every number of `claim.md` from its
source again and got the same numbers as in `claim.rendered.md` (94 compared). The words of `claim.md` and `claim.rendered.md` are the same. `results.json`, the card, the evaluation and the
pin list have the same hashes as before. Running `after_the_run.py` again gives the same file.

I read every other sentence once more as an outsider. I found none that is wrong or that says more than the evidence allows. This includes the first one: by the run's
own plan the idea was wrong for these models and these questions. Three that I tested hardest:

- "so this loss is real errors": two of the 26 lost answers say the right UNKNOWN in the wrong form. The same happened twice without a prompt. Counted as right, the loss is still 17.5 points.
- "skipped working explains a part of the loss at most": 8 of 26 went from longer to short, and in 3 more the text shrank to less than half. That is still a part.
- "The prompt makes the hosted model write more": 151 tokens more, from 85 to 217 when questions are redrawn.

One sentence I cannot check: that the practice counts come from earlier practice runs. The claim says itself that those answers are not in the folder.

## Faults of the harness and the card, apart from the claim

All but the last two are now stated in the claim.

- The name of the model that answered is not stored (`experiments/*_cli.py` line 80, `experiments/harness.py` line 158).
- Votes and drafts are not stored (`experiments/harness.py` line 163).
- `consistency` shares its first seed with the single answer (`experiments/harness.py` lines 34 to 36 and 69).
- The p of a rule is drawn at random (`experiments/analyse.py` line 35).
- The practice counts on the card have no file (`card.md` lines 25 to 30).
- The arm list says "no system prompt", but the hosted model gets one line (`experiments/arms.py` line 17, `experiments/*_cli.py` line 73).
- The rows of the hosted model record a temperature of 0.7 that was never sent.
- The seal is a plain compressed file, and the list made at the freeze has a hash for one of 105 files.

## Closing

The numbers can be trusted and the main reading follows from them. With the two sentences put right I would have no sentence left to object to. The biggest weakness is still that
no arm separates what the lite prompt says from how long it is, and the claim now says so itself.
