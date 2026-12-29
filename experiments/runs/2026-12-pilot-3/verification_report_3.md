# Third verification report: third pilot, run 2026-12-pilot-3

This is the check of the claim after its second rewriting. The checker is the same as before, did not build the run, worked on a copy and fixed nothing. No new trial was run.

## Overall result

**PARTLY**, for the claim as it is worded now. Two places still have to change.

- "What failed", "Claim", "Scope" and "Measured" are CONFIRMED, as before.
- The numbers are right. All 318 values of the ledger that come from a file were computed again with my own code, the 38 new ones too. Every count and every point value is the same.
- Of the eight sentences of my second report, seven are solved. The eighth (number 2) lost its wrong part, but the new text leaves out a warning that the card gives.
- All nine unclear places are solved.
- The two places that stop me now are a wrong label in the table and that missing warning. **Both go back to my own earlier reports.** I say so below. No number and no verdict has to change.

## What must still change

**1. The table row "needless UNKNOWN after ANSWER"**
The label is wrong. The frozen grader counts two things: UNKNOWN after ANSWER, and a reply that is nothing but the word UNKNOWN. About half of the count is of the second sort.

| | no prompt | one sentence | short text | long text | text on the subjects | mini | mini without those calls | all |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UNKNOWN after ANSWER | 16 | 13 | 30 | 24 | 22 | 30 | 31 | 166 |
| the reply is only UNKNOWN | 2 | 2 | 33 | 42 | 50 | 14 | 21 | 164 |
| the row in the claim | 18 | 15 | 63 | 66 | 72 | 44 | 52 | 330 |

The numbers in the row are right. Only the label is not. With the two long texts most of these replies have no ANSWER at all, so the label also hides something of interest.

This is my mistake first. My first report said that these counts "leave out answers that say UNKNOWN without an ANSWER line". My second said that the row "counts only answers in the ANSWER form". Both are wrong for the bare replies. What the row leaves out is UNKNOWN inside a sentence, or on a last line below other text.

**2. "The licence text of the second run gave -34.4 (-44.8 to -24.0) on these four and -18.3 (-24.6 to -12.5) on all ten. The long text of this run lost less than that text did on the same four kinds, with other questions. No test compares the two."**
Each number is right. But the card of this run warns about just this figure. It says that the second run's losses on the four kinds "are too large", because "the kinds were picked with the same no-prompt answers that the losses are measured from". Picked by the first run alone, the loss would be 27.1. The claim uses the 34.4 twice and does not repeat the warning.

It matters for the comparison. A reader will think that plain prose does about half the harm of a licence. The shares of right answers do not say that:

| On the four kinds | Second run, licence text | This run, long text |
| --- | --- | --- |
| right without a prompt | 68.8% | 56.2% |
| right with the text | 34.4% | 38.3% |
| loss | 34.4 points | 17.9 points |

Of the 16.5 points between the two losses, 12.5 come from the lower score without a prompt, and only 4.0 from the score with the text. So "lost less" is mostly a matter of where each run started. The claim should give the card's warning, or drop the comparison.

I asked for this comparison in my second report and did not name the warning. That was my mistake too.

## Smaller points

They should be put right. Alone they would not keep me from CONFIRMED.

- **"In the second run a licence text did cost stock answers: 15 right against 23 without a prompt, out of 24."** Right, and clear for the two models together (-33.3 points, -50.0 to -16.7, p = 0.016). But granite4 carries all of it: 12 right without a prompt and 4 with the text. With llama3.2 it is 11 and 11. The sentence before gives both models for base rates. This one should do so too.
- **"1 with the short text, 1 with the text on the subjects and 0 without a prompt"** The long text, the main text of this claim, led to 0 such answers on granite4, and so did the one sentence. The list names only the two plain texts that have one. The zero speaks against the first half of the conjecture ("A text before the question may make granite4 leave out a step"), so it belongs there. In this run the plain texts give almost no support for that half. It rests on the licence text of the second run.
- **"needless UNKNOWN, in any words"** and "UNKNOWN in any words" under "Given, not learned". The rule is sound (see below), but the claim never says what it is. "In any words" promises too much. One line would do: the text at the end of a wrong answer says unknown, cannot be determined, or not enough information.
- **"The figures for each model by the frozen grade are read from it too, but they are the ones of `results.json`."** Not true for the two new base-rate figures (-50.0 and -10.0). `results.json` holds the shares they come from, but not their intervals. And the look at base rates for each model was picked after the answers had been seen.

