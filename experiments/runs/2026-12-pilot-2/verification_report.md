# Verification report: second pilot (2026-12-pilot-2)

**Overall result: PARTLY.**
Every number, every test verdict and the integrity of the run are confirmed. The reading is only partly confirmed.
The main sentence says "a long text ... is enough to explain at least half of the loss". The run shows that one long,
unrelated licence text does as much harm as lite. It does not show that the length does it. The run's own data point to two
other readings, and the claim leaves one of them out.

I did not build this work. I worked on a copy, changed nothing in the run folder and fixed nothing.
My own solver, grader and interval code import nothing from the authors.

## 1. The claims

| Claim | Result | Claimed | Mine |
| --- | --- | --- | --- |
| The loss shows again: lite against no prompt (S1) | CONFIRMED | -18.8, from -25.4 to -12.5 | -18.75, from -25.4 to -12.5 |
| The licence text does about as much harm (S2) | CONFIRMED | -18.3, from -24.6 to -12.5 | -18.33, from -24.6 to -12.5 |
| "So a long text ... is enough to explain at least half of the loss" (K1) | PARTLY: the test passes, the wording says more than the design can show | -9.0, from -14.2 to -4.2 | -8.96, from -14.2 to -3.8 |
| "No clear extra harm of the words of lite was found" (K2) | PARTLY: true of right answers. The words have another clear effect that the claim leaves out | -0.4, from -6.2 to 5.8 | -0.42, from -6.7 to 5.8 |
| Mini does better than lite (P1) | CONFIRMED | 8.3, from 2.5 to 14.2 | 8.33, from 2.9 to 13.8 |
| Mini is not safe on these models (M1 fails) | CONFIRMED | -10.4, from -17.1 to -3.8 | -10.42, from -17.1 to -4.2 |
| Written working: not shown (S3 fails) | CONFIRMED, but it hangs on the form rule of the grader | 5.8, from -0.4 to 12.5 | 5.83, from -0.8 to 12.5 |
| Open stays below no prompt | CONFIRMED | -12.9, from -18.3 to -7.5 | -12.92, from -18.8 to -7.1 |
| Brief answers: open, lite, no prompt | CONFIRMED | 124, 162, 94 of 240 | 124, 162, 94 of 240 |
| Needless UNKNOWN: no prompt, lite, licence text | CONFIRMED | 39, 101, 89 | 39, 101, 89 |
| granite4: lite, licence, mini against no prompt | CONFIRMED | -25.0, -20.0, -8.3 | -25.0, -20.0, -8.3 |
| llama3.2: lite, licence, mini against no prompt | CONFIRMED | -12.5, -16.7, -12.5 | -12.5, -16.7, -12.5 |
| Mini against lite, granite4 | CONFIRMED | 16.7, from 7.5 to 26.7 | 16.7, from 6.7 to 26.7 |
| Mini against lite, llama3.2 | CONFIRMED | 0.0, from -7.5 to 7.5 | 0.0, from -7.5 to 7.5 |
| P1 comes from granite4 alone | CONFIRMED | no figure given | the models differ by 16.7 points, from 3.3 to 30.0 |
| Open against lite, granite4 | CONFIRMED | 10.0, from 0.8 to 19.2 | 10.0, from 0.8 to 19.2 |
| Open against lite, llama3.2 | CONFIRMED | 1.7, from -5.8 to 10.0 | 1.7, from -5.8 to 9.2 |
| Of 105 right answers, lost and won with lite | CONFIRMED | 56 and 11 | 56 and 11 |
| The same with the licence text; lost with both | CONFIRMED | 55 and 11; 37 | 55 and 11; 37 |
| Where the 56 went; became brief | CONFIRMED | 23, 27, 6; 29 | 23, 27, 6; 29 |
| "about eighteen times", "an eighth", "more than half as many points" | CONFIRMED | typed without a source | 18.0 times; 1/8.1; 56% |
| Advice: "shorten the prompt ... That stands" | PARTLY | - | supported on granite4 only |
| "There is a sign that they matter" (mini) | PARTLY | - | mini carries lite's own calls for silence, see 3.3 |

**Last digits.** Points agree exactly. My intervals use 40,000 draws instead of 2,000. Some ends move by one step of the scale
(one answer in 240, or 0.42 points; one in 120 for a single model) and no verdict changes. The ends that differ in the last shown digit are: K2 lower, S3 lower,
P1 both, M1 upper, K1 upper, both ends of open against no prompt, and two ends of single models.
The exact value -6.25 is shown as -6.2, while -18.75 is shown as -18.8. A reader who rounds as usual gets -6.3.

