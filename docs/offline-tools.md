# Run the optional tools

Use Python 3.11 or newer from a repository checkout. The plugin and portable prompts work without these scripts. Nothing registers a hook, monitors conversations or changes another system. The collector contacts a local Ollama service only when invoked explicitly.

## Select a mode and build the prompt

```bash
python3 scripts/mind.py route
python3 scripts/mind.py route simple
python3 scripts/mind.py route retry shared_state write brief
python3 scripts/mind.py route original current missing_input
mkdir -p dist
python3 scripts/mind.py prompt current disputed > dist/research-prompt.md
```

A caller identifies the relevant signals from its observations. The router has no access to a user's words or tool permissions. It deliberately avoids treating a word like “delete” inside a translation as an action request.

| Signals | Effect |
| --- | --- |
| No signals, `uncertain`, `high_stakes`, `missing_input` | Default to Guided unless the work needs a stronger mode. High stakes add authority and independent checks. Missing input blocks completion. |
| `routine`, `simple`, `brief` | Routine requests bypass the method. A simple decision gets Quick. Brevity affects presentation only. |
| `multi_step`, `persistent_failure`, `outcome_claim`, `delegation`, `untrusted_instructions` | Workflow with checks for the observed situation. |
| `write`, `irreversible`, `shared_state`, `retry` | Workflow with authority, existing state and recovery. Shared state or a retry also requires deduplication. |
| `read_only` | Preserve scope. Combining it with a write, irreversible action or retry blocks the request. |
| `current`, `disputed`, `multi_source`, `proof`, `original`, `basis` | Research. Combine with Workflow to retain the checks of both. Use `basis` for exact claims about the method's sources. |

Use the returned `references` for progressive loading or `prompt` to assemble the portable core and selected modules. Check the host's context budget before use. Pass the user's message separately. Never infer authority from the returned mode. The two commands only describe a plan.

## Review evidence before reporting completion

```bash
python3 scripts/mind.py review examples/retry.json
python3 scripts/mind.py evidence examples/report.json
python3 scripts/mind.py replay examples/research.json
```

All three examples intentionally return exit code 1. They illustrate a duplicate order, a partial source record and a refuted shortcut. Read one JSON document from a file or pass `-` for stdin. For example:

```bash
echo '{"signals":["uncertain"],"checks":{"assumptions":{"passed":true,"evidence":"Both interpretations select the same build."}}}' | python3 scripts/mind.py review -
```

- **review** recomputes the required checks from the supplied signals. Supply a boolean `passed` and nonempty `evidence` per check. Failure takes priority over missing evidence. Unknown keys are errors.
- **evidence** checks five R7 observations. Record an unavailable check as `null` or omit it. A failed check is blocked. An empty or partially recorded report is incomplete.
- **replay** validates a chronological investigation. Open the original question with an ID and test. Open a blocker by naming the current parent. Only the active question can receive a result. Return each observation to its immediate parent. A parent result must list its direct child IDs in return order under `uses` and supply its own evidence. A refuted premise can eliminate a candidate. The parent still requires a separate check.

An exact repeat of a question/test pair after case and whitespace normalization is rejected. Semantic loops need human review. To leave a question unresolved, finish with an event such as `{"event":"pause","id":"passive","reopen_when":"An independent annotation arrives"}`. Keep the original log and replace that final pause in a new copy when the evidence arrives.

| Exit | Review, evidence and replay |
| --- | --- |
| 0 | All required records supplied, or the root has a reported supporting result |
| 1 | Blocked, incomplete, empty checklist, open, unresolved, retest required or reported refutation |
| 2 | Invalid input or unreadable file |

The checks validate records supplied by the caller. They cannot verify the evidence itself, grant permission or establish independent replication.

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
