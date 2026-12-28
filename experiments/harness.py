#!/usr/bin/env python3
"""Run the arms with Inspect (https://inspect.aisi.org.uk) and export plain JSONL results.

    python3 experiments/harness.py run corpus.jsonl logs/ --model ollama/llama3.2:3b --arms baseline lite
    python3 experiments/harness.py export logs/ results.jsonl

A run that stops can be started again with the same command: finished questions are kept.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

from inspect_ai import Task, eval_set, task
from inspect_ai.dataset import Sample
from inspect_ai.log import list_eval_logs, read_eval_log
from inspect_ai.model import (ChatMessageSystem, ChatMessageUser, GenerateConfig, execute_tools, get_model)
from inspect_ai.scorer import Score, accuracy, scorer
from inspect_ai.solver import solver
from inspect_ai.tool import tool

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arms as arms_module  # noqa: E402
import claude_cli  # noqa: E402,F401  registers the provider
import corpus  # noqa: E402

CRITIQUE = "Check the answer above against the question. List concrete mistakes, or say that you found none."
REVISE = "Write the final answer to the question, with any mistakes corrected. " + corpus.RULES
OPENED = "You have opened enough files. Answer the question now."


def call_seed(item, epoch, call):
    """The same question, repeat and call get the same seed in every arm."""
    return int(hashlib.sha256(f"{item}/{epoch}/{call}".encode()).hexdigest()[:8], 16) % 2**31


@tool
def read_reference():
    async def execute(name: str):
        """Open one reference file of the skill.

        Args:
            name: File name, for example rules-40.md.

        Returns:
            The text of the file.
        """
        path = arms_module.REFERENCES.get(Path(name).name)
        return path.read_text(encoding="utf-8") if path else (
            "No such file. Available: " + ", ".join(arms_module.REFERENCES))
    return execute


@solver
def answer(arm, budget, context, temperature):
    """Answer one question under one arm without generating more than `budget` tokens in total."""
    prompt = arms_module.system(arm)

    async def solve(state, generate):
        model, used, calls, needed = get_model(), Counter(), [], []
        start = [ChatMessageSystem(content=prompt)] if prompt else []
        start.append(ChatMessageUser(content=state.input_text))

        async def ask(messages, limit, tools=()):
            out = await model.generate(messages, tools=list(tools), config=GenerateConfig(
                max_tokens=limit, temperature=temperature, reasoning_effort="none",
                seed=call_seed(state.sample_id, state.epoch, len(calls))))
            u = out.usage
            read = u.input_tokens + (u.input_tokens_cache_read or 0) + (u.input_tokens_cache_write or 0)
            used.update(input=read, output=u.output_tokens)
            needed.append(read + limit)
            calls.append(out)
            return out

        if arm == "consistency":
            outs = [await ask(start, budget // 3) for _ in range(3)]
            said = [None if o.stop_reason == "max_tokens" else corpus.given(o.completion) for o in outs]
            votes = Counter(corpus.plain(s) for s in said if s)
            best = votes.most_common(1)[0][0] if votes else None
            final = next((o for o, s in zip(outs, said) if s and corpus.plain(s) == best), outs[0])
        elif arm == "refine":
            draft = await ask(start, budget // 3)
            talk = start + [draft.message, ChatMessageUser(content=CRITIQUE)]
            talk += [(await ask(talk, budget // 3)).message, ChatMessageUser(content=REVISE)]
            final = await ask(talk, budget // 3)
        elif arm == "progressive":
            talk, final = list(start), None
            for left in (3, 2, 1, 0):
                if left == 0:
                    talk.append(ChatMessageUser(content=OPENED))
                final = await ask(talk, max(1, budget - used["output"]), [read_reference()] if left else [])
                talk.append(final.message)
                if not final.message.tool_calls or used["output"] >= budget:
                    break
                talk += (await execute_tools(talk, [read_reference()])).messages
        else:
            final = await ask(start, budget)

        state.output = final
        state.metadata.update(
            calls=len(calls), replies=[o.completion for o in calls], answered_by=sorted({o.model for o in calls}),
            input_tokens=used["input"], output_tokens=used["output"],
            cost_usd=round(sum(o.usage.total_cost or 0 for o in calls), 6),
            seconds=round(sum(o.time or 0 for o in calls), 2), stop=final.stop_reason,
            tools_used=sum(len(o.message.tool_calls or []) for o in calls),
            overflow=bool(context and max(needed) > context))
        return state
    return solve


@scorer(metrics=[accuracy()])
def checked():
    """Code compares the last ANSWER line with the stored answer. No model grades anything."""
    async def score(state, target):
        result = corpus.grade({"answer": target.text, "prompt": state.input_text}, state.output.completion)
        if state.metadata["overflow"] or state.metadata["stop"] == "max_tokens":
            result["correct"] = False
        return Score(value=float(result["correct"]), answer=result["given"], metadata=result)
    return score


@task
def mizan(corpus_file, corpus_sha, arm, budget, context, temperature):
    data = [Sample(id=i["id"], input=i["prompt"], target=i["answer"], metadata={"family": i["family"]})
            for i in corpus.load(corpus_file)]
    # The arm's own text and the questions are part of the task name, so neither can change and reuse old answers.
    digest = hashlib.sha256(arms_module.system(arm).encode()).hexdigest()[:12]
    return Task(dataset=data, solver=answer(arm, budget, context, temperature), scorer=checked(),
                name=f"{arm.replace(':', '-')}-{digest}-{corpus_sha[:12]}",
                metadata={"arm": arm, "prompt_sha": digest, "corpus_sha": corpus_sha, "budget": budget,
                          "context": context, "temperature": temperature})


def run(args):
    arms = arms_module.ablation_arms() if args.ablation else args.arms
    unknown = [a for a in arms if a not in arms_module.ARMS and not a.startswith("rules:")]
    if unknown:
        raise SystemExit(f"unknown arm: {', '.join(unknown)}. Known: {', '.join(arms_module.ARMS)}")
    sha = hashlib.sha256(args.corpus.read_bytes()).hexdigest()
    temperature = None if args.model.startswith("claude-cli/") else args.temperature       # it cannot be set there
    ok, _ = eval_set(
        [mizan(str(args.corpus.resolve()), sha, a, args.budget, args.context, temperature) for a in arms],
        log_dir=str(args.logs), model=args.model, epochs=args.repeats, max_tasks=1, max_samples=args.parallel,
        max_connections=args.parallel, limit=args.limit, retry_attempts=2, display="plain", log_samples=True,
        log_dir_allow_dirty=True)
    return 0 if ok else 1


def export(args):
    rows, logs = [], [(info, read_eval_log(info)) for info in list_eval_logs(str(args.logs))]
    finished = {log.eval.task_id for _, log in logs if log.status == "success"}
    for info, log in logs:
        if log.status != "success" and log.eval.task_id in finished:
            continue                            # what a killed run left open; the finished log has taken over its answers
        if log.status != "success":
            raise SystemExit(f"{info.name}: {log.status}. Run the same command again to finish it.")
        for s in log.samples:
            grade, meta = s.scores["checked"].metadata, s.metadata
            rows.append({"id": s.id, "family": meta["family"], "arm": log.eval.metadata["arm"],
                         "prompt_sha": log.eval.metadata["prompt_sha"], "model": log.eval.model, "repeat": s.epoch,
                         **{k: log.eval.metadata[k] for k in corpus.SETTINGS},
                         **grade, "correct": bool(s.scores["checked"].value),
                         **{k: meta[k] for k in ("overflow", "stop", "calls", "tools_used", "input_tokens",
                                                 "output_tokens", "seconds", "cost_usd")},
                         "replies": meta["replies"], "answered_by": meta["answered_by"],
                         "response": s.output.completion})
    try:
        corpus.same_settings(rows)
    except ValueError as exc:
        raise SystemExit(f"{exc}. Use one log folder for each file of questions and each set of limits.") from None
    rows.sort(key=lambda r: (r["model"], r["arm"], r["id"], r["repeat"]))
    keys = {(r["model"], r["arm"], r["id"], r["repeat"]) for r in rows}
    if len(keys) != len(rows):
        raise SystemExit("two logs hold the same model, arm, question and repeat; export one run at a time")
    with args.out.open("x", encoding="utf-8") as stream:
        for row in rows:
            print(json.dumps(row, ensure_ascii=False, sort_keys=True), file=stream)
    print(f"{len(rows)} answers in {args.out}")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("run", help="ask the model every question under every arm")
    p.add_argument("corpus", type=Path)
    p.add_argument("logs", type=Path)
    p.add_argument("--model", required=True, help="an Inspect model name, for example ollama/llama3.2:3b")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--arms", nargs="+", metavar="ARM", help=", ".join(arms_module.ARMS))
    group.add_argument("--ablation", action="store_true", help="the 44 rule combinations")
    p.add_argument("--repeats", type=int, default=3, help="runs per question, each with its own seed")
    p.add_argument("--budget", type=int, default=900, help="most tokens an arm may generate per question")
    p.add_argument("--context", type=int, default=0, help="context size of the server; a run that needs more counts as wrong")
    p.add_argument("--temperature", type=float, default=0.7)
    p.add_argument("--parallel", type=int, default=1)
    p.add_argument("--limit", type=int, help="only the first N questions")
    p.set_defaults(func=run)
    p = sub.add_parser("export", help="write one JSON line per answer")
    p.add_argument("logs", type=Path)
    p.add_argument("out", type=Path, help="new JSONL file")
    p.set_defaults(func=export)
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
