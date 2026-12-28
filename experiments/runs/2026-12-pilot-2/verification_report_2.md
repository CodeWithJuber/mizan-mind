# Verification report 2: second pilot (2026-12-pilot-2), revised claim

**Overall result: PARTLY.**
The Claim section itself is now CONFIRMED, and so is every number in the whole text. What keeps the result at "partly" is four sentences
further down: two say more than the figures allow, one promises that a next run would settle something it cannot settle, and one describes the
first draft of the plan wrongly. All four can be put right with words. None needs a new run or changes a test.

I checked the text of `claim.md` as it stood on 28 December, 16:29 UTC. I worked on a copy, changed nothing in the run folder and fixed nothing.
No new answers were asked of any model.

## 1. What is unchanged

`results/`, `results.json`, `data/`, `card.md`, `evaluate.py`, `pinned.json` and the whole first run are byte for byte the same as when I
made my first check. The three frozen files still match commit 97d0992. My first report is stored unchanged. `after_the_run.py` and the
rendering of the claim give identical files when I run them again. The only complaint of `burhan check` is that my first check no longer covers the
new text, which is right.

## 2. The numbers that are new

All recomputed from the published answers with my own solver, grader and interval code (40,000 draws, the run uses 2,000).

| Number | Claimed | Mine | Result |
| --- | --- | --- | --- |
| Brief answers of 240: no prompt, mini, lite, licence, open | 94, 131, 162, 127, 124 | the same | CONFIRMED |
| Brief, lite against licence text | 14.6, from 9.2 to 20.0 | 14.6, from 9.2 to 20.0 | CONFIRMED |
| Brief on granite4: lite, licence (of 120) | 84, 43 | 84, 43 | CONFIRMED |
| Brief on llama3.2: lite, licence (of 120) | 78, 84 | 78, 84 | CONFIRMED |
| Right answers, lite against licence, granite4 | -5.0, from -13.3 to 2.5 | -5.0, from -13.3 to 3.3 | CONFIRMED |
| Right answers, lite against licence, llama3.2 | 4.2, from -3.3 to 12.5 | 4.2, from -4.2 to 12.5 | CONFIRMED |
| Net loss with lite: 56 lost, 11 won | 45 | 45 | CONFIRMED |
| Net loss with the licence text: 55 lost, 11 won | 44 | 44 | CONFIRMED |
| Net loss in the four kinds: lite, licence | 37, 33 | 37, 33 | CONFIRMED |
| Right answers wrong when asked again, first run | 30% | 26 of 88 pairs, 29.5% | CONFIRMED, see 4.5 |
| Answers cut off at the limit | 3 | 3 (mini, licence, open; all llama3.2) | CONFIRMED |
| Temperature | 0.7 | 0.7 in all 1,200 logged requests | CONFIRMED |
| K2 lower end, now with two decimals | -6.25 | -6.7 with more draws | CONFIRMED |

The ends that differ do so by one step of the scale (one answer in 120 for a single model). The numbers that were already in the first text have
not changed.

"In most other kinds few answers were right to begin with" is also right: five of the six had at most 6 of 24 right without a prompt.
The exception is the kind with missing input (19 of 24).

## 3. My earlier objections

| Objection of the first report | Now | Why |
| --- | --- | --- |
| 3.1 "Long" is not shown to be the cause | MET | The Claim section now speaks of an unrelated text and names the three things that were not separated. |
| 3.2 The result on brief answers is missing | MET | All five counts, the interval and both models are given, with "equal losses need not have the same cause". It stands under Inference, not under Claim. |
| 3.3 Mini carries lite's calls for silence | MET | Said twice, and a version of mini without them is proposed. |
| 3.4 The advice to shorten "stands" | PARTLY MET | The rule is now called too strong. The new sentence brings a new slip, see 4.2. |
| 3.5 The zero averages two opposite signs | MET | Both figures and intervals are given. |
| 3.6 Chance in the answer-by-answer counts | MET | The 30% and the net losses are given. The small base of the 30% is not, see 4.5. |
| 3.7 No split by kind of question | PARTLY MET | The loss is split. That the effect of `open` depends on the kind (up 9 in base rates and 6 in counterexamples, down 3 in stock) is still not mentioned. |
| 3.8 The hypothesis was turned round | PARTLY MET | It is told, but the first draft is described wrongly, see 4.4. |
| 3.9 Smaller points | MOSTLY MET | Met: number of tests, answers cut off, rounding, wording under Established, the form rule in S3. Not taken up: the evidence that both model builds are unchanged since before the first run (A1), and that `evaluate.py` uses an answer file it finds without asking (line 48) and does not check the server's context size. The last two concern a frozen file and did no harm here. |

All eleven sentences that I listed in the first report were changed. Two of the new versions have a new fault (4.2 and 4.4).

## 4. Objections that remain, in order of weight

**4.1 "A short text without advice, as long as mini, and one or two lengths in between would settle it." It would not. (Open)**
The claim lists three possible causes: the length, that the text is unrelated, and that a text is there at all. Short and middle
lengths of the licence text separate the first from the third. They say nothing about the second, because a short licence text is just as unrelated.
For that the next run needs a text that belongs to the task and gives no advice, or plain filler, at the same length. The same gap is in
"The missing version: a short text without advice". This was in the first text too, and I did not catch it then.
It matters because the next run would be planned from this sentence.

**4.2 "shorter was better on granite4, not on llama3.2, and still worse than no prompt" is stronger than the figures. (Inference)**
"Still worse than no prompt" is clear for both models together (-10.4, from -17.1 to -3.8) and for llama3.2 alone (-12.5, from -21.7 to -4.2).
For granite4 alone it is not: -8.3, from -18.3 to 1.7. The interval is in `after_the_run.json` and the claim does not show it.
The list by model gives mini, lite and the licence text against no prompt as bare points, while the comparisons beside them have intervals.
"Shorter was better" also names the length as the reason, and the claim says elsewhere that this comparison is no proof about length.
"Mini was better" is what was seen. My own first report used nearly the same words, and they were too loose there as well.

