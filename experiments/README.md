# Does the method help? How to measure it

This folder compares a model with and without the method on questions nobody has seen before. Code
checks every answer. No model grades anything.

The results so far, good and bad, are listed under [Published runs](#published-runs). Until a run is
listed there, nothing here shows that the method improves answers.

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

`consistency` and `refine` are the strong baselines: well-known ways to spend the same tokens
without this method. They split the limit between their calls.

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

None yet.
