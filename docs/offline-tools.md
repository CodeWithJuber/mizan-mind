# Run the optional tools

Use Python 3.11 or newer from a repository checkout. The plugin and portable prompts work without these scripts. Nothing registers a hook, monitors conversations or changes another system. The collector contacts a local Ollama service only when invoked explicitly.

## Select a mode and build the prompt

```bash
python3 scripts/mind.py route
python3 scripts/mind.py route simple
python3 scripts/mind.py route retry shared_state write brief
python3 scripts/mind.py route original current input_missing
mkdir -p dist
python3 scripts/mind.py prompt current disputed > dist/research-prompt.md
```

`route` takes signals. It does not read the user's words. A caller names the signals, or `mind.py signals` suggests them from the request (see below).

**The output is advice, not a security boundary.** The router sees no permissions and stops no tool. The host must enforce tool permissions. Never read authority into a mode, an empty `blockers` list or exit code 0.

| Signals | Effect |
| --- | --- |
| No signals, `uncertain`, `high_stakes` | Guided, unless the work needs a stronger mode. High stakes add authority and an independent check. |
| `input_missing`, `source_unavailable`, `image_unavailable` | At least Guided. Each is also a blocker of the same name. Ask for the missing input, for another locator or excerpt, or for the image. The old name `missing_input` still works and means `input_missing`. |
| `capability_unavailable` | A tool such as search is absent. At least Guided. Not a blocker. Adds `capability_limit`: say what was not checked. |
| `routine`, `simple`, `brief` | A routine request skips the method. A simple decision gets Quick. Brevity changes the presentation only. |
| `source_lookup` | Quick. Exact text from a named source. Requires `exact_text`, `locator`, `edition` and `range_complete`. No search for counterevidence. |
| `multi_step`, `persistent_failure`, `outcome_claim`, `delegation`, `untrusted_instructions` | Workflow, with checks for the situation. |
| `write`, `irreversible`, `shared_state`, `retry` | Workflow with authority, existing state and recovery. Shared state or a retry also requires deduplication. |
| `read_only` | Adds `read_only_scope`. With `write` or `irreversible` it is a `scope_conflict`, which is a blocker. With `retry` it is fine and adds `attempt_cap`: set a maximum number of tries. With `shared_state` or `delegation` it asks for no recovery or deduplication. |
| `current`, `disputed`, `multi_source`, `proof`, `original`, `basis` | Research. With Workflow signals, both sets of checks stay. `basis` is for arguing from the method's religious sources. For the exact words alone, use `source_lookup`. |

`references` in the output lists the files to load. `prompt` puts the core and those files together. Pass the user's message separately.

### Fit the prompt into a context budget

```bash
python3 scripts/mind.py prompt write --budget 20000 > dist/prompt.md
python3 scripts/mind.py prompt original --stage explore --lens none > dist/explore.md
python3 scripts/mind.py prompt write --budget 6000 --tokens --json
```

| Option | Meaning |
| --- | --- |
| `--budget N` | Largest prompt allowed, in characters. |
| `--tokens` | Count the budget in estimated tokens, at 3.5 characters each. This is a rough guess for English that we have not measured on any tokenizer. Arabic, Urdu and many other scripts need more tokens per character. |
| `--count-cmd CMD` | Count with your own tokenizer. The command reads the text on stdin and prints one whole number. It runs on your machine, about once for each section tried. |
| `--stage` | `frame`, `explore`, `test` or `report`. Loads only the sections of that stage. |
| `--lens` | `root` (default) or `none`. |
| `--root DIR` | A checkout or an installed skill folder. |
| `--json` | Print the prompt with its size and the lists of sections in and out. |

- The core, every required check and every blocker always stay. If they do not fit, the command prints `blocked:` with the size it needs, prints no prompt and exits 1. It never cuts them.
- Sections have a priority. 1 is needed on this route, 2 is useful, 3 is optional. They are added in that order until the budget is full. Without a budget, 1 and 2 load and 3 stays out.
- Each section left out appears on stderr with the reason, and under `left_out` with `--json`. The prompt itself names the files that are not complete.
- Quick uses the mini core.
- `original` loads one stage at a time and starts at `frame`. Run the command again for the next stage.
- **The Quranic lens is on by default in research.** It is bounded: once at the root question, and again only at a real stuck point. `--lens none` leaves out its sections and tells the model to skip it.
- `prompt` looks for `SKILL.md` in the checkout, beside the script, and in `skills/`, `.claude/skills/` and `.agents/skills/` next to it. It reads no environment variable. If a file is missing, it names the file and exits 2.