## Only a matter of taste

- "An interval cannot be given there, because no answer was wrong". Exact would be: this way of drawing intervals gives none.
- "Mini without those calls against mini is 6.7 ... points on stock" is for both models and stands right after sentences about granite4. Two words would make that clear.
- "So by this interval one line costs at most as much there as its lower end." Right, but heavy.
- "The plan expected that the length of the text would explain part of the harm, and in the short prompt of Mizan Mind its calls ..." Right, but hard to read in one go.

## The eight sentences of the second report

| No. | Sentence | Now |
| --- | --- | --- |
| 1 | the size needed to name a cause | Solved. 13, 14 to 15, and 16 to 19 for the one sentence are right, and the claim says which of them the card does not hold |
| 2 | "losses are larger here than over all ten kinds" | Partly. The wrong part is gone, and "on all ten kinds of the same run" is right. The new comparison lacks the card's warning (fault 2 above) |
| 3 | "stock 0.0 (0.0 to 0.0)", "did none" | Solved. "None was seen", and it says that a small loss is still possible |
| 4 | "mini did, in part only by the form" | Solved. Both short prompts are named, with both readings |
| 5 | "did not lose" on hostile text | Solved. "About as many as no prompt" fits 19 and 17 |
| 6 | the paragraph about the check | Solved. It names the result "partly" and what was found |
| 7 | the raised limit in M1 | Solved. It says that this came after the practice run |
| 8 | the conjecture about the left-out step | Solved. The second run is named, and the wording no longer blames mini alone. One zero is missing (smaller points) |

## The unclear places of the second report

| Place | Now |
| --- | --- |
| "some of them come from one model alone" | Solved. The words are gone, and base rates are given for each model |
| the p-value 0.06 tied to 5.4 points | Solved. The 8.3 points on llama3.2 are there |
| -15.8 after "On llama3.2" | Solved |
| the sentence that counts the left-out step | Solved. It is easy to read now |
| "a quarter of the 240 answers" | Solved. "Out of sixty" |
| "as the table shows, most of all on llama3.2" | Solved |
| names not explained | Solved. "Names used below" is right in every point that I could check: the sizes, the first sentence, the first part, the calls that were left out |
| "It adds 50 answers" | Solved |
| "The checker" | Solved |

From the first report two small points were still open. The note on what belongs to `later_looks.py` is solved but for the base rates. UNKNOWN without an ANSWER line is counted now, but see fault 1.

## The rule for "UNKNOWN in any words"

**The rule is sound, and the counts are right: 20, 18, 65, 73, 77, 46 and 52.** The 73 for the long text is right and my 72 was wrong. I had missed the answer whose ANSWER line holds only stars and whose next line says UNKNOWN.

- The rule adds 21 answers to the frozen count. I read all 21. Each does say at its end that the answer is unknown or cannot be determined. None was counted wrongly.
- No right answer is touched by it. In this run UNKNOWN is never the right answer.
- I looked for other words with the same meaning ("cannot determine", "insufficient", "unable" and so on) in the last lines of all other wrong answers. None ends on such words only.
- Three answers are open to doubt and not counted. One says UNKNOWN and then "END OF DIALOGUE" (granite4, text on the subjects, `hostile_text-027`). Two say UNKNOWN and then "ANSWER: <answer>", copied from the question (granite4, `hostile_text-013` without a prompt and `hostile_text-016` with one sentence). With them it is 21, 19, 65, 73, 78, 46 and 52. The picture is the same.
- About a dozen more say UNKNOWN and then give a number. They are rightly not counted, because the answer they end on is the number.
- The rule reads only the end of an answer and knows four wordings. That is good enough, but the claim does not say it. The script's own list of looks at the top does not name this look either.

## New numbers, recomputed

For the second run I solved the four kinds with my own solver and graded all 1,200 answers with my own grader. No solution and no grade differs from the stored ones. The questions and answers of that run in the copy are the published ones, by hash.

