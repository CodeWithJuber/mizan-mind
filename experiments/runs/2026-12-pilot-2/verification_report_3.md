# Verification report 3: second pilot (2026-12-pilot-2), third text of the claim

**Overall result: CONFIRMED.**
I found no sentence that is wrong, unsupported or stronger than its evidence. All numbers are confirmed, all five objections of my second report
are met, and nothing has to be fixed before the claim can be called confirmed. Part 5 lists remarks that would make it better. One of them corrects
an omission of my own.

"Confirmed" covers what the claim says, and the claim is modest. It does not mean that the cause of the loss is known, and nobody has yet
repeated the run.

I checked the text of `claim.md` as it stood on 28 December, 16:32:48 UTC. I worked on a copy, changed nothing in the run folder, fixed
nothing and asked no model anything.

## 1. What is unchanged

- `results/`, `results.json`, `data/`, `card.md`, `evaluate.py`, `pinned.json`, the whole first run, the shared code and the prompts are byte for
  byte the same as at my second check. The frozen files match commit 97d0992. Both earlier reports are stored unchanged.
- In `after_the_run.json` one old value changed: `first_run.questions` is now 20 instead of 40, which is the slip I had named. All other old
  values are the same and the rest is added. No old number in the claim's list changed its value or its source.
- Running `after_the_run.py` and the rendering of the claim again gives identical files.
- Besides the files you named, the kit's own log and state changed, as they do with every step. There is also a new folder `.ruff_cache`. It is the
  cache of a code checker, has nothing to do with the run, and does not belong in what is published.

## 2. The numbers that are new

Recomputed with my own solver, grader and interval code (40,000 draws, the run uses 2,000).

| Number | Claimed | Mine | Result |
| --- | --- | --- | --- |
| granite4, lite against no prompt | -25.0 (-33.3 to -16.7) | -25.0 (-33.3 to -16.7) | CONFIRMED |
| granite4, licence text against no prompt | -20.0 (-29.2 to -11.7) | -20.0 (-29.2 to -10.8) | CONFIRMED |
| granite4, mini against no prompt | -8.3 (-18.3 to 1.7) | -8.3 (-18.3 to 1.7) | CONFIRMED |
| llama3.2, lite against no prompt | -12.5 (-21.7 to -3.3) | -12.5 (-21.7 to -3.3) | CONFIRMED |
| llama3.2, licence text against no prompt | -16.7 (-25.0 to -8.3) | -16.7 (-25.8 to -8.3) | CONFIRMED |
| llama3.2, mini against no prompt | -12.5 (-20.8 to -4.2) | -12.5 (-21.7 to -4.2) | CONFIRMED |
| Brief answers, lite against licence, granite4 | 34.2 (25.8 to 42.5) | 34.2 (25.8 to 42.5) | CONFIRMED |
| Brief answers, lite against licence, llama3.2 | -5.0 (-13.3 to 3.3) | -5.0 (-13.3 to 2.5) | CONFIRMED |
| Mini less half of lite | -1.0 (-6.5 to 4.4) | -1.0 (-6.0 to 4.0) | CONFIRMED |
| Wrong when asked again, first run | about 30%, between 19% and 45%, 20 questions | 29.5%, between 19% and 46%, 20 questions | CONFIRMED |
| Right answers, open and lite: base rates | 12 and 3 | 12 and 3 (of 24 each) | CONFIRMED |
| Right answers, open and lite: counterexamples | 14 and 8 | 14 and 8 (of 24 each) | CONFIRMED |
| Right answers, open and lite: stock | 14 and 17 | 14 and 17 (of 24 each) | CONFIRMED |

Every end that differs lies within what 2,000 draws give when their seed changes. No reading depends on it.

## 3. The first draft of the plan

I compared the paragraph with the draft (commit 627bc9d) and with the later drafts.

| The claim says | The sources say | Result |
| --- | --- | --- |
| The hypothesis and the tests were turned round after practice and before any real question existed. | The turned version was committed at 07:55 UTC, with practice given as the reason. The questions were made at 09:49. | CONFIRMED |
| The first draft expected that a part of the loss comes from the calls for silence, and that length alone does not explain it. | "A part of it comes from the calls for silence, brevity and an early answer. Length alone does not explain it." | CONFIRMED |
| The frozen card says that the draft held those calls for the main cause. That is not what the draft says. | The card: "expected the calls for silence to be the main cause". The words "main cause" are not in the draft. | CONFIRMED |
| By the draft's own reading rules this result would have left the cause open. | Draft: if S2 (`open` better than lite) and S3 (lite worse than the licence text) both fail, "the claim then says that the cause is still open". Both would have failed: the ends are -0.4 and 5.8. | CONFIRMED, but not the whole story, see 5.1 |
| The practice answers are not in this folder. | They are not. | CONFIRMED |

