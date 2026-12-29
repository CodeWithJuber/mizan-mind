# Fourth verification report: third pilot, run 2026-12-pilot-3

This is the check of the claim after its third rewriting. The checker is the same as before, did not build the run, worked on a copy and fixed nothing. No new trial was run.

## Overall result

**CONFIRMED**, for the claim as it is worded now.

- I read the whole claim again, sentence by sentence, with the same bar as before: wrong, more than was shown, or something left out that a reader needs. I found nothing of that kind any more.
- Both faults of my third report are solved, and all four smaller points.
- The numbers are right, as before. No value of the ledger has changed since the last check, when I had computed all 318 of them that come from a file.
- A few small remarks stay. They are listed below, with the reason why I do not count them as faults.

What CONFIRMED means here: the numbers follow from the stored answers, the verdicts follow from the frozen rules, and the words do not go beyond them. It does not mean that the run was repeated. It was not.

One thing weakens this check. The same checker read all four versions, and the last versions follow that checker's own remarks. Three faults on the way had come from my reports: the size needed to name the one sentence as a cause, the label of the UNKNOWN row, and the comparison with the second run without the card's warning. I found them again myself, but a fresh reader could still see what I do not.

## The changed places

| Place | What I checked | Result |
| --- | --- | --- |
| Row "needless UNKNOWN, after ANSWER or as the whole reply" | the grader's code, and all 330 answers behind the row: 166 after ANSWER, 164 as the whole reply | Right |
| Row "the same, or ends by saying that it is unknown", and the sentence under the table | counted again with the wordings that the sentence names: 20, 18, 65, 73, 77, 46, 52 | Right, with two trifles (remarks 1 and 2) |
| "So losses here must not be set beside the losses over all ten kinds of those runs. Nor beside their losses on these four ..." | the card gives both reasons, and says "too large" | Right. This is what the card says |
| "All of that loss was granite4's." | second run, stock: granite4 12 right without a prompt and 4 with the licence text, llama3.2 11 and 11 | Right |
| "This way of drawing intervals gives none there" | all 60 answers right both times | Right in substance (remark 3) |
| "Mini may make granite4 leave out a step more often than the plain texts of this run do." | 9 of 30 with mini. Short text 1, text on the subjects 1, long text 0, one sentence 0, no prompt 0 | Right, and marked as a conjecture. The licence text of the second run (6 of 12, against 3 with mini) is named as what speaks against it |
| "Over both models mini without those calls against mini is ..." | 6.7 and 10.0 points are for both models | Right |
| The sentences on what belongs to `later_looks.py` | the figures of each model over all four kinds are the same as in `results.json`: 13 pairs, two models, points and both ends | Right. The base rates of each model are now named as a later look |
| "The first three came back as "partly" ..." | my three reports | Right, and it stays right after this one |
| The text at the top of `later_looks.py` | only this text was changed. The script writes the same file as before, byte for byte | Right |

## The points of the third report

| Point | Now |
| --- | --- |
| 1. Label of the UNKNOWN row | Solved |
| 2. The second run's losses without the card's warning | Solved. The comparison is gone and the reason is given |
| Stock loss of the second run is granite4's | Solved |
| The zeros of the long text and the one sentence | Solved |
| "In any words" was not explained | Solved |
| "They are the ones of `results.json`" | Solved |

## Remarks that stay

None of these changes what a reader takes from the claim.

1. "It reads no other wording." The script also knows "can't be determined", the short form of a wording that is named. None of the 1,680 answers holds it.
2. "whose last line, or whose text after ANSWER, says ..." If an answer has both, the script looks only at the text after ANSWER. This matters for one answer: granite4, long text, `hostile_text-026`. It says "ANSWER: 359" and then UNKNOWN on the last line. It is not counted. With it the 73 would be 74.
3. "gives none": the method gives an interval without width, from 0 to 0. The meaning is right, and the claim says that a small loss is still possible.
4. The claim says that losses here must not be set beside those of the second run on the same four kinds. It also names one stock count of the second run. I do not see a conflict. The count is not used to compare the size of two losses, only to show that another text can cost stock answers. And the answers of the first run alone would have picked stock too, so the card's warning hardly touches this kind.
5. Some sentences are heavy to read, above all "The plan expected that ..." and "So by this interval one line costs at most as much there as its lower end." This is taste.

