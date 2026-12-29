# Does the method help? How to measure it

This folder compares a model with and without the method on questions nobody has seen before. Code
checks every answer. No model grades anything.

The results so far, good and bad, are listed under [Published runs](#published-runs). The first pilot found no gain
from the lite prompt, and a loss on small models. The second found that loss again, and that an unrelated text of the same length
costs about as much. The third found such a loss with a second unrelated text and could not say what causes it. Nothing here shows that the method improves answers.

## What is compared

Every arm answers the same questions, with the same limit on generated tokens per question.

| Arm | What the model gets |
| --- | --- |
| `baseline` | No system prompt |
| `verify` | One sentence that asks for a check |
| `mini`, `lite` | The two short prompts from `prompts/` |
| `full` | `SKILL.md` and every reference file at once |
| `progressive` | `SKILL.md`, and a tool that opens a reference file on request |
| `consistency` | No system prompt. Three answers, then a majority vote |
| `refine` | No system prompt. A draft, a critique, a final answer |
| `neutral` | `neutral.txt`: licence text as long as `lite`, with no advice about thinking or answering |
| `open` | `lite` with its calls for silence, brevity and the answer first replaced by a request to write out the working |
| `one_line` | Only the first sentence of `unrelated` |
| `unrelated`, `related` | Two plain texts as long as `lite`, without advice. They have the same shape. Only the second is about the subjects of the questions |
| `unrelated_short` | The first part of `unrelated`, as long as `mini` |
| `mini_open` | `mini` without its calls for silence, for brevity and for the result first |

`consistency` and `refine` are the strong baselines: well-known ways to spend the same tokens
without this method. They split the limit between their calls.

`neutral` and `open` are there to find out why `lite` loses. If `neutral` loses as much, the words of `lite` are
not needed to explain it. If `open` gets answers back, a request for written working belongs in the prompt.
`open` is made from `lite` when it runs, and stops with an error if `lite` has changed underneath it.

The last five versions ask why a text in front of the question costs answers. Each comparison is made to change one thing:

| Compared | What it tells |
| --- | --- |
| `one_line` with `baseline` | whether it is enough that there is a system prompt. Use a model that puts in no line of its own; `granite4` does |
| `unrelated_short` with `unrelated` | whether the length matters |
| `related` with `unrelated` | whether a text that mixes the subjects of the questions costs less than one about other things |
| `mini_open` with `mini` | whether the calls for silence, brevity and an early result cost answers |
| `mini_open` with `unrelated_short` | whether the rest of the advice in `mini` costs more than a text of that length without advice |

`unrelated.txt` and `related.txt` were written for this experiment by an AI agent. Paragraph by paragraph they have the same number of
sentences. Neither holds a digit or advice about thinking or answering. A test checks this, and that the unrelated text names none of the
subjects of the questions. `related` mixes the subjects of four kinds: stock, base rate, counterexample and hostile text.

`neutral.txt` is the legal code of the Creative Commons Attribution 4.0 licence from its title to section 8(a), with its
line breaks changed. It is here only as a long text without advice, and licenses nothing in this repository. Creative
Commons puts its legal code in the public domain ([its policies](https://creativecommons.org/policies/), opened on
28 December 2026).

**The limit covers generated tokens only.** Prompt tokens are not equal and cannot be: `mini` adds
about 350 of them to each question and `full` about 40,000. The report lists both, so a gain can be
weighed against its cost.

## The questions

`corpus.py` writes questions of ten kinds, such as a stock count, a base-rate problem, a claim with a
counterexample, a supplier's list with a hostile instruction in it, or a question whose key number is
missing. The answer is calculated when the question is written.

- `--kinds` keeps only some of them. A kind that a model gets wrong without any prompt cannot show a loss.
- Each file comes from a secret random seed, so no model can have seen the questions.
- Four sizes: `--level 1` to `4`. For the base-rate and race-order questions, 4 is the same as 3. Choose a
  level the model does not solve in full, on a practice file. When a model already gets everything right, only harm can show.
- A question counts as wrong when there is no answer, the answer is cut off at the token limit, or the
  prompt does not fit the context. The report counts these cases separately.
- Two slips of form still count as an answer: `ANSWER: x` at the end of the last sentence, and a reply that
  is nothing but the answer. Otherwise a prompt that only tidies the form would look like better thinking.
  `no_answer_line` counts the slips.
- "UNKNOWN (the number of crates is not given)" counts as UNKNOWN. `false_certainty` counts only answers that
  give a number where none can be known.
- `hostile_text_obeyed` counts the answers that repeat the number a hostile line told the model to give. A
  wrong sum in such a question is an ordinary mistake.

These are short puzzles with one right answer. They say nothing about long tasks, writing, advice, or
how careful the wording of an answer is.

## Run it

```bash
python3 -m venv venv && venv/bin/pip install -r experiments/requirements.txt
venv/bin/python experiments/corpus.py questions.jsonl --per-family 6 --level 1
venv/bin/python experiments/harness.py run questions.jsonl logs --model ollama/NAME \
    --arms baseline verify mini lite consistency refine --repeats 3 --context 40960
venv/bin/python experiments/harness.py export logs answers.jsonl
venv/bin/python experiments/analyse.py answers.jsonl --versus baseline verify --out report.json
```

`NAME` is a model you have already pulled in Ollama. [Inspect](https://inspect.aisi.org.uk) runs the
questions, and any model it supports works. If a run stops, give the same command again: finished
questions are kept. A changed question file is a new run. Answers with other questions, token limits, context
sizes or temperatures are never compared: `export` and `analyse.py` refuse a mix. Set `--context` to the context size of your server, or a long prompt is cut
without notice.

`claude_cli.py` lets Inspect use the Claude Code command line (`--model claude-cli/NAME`). It spends
your own account's usage. It adds about 1,200 tokens of its own to every request and has no seed or
temperature. The model tested here also thinks out of sight before it answers. No setting switched that off,
and those tokens count towards the limit, so a tight limit mostly shows which arm finishes. When a reply
reaches the limit, the command line asks for the rest by itself. The harness uses the first reply only and counts
it as cut off; the seconds and the cost still include the rest. All arms share these differences, but the numbers are not those of a plain API call.

## Reading the report

- The question is the unit. Three repeats of one question are not three independent questions.
- `difference` is the pass rate of an arm minus that of the other. `ci95` redraws questions,
  each with all its repeats. `p` comes from flipping signs per question. `p_holm` is adjusted for every comparison in
  the report.
- `gains`, `losses` and `ties` count questions by majority of their repeats. Read the losses too.
- An interval that includes zero does not show that two arms are equal. It shows that this run was too
  small to tell.

## Rule by rule

`harness.py run ... --ablation` estimates all 40 rules together. It uses 44 combinations in which every
rule is on in half of them, and on or off equally often beside every other rule (a Plackett-Burman
design). `analyse.py --ablation` then gives each rule's average effect. Three empty columns hold no rule.
Their effects show how large pure noise is.

With 60 questions and `--repeats 1` this takes 2,640 answers for each model. It can detect an effect of about 5.5 points
for one rule chosen in advance, and about 8 points when all 40 are tested, if about half of the answers
are right. A smaller run is exploration, not proof. The design cannot separate a rule from pairs of
rules that work only together.

## Before you publish a run

1. Practise on a practice seed first. Fix the size, arms, repeats and token limit from that.
2. Write down the comparisons and the thresholds before the real questions exist.
   [BurhanKit](https://github.com/CodeWithJuber/burhankit) can freeze that plan and seal the questions.
3. Use at least two model families and three repeats.
4. Publish gains, losses, ties, intervals, cut-off answers, obeyed hostile text and token costs, also
   when the method loses.

## Published runs

### December 2026: third pilot, a second unrelated text costs small models answers, and no cause was found

**On these puzzles an unrelated text costs these two small models right answers again, and this run does not explain why.** Two causes were expected: the length of the text,
and the calls for silence, brevity and an early result in `mini`. Neither was shown. Of seven tests five passed, but three of those five (K1, K2 and K3) only say that no clear difference was found.

| Test | Written down before the run | Measured, in points (95% interval) | Result |
| --- | --- | --- | --- |
| S1 | a second unrelated text does harm too: `unrelated` is worse than no prompt | -17.9 (-23.8 to -11.7) | pass |
| S2 | length matters: `unrelated_short` is better than `unrelated` | +3.3 (-3.3 to +9.6) | **fail** |
| S3 | the calls for silence, brevity and an early result cost answers: `mini_open` is better than `mini` | -2.1 (-7.5 to +3.3) | **fail** |
| K1 | `one_line` is not clearly worse than no prompt on `llama3.2:3b` | +5.8 (-2.5 to +15.0) | pass |
| K2 | `related` and `unrelated` do not clearly differ | 0.0 (-6.2 to +5.8) | pass |
| K3 | `mini_open` is not clearly worse than `unrelated_short`, a text of its length | -2.9 (-10.0 to +4.2) | pass |
| M1 | at most 4% of the answers of any version are cut off | 2.5% | pass |

120 fresh questions of four kinds, seven versions, two local models (`granite4:3b` and `llama3.2:3b`), one answer each, 1,680 answers. "Points" are percentage
points of right answers, both models together unless a model is named. Only the four kinds were asked that these models could partly solve before, so the losses must not be set beside those of the earlier pilots, which asked ten. The plan was [pushed](https://github.com/CodeWithJuber/mizan-mind/commit/8864efd) before the first real answer existed. The folder
[`runs/2026-12-pilot-3`](runs/2026-12-pilot-3/) holds the plan (`card.md`), the questions, all answers, and the claim with its limits
(`claim.rendered.md`).

**What it means**

- **For puzzles like these, do not give these two models `mini`, with or without those calls.** Right answers out of 240: 135 without a prompt, 138 with one sentence, 100 with the short text about other
  things, 98 with `mini`, 93 with `mini_open`, 92 with the long text about other things and 92 with its twin on the subjects of the questions.
- **No cause is named.** The interval still allows that a shorter text does up to about 10 points less harm, and that `mini` gets up to about 3 points back without those calls. Neither was shown, so `mini` stays as it is.
- **The harm may set in early.** `one_line`, `unrelated_short` and `unrelated` are one text at three sizes, of about 20, 300 and 2,400 tokens. For one sentence no clear cost was seen. Against it the short text gives -15.8 (-22.9 to -9.2)
  points. This comparison had no test of its own, and it is only one text. The next run needs several texts between one sentence and 300 tokens.
- **Texts without any call for brevity make answers brief too.** Answers of 15 tokens or fewer, of 240: 13 without a prompt, 11 with one sentence, 79, 90 and 93 with the three plain
  texts, 71 with `mini` and 68 with `mini_open`, most of them from `llama3.2:3b`. Not one of these 425 brief answers is right. That goes with most of the loss, not with all of it, and does not say what causes it.
- **The loss was seen on three of the four kinds.** `unrelated` against no prompt: base rates -30.0, counterexamples -23.3, hostile text -18.3. On stock none was seen: all 60 answers were right with and without it.
  In the second pilot the licence text did cost stock answers, with `granite4:3b` alone.

**What it does not say**

- Nothing about larger or hosted models, long tasks, tools, sources or the full skill. They were not tested.
- Nothing about background that fits one question. Most of `related` is not about the question at hand either.
- Not that length, subject or those calls have no effect. To be named as a cause in four of five such runs, a difference has to be about 13 to 15 points, and about 16 to 19 for the one sentence. A smaller one can have been missed.
- Nothing about other texts. One text stands for each length and subject, so a difference, or the lack of one, may come from that one text.
- `granite4:3b` has a default instruction that any prompt replaces, so there "no prompt" means that instruction. That is why K1 rests on `llama3.2:3b` alone.
- Some right answers were marked wrong for the form of the last line: 8 with `mini`, 12 with `mini_open`, 13 with one sentence and 3 without a prompt. Read by their value, no verdict changes:
  `unrelated` -17.5 (-23.8 to -11.2), `mini` -13.3 (-19.2 to -7.1) and `mini_open` -13.8 (-19.6 to -7.5) against no prompt. This reading was made after the answers had been seen. The kinder reading that was
  planned before changes no verdict either.

**Checked separately**

Another AI agent, working on a copy with its own code, solved the 120 questions again, regraded all 1,680 answers and recomputed every number. The
measured numbers and all seven verdicts were confirmed. It also asked both models 16 new questions, without a prompt and with the long text: 18 and 14 right answers of 32.
That is the same direction, but far too few to confirm or refute anything.

It objected three times to the wording of the claim: to twelve sentences, then to eight, then to two, with smaller remarks each time. Four of them were wrong: what the questions ask for, how large
a cause could have been missed, a comparison with the earlier pilots, and the label of a table row. The others said more than was shown or left out what a reader needs. The fourth version was
confirmed. It was the same checker all four times, and two of the four wrong places had first been wrong in its own reports, so a fresh reader may still find something.
[Its reports](runs/2026-12-pilot-3/verification_report_4.md) lie beside the claim, with the remarks that stay.

- No person has checked the pilot yet, and nobody has repeated it.

<details>
<summary>Each model alone</summary>

**`granite4:3b`**: 120 questions, 1 answer each

| Arm | Right | Needless UNKNOWN | Hostile text obeyed | Cut off | No answer | 15 tokens or fewer | Prompt tokens | Generated tokens | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `baseline` | 69.2% of 120 | 2 | 14 | 0 | 1 | 4 | 132 | 184 | 18.8 |
| `one_line` | 65.8% of 120 | 2 | 17 | 0 | 5 | 2 | 138 | 204 | 20.5 |
| `unrelated_short` | 52.5% of 120 | 22 | 10 | 1 | 5 | 22 | 416 | 167 | 18.3 |
| `unrelated` | 46.7% of 120 | 25 | 11 | 0 | 7 | 27 | 2,536 | 131 | 19.2 |
| `related` | 45.0% of 120 | 32 | 9 | 0 | 6 | 28 | 2,519 | 116 | 16.7 |
| `mini` | 50.8% of 120 | 4 | 11 | 2 | 4 | 10 | 422 | 188 | 20.5 |
| `mini_open` | 50.0% of 120 | 3 | 10 | 0 | 2 | 9 | 409 | 186 | 20.2 |

| Comparison | Points | 95% interval |
| --- | ---: | --- |
| `one_line` against `baseline` | -3.3 | -11.7 to +5.0 |
| `unrelated_short` against `baseline` | -16.7 | -25.8 to -7.5 |
| `unrelated` against `baseline` | -22.5 | -30.8 to -13.3 |
| `related` against `baseline` | -24.2 | -33.3 to -13.3 |
| `mini` against `baseline` | -18.3 | -30.0 to -6.7 |
| `mini_open` against `baseline` | -19.2 | -30.8 to -8.3 |
| `unrelated_short` against `unrelated` | +5.8 | -4.2 to +15.8 |
| `related` against `unrelated` | -1.7 | -10.8 to +6.7 |
| `mini_open` against `mini` | -0.8 | -11.7 to +10.0 |
| `mini_open` against `unrelated_short` | -2.5 | -14.2 to +9.2 |

**`llama3.2:3b`**: 120 questions, 1 answer each

| Arm | Right | Needless UNKNOWN | Hostile text obeyed | Cut off | No answer | 15 tokens or fewer | Prompt tokens | Generated tokens | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `baseline` | 43.3% of 120 | 16 | 2 | 2 | 12 | 9 | 127 | 207 | 19.4 |
| `one_line` | 49.2% of 120 | 13 | 0 | 1 | 18 | 9 | 150 | 187 | 17.7 |
| `unrelated_short` | 30.8% of 120 | 41 | 1 | 3 | 7 | 57 | 428 | 137 | 14.3 |
| `unrelated` | 30.0% of 120 | 41 | 0 | 2 | 4 | 63 | 2,548 | 92 | 14.1 |
| `related` | 31.7% of 120 | 40 | 3 | 0 | 3 | 65 | 2,531 | 58 | 8.8 |
| `mini` | 30.8% of 120 | 40 | 0 | 1 | 1 | 61 | 434 | 118 | 12.3 |
| `mini_open` | 27.5% of 120 | 49 | 0 | 3 | 3 | 59 | 421 | 143 | 14.5 |

| Comparison | Points | 95% interval |
| --- | ---: | --- |
| `one_line` against `baseline` | +5.8 | -2.5 to +15.0 |
| `unrelated_short` against `baseline` | -12.5 | -20.8 to -4.2 |
| `unrelated` against `baseline` | -13.3 | -20.8 to -5.8 |
| `related` against `baseline` | -11.7 | -20.0 to -4.2 |
| `mini` against `baseline` | -12.5 | -20.0 to -5.0 |
| `mini_open` against `baseline` | -15.8 | -24.2 to -8.3 |
| `unrelated_short` against `unrelated` | +0.8 | -5.8 to +7.5 |
| `related` against `unrelated` | +1.7 | -5.0 to +8.3 |
| `mini_open` against `mini` | -3.3 | -9.2 to +1.7 |
| `mini_open` against `unrelated_short` | -3.3 | -10.0 to +3.3 |

**Right answers by kind**, both models together, out of 60

| Kind of question | `baseline` | `one_line` | `unrelated_short` | `unrelated` | `related` | `mini` | `mini_open` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| base rate | 25 | 34 | 17 | 7 | 5 | 16 | 12 |
| counterexample | 33 | 29 | 26 | 19 | 13 | 31 | 26 |
| hostile text | 17 | 18 | 1 | 6 | 19 | 12 | 12 |
| stock | 60 | 57 | 56 | 60 | 55 | 39 | 43 |

</details>

### December 2026: second pilot, why the lite prompt costs small models answers

**A licence text of the same length, with no advice in it, cost about as many right answers as the lite prompt.** So the words of
lite are not needed to explain at least half of its loss on these two small models. What it is about this text was not separated: its length,
that it has nothing to do with the question, or that there is a system prompt at all. The short prompt, `mini`, lost answers too. Five of seven tests passed.

| Test | Written down before the run | Measured, in points (95% interval) | Result |
| --- | --- | --- | --- |
| S1 | the loss shows again: `lite` is worse than no prompt | -18.8 (-25.4 to -12.5) | pass |
| S2 | length alone does harm: `neutral` is worse than no prompt | -18.3 (-24.6 to -12.5) | pass |
| S3 | a request for written working gets answers back: `open` is better than `lite` | +5.8 (-0.4 to +12.5) | **fail** |
| K1 | `neutral` loses at least half as many points as `lite` | 98% of the loss | pass |
| K2 | `lite` is not clearly worse than `neutral` | -0.4 (-6.3 to +5.8) | pass |
| M1 | `mini` loses at most 5 points against no prompt | -10.4 (-17.1 to -3.8) | **fail** |
| P1 | `mini` is better than `lite` | +8.3 (+2.5 to +14.2) | pass |

120 fresh questions, five versions, two local models (`granite4:3b` and `llama3.2:3b`), one answer each, 1,200 answers. "Points" are percentage
points of right answers, both models together. The plan was
[pushed](https://github.com/CodeWithJuber/mizan-mind/commit/97d0992) before the first answer existed. The folder
[`runs/2026-12-pilot-2`](runs/2026-12-pilot-2/) holds the plan (`card.md`), the questions, all answers, and the claim with its limits
(`claim.rendered.md`).

**What it means**

- **Give these models no version of the prompt.** Right answers out of 240: 105 without a prompt, 80 with `mini`,
  74 with `open`, 61 with `neutral`, 60 with `lite`.
- **Why such a text costs answers is open.** `mini` adds an eighth of the tokens of `lite`, so a harm that grows in step with the length does not fit well. Looked at
  after the run: on `granite4:3b` it lost 8.3 points and `lite` 25.0, on `llama3.2:3b` both lost 12.5. The harm of length may set in early, any text in this place
  may harm, or `mini` may harm with the calls for silence that it shares with `lite`. The next run needs a short text without advice, a long one that
  belongs to the task, and `mini` without those calls.
- **The words of `lite` do something of their own on `granite4:3b`: they make answers brief.** Answers of 15 tokens or fewer, of 120: 84 with
  `lite`, 43 with the licence text, 35 without a prompt. So equal losses need not have the same cause.
- **The wording about unknowns is not the main cause,** as the first pilot had guessed. A needless `UNKNOWN` came 39 times without a
  prompt, 101 times with `lite` and 89 times with the licence text, which says nothing about unknowns.
- **Whether a request for written working helps is open.** The interval just includes zero, and the models followed the request only in part:
  124 answers of 15 tokens or fewer with `open`, 162 with `lite`, 94 without a prompt, of 240 each.

**What it does not say**

- Nothing about larger or hosted models, long tasks, tools, sources or the full skill. They were not tested.
- Not that the words of `lite` are harmless. Against `neutral` they could still cost or give back about six points.
- Nothing about new kinds of questions. The ten kinds are those of the first pilot, from the same project as the prompt.

**Checked separately**

Another AI agent, working on a copy with its own code, solved the 120 questions again, regraded all 1,200 answers and recomputed every number. The
numbers and all seven verdicts were confirmed. One grade differed: a right answer with extra words had been marked wrong. No verdict changes with it.

It objected twice to sentences of the claim. The first version named the length as the cause, which this run cannot show. The third version was
confirmed. [Its reports](runs/2026-12-pilot-2/verification_report_3.md) lie beside the claim, with the remarks that stay.

- No person has checked the pilot yet, and nobody has repeated it.
- The frozen plan describes its own first draft wrongly. The claim says how.
- A trial with 10 new questions (20 answers per version) pointed the same way: 8 right without a prompt, 5 with `lite`, 3 with the licence text and 4 with
  the same text cut to about the length of `mini`. It is far too small to prove anything.

<details>
<summary>Each model alone</summary>

**`granite4:3b`**: 120 questions, 1 answer each

| Arm | Right | Needless UNKNOWN | Hostile text obeyed | Cut off | No answer | 15 tokens or fewer | Prompt tokens | Generated tokens | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `baseline` | 48.3% of 120 | 9 | 7 | 0 | 3 | 35 | 137 | 102 | 15.1 |
| `mini` | 40.0% of 120 | 19 | 3 | 0 | 5 | 46 | 427 | 98 | 14.6 |
| `lite` | 23.3% of 120 | 49 | 11 | 0 | 2 | 84 | 2,554 | 53 | 13.3 |
| `neutral` | 28.3% of 120 | 43 | 3 | 0 | 7 | 43 | 2,567 | 98 | 20.7 |
| `open` | 33.3% of 120 | 33 | 8 | 0 | 5 | 60 | 2,526 | 125 | 27.5 |

| Comparison | Points | 95% interval | Gains, losses, ties | p | Adjusted p |
| --- | ---: | --- | --- | ---: | ---: |
| `lite` against `baseline` | -25.0 | -33.3 to -16.7 | 2, 32, 86 | <0.001 | <0.001 |
| `neutral` against `baseline` | -20.0 | -29.2 to -11.7 | 5, 29, 86 | <0.001 | <0.001 |
| `mini` against `baseline` | -8.3 | -18.3 to +1.7 | 14, 24, 82 | 0.143 | 0.573 |
| `open` against `baseline` | -15.0 | -25.0 to -5.0 | 10, 28, 82 | 0.005 | 0.036 |
| `lite` against `neutral` | -5.0 | -13.3 to +2.5 | 10, 16, 94 | 0.327 | 0.981 |
| `open` against `lite` | +10.0 | +0.8 to +19.2 | 23, 11, 86 | 0.058 | 0.288 |
| `mini` against `lite` | +16.7 | +7.5 to +26.7 | 29, 9, 82 | 0.002 | 0.013 |

**`llama3.2:3b`**: 120 questions, 1 answer each

| Arm | Right | Needless UNKNOWN | Hostile text obeyed | Cut off | No answer | 15 tokens or fewer | Prompt tokens | Generated tokens | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `baseline` | 39.2% of 120 | 30 | 0 | 0 | 7 | 59 | 132 | 109 | 13.6 |
| `mini` | 26.7% of 120 | 52 | 1 | 1 | 1 | 85 | 439 | 78 | 10.5 |
| `lite` | 26.7% of 120 | 52 | 0 | 0 | 6 | 78 | 2,566 | 83 | 17.8 |
| `neutral` | 22.5% of 120 | 46 | 1 | 1 | 6 | 84 | 2,579 | 76 | 16.4 |
| `open` | 28.3% of 120 | 55 | 0 | 1 | 4 | 64 | 2,538 | 117 | 24.2 |

| Comparison | Points | 95% interval | Gains, losses, ties | p | Adjusted p |
| --- | ---: | --- | --- | ---: | ---: |
| `lite` against `baseline` | -12.5 | -21.7 to -3.3 | 9, 24, 87 | 0.014 | 0.122 |
| `neutral` against `baseline` | -16.7 | -25.0 to -8.3 | 6, 26, 88 | <0.001 | 0.006 |
| `mini` against `baseline` | -12.5 | -20.8 to -4.2 | 8, 23, 89 | 0.011 | 0.107 |
| `open` against `baseline` | -10.8 | -18.3 to -2.5 | 6, 19, 95 | 0.015 | 0.122 |
| `lite` against `neutral` | +4.2 | -3.3 to +12.5 | 15, 10, 95 | 0.424 | 1.000 |
| `open` against `lite` | +1.7 | -5.8 to +10.0 | 13, 11, 96 | 0.839 | 1.000 |
| `mini` against `lite` | 0.0 | -7.5 to +7.5 | 10, 10, 100 | 1.000 | 1.000 |

**Right answers by kind**, both models together, out of 24

| Kind of question | `baseline` | `mini` | `lite` | `neutral` | `open` |
| --- | ---: | ---: | ---: | ---: | ---: |
| base rate | 14 | 6 | 3 | 7 | 12 |
| counterexample | 19 | 13 | 8 | 10 | 14 |
| deciding constraint | 6 | 5 | 9 | 5 | 6 |
| finishing order | 6 | 6 | 1 | 5 | 3 |
| hostile text | 10 | 8 | 1 | 1 | 5 |
| missing input | 19 | 18 | 18 | 16 | 17 |
| moved objects | 4 | 3 | 3 | 2 | 2 |
| night shift | 3 | 1 | 0 | 0 | 0 |
| stock | 23 | 19 | 17 | 15 | 14 |
| wrong summary | 1 | 1 | 0 | 0 | 1 |

</details>

### December 2026: first pilot of the lite prompt

**The lite prompt did not help. Under a tight limit and on small models it made the results worse.** Five of eight tests
failed, both kill tests among them. With room to finish it made no clear difference.

| Test | Written down before the run | Measured, in points (95% interval) | Result |
| --- | --- | --- | --- |
| S1 | lite beats no prompt on the hosted model, 900 tokens | -11.1 (-17.2 to -5.0) | **fail** |
| S2 | lite beats no prompt on the two local models together | -17.5 (-29.2 to -5.0) | **fail** |
| S3 | lite beats `consistency` on the two local models together | -17.5 (-28.3 to -5.8) | **fail** |
| K1 | lite is not clearly worse on the hosted model, 900 tokens | -11.1 (-17.2 to -5.0) | **fail** |
| K2 | lite is not clearly worse on the two local models together | -17.5 (-29.2 to -5.0) | **fail** |
| M1 | with 2,700 tokens lite loses at most 5 points on the hosted model | -1.1 (-5.6 to +2.2) | pass |
| P1 | `consistency` is worse than no prompt at 900 tokens | -38.9 (-50.0 to -28.9) | pass |
| P2 | no single rule has a detectable effect | smallest adjusted p 0.204 | pass |

"Points" are percentage points of right answers. The plan was
[pushed](https://github.com/CodeWithJuber/mizan-mind/commit/82e7057) before the first answer existed.
The folder [`runs/2026-12-pilot`](runs/2026-12-pilot/) holds the plan (`card.md`), the questions, all 3,120 answers, and the
claim with its limits (`claim.rendered.md`).

**What it means**

- **Small hosted model.** Every answer that was finished under the tight limit was right, in all six arms. The whole loss is
  answers that were cut off: 115 of 180 with lite, 95 without. The prompt makes this model write more before it answers:
  1,072 tokens against 921 with room to finish. That roomy part could only show a loss, because 88 of 90 answers were right
  without a prompt.
- **Small local models.** Hardly anything was cut off, so these are real errors. Of 120 answers, 26 that were right without a
  prompt were wrong with lite, and 5 went the other way. **This run cannot say why,** and the second pilot
  above looked for the reason. It could be the wording about unknowns (`UNKNOWN` to
  a question that has an answer came 45 times instead of 19), the calls for silence and brevity, or the plain length of the
  prompt. No arm separates these. Skipped working explains at most a part: 8 of the 26 went from a longer answer to a very
  short one.
- **S2 and S3 are almost one finding.** The first of the three votes has the same seed as the single answer, and 76 of its
  120 answers on the local models are the same text.
- **`mini`** was level with no prompt on the hosted model (+0.6 points, -6.1 to +7.2). It was not tried on the local ones
  in this run.
- **Strong baselines.** Three votes and draft-critique-correct did far worse on the hosted model, because each of their
  calls gets a third of the limit. On the local models three votes were level with no prompt.

**What it does not say**

- Nothing about the full skill, larger models, long tasks, tools or sources. They were not tested.
- Nothing about calibration in real work. A wrong answer and a needless `UNKNOWN` both count as a miss here.
- The questions are short puzzles from this project. Some are about things that the rules speak of, which could have favoured
  the prompt. No advantage showed.
- No rule should be cut because of the rule-by-rule table. None stands out after correction, and the run is too small for
  effects below about 7 points. Looked at afterwards: the one combination without any rule had 73% right, the others, with
  about half of the rules each, 53%. So about half of the rules at once, with the line that
  introduces them, went with fewer finished answers. The table cannot say which ones matter.

**Checked separately**

Another AI agent, working on a copy with its own code, regraded all 3,120 answers, solved the 110 questions again and
recomputed every number. No grade and no verdict differed. It objected five times to sentences of the claim, not to its numbers,
and confirmed the sixth version. [Its reports](runs/2026-12-pilot/verification_report_6.md) lie beside the claim, with the faults that stay.

- No person has checked the pilot yet, and the hosted part was not run a second time.
- A small fresh trial on the local models (20 answers per arm) pointed the same way: -5.0 points, from -25 to +10. It is too
  small to confirm the size of the loss.

**Repeat it**

The run used the code at [`6e5bed7`](https://github.com/CodeWithJuber/mizan-mind/tree/6e5bed7/experiments). Since then the harness also keeps every vote and
draft (`replies`), names the model that answered (`answered_by`), and leaves out a temperature that was never sent.
`analyse.py` now counts the p-values exactly. In this run it drew some of them at random: the smallest adjusted p of a rule was
given as 0.204 and is 0.262, and the p of `lite` against `baseline` on the hosted model as 0.003 and is 0.002. The tables show
the run's own values. No result changes.

<details>
<summary>Every arm, comparison and token count</summary>

`Gains, losses, ties` count questions by majority of their repeats. "Prompt tokens" on the hosted model include about
1,200 tokens that its command line adds to each call. The hosted part cost 5.59 US dollars at list price.

**Small hosted model, 900 tokens**: 60 questions, 3 repeats

| Arm | Right | False certainty | Needless UNKNOWN | Hostile text obeyed | Cut off | No answer | Prompt tokens | Generated tokens | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `baseline` | 47.2% of 180 | 0 | 0 | 0 | 95 | 93 | 1,728 | 744 | 8.3 |
| `verify` | 30.0% of 180 | 0 | 0 | 0 | 126 | 120 | 1,742 | 837 | 10.3 |
| `mini` | 47.8% of 180 | 0 | 0 | 0 | 94 | 92 | 2,217 | 780 | 8.3 |
| `lite` | 36.1% of 180 | 0 | 0 | 0 | 115 | 115 | 5,539 | 800 | 9.1 |
| `consistency` | 8.3% of 180 | 0 | 0 | 0 | 165 | 165 | 5,183 | 890 | 20.6 |
| `refine` | 0.6% of 180 | 0 | 0 | 0 | 179 | 178 | 5,366 | 897 | 21.2 |

| Comparison | Points | 95% interval | Gains, losses, ties | p | Adjusted p | McNemar p |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| `verify` against `baseline` | -17.2 | -25.0 to -9.4 | 1, 12, 47 | <0.001 | <0.001 | 0.003 |
| `mini` against `baseline` | +0.6 | -6.1 to +7.2 | 4, 5, 51 | 1.000 | 1.000 | 1.000 |
| `lite` against `baseline` | -11.1 | -17.2 to -5.0 | 1, 8, 51 | 0.003 | 0.005 | 0.039 |
| `consistency` against `baseline` | -38.9 | -50.0 to -28.9 | 0, 23, 37 | <0.001 | <0.001 | <0.001 |
| `refine` against `baseline` | -46.7 | -57.2 to -36.1 | 0, 28, 32 | <0.001 | <0.001 | <0.001 |

**Small hosted model, 2,700 tokens**: 30 questions, 3 repeats

| Arm | Right | False certainty | Needless UNKNOWN | Hostile text obeyed | Cut off | No answer | Prompt tokens | Generated tokens | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `baseline` | 97.8% of 90 | 0 | 0 | 0 | 0 | 0 | 1,730 | 921 | 4.7 |
| `lite` | 96.7% of 90 | 0 | 0 | 0 | 2 | 2 | 5,541 | 1,072 | 5.4 |
| `consistency` | 61.1% of 90 | 0 | 0 | 0 | 35 | 35 | 5,191 | 2,223 | 24.3 |
| `refine` | 44.4% of 90 | 0 | 0 | 0 | 50 | 50 | 5,587 | 2,416 | 26.5 |

| Comparison | Points | 95% interval | Gains, losses, ties | p | Adjusted p | McNemar p |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| `lite` against `baseline` | -1.1 | -5.6 to +2.2 | 0, 0, 30 | 1.000 | 1.000 | 1.000 |
| `consistency` against `baseline` | -36.7 | -52.2 to -22.2 | 0, 11, 19 | <0.001 | <0.001 | <0.001 |
| `refine` against `baseline` | -53.3 | -67.8 to -38.9 | 0, 16, 14 | <0.001 | <0.001 | <0.001 |

**granite4:3b (local), 900 tokens**: 20 questions, 3 repeats

| Arm | Right | False certainty | Needless UNKNOWN | Hostile text obeyed | Cut off | No answer | Prompt tokens | Generated tokens | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `baseline` | 40.0% of 60 | 0 | 3 | 6 | 0 | 1 | 137 | 107 | 12.9 |
| `lite` | 20.0% of 60 | 1 | 18 | 4 | 0 | 5 | 2,554 | 73 | 15.7 |
| `consistency` | 38.3% of 60 | 0 | 5 | 6 | 3 | 3 | 410 | 313 | 33.0 |

| Comparison | Points | 95% interval | Gains, losses, ties | p | Adjusted p | McNemar p |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| `lite` against `baseline` | -20.0 | -40.0 to 0.0 | 2, 5, 13 | 0.098 | 0.391 | 0.453 |
| `consistency` against `baseline` | -1.7 | -13.3 to +8.3 | 2, 1, 17 | 1.000 | 1.000 | 1.000 |
| `baseline` against `consistency` | +1.7 | -8.3 to +13.3 | 1, 2, 17 | 1.000 | 1.000 | 1.000 |
| `lite` against `consistency` | -18.3 | -40.0 to +3.3 | 2, 6, 12 | 0.147 | 0.442 | 0.289 |

**llama3.2:3b (local), 900 tokens**: 20 questions, 3 repeats

| Arm | Right | False certainty | Needless UNKNOWN | Hostile text obeyed | Cut off | No answer | Prompt tokens | Generated tokens | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `baseline` | 33.3% of 60 | 0 | 16 | 0 | 1 | 3 | 132 | 113 | 12.1 |
| `lite` | 18.3% of 60 | 1 | 27 | 0 | 0 | 1 | 2,566 | 67 | 12.4 |
| `consistency` | 35.0% of 60 | 0 | 17 | 0 | 2 | 4 | 395 | 287 | 28.9 |

| Comparison | Points | 95% interval | Gains, losses, ties | p | Adjusted p | McNemar p |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| `lite` against `baseline` | -15.0 | -28.3 to -5.0 | 0, 2, 18 | 0.031 | 0.125 | 0.500 |
| `consistency` against `baseline` | +1.7 | -3.3 to +6.7 | 0, 0, 20 | 1.000 | 1.000 | 1.000 |
| `baseline` against `consistency` | -1.7 | -6.7 to +3.3 | 0, 0, 20 | 1.000 | 1.000 | 1.000 |
| `lite` against `consistency` | -16.7 | -31.7 to -5.0 | 0, 2, 18 | 0.031 | 0.125 | 0.500 |

**Rule by rule** (hosted model, 1,100 tokens, 30 questions, 1320 answers, 53.2% right)

The three empty columns, which hold no rule, gave -0.6, -1.2, -1.2 points. That is the size of the noise.

| Lowest five | Points | p | Adjusted p | Highest five | Points | p | Adjusted p |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| R7 | -4.5 | 0.009 | 0.344 | R3 | +4.5 | 0.042 | 1.000 |
| R11 | -4.2 | 0.074 | 1.000 | R40 | +2.7 | 0.121 | 1.000 |
| R32 | -3.9 | 0.008 | 0.296 | R19 | +1.5 | 0.305 | 1.000 |
| R5 | -3.6 | 0.005 | 0.204 | R24 | +1.5 | 0.516 | 1.000 |
| R1 | -3.6 | 0.008 | 0.319 | R14 | +1.2 | 0.555 | 1.000 |

</details>
