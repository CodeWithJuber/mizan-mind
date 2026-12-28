# Verification of the pilot run, final text of the claim

Overall result: **CONFIRMED**. I hold every sentence of the claim to be right as worded. That includes the first one: by the run's own plan the idea was wrong for these models and
these questions. The lite prompt did not help, and it hurt in two of three settings.

"Confirmed" is about the claim. It does not say that the harness is without faults, that the cause of the loss is known, or that the result holds for other models or tasks.

This is the sixth round. It can be read alone. The first five ended with "partly", each time because of sentences and not because of numbers. "The small hosted model" is the name used here for
the model reached over the network.

## This round

| Change | Verdict | Evidence |
| --- | --- | --- |
| "76 of the 120 `consistency` answers of the local models are the same text" | CONFIRMED | Counted again: 36 of 60 for granite4 and 40 of 60 for llama3.2. |
| "No source on these methods was opened in this run, so none is cited" | CONFIRMED | The search log holds no entry. The only sources in the run's log belong to its guiding questions. |

Nothing else changed. With the two changes undone the word count is that of the fifth round. The rendered text equals the source text with every number filled in from its file. The answers, results, card, evaluation, pin list and
after-the-run files are unchanged, and the hash chain of the log is whole.

## The main numbers

| Comparison, in points | Claimed | My own count |
| --- | --- | --- |
| Hosted, 900 tokens: lite minus no prompt | -11.1, from -17.2 to -5.0 | -11.1, from -17.8 to -5.0 |
| Hosted, 2,700 tokens: lite minus no prompt | -1.1, from -5.6 to 2.2 | -1.1, from -5.6 to 2.2 |
| Hosted, 900 tokens: `consistency` minus no prompt | -38.9, from -50.0 to -28.9 | -38.9, from -49.4 to -28.3 |
| Two local models: lite minus no prompt | -17.5, from -29.2 to -5.0 | -17.5, from -29.2 to -5.0 |
| Two local models: lite minus `consistency` | -17.5, from -28.3 to -5.8 | -17.5, from -29.2 to -5.8 |
| Smallest adjusted p of 40 rules | 0.20 drawn, 0.26 counted | 0.262 counted |

All eight verdicts of the run come out the same: K1, K2, S1, S2 and S3 fail; M1, P1 and P2 pass.

## What was checked over all rounds

- All 3,120 stored answers were regraded from their text with my own grader. No grade differed.
- All 110 answer keys were solved again with my own program, and the 20 local ones by hand. All are right.
- Every pass rate, difference, interval, p and count in the claim was computed again with my own code.
- The two losses stay below zero when questions, repeats or the ten kinds of question are redrawn. For granite4 alone the interval touches zero (-40.0 to 0.0).
- Fairness: the same questions, limits and settings in every arm of a part. No prompt holds text of the questions.
- Order of events: questions sealed, practice, plan frozen, questions opened, one evaluation. The log shows no earlier opening.
- Every sentence was held against the numbers, the code, the prompt and the files.

## What was not checked, or could not be

- The hosted part was not run again. That was outside my limits.
- The size of the local loss was not confirmed on fresh questions. My trial had 20 answers per arm: 7 right without a prompt, 6 with lite, 7 with a neutral text of about the same length. Lite minus no prompt was -5.0
  points, from -25 to 10. The direction is the same, but the interval includes zero. The prediction was written first. It took 18 minutes of model time instead of 10, and I used my own script, not the harness.
- The cause of the local loss. No arm separates what the lite prompt says from how long it is. The claim says so.
- That the practice counts on the card come from earlier practice runs. I take this one sentence on trust. The answers are not in the folder, as the claim says.
- Whether the hosted model stayed the same. Its answering name was not stored.
- The votes and drafts of the three-call arms. Only one text of each was kept.
- That nobody looked at the sealed questions. The log shows no sign of it, but the seal would not have prevented it.

Two things a reader should know about this check. It was done by the same checker in all rounds, and several sentences of the claim now use wording that I proposed. A fresh reader would be more independent on the wording than I am.
Three of my own proposals or statements were wrong and were taken back in later reports: how to read my trial, and twice which text of a three-call arm was kept.

One loose spot, not counted as wrong: the 45 needless UNKNOWN with lite follow the recorded grading, like all counts. One more answer ends in the word UNKNOWN in a form that the grader does not read.

## Faults of the harness and the card that stay

Stated in the claim:

- The name of the hosted model that answered is not stored (`experiments/*_cli.py` line 80, `experiments/harness.py` line 158).
- Only one text of each three-call answer is stored (`experiments/harness.py` line 163).
- `consistency` shares its first seed with the single answer on the local models (`experiments/harness.py` lines 34 to 36 and 69).
- The p of a rule is drawn at random in the evaluation (`experiments/analyse.py` line 35).
- The arm without a prompt gets one line of system text on the hosted model (`experiments/*_cli.py` line 73), and the template of granite4 adds a default line.
- The hosted rows name a temperature that was never sent (`experiments/harness.py` lines 68 and 132).
- The practice counts have no file (`card.md` lines 25 to 30).

Not stated in the claim:

- The seal is a plain compressed file that anyone who can read the folder could open, and the list made at the freeze has a hash for one of 105 files.

## Closing

The numbers can be trusted, and the interpretation follows from them. On the hosted model lite costs finished answers under a tight limit, because it makes the model write more. On the two small local models it costs right answers, and
why is open. The single biggest weakness is that no arm separates the wording of the prompt from its length.