## 4. The objections of my second report

| Objection | Now | Why |
| --- | --- | --- |
| 4.1 The next step would not settle what it promises | MET | Three separate comparisons are named, each with what it can tell apart. "Would settle it" is gone. |
| 4.2 "Still worse than no prompt" on granite4 | MET | It now says "over both models together" and "not clear on granite4 alone". All intervals by model are given. "Shorter" became "mini". |
| 4.3 A third reading of length was shut out | MET | Harm that levels off is named, the interval of "more than half" is given, and it says "at least three readings". |
| 4.4 The first draft was described wrongly | MET | See part 3. The claim even corrects the frozen card openly. |
| 4.5 Smaller points | MET | The base and interval of the 30%, the figure of granite4 in the bold paragraph, "two differences" without "small", who the checker is and that the text was revised, "one unrelated text", and the count of 20 questions. |

Two points that were only partly met last time are now met as well: the effect of `open` by kind of question, and the account of the change after
practice.

## 5. Remarks that do not stand in the way

These are not faults that make a sentence false. I would change the first two.

**5.1 The draft had a second rule that also applies.** It says: if lite is not shown to be worse than the licence text, and the licence text loses about as much as
lite, "shorten the prompt first, whatever its words". That is what happened. So the draft would have left the cause open and also given
the advice to shorten, much like the frozen card. The claim quotes only the first half. The sentence is true, because it speaks of the cause,
and nothing else in the claim rests on it. A reader who wants to know how much the turn changed should still get both halves.
My second report quoted only the first half too, so this omission began with me. One more detail: the draft's `open` only allowed written working,
while the version that was run asks for it.

**5.2 The sentence on harm "in step with the length" is right, but its own figure is missing.** The claim supports it with the points and
then gives an interval that belongs to another question (half of lite, which includes zero). The fitting comparison is mini less an eighth of
lite, the share of the tokens it adds: -8.1 points, from -14.1 to -2.3. A reader who does not have this may think the sentence hangs in the air.

**5.3 Clarity and taste.**

- "Base rates 12 and 3, counterexamples 14 and 8, stock 14 and 17": add "of 24 each". Without it a reader cannot weigh them. These are three of
  ten kinds, picked after looking.
- "Or plain filler, tells whether it matters that the text is unrelated": filler shows whether the content of the text distracts. The text that
  belongs to the task is the better test of "unrelated". The loose wording came from my second report.
- "It did about as badly as the whole one": the figures (4 and 3 right of 20, against 8 without a prompt) would show at once how little that is.
- A1 could name the evidence there is: the model server lists both builds as unchanged since before the code of the first run was committed.

## 6. The whole text, sentence by sentence

**Claim.** All five statements hold: the loss shows again; the licence text costs about as many answers; the words of lite are not
needed for at least half of the loss (also on each model alone, where the end for granite4 just touches zero); one unrelated text does it;
three possible reasons were not separated. The new last sentence, "This does not show that the words of lite are harmless", answers the strongest attack I
could find last time.

**Scope, Established, Measured.** They hold. The papers are described no more strongly than their abstracts allow.

**Inference.** It holds. The card's reading rule is quoted and then called too strong, which is right: the rule was fixed without a short text to
compare with. M1 and S3 are reported as failures, with the frozen verdicts. What was seen afterwards is marked as such. "Only the net loss counts as harm" is
sound, and the net loss has its interval in the headline.

**Conjecture and Open.** Marked as guesses, and they follow from the figures.

**Given, deviations, stronger claim.** They hold. "The numbers and verdicts were confirmed each time" is true of my two reports. I cannot check
"No person has checked this run yet".

## 7. The eight checks

| Check | Result |
| --- | --- |
| Clean rerun | PASS for the calculation. The 1,200 answers were not all asked again; five of six samples came back word for word in my first check. |
| Independent replication | CANNOT CHECK. My 20 answers per version are far too few. |
| Robustness | PASS. S3 stays on the line, and the claim says so. |
| Leakage | PASS |
| Rival explanations | PASS for the claim as it is now worded: it names them and chooses none. The design still cannot separate them. |
| Scope | PASS |
| Statement fidelity | PASS |
| Can a person explain why it holds? | CANNOT CHECK. The claim itself says that the reason is open. |

## 8. What I could not check

The practice answers, whether anybody looked at the questions before the freeze (no code does), and the time of the push from an outside source.

## 9. Conclusion

The numbers can be trusted, and the interpretation now follows from them. What is confirmed is narrow: for two small models and short puzzles, lite costs
about 19 points of right answers, one unrelated text of the same length costs about as many, and why is open. The single biggest weakness is
still the design: a single text without advice, at a single length, each question asked once. The claim says so itself.