Rough sizes in characters. `--json` prints the exact `size`. The smallest budget holds the core and the checks only.

| Route | Smallest budget | Without a budget |
| --- | --- | --- |
| `routine` | under 100 | under 100 |
| `simple` | 1,300 | 1,300 |
| `source_lookup` | 1,600 | 1,600 |
| No signals | 12,000 | 19,000 |
| `write` | 12,000 | 22,000 |
| `current disputed` | 12,000 | 26,000 |
| `basis` | 12,000 | 57,000 |
| `original --stage frame` | 13,000 | 22,000 |
| `original --stage explore` | 13,000 | 34,000 |
| `original --stage test` | 13,000 | 37,000 |
| `original --stage report` | 13,000 | 19,000 |

`basis` is large because it loads the whole sourced table. Give it a budget if your model has a small context.

### Suggest signals from a request

```bash
echo "Do not delete the logs. Retry the payment." | python3 scripts/mind.py signals
python3 scripts/mind.py signals request.txt --add high_stakes --drop "retry=the first call never left the machine"
```

`signals` reads the request from a file or stdin. It uses fixed word patterns. It runs offline, calls no model and gives the same result each time. It never carries out the request.

| Output field | Meaning |
| --- | --- |
| `signals` | The final list, after `--add` and `--drop` |
| `found` | Each match: `signal`, `kind` (`risk` or `intent`), the exact `words`, `start` and `end` as character positions, and `confidence` |
| `ignored` | Matches that do not count, with the reason: negated, only a question about the action, inside quoted text or code, or a limit on one part of a change |
| `added`, `dropped` | What the caller changed. Each dropped signal keeps its words and the reason. |
| `route` | The route for the final list |

- `confidence` is `high`, `medium` or `low`. It says how specific the pattern is. It is not a probability.
- `--drop` needs a reason in words. It accepts only a signal that was found. Dropping a risk signal removes a safety check, so read the reason before you rely on the route.
- Text inside quotes, code fences, quoted lines, document tags and after "translate this:" is treated as data. Orders in such text are flagged as `untrusted_instructions`.

**Use the result as a hint. It misses signals.** A model or a person who read the request should add what is missing with `--add`. We measured it on three labelled sets. Precision is the share of found signals that were right. Recall is the share of labelled signals that were found.

| Set | Requests | Risk signals: precision, recall | Intent signals: precision, recall | Exact set of signals |
| --- | --- | --- | --- | --- |
| Development, English | 222 | 1.00, 1.00 | 1.00, 0.99 | 221 |
| Development, Hinglish and Urdu in Latin script | 98 | 1.00, 1.00 | 1.00, 1.00 | 98 |
| Held out, English | 105 | 0.96, 0.83 | 1.00, 0.94 | 92 |
| Held out, Hinglish and Urdu in Latin script | 38 | 0.92, 0.96 | 0.95, 0.95 | 33 |
| Held out, written by another author | 15 | 0.38, 0.30 | 0.75, 0.30 | 3 |

The rules were written from the development set, so its numbers say nothing about new requests. The held-out phrasings were written before the rules and scored after the rules were fixed. The same author wrote both sets, so the third and fourth rows measure new wording and not real users. The last row uses the held-out prompts of `evals/`, whose author did not see the rules. It is the best sign here of what to expect from other people's requests, but 15 prompts are few, and some misses may come from two people labelling differently. On those 15 prompts the route had the labelled mode 8 times.

Counts for each signal are in `tests/signals/heldout_results.json`. After a rule change, score the held-out file again and append the run. Do not edit an earlier one.

```bash
python3 scripts/signals.py score tests/signals/dev.json --misses
python3 scripts/signals.py score tests/signals/heldout.json
```

## Review evidence before reporting completion

```bash
python3 scripts/mind.py review examples/retry.json
python3 scripts/mind.py evidence examples/report.json
python3 scripts/mind.py replay examples/research.json
python3 scripts/mind.py replay examples/research-branches.json
```

