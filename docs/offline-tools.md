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