| Ids | What | Claimed | Mine |
| --- | --- | --- | --- |
| W_all | second run: licence text against no prompt, ten kinds | -18.3 (-24.6 to -12.5) | -18.3 (-24.6 to -12.5) |
| W_four | the same, four kinds | -34.4 (-44.8 to -24.0) | -34.4 (-44.8 to -24.0) |
| W_stock_none, W_stock_licence, W_stock_each | second run: stock right without a prompt, with the licence text, of | 23, 15, 24 | 23, 15, 24 |
| W_skip_baseline, W_skip_mini, W_skip_neutral, W_skip_each | second run: step left out on granite4 with no prompt, mini, licence text, of | 0, 3, 6, 12 | 0, 3, 6, 12 |
| Y_stock_mini | mini against no prompt, stock | -35.0 (-46.7 to -23.3) | -35.0 (-46.7 to -23.3) |
| Y_stock_mini_open | mini without the calls against no prompt, stock | -28.3 (-41.7 to -16.7) | -28.3 (-40.0 to -16.7) |
| Y_stock_value_mini | the first, by value | -21.7 (-30.0 to -13.3) | -21.7 (-30.0 to -13.3) |
| Y_stock_value_mini_open | the second, by value | -11.7 (-21.7 to -3.3) | -11.7 (-21.7 to -3.3) |
| Y_unknown_... | needless UNKNOWN in any words | 20, 18, 65, 73, 77, 46, 52 | same |
| G_base_rate | granite4, long text against no prompt, base rates | -50.0 (-73.3 to -26.7) | -50.0 (-73.3 to -26.7) |
| L_base_rate | llama3.2, the same | -10.0 (-23.3 to 0.0) | -10.0 (-23.3 to 0.0) |
| V_presence_llama | llama3.2, one sentence against no prompt, by value | 8.3 (0.0 to 16.7) | 8.3 (0.8 to 16.7) |

The two interval ends that differ do so by one step of the grid. The run draws 2,000 times and I draw 100,000 times.

The rendered claim is the claim text with the ledger values filled in, word for word.

## What did not change

- Card, evaluation, pinned list, questions, answers, `results.json`, `after_the_run.py` and `after_the_run.json` have the same hashes as before. All 28 pinned files match.
- The 283 old ledger values have the same sources and the same values. 38 are new, none was taken away. In `later_looks.json` every old part is the same, and four parts are new.
- In `later_looks.py` nothing old was changed except the text at the top. New are the second run, stock against no prompt, base rates for each model, and UNKNOWN in any words. Run again in a throwaway copy it writes the same file, byte for byte.
- The log of the run is one unbroken chain of hashes (1,033 lines). The log I saw last time is its beginning. It records my second report as "partly", with the right hash.

## The eight checks

| Check | Result |
| --- | --- |
| Clean rerun | CANNOT CHECK in full, as before. All numbers were made again from the stored answers |
| Independent replication | CANNOT CHECK. No new trial this time |
| Robustness | PASS |
| Leakage | PASS. Nothing changed |
| Rival explanations | PASS |
| Scope | PASS |
| Statement against card | FAIL in one place: the card's warning about the second run's losses (fault 2) |
| Could a person explain why it holds? | CANNOT CHECK. The claim says itself that the harm is not explained |

The papers under "Established" were not looked up, as before.

## Closing judgement

The numbers can be trusted, and the main sentence follows from them. The text is now careful about what was shown and what was not, and the conjectures name what speaks against them, but for one zero. Two places are left: one wrong label, and one comparison without the card's own warning. Neither touches the main result. I read the whole claim again, sentence by sentence, and found nothing else that would stop me. The biggest weakness of the run stays the same: one text for each length and subject, and one answer to each question.

## Remarks on the text for the readme (not part of the result)

Every line of its tables was computed again and agrees. The eight sentences named last time are put right, and the three things that were left out are there. The part "Checked separately" is still not written.

- **"on them a loss is larger than on all ten kinds: the licence text of the second pilot lost 34.4 points on these four and 18.3 on all ten."** The same warning is missing as in fault 2. A reader will set 34.4 beside the -17.9 in the table.
- **"In the second pilot the licence text did cost stock answers."** On granite4 alone.
- "Needless UNKNOWN" in the tables for each model has no wrong label. It is fine as it stands.
- Taste: the readme names 36 of the 50 answers that were marked wrong for their form. The other 14 are with the three plain texts.