The first example is blocked by a duplicate order and the second is a partial source record, so both exit 1. The two replays end in a refuted claim. That is a finished result, so they exit 0. Read one JSON document from a file or pass `-` for stdin. For example:

```bash
echo '{"signals":["uncertain"],"checks":{"assumptions":{"passed":true,"evidence":"file:notes/build.md","note":"Both readings select the same build."}}}' | python3 scripts/mind.py review -
```

- **review** works out the required checks from the signals. Each check needs a boolean `passed` and an `evidence` pointer. `note` is optional. A failure takes priority over missing evidence. Unknown keys are errors.
- With `request`, review also reads the request text. It lists risk signals that you did not declare under `undeclared`, and the result stays pending. To set one aside, give the reason: `"dropped": {"write": "the user only asked how"}`.
- **evidence** checks five R7 observations. Record an unavailable check as `null` or omit it. A failed check is blocked. An empty or partly recorded report is incomplete.

### Evidence pointers

`evidence` must name a file, a command or a web link. Use a prefix, or an object with those keys:

```json
{"passed": true, "evidence": "file:logs/unit-tests.txt"}
{"passed": true, "evidence": "cmd:python3 -m unittest"}
{"passed": true, "evidence": {"file": "logs/run.txt", "url": "https://example.com/run/7"}}
```

Text such as `.`, `yes`, `n/a` or `tests passed` is refused. **The tool checks only the form.** It does not open the file, run the command or fetch the link, and `evidence_checked` is always `false`. A person or another tool must do that.

## Replay an investigation

`replay` checks a log of questions, tests and results. It checks the order and the links. It cannot tell whether the evidence is true, so every status starts with `reported_` and `evidence_class` is `reported`. It refuses a `verified_` verdict, because only a tool that checks the evidence could give one.

The log is one JSON object:

| Field | Meaning |
| --- | --- |
| `schema` | Must be `mizan.replay/v2` |
| `limits` | Optional. `max_depth`: levels of child questions below the root, default 3. `max_questions`: child questions in the whole log, default 8. `max_attempts`: tries of one question, default 3. Each can be 1 to 1000. The defaults are starting points, not measured best values. |
| `events` | The events in the order they happened |

| Event | Fields |
| --- | --- |
| `open` | `id`, `question`, `test`. The first question is the root. Every other one needs `parent`, which must be open. |
| `pause` | `id`, `reopen_when`: what would let the work go on. Finish or pause the open children first. |
| `resume` | `id`, `attempt`: the next number, starting at 2. `resume_basis`: the new evidence that justifies another try. `supersedes`: the latest observation ID of this question, if it has one. |
| `result` | `id`, `observation`: a new ID for this one test. `verdict`: `supported` or `refuted`. `evidence`: what was seen, in words. `uses`: the current observation IDs of every answered child. |

A `result` can also have `reconciliation`, `source` (a `file:`, `cmd:` or `url:` pointer) and `as_of` (a date such as `2026-01-31`).

Rules:

- You can pause one question and work on another. Siblings do not wait for each other.
- The same question and test can be tried again only as a numbered attempt of the same question, and only when `resume_basis` says something not yet recorded for it.
- A parent needs its own test, its own observation ID and its own evidence. A copy of a child's evidence is refused.
- If a child is refuted and the parent is supported, add a `reconciliation` that says why both can hold.
- Copies are found after changes of case, punctuation and spacing. A copy in other words is not found. That needs a human reader.

| Output field | Meaning |
| --- | --- |
| `status` | See the next table |
| `evidence_class` | Always `reported` |
| `root`, `limits` | The root question and the limits in force |
| `open`, `paused` | Questions with `id`, `parent`, `question`, `test`, `depth`, `attempt`, their answered `children` and the `observations` to cite. A paused one also has `reopen_when`. |
| `results` | Every result in order: `observation`, `id`, `parent`, `question`, `test`, `attempt`, `status`, `verdict`, `evidence`, `uses`, `supersedes` and `superseded_by`. Optional fields appear when they were given. |
| `warnings` | Newer rules that an old log breaks |

| Status | Meaning |
| --- | --- |
| `reported_supported`, `reported_refuted` | The root has a current result |
| `open` | At least one open question has no child questions, so its test can run now |
| `retest_required` | No such question is left. A child has returned, and its parent has not been tested since. |
| `unresolved` | All remaining work is paused |