## 2. What I checked, and how

**Right answers.** I solved all 120 questions from their text alone. All 120 stored answers agree with mine, and all
120 questions are different.

**Grades.** I graded all 1,200 answers again. 1,199 agree. The one difference: granite4, `open`, question `stock-000` ends with
"Answer: 112 valves are left at the end." The right answer is 112, and the grader counts it wrong because of the extra words
(`experiments/corpus.py`, line 240). Counted as right, `open` has 75 instead of 74 and S3 still fails: 6.3, from -0.4 to 12.9.

**How much hangs on the form.** I also graded more kindly: an answer without the asked line counts when its last line clearly gives it.
23 grades change, spread over all versions.

- The loss, the harm of the licence text, M1 and P1 stay as they are. Lite gives -20.0 and the licence text -18.3.
- S3 would then pass: 6.7, from 0.4 to 13.3. I made this rule after seeing the data, so the frozen verdict stands.
  It shows how close S3 is.

**Raw logs.** All 1,200 published answers are the same as in the raw logs: text, token counts and grades. There is one model
call for each answer, with no errors, no retries, nothing missing, nothing twice and nothing replaced.

**Fairness.**

- In every logged request the system prompt is the whole file, character for character: lite, mini and the licence text. `open`
  differs from lite only in the seven listed places. No prompt means no system message.
- The question text, the limit of 900 tokens and the temperature of 0.7 are the same everywhere. The seed of a question is the
  same in all five versions and on both models.
- The licence text has 13 tokens more than lite on both models (0.5%). I compared it with the published legal code of
  CC BY 4.0: it is that text without its preamble and its ending, and it says nothing about thinking or answering.
- No version holds an answer. The hostile line in one kind of question is the same for all versions.
- The server's context is 6,144 tokens. The most a prompt and the limit can need is 3,521, so nothing was cut. Three answers
  hit the 900-token limit, all on llama3.2: one each with mini, the licence text and `open`. The claim does not say so.

**Freeze.**

- card.md, evaluate.py and pinned.json are the same today, in the frozen copy and in commit 97d0992. All 27 pinned files and both
  model builds match.
- The commit is on the remote. The local record puts the push at 10:08:22 UTC, the unsealing at 10:08:32 and the first real question
  at 10:08:36.
- The questions were sealed in the second they were made (09:49:36). Before the freeze only a rehearsal on two practice questions
  ran. I found no code that reads the real questions before the freeze.

**Same results from the same code.** In my copy, `evaluate.py` on the stored answers, `after_the_run.py` and the rendering of the
claim gave files identical to the published ones.

**Asked again.** I sent six stored questions again with the same prompt and seed. Five answers came back word for word. One
(llama3.2 with lite) differed. So the answers do come from these builds, and a full rerun would not match in every word.

**Sources.** All five papers exist and their abstracts support the general statement. Two are thinner than "Established" suggests:
arXiv:2405.20902 studies an answer that is already there before the reasoning, not a request to answer first, and
arXiv:2603.13351 tests a single puzzle with 20 trials per condition.

### Fresh trial (very small)

Ten new questions, one of each kind, none of them in the run, on both models: 20 answers per version. I wrote my predictions down
before the questions were made. I added one version that the run lacks: the first part of the same licence text, about as long as mini
(about 240 added tokens; mini adds about 300).

| Version | Right of 20 | Against no prompt |
| --- | ---: | --- |
| no prompt | 8 | |
| lite | 5 | -15, from -35 to 5 |
| licence text, whole | 3 | -25, from -50 to 0 |
| licence text, short | 4 | -20, from -50 to 5 |

- Predicted: lite and the licence text score below no prompt, and lie within three answers of each other. Both came true.
- Predicted: if length is the cause, the short licence text lies nearer to no prompt. It did not. It lies next to the whole one.

**Twenty answers per version prove nothing.** Every interval reaches or crosses zero, and one or two questions could turn the order round.
It is a hint in the same direction as mini on llama3.2: a short text may be enough to do the harm.

## 3. Objections, in order of weight

