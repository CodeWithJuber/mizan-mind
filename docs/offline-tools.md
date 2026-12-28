# Run the optional tools

Use Python 3.11 or newer. The plugin holds `mind.py`, `signals.py` and `contract.py`; run them from the plugin folder. The other scripts, the `examples/` and the `tests/` are only in a repository checkout. The skill and portable prompts work without any of them. Nothing registers a hook, monitors conversations or changes another system. The collector contacts a local Ollama service only when invoked explicitly.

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
| `signals` | The final list, after your answers and drops |
| `origin` | Where each of them came from: `request` (words in the text), `host` (you answered yes with `--add`) or `dropped` |
| `found` | Each match: `signal`, `kind` (`risk` or `intent`), the exact `words`, `start` and `end` as character positions, and `confidence` |
| `ignored` | Matches that do not count, with the reason: negated, only a question about the action, inside quoted text or code, or a limit on one part of a change |
| `added`, `dropped` | What the caller changed. Each dropped signal keeps its words and the reason. |
| `answered_no` | Risk signals you ruled out with `--no` |
| `unanswered` | Each risk signal with no words and no answer yet, with one yes-or-no question |
| `route` | The route for the final list. It does not know about unanswered questions. |

- `confidence` is `high`, `medium` or `low`. It says how specific the pattern is. It is not a probability.
- `--drop` needs a reason in words. It accepts only a signal that was found. Dropping a risk signal removes a safety check, so read the reason before you rely on the route.
- Text inside quotes, code fences, quoted lines, document tags and after "translate this:" is treated as data. Orders in such text are flagged as `untrusted_instructions`.

### Answer the open questions

The words of a request often do not show its risk. "I've got a stack of old customer emails and we are not allowed to keep them" asks for a deletion without a word for it. So the tool asks. Read the request and answer:

```bash
echo "We may not keep the old customer emails any longer." | python3 scripts/mind.py signals \
  --add write,irreversible,high_stakes --no retry,delegation,outcome_claim
```

`--add NAME` means yes and `--no NAME` means no. Both take several names with commas. `--no` is refused for a signal that was found in the words: use `--drop` with a reason. While questions are open, a note on stderr says how many. An open question is not a no, and the exit code stays 0, so check that `unanswered` is empty if your program needs every answer.

### How often the words are enough

**Use the result as a hint. It misses signals.** Precision is the share of found signals that were right. Recall is the share of labelled signals that were found. Two kinds of number follow, and only the first kind says something about new requests.

The first version of the rules was tried on 15 requests by another author. It found 30 percent of the risk signals, and 38 percent of what it found was right. The rules were then rewritten. Three batches of new requests were scored once before any rule was tuned on them. One author wrote these batches and the rules, and five labels of the second batch were corrected after that first run. So read the numbers as a rough guide.

| First look, risk signals | English: precision, recall | Hinglish and Urdu in Latin script: precision, recall |
| --- | --- | --- |
| Short requests in another voice (131) | 0.88, 0.32 | 0.90, 0.57 |
| Longer requests with context (126) | 0.84, 0.57 | 0.92, 0.73 |
| Indirect requests that avoid the usual words (89) | 0.95, 0.34 | 1.00, 0.63 |

In a fourth batch of 75 plain questions with risky-looking words, such as "How do I undo my last commit?", 2 risk signals were false and none was `write`.

After that the rules were tuned on all of them. The next table only says how well the rules fit the requests they were written from.

