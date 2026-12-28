# Fourth verification of the pilot run

Overall result: **PARTLY**. One sentence is still not right as worded, and the wording was mine. Everything else holds, including that the idea was wrong here.

No model was run. Line numbers are those of `claim.md`.

## The changed sentences

| Sentence | Verdict | Evidence |
| --- | --- | --- |
| "ended only one answer behind" (lines 88 to 89) | CONFIRMED | 6 against 7 of 20. |
| `verification_report_2.md` corrects how the trial was read (line 89) | CONFIRMED | The second report takes the reading back. |
| "only one text was kept: the answer that won the vote, or the final answer of refine" (line 109) | NOT CONFIRMED as worded | True for `refine`, and for `consistency` when there was a vote. See below. |
| "The other votes and the drafts cannot be checked from this folder" (lines 109 to 110) | CONFIRMED | Each row holds one text. |
| "The rows of the hosted model name a temperature that was never sent to it" (line 110) | CONFIRMED | All 2,760 hosted rows say 0.7. The provider module never passes a temperature on. |

## What is still wrong

**Line 109.** When none of the three answers can be read, nobody wins the vote and the code keeps the first answer (`experiments/harness.py` line 82). That is not a rare case:

| Part | `consistency` rows without any vote |
| --- | --- |
| Hosted, 900 tokens | 165 of 180 |
| Hosted, 2,700 tokens | 35 of 90 |
| granite4 | 3 of 60 |
| llama3.2 | 4 of 60 |
| All | 207 of 390 |

So for more than half of these rows the kept text won no vote. My third report described this case and then left it out of the wording it proposed. That was my mistake.

Right would be: "Of the arms with three calls only one text was kept: for `consistency` the answer that won the vote, or the first answer when no vote could be read; for refine the final answer."

No number changes. The rows without a vote count as wrong, as they should.

## The rest of the claim

Nothing else differs from the version of my third report. I undid the announced changes and got the same count of 1,142 words, and I read both texts side by side. All 95 numbers in the
rendered text equal their sources. The results, the card, the evaluation, the pin list, `after_the_run.py` and `after_the_run.json` are unchanged.

I went through every other sentence again and each holds as worded. The origin of the practice counts (line 107) is the one statement I cannot check, and the claim says why.

Two wordings are loose but not wrong: the neutral text had about the same length as lite, not exactly (about 60 tokens fewer of 2,430), and the "voted answers" of line 63 are all answers of
the voting arm, 7 of 120 without a vote.

## Faults of the harness and the card

Stated in the claim:

- The name of the model that answered is not stored.
- Votes and drafts are not stored.
- `consistency` shares its first seed with the single answer.
- The p of a rule is drawn at random.
- The hosted arm without a prompt gets one line of system text.
- The hosted rows name a temperature that was never sent.
- The practice counts on the card have no file.

Not stated in the claim:

- The seal is a plain compressed file, and the list made at the freeze has a hash for one of 105 files.

## Closing

The numbers can be trusted and the reading follows from them. Line 109 is the only sentence I still object to. It is about record keeping and touches no result. The biggest weakness is unchanged and
is stated in the claim: no arm separates what the lite prompt says from how long it is.