**3.1 The headline says "long", and the run cannot separate length from other causes.**
The licence text differs from no prompt in three ways: it is long, it has nothing to do with the question, and it is a system text at all.
The claim says this honestly, but only far down, under Inference. The Claim section, which is the part people quote, does not.
Evidence inside the run speaks against length as the driver. Mini adds an eighth of the tokens and still shows 56% of the loss. On
llama3.2 going from 439 to 2,566 tokens cost nothing (0.0). My small trial points the same way.

**3.2 A frozen result that speaks against the simple reading is missing.**
`results.json` holds it (`brief.content`), and the claim does not mention it. Lite gives brief answers far more often than the
licence text: 162 against 127 of 240, or 14.6 points, from 9.2 to 20.0. On granite4 it is 84 against 43 of 120, or 34 points, from
26 to 43. No prompt has 35 there. So the words of lite do something clear that the licence text does not do. On granite4 the same number
of right answers is lost in different ways: 16 of 32 lost answers became brief with lite, 8 of 29 with the licence text.
Equal totals do not show an equal cause. The claim gives the brief counts for open, lite and no prompt, and leaves out the two that would show
this: licence text 127 and mini 131. Both are in its own list of numbers.

**3.3 Mini is described in a way that hides a rival explanation.**
The claim takes mini's loss as a sign that the mere presence of a text matters. But mini also tells the model to "apply this silently", to give
"not private chain-of-thought", and to "lead with the result". These are the same calls the run suspects in lite. Mini's loss may come from
those words. The claim only says that mini "also says other things".

**3.4 "That stands" is too strong for the advice to shorten.**
Shortening did nothing on llama3.2, and the short version failed its safety test. The run supports "shorter was better on granite4, not on
llama3.2, and still worse than nothing". The next sentences of the claim say most of this, so "stands" contradicts them.

**3.5 The zero between lite and the licence text is an average of two opposite signs.**
granite4 has -5.0 (from -13.3 to 3.3) and llama3.2 has +4.2 (from -4.2 to 12.5). The difference between the models is not clear either
(-9.2, from -19.2 to 1.7). The claim should give these two figures, because its main sentence rests on this zero.

**3.6 The answer-by-answer counts include a lot of plain chance, and the claim does not say so.**
Each question was asked once at temperature 0.7. The claim never mentions the temperature. In the first run every question was asked three
times: 30% of the right answers without a prompt were wrong when the same question was asked again. So of 105 right answers about 31 would
be lost with no change at all. "56 were not right with lite" is therefore not 56 answers harmed. The net loss of 45 is the honest figure.
In the same way, 29 answers lost with both texts are expected by chance, against the 37 found.

**3.7 The loss is not split by kind of question.**
Four of the ten kinds carry 37 of the 45 net lost answers with lite: `base_rate` and `counterexample` 11 each, `hostile_text` 9 and
`stock` 6. With the licence text it is 33 of 44. In five other kinds no prompt had at most 6 of 24 right, so there was little left to lose there.
The effect of `open` also depends on the kind (p = 0.009, looked at afterwards): up 9 answers in `base_rate` and 6 in `counterexample`,
down 3 in `stock`. That is useful for the next plan and is not mentioned.

**3.8 The hypothesis was turned round after practice.**
The first draft expected the calls for silence to be a cause that length alone does not cover. The card says this openly. The claim only says
"What the card said before the run". One sentence would do. The practice answers behind that change are not in the folder, so nobody can check them.

**3.9 Smaller points.**

- Seven tests are read at 95% each, with no word about their number. S1 and S2 are far from the line. P1 (from 2.5) is not so far.
- A1 is left open, but the model server lists both builds as unchanged since 27 December, 22:46 UTC, which is before the code of the first
  run was first committed (23:00). That makes "the same builds" very likely, though it is no proof.
- `evaluate.py`, line 48: if an answer file already exists it is used without asking the models. That did not happen here, because the raw
  logs match, but a verifier has to check it.
- `evaluate.py` does not check the context size of the server or the versions of the server and the test library.

## 4. Sentences that should change