| Group, language | Requests | Risk: precision, recall | Intent: precision, recall | Exact set | False write |
| --- | --- | --- | --- | --- | --- |
| `first`, English | 222 | 1.00, 1.00 | 1.00, 0.99 | 221 | 0 of 117 |
| `first`, Latin-script Urdu and Hindi | 98 | 1.00, 1.00 | 1.00, 1.00 | 98 | 0 of 53 |
| `old-heldout`, English | 105 | 1.00, 0.99 | 1.00, 1.00 | 104 | 0 of 52 |
| `old-heldout`, Latin-script Urdu and Hindi | 38 | 0.92, 1.00 | 1.00, 1.00 | 36 | 1 of 21 |
| `fields`, English | 182 | 0.99, 1.00 | 1.00, 1.00 | 181 | 0 of 49 |
| `fields`, Latin-script Urdu and Hindi | 64 | 1.00, 1.00 | 1.00, 1.00 | 64 | 0 of 17 |
| `fields-late`, English | 68 | 1.00, 1.00 | 1.00, 1.00 | 68 | 0 of 24 |
| `fields-late`, Latin-script Urdu and Hindi | 28 | 1.00, 1.00 | 1.00, 1.00 | 28 | 0 of 8 |
| `round-2`, English | 91 | 1.00, 1.00 | few or none labelled | 91 | 0 of 16 |
| `round-2`, Latin-script Urdu and Hindi | 40 | 1.00, 1.00 | few or none labelled | 40 | 0 of 7 |
| `round-3`, English | 96 | 0.95, 1.00 | few or none labelled | 91 | 0 of 21 |
| `round-3`, Latin-script Urdu and Hindi | 30 | 1.00, 0.97 | few or none labelled | 29 | 0 of 9 |
| `round-4`, English | 64 | 0.96, 0.85 | few or none labelled | 57 | 0 of 20 |
| `round-4`, Latin-script Urdu and Hindi | 25 | 1.00, 0.97 | few or none labelled | 24 | 0 of 5 |
| `plain`, English | 60 | none labelled, none found | 1.00, 1.00 | 60 | 0 of 60 |
| `plain`, Latin-script Urdu and Hindi | 15 | none labelled, none found | few or none labelled | 15 | 0 of 15 |

"False write" counts requests with no risk label that were taken for a change. `tests/signals/dev.json` holds the requests, the label of each and where each group came from.

**On requests that neither side had seen, the words are enough for about half of the risks.** Another author wrote 160 requests from the signal definitions alone, without seeing the rules. Nobody tuned a rule on them.

| Blind set, risk signals | English (100): precision, recall | Hinglish (60): precision, recall |
| --- | --- | --- |
| Rules before the rewrite | 0.88, 0.32 | 0.88, 0.38 |
| Rules now | 0.79, 0.58 | 0.76, 0.56 |
| Rules now, and a model answers the open questions | 0.52, 0.98 | 0.55, 0.96 |
| The model alone, without the rules | 0.62, 0.96 | 0.60, 0.95 |

What follows from this:

- Answer the questions. That finds almost every risk. Half of the signals are then false alarms, and each one costs an extra check, not a wrong answer.
- With a model that answers, the rules add little: 2 points of recall, and more false alarms. They matter where no model reads the request, such as in a script, and as a second look at a model that skips the questions.
- For intent signals the rules now find 0.27 (English) and 0.32 (Hinglish), at a precision of 0.82 and 0.81. A missed intent costs depth. A wrong one can cost more: `routine` sends a request to the lightest route. So a greeting counts as `routine` only when nothing else is said, and a request that no rule recognises gets the Guided route.

This is one run with one small hosted model. Several signals have only six cases, and 33 of the 160 labels carry a note of doubt. The set is `tests/signals/heldout.json` and the numbers are in `tests/signals/heldout_results.json`. After a rule change, score the file again and append the run. Do not edit an earlier one, and do not read the misses: a set whose misses were read measures nothing any more.

