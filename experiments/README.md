# Does the method help? How to measure it

This folder compares a model with and without the method on questions nobody has seen before. Code
checks every answer. No model grades anything.

The results so far, good and bad, are listed under [Published runs](#published-runs). The first pilot found no gain
from the lite prompt, and a loss on small models. Nothing here shows that the method improves answers.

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
| `open` | `lite` with its calls for silence, brevity and the answer first taken out. The model may write out its working |

`consistency` and `refine` are the strong baselines: well-known ways to spend the same tokens
without this method. They split the limit between their calls.

`neutral` and `open` are there to find out why `lite` loses. If `neutral` loses as much, the plain length of the
prompt is enough to explain it. If `open` gets answers back, the calls for silence and an early answer cost them.
`open` is made from `lite` when it runs, and stops with an error if `lite` has changed underneath it.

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
  prompt were wrong with lite, and 5 went the other way. **Why is open.** It could be the wording about unknowns (`UNKNOWN` to
  a question that has an answer came 45 times instead of 19), the calls for silence and brevity, or the plain length of the
  prompt. No arm separates these. Skipped working explains at most a part: 8 of the 26 went from a longer answer to a very
  short one.
- **S2 and S3 are almost one finding.** The first of the three votes has the same seed as the single answer, and 76 of its
  120 answers on the local models are the same text.
- **`mini`** was level with no prompt on the hosted model (+0.6 points, -6.1 to +7.2). It was not tried on the local ones.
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