**4.3 "Length alone does not fit these figures well ... That can have two reasons" leaves out a third. (Inference)**
The sentence assumes that harm grows in step with length. If it does, the figures really do not fit: mini loses 8.1 points more than its share
of the tokens predicts, from 2.3 to 14.1 more. But harm that sets in early and then levels off is also an effect of length, and it fits these figures. So there
are at least three readings, and the claim shuts out the one that keeps length alive. The rest is softer than it sounds, too. "Still loses more
than half as many points" holds for the points only: mini less half of lite is -1.0, from -6.0 to 4.0. For granite4 alone the step-by-step
reading is not excluded (-5.3, from -14.8 to 4.1), and the claim itself supposes for granite4 that the loss grows with the length.

**4.4 "The first draft of the plan expected the calls for silence to be the main cause" is not what the draft says. (Given)**
The draft (commit 627bc9d) says: "A part of it comes from the calls for silence, brevity and an early answer. Length alone does not explain it."
The words "main cause" come from the frozen card, which describes its own draft wrongly, and the claim repeats them. The
claim also leaves out that the tests were turned round with the hypothesis. The draft wanted to show that lite is worse than the licence text. It
said that if neither that nor the gain of `open` was shown, "the cause is still open". Neither was shown. So the headline as it now stands
is what the first plan would also have led to, and saying so would strengthen the claim.

**4.5 Smaller points.**

- "In the first run 30% of the right answers without a prompt were wrong when the same question was asked again" rests on 20 questions.
  Over questions the interval runs from 19% to 47%. Say "about 30%, from only 20 questions".
- "**On granite4 the words of lite do have an effect of their own**" is right, but only the interval of both models together is given. That
  mixes two opposite signs: granite4 has 34.2 points more brief answers (from 25.8 to 42.5), llama3.2 has 5.0 fewer (from -13.3 to 2.5).
  The bold sentence should carry the figure of granite4.
- "two small differences with opposite signs": the points are small, but the intervals reach 13 points on either side. "Neither of them clear" is
  enough.
- "The separate checker" appears without a word on who that is or which report is meant. The claim does not say that its text was
  revised after a first check that ended with "partly". One line would do.
- "An unrelated text in the same place does that": one such text was tried, and it is a legal one. "One unrelated text" would be exact.
- `after_the_run.py`, line 93: `first_run.questions` is 40, but it counts pairs of question and model. There are 20 questions. The claim does not use
  this figure.

## 5. The Claim section, sentence by sentence

| Sentence | Result |
| --- | --- |
| "... the lite prompt gives -18.8 points of right answers against no prompt, from -25.4 to -12.5." | CONFIRMED |
| "A licence text of the same length, which gives no advice, costs about as many: -18.3 points, from -24.6 to -12.5." | CONFIRMED |
| "So the words of lite are not needed to explain at least half of its loss." | CONFIRMED as worded. It says that a loss of this size also comes without these words. It does not say that the words do nothing, and the claim explains this under Inference. It holds on each model alone: the licence text loses 7.5 points more than half of lite's loss on granite4 (from 0.0 to 15.0) and 10.4 more on llama3.2 (from 3.3 to 17.5). |
| "An unrelated text in the same place does that." | CONFIRMED for the one text that was tried |
| "What it is about such a text was not separated ..." | CONFIRMED |

**The strongest attack I could find on the headline.** On granite4 lite may lose its answers for its own reasons after all. There 16 of 32 lost answers became
brief with lite, and 8 of 29 with the licence text. Twenty answers were lost with both, where 16 would be expected by chance, so the two texts
mostly do not hit the same questions beyond luck. This does not refute "not needed". It does mean that a reader must not
take the sentence as "the words of lite are harmless on granite4". The claim guards against this with its bold sentence, but only outside the
Claim section. I would add half a sentence there. I do not count its absence as an error.

**The rest of the text.** Everything not named in part 4 follows from the numbers: M1 and S3 come first and as failures, no version is recommended,
the verdict of S3 stands although a kinder grading would tip it, the ten questions of my trial are called far too few, and what was seen
afterwards for single models is marked as such. P1 would also hold after a correction for seven tests (from 0.8 to 15.8).

## 6. The eight checks

| Check | Result | Change |
| --- | --- | --- |
| Clean rerun | PASS for the calculation; the 1,200 answers were not all asked again | none |
| Independent replication | CANNOT CHECK | none |
| Robustness | PASS; S3 stays on the line | none |
| Leakage | PASS | none |
| Rival explanations | PARTLY, counted as FAIL: they are now named in the headline, but the design cannot separate them, one is missing (4.3), and the proposed next step would not separate all of them (4.1) | better |
| Scope | PASS | better |
| Statement fidelity | FAIL because of 4.2 and 4.4. The Claim section itself passes. | better |
| Can a person explain why it holds? | CANNOT CHECK: the claim says itself that the reason is open | none |

## 7. What I could not check

As in my first report: the practice answers, whether anybody looked at the questions before the freeze (no code does), and the time of the push from an
outside source.

## 8. Conclusion

The numbers can be trusted, old and new. The headline is now fair: it says what was shown and what was not separated. What remains is in
the body: a next step that cannot settle what it promises to settle (4.1), one comparison with no prompt that is not clear on granite4 (4.2), a third
reading of the length figures that is shut out (4.3), and a wrong account of the first draft (4.4). The single biggest weakness is still one of
design: a single unrelated text at a single length.