## What did not change

- Card, evaluation, pinned list, questions, answers, `results.json`, `after_the_run.py` and `after_the_run.json` have the same hashes as in the earlier checks.
- The ledger and `later_looks.json` are the same files as last time, byte for byte. It has 321 values, 318 from files and 3 constants.
- The rendered claim is the claim text with the ledger values filled in, word for word.
- The changed files were the same in both folders when I started.

## Result for each part

| Part of the claim | Result |
| --- | --- |
| S1: the long text costs right answers. -17.9 (-23.8 to -11.7), mine -17.9 (-23.8 to -12.1) | CONFIRMED |
| S2 not shown: 3.3 (-3.3 to 9.6), mine 3.3 (-2.9 to 9.6) | CONFIRMED |
| S3 not shown: -2.1 (-7.5 to 3.3), mine -2.1 (-7.5 to 3.8) | CONFIRMED |
| K1: 5.8 (-2.5 to 15.0), mine 5.8 (-2.5 to 14.2) | CONFIRMED |
| K2: 0.0 (-6.2 to 5.8), mine 0.0 (-5.8 to 5.8) | CONFIRMED |
| K3: -2.9 (-10.0 to 4.2), mine -2.9 (-9.6 to 3.8) | CONFIRMED |
| M1: 2.5%, mine 2.5% | CONFIRMED |
| No cause was found. All five p-values are 1.0 after the adjustment | CONFIRMED |
| Loss by kind, brief answers, UNKNOWN, answers marked wrong for their form | CONFIRMED |
| The two conjectures | CONFIRMED as conjectures. They are not shown, and the claim says so |

## The eight checks

| Check | Result |
| --- | --- |
| Clean rerun | CANNOT CHECK in full. All numbers were made again from the stored answers. Five answers that were asked again in the first round came back letter for letter |
| Independent replication | CANNOT CHECK. The small trial of the first round went the same way (-12.5 points, -34.4 to 9.4), but it is too small to decide anything |
| Robustness | PASS |
| Leakage | PASS |
| Rival explanations | PASS. No cause is named |
| Scope | PASS |
| Statement against card | PASS. All four reading rules are kept, and everything that the card promised to report is there |
| Could a person explain why it holds? | CANNOT CHECK. The claim says itself that the harm is not explained |

The papers under "Established" were not looked up. The sentences agree with the notes in `novelty.md`.

## Closing judgement

The numbers can be trusted, and the interpretation follows from them. This plain text costs these two models right answers on these puzzles, and this run does not show why. The biggest weakness is in the run and not in the words: one text stands for each length and subject, and each question was asked once. So nobody can tell a rule about texts from a trait of this one text. The claim says this.

## Remarks on the text for the readme (not part of the result)

The tables agree with my numbers, line by line. The changed sentences above "Checked separately" are right.

"Checked separately", statement by statement:

| Statement | True? |
| --- | --- |
| "solved the 120 questions again, regraded all 1,680 answers and recomputed every number" | Yes |
| "The numbers and all seven verdicts were confirmed." | Yes |
| "It also asked both models 16 new questions ... 18 and 14 right answers of 32." and "far too few to confirm or refute anything" | Yes |
| "It objected three times to sentences of the claim, not to its numbers: twelve sentences, then eight, then two." | Nearly. The counts are right for the main points. There were smaller ones each time. But one objection was to a number: "thirteen to fifteen" points stood with the wrong words. It was written by hand and is not in the ledger |
| "Some said more than was shown, some left out what a reader needs, and two were wrong." | **No.** Four were wrong: what the question asks for (first report), the size needed to name a cause and the comparison with all ten kinds (second report), and the label of the UNKNOWN row (third report) |
| "The fourth version was confirmed." | Yes, by this report |
| "Its reports lie beside the claim, with the remarks that stay." | Yes, once this file lies there too |
| "No person has checked the pilot yet, and nobody has repeated it." | Yes, as far as I can see |

What a reader should also be told there: it was the same checker all four times, and two of the four wrong places had first been wrong in the checker's own reports (the size and the label).