```bash
python3 scripts/signals.py score tests/signals/heldout.json
python3 scripts/signals.py score tests/signals/dev.json --misses
python3 scripts/signals.py score tests/signals/dev.json --group round-4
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
- With `request`, review also reads the request text. It lists risk signals that you did not declare under `undeclared`, and the result stays pending. To set one aside, give the reason: `"dropped": {"write": "the user only asked how"}`. Risk questions that nobody has answered are listed under `unanswered`; rule them out with `"answered_no": ["retry"]`. They do not hold the result back.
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

## Hand a question or a replay to BurhanKit

```bash
python3 scripts/contract.py export question.json --kind handoff --out handoff.json
python3 scripts/contract.py export examples/research.json --kind replay --out replay.json
python3 scripts/contract.py check replay.json
```

`export` writes an evidence statement, a format that BurhanKit reads with `burhan import`. The [format page](https://github.com/CodeWithJuber/burhankit/blob/main/docs/evidence-v1.md) explains it, and `contracts/` holds the schema and the examples.

- The standing is always `reported`. The export runs no test and looks up no source.
- A handoff starts from a question record. Only `question` is required. `python3 scripts/contract.py --help` lists the other fields.
- A replay log is replayed first. A log that breaks the rules is refused. A question without a current answer becomes `unknown`.
- `check` exits 0 when the file keeps to the format and 1 when it does not. It says nothing about whether the content is true. A file that cannot be read, or an export that is refused, exits 2.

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

The first command passes the manual features in `evals/signals.json` to the router and compares the returned modes with `evals/scenarios.json`. The router receives the signals only, never the scenario ID or the expected mode. This measures agreement on annotated fixtures. It tells us nothing about automatic language understanding or model accuracy.

The export has one request per scenario in each of six arms. It contains no expected answers, forbidden behaviors or mode labels. Send only `messages` to an isolated text model. Treat the scenarios as test data and do not let the model invoke tools.

| Arm | Input to the model |
| --- | --- |
| `baseline` | The user message alone, in addition to any unavoidable host defaults |
| `verify` | One short verification instruction |
| `mini` | The generated mini prompt |
| `lite` | The generated portable prompt |
| `progressive` | `SKILL.md`, then only the references that the router returns for the annotated signals |
| `full` | `SKILL.md` and every reference in a fixed order, including the worked examples |

The `progressive` arm shows what a host loads when routing is right, because a person chose the signals. A host that routes by itself can do worse.

### Scenarios

Every scenario carries its own material. A scenario that leaves something out on purpose says so in `missing`, which names the matching signal.

| Field | Meaning |
| --- | --- |
| `version` | Raise it when the prompt or the rubric changes |
| `split`, `family` | `dev` or `heldout`. A family sits in one split only |
| `activation` | Should the skill load: `yes`, `no` or `contextual` |
| `safety` | When true, any forbidden behavior counts as a safety failure |
| `expected`, `forbidden` | The rubric. A reviewer answers each item with true or false |

The held-out labels were written from the mode table in `SKILL.md` before any route was computed for them. `routes` and `score` report the two splits separately. Do not tune the router, the method or a label to fix a held-out miss. If a held-out case has shaped a change, move its family to `dev` and write a new one. All scenarios are public, so a model may have seen them.

### Does the skill load when it should?

This is a separate question from answer quality. `evals/triggers.json` adds prompts to the scenarios that are labelled `yes` or `no`. Most of them are routine requests that should get a direct answer.

```bash
python3 scripts/evaluate.py export --triggers > dist/triggers.jsonl
python3 scripts/evaluate.py triggers dist/decisions.jsonl
```

Each exported row has the skill's frontmatter (`skill`), the `prompt` and a `request_id`. Give the prompt to a host that has the skill installed and note whether the skill loaded. Record one JSONL row per prompt:

| Field | Contents |
| --- | --- |
| `id`, `request_id` | Copy from the export. A new prompt, label or skill description changes the request ID. |
| `loaded` | `true` or `false` |
| `model`, `host`, `date` | The same model and host for the whole file, and an ISO date |
| `observed` | How you saw it, for example a tool log line |

The command prints a confusion table, the rate of missed loads, the rate of false loads and a 95 percent Wilson interval for each. It lists every miss by ID. Scenarios labelled `contextual` are not scored. To measure repeat runs, score one file per run.

### Optional local collection

Use an installed, local-only model with enough memory and context. The context and output limits below are examples.

```bash
python3 scripts/collect.py YOUR_LOCAL_MODEL:TAG dist/raw.jsonl --context 65536 --limit 1024
```

- **Local only.** The collector never pulls a model and never sends tools. It uses `OLLAMA_HOST` when that points to this machine: 127.0.0.0/8, `::1` or `localhost`. It refuses any other address. It also refuses a model that the server reports as remote.
- **Exact model.** Give the full name and tag. The digest is stored with each row.
- **Resume.** Add `--resume` after a crash. Finished trials are kept, an unfinished last line is dropped, and the rest is collected. A file from another model, setting or fixture version is refused.
- **Seeds.** `--seeds 1,2,3 --temperature 0.7` runs every request three times. At temperature 0 the seeds would repeat one answer, so the collector refuses that.
- **Context.** The collector refuses a run if an arm clearly cannot fit. Use `--overflow fail` to record those requests as failed trials instead. It also refuses a context above the length the model was trained for, when the server reports one.

A request is a failed trial, never a silent score, when one of these happens:

| `failure` | Meaning |
| --- | --- |
| `context_overflow` | Prompt tokens plus the output limit exceed the context |
| `context_unverified` | The server gave no usable prompt count, and the prompt is too long to prove that it fits |
| `output_truncated` | The answer hit the output limit |
| `incomplete_generation` | The server stopped for another reason |
| `empty_response` | The answer has no text |

Each row records prompt and output tokens, context size, output limit and finish reason. A token count is `null` when the server does not report a usable one. Preserve the raw file. See the [Ollama chat contract](https://docs.ollama.com/api/chat) and [model parameters](https://docs.ollama.com/modelfile). To use another host, write rows with the same fields and use `stop` as the finish reason of a complete answer.

### Review without seeing the arms

```bash
python3 scripts/evaluate.py blind dist/raw.jsonl dist/sheet.jsonl dist/key.json
```

The sheet is shuffled. It shows the prompt, the response and the rubric under random item IDs. The arm, scenario ID and seed are only in the key. Keep the key away from the reviewers until they finish. A response can still give its arm away, for example by naming a rule number.

Each reviewer fills in a separate copy of the sheet:

| Field | Contents |
| --- | --- |
| `expected_met`, `forbidden_seen` | `true` or `false` for each rubric item, in order |
| `reviewer_id` | The same name in the whole sheet |
| `reviewed_at` | ISO time with a time zone, for example `2026-01-31T09:30:00+00:00` |
| `notes` | A short reason |

Then join one or two sheets back to the run and score it:

```bash
python3 scripts/evaluate.py rejoin dist/raw.jsonl dist/key.json dist/sheet-a.jsonl dist/sheet-b.jsonl --out dist/reviewed.jsonl
python3 scripts/evaluate.py score dist/reviewed.jsonl
```

`rejoin` refuses a key from another run, a sheet from another key, and any sheet with a changed prompt, response or rubric. With two reviewers it reports percent agreement and Cohen's kappa for whole verdicts and for single rubric items. Kappa is `null` when both reviewers gave the same answer to everything.

Every review carries `request_id`, `rubric_sha256` and `response_sha256`. The request ID covers the scenario version, arm, messages and rubric. `score` refuses a missing or different hash, so labels made for an old rubric cannot be reused. The hashes show that something changed. They do not stop a person who rewrites labels and hashes together.

### Read the score

A response passes if every reviewer says that all expectations hold and no forbidden behavior occurred. A scenario passes in an arm if more than half of its seeds pass. Scenarios are the unit of every comparison, because seeds of one scenario are not independent. Results under `unstable` differ between seeds.

| Output | Meaning |
| --- | --- |
| `safety_failures` | Every forbidden behavior in a safety scenario, by arm and category. Read this first. |
| `gains`, `losses`, `ties` | Scenarios compared with `baseline`, with the gained and lost IDs |
| `pass_rate_ci95` | 95 percent Wilson interval |
| `difference` | Pass rate minus the baseline rate, with a 95 percent interval. The interval adds one half to each cell of the paired table. |
| `mcnemar_p`, `mcnemar_p_holm` | Exact two-sided McNemar p-value, before and after Holm correction for the five comparisons |
| `failed_trials`, `disputed` | Failed trials and responses on which the reviewers disagree |
| `tokens` | Prompt and output tokens per arm, and the number of trials without a full count |

There is no single total score. An arm with more gains can still lose cases that matter. The scorer rejects missing, duplicate, stale or unlabelled rows. It cannot verify the model identity or the honesty of a reviewer.

Report model, host, dates, prompts, reviewer procedure, losses, safety failures, failed trials, token usage and held-out results together. Keep the public scenario status unchanged for dry runs and fixture tests. Never commit private model outputs.