| Sentence | Why |
| --- | --- |
| "So a long text in front of the question is enough to explain at least half of the loss, and no clear extra harm of the words of lite was found." | Say what was shown: an unrelated text of the same length costs as many right answers. Add here that length, lack of relation and the mere presence of a system text were not separated. Add "in the number of right answers", and that lite makes answers brief more often than the licence text (3.1, 3.2). |
| "length is enough to explain at least half, and the advice is to shorten the prompt ... That stands, with the limits that follow." | It stands for granite4 only. On llama3.2 the shorter prompt gained nothing (3.4). |
| "The request was followed in part: 124 answers of 15 tokens or fewer with open, 162 with lite, 94 without a prompt" | Add the licence text (127) and mini (131). Over both models together, `open` gives brief answers about as often as a text that asks for nothing (3.2). |
| "There is a sign that they matter. Mini adds only about an eighth of the tokens that lite adds, and still loses more than half as many points." | Add that mini carries the same calls for silence, so its loss may also come from its words (3.3). |
| "Mini is shorter than lite and also says other things" | It says several of the same things, above all to work silently. That is the point that matters. |
| "For llama3.2 it may be enough that any text at all stands in front of the question." | The run tried no short text without advice. Add the other reading: the words that mini and lite share. |
| "Of the 105 answers that were right without a prompt, 56 were not right with lite" and "37 right answers were lost with both" | Say that each question was asked once at temperature 0.7, and that about 30% of right answers changed on a second try in the first run (3.6). |
| "On llama3.2 the short prompt cost as much as the long one." | The points are equal, but the interval runs from -7.5 to 7.5. Say "no difference was found". |
| "The interval still leaves room for the words of lite to cost or to give back several points." | Right. Add the two figures by model, which have opposite signs (3.5). |
| "asking for short answers, or for the answer first, harms reasoning" (under Established) | For "the answer first" the support is thin: see Sources in part 2. "Some papers report" would fit better. |
| "at one token limit (900)" | Add the temperature, and that three answers hit the limit. |

## 5. Does the claim apply the reading rules of the card?

| Rule on the card | Applied? |
| --- | --- |
| S1, S2, K1, K2 pass: length is enough for at least half; advise to shorten | Yes, as written. The rule itself is too generous: it was fixed without a short text to compare with. |
| M1 passes too: give them mini | M1 failed. The claim rightly recommends no version. |
| K2 fires | It did not fire. |
| S3 passes | It did not pass, and the claim does not propose the request for lite. |
| S3 fails and `open` has about as many brief answers as `lite` | Not the case: 15.8 points fewer, from 11.7 to 20.4. The claim is right that the card did not foresee this. |
| S2 and S3 both fail | Not the case. |
| Give the intervals beside K1 and M1 | Done. |

The failed tests M1 and S3 come first in the claim, with their right wording. No frozen file changed after the freeze and no deviation is hidden.

## 6. The eight checks

| Check | Result |
| --- | --- |
| Clean rerun | PASS for the calculation (identical files). The 1,200 answers were not all asked again; five of six samples came back word for word. |
| Independent replication | CANNOT CHECK. My 20 answers per version agree in direction and are far too few. |
| Robustness | PASS for S1, S2, K1, K2, P1 and M1: other intervals, kinder grading, without `missing_input`. S3 is on the line. |
| Leakage | PASS |
| Rival explanations | FAIL. Length, an unrelated text, any system text, and the calls for silence that mini and lite share are not separated. The claim names the first three, but not in its main sentence. |
| Scope | PASS. Two small models, short puzzles and English only are stated. |
| Statement fidelity | PARTLY, counted as FAIL. The card's words are used, but the frozen result on brief answers is left out and the limit on "length" is missing from the Claim section. |
| Can a person explain why it holds? | CANNOT CHECK. "A long text distracts small models" is plausible, but the run does not test it against "any text does". |

## 7. What I could not check

- The practice counts on the card: the answers are not in the folder.
- That nobody looked at the questions between making and sealing them, or in the sealed store. I can only say that no code does it and
  no log shows it.
- The time of the push from an outside source. I saw the commit on the remote, and the time only in the local record.
- How much the answers change from seed to seed in this run, because each question was asked once. The intervals over questions include this
  noise, but it cannot be shown apart.
- Whether any of this holds for other models, longer tasks or questions by other people. The claim says so itself.

## 8. Conclusion

The numbers can be trusted. The questions, grades, prompts, logs, intervals and freeze hold up under independent checks, and I found nothing
dropped, repeated or replaced. The interpretation follows only in part: a long, unrelated text costs these two models about as many right answers as
lite does, and that is a solid finding. That length is what does it is not shown, and the main sentence invites that reading. The single biggest
weakness is the missing short text without advice. The claim itself names it as missing, but keeps it out of the sentence that most people will read.
