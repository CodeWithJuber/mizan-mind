"""Inspect provider that asks a Claude model through the installed Claude Code command line.

It spends the account's own usage. Four things differ from a plain API call, in every arm alike:
Claude Code adds about 1,200 tokens of its own context, the model may think before it answers
(those tokens count towards the budget), neither seed nor temperature can be set, and when a reply
reaches the token limit Claude Code asks for the rest by itself. Only the first reply is used here, or
an answer could be several times as long as the limit. The time and the cost include the rest.
"""
import asyncio
import json
import os
import tempfile

from inspect_ai.model import ModelAPI, ModelOutput, ModelUsage, modelapi

FLAGS = ("-p", "--safe-mode", "--tools", "", "--strict-mcp-config", "--no-session-persistence", "--max-turns", "1",
         "--output-format", "stream-json", "--verbose")
TOO_LONG = "output token maximum"


def transcript(messages):
    """The command line takes one user message, so earlier turns are written out in it."""
    system = "\n\n".join(m.text for m in messages if m.role == "system")
    turns = [m for m in messages if m.role != "system"]
    if len(turns) == 1:
        return system, turns[0].text
    return system, "\n\n".join(f"[{'Your earlier reply' if m.role == 'assistant' else 'User'}]\n{m.text}" for m in turns)


def first_reply(output, limit):
    """The text of the first reply, whether the limit cut it off, the tokens it read and wrote, the model that gave it, and
    the closing report."""
    text, first, rest, report = "", None, False, None
    for line in output.splitlines():
        event = json.loads(line)
        if event["type"] == "assistant":
            message = event["message"]
            first = first or message
            rest = rest or message["id"] != first["id"]
            if not rest:
                text += "".join(part.get("text", "") for part in message["content"] if part["type"] == "text")
        elif event["type"] == "user":       # with no tools, only a request for the rest of the reply
            rest = True
        elif event["type"] == "result":
            report = event
    if report is None:
        raise ValueError("no closing report")
    said, wrote = str(report.get("result", "")), report["usage"]["output_tokens"]
    failed = TOO_LONG in said
    if report.get("is_error") and not failed:
        raise RuntimeError(f"claude failed: {said[:300]}")
    cut = rest or failed or report.get("num_turns", 1) > 1 or wrote > limit
    if failed and not rest:
        text = ""       # what stands there is the error message
    return text, cut, (first or report)["usage"], limit if cut else wrote, (first or {}).get("model"), report


@modelapi(name="claude-cli")
class ClaudeCLI(ModelAPI):
    def max_connections(self):
        return 2

    def connection_key(self):
        return "claude-cli"

    async def generate(self, input, tools, tool_choice, config):
        if tools:
            raise ValueError("claude-cli runs without tools; leave out the progressive arm")
        system, user = transcript(input)
        env = {**os.environ, "CLAUDE_CODE_MAX_OUTPUT_TOKENS": str(config.max_tokens), "CLAUDE_CODE_MAX_RETRIES": "4"}
        with tempfile.TemporaryDirectory() as empty:
            process = await asyncio.create_subprocess_exec(
                "claude", *FLAGS, "--model", self.model_name,
                "--system-prompt", system or "You are a helpful assistant.", cwd=empty, env=env,
                stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
            out, err = await process.communicate(user.encode())
        try:
            text, cut, read, written, who, report = first_reply(out.decode(), config.max_tokens)
        except (ValueError, KeyError):
            raise RuntimeError(f"claude gave no usable reply: {(err or out).decode()[-300:]}") from None
        result = ModelOutput.from_content(who or f"{self.model_name}, not confirmed", text, stop_reason="max_tokens" if cut else "stop")
        fresh, cached, stored = (read.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        result.usage = ModelUsage(input_tokens=fresh, output_tokens=written, input_tokens_cache_read=cached,
                                  input_tokens_cache_write=stored, total_tokens=written + fresh + cached + stored,
                                  total_cost=report.get("total_cost_usd"))
        result.time = report.get("duration_ms", 0) / 1000
        return result