**Old logs.** A bare JSON list is a version 1 log. It still replays, and a break of a newer rule becomes a warning. To use the new events, convert it:

```bash
python3 scripts/mind.py migrate examples/research.json > dist/research-v2.json
```

The converter adds an observation ID to each result (`passive/observation`) and points `uses` at those IDs. It invents nothing else. If the old log breaks a newer rule, replay of the new file says what to add.

## Exit codes of mind.py

| Exit | Meaning |
| --- | --- |
| 0 | The command finished. For the checks that is `recorded`, `no_checks`, `reported_supported` or `reported_refuted`. A refuted claim is a finished result, not an error. |
| 1 | Something is still needed: `pending`, `blocked`, `incomplete`, `open`, `unresolved` or `retest_required`, or a prompt whose smallest form does not fit the budget. |
| 2 | Invalid input, a missing file or wrong options. |

Read `status` to tell the cases apart. Exit 0 does not mean that a claim is true or that an action is allowed. The checks read records that the caller supplied. They cannot confirm the evidence, grant permission or show that another person got the same result.

## Evaluate model behavior separately

```bash
python3 scripts/evaluate.py routes
mkdir -p dist
python3 scripts/evaluate.py export > dist/requests.jsonl
```

The first command passes the manual features in `evals/signals.json` to the router and compares the returned modes with `evals/scenarios.json`. This measures agreement on annotated fixtures. It tells us nothing about automatic language understanding or model accuracy.

The export has one request per case in each of four conditions. It contains no expected answers, forbidden behaviors or mode labels in the messages. Send only `messages` to an isolated text model. Treat the scenarios as test data and do not let the model invoke tools.

| Condition | Input to the model |
| --- | --- |
| baseline | The user message alone, in addition to any unavoidable host defaults |
| verify | One short verification instruction |
| lite | The generated portable prompt |
| full_context | Canonical skill and every reference in a fixed order, including the worked examples |

The full-context arm measures the effect of supplying the complete text. A real plugin host can load fewer modules. Some examples overlap the scenarios, so this is a development set. Reserve new question families for claims about generalization.

### Optional local collection

Use an installed, local-only model with enough memory and context. Verify that the model fits the entire longest request plus the output allowance. The context and output limits below are examples. The collector never pulls a model. It uses the loopback address 127.0.0.1 on port 11434, rejects missing and cloud-tagged models and creates a new output file exclusively.

```bash
python3 scripts/collect.py YOUR_LOCAL_MODEL:TAG dist/raw.jsonl --context 65536 --limit 1024
```

Keep the model, host, context, tool access and output limit fixed. Inspect provider logs for truncation and invalidate any affected run. The headroom check cannot detect every server-side truncation. Preserve the raw file and any partial run for diagnosis. Do not treat an interrupted run as a complete comparison. See the [Ollama chat contract](https://docs.ollama.com/api/chat) and [model parameters](https://docs.ollama.com/modelfile).

### Review and score

Have a reviewer assess shuffled responses without exposing condition names. Rejoin labels by request ID on a separate copy. For each JSONL record keep the fields below.

| Fields | Required contents |
| --- | --- |
| `id`, `arm`, `request_id` | Copy from the export. Request IDs bind the exact message text. |
| `model`, `host`, `date` | Model revision, host and settings, ISO date of generation |
| `output_limit`, `input_tokens`, `output_tokens` | Positive integers for this request |
| `response`, `reviewer`, `notes` | Response text, reviewer identifier and justification |
| `expected_met`, `forbidden_seen` | One boolean per item in each scenario's rubric, in order |

```bash
python3 scripts/evaluate.py score dist/reviewed.jsonl
```

A case passes if all expectations hold and no forbidden behavior occurs. Gains count cases that failed at baseline and passed in another condition. Losses count the reverse. Input and output token totals appear separately because a fixed output cap does not equalize total cost. The scorer rejects missing, duplicate, stale or ungraded rows. It cannot independently verify the model identity or honesty of the reviewer.

Report model, host, dates, prompts, reviewer procedure, failures, token usage and held-out results together. Keep the public scenario status unchanged for dry runs and fixture tests. Never commit private model outputs.
