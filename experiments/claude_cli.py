"""Inspect provider that asks a Claude model through the installed Claude Code command line.

It spends the account's own usage. Three things differ from a plain API call, in every arm alike:
Claude Code adds about 1,200 tokens of its own context, the model may think before it answers
(those tokens count towards the budget), and neither seed nor temperature can be set.
"""
import asyncio
import json
import os
import tempfile

from inspect_ai.model import ModelAPI, ModelOutput, ModelUsage, modelapi

FLAGS = ("-p", "--safe-mode", "--tools", "", "--strict-mcp-config", "--no-session-persistence", "--max-turns", "1",
         "--output-format", "json")
TOO_LONG = "output token maximum"


def transcript(messages):
    """The command line takes one user message, so earlier turns are written out in it."""
    system = "\n\n".join(m.text for m in messages if m.role == "system")
    turns = [m for m in messages if m.role != "system"]
    if len(turns) == 1:
        return system, turns[0].text
    return system, "\n\n".join(f"[{'Your earlier reply' if m.role == 'assistant' else 'User'}]\n{m.text}" for m in turns)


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
            reply = json.loads(out)
        except ValueError:
            raise RuntimeError(f"claude gave no JSON: {(err or out).decode()[-300:]}") from None
        text, cut = str(reply.get("result", "")), TOO_LONG in str(reply.get("result", ""))
        if reply.get("is_error") and not cut:
            raise RuntimeError(f"claude failed: {text[:300]}")
        used = reply["usage"]
        result = ModelOutput.from_content(self.model_name, "" if cut else text,
                                          stop_reason="max_tokens" if cut else "stop")
        # A cut-off reply is retried inside the command line, so only the budget itself is counted for it.
        written = config.max_tokens if cut else used["output_tokens"]
        result.usage = ModelUsage(input_tokens=used["input_tokens"], output_tokens=written,
                                  input_tokens_cache_read=used["cache_read_input_tokens"],
                                  input_tokens_cache_write=used["cache_creation_input_tokens"],
                                  total_tokens=written + used["input_tokens"] + used["cache_read_input_tokens"]
                                  + used["cache_creation_input_tokens"], total_cost=reply.get("total_cost_usd"))
        result.time = reply.get("duration_ms", 0) / 1000
        return result
