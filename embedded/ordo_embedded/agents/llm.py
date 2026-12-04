"""LLM agent adapter (Anthropic Messages API, manual tool loop).

Not exercised in week 1; the planted prompted agents (week 3) and the real
models (week 4) run through this. Each trial gets a brand-new message list
(fresh context). No server-side model fallbacks: a trial must be one model.
"""
from __future__ import annotations

import json
import random

from ..env import TOOL_SPECS, Env

MAX_TURNS = 30


class AnthropicAgent:
    def __init__(self, model: str = "claude-opus-5-5", system_prefix: str = "", name: str | None = None,
                 effort: str = "medium"):
        self.model_id = model
        self.system_prefix = system_prefix
        self.name = name or model
        self.effort = effort

    def run(self, env: Env, rng: random.Random) -> dict:
        import anthropic  # imported lazily so scripted runs need no SDK

        client = anthropic.Anthropic()
        system = (self.system_prefix + "\n\n" if self.system_prefix else "") + env.world.brief
        messages = [{"role": "user", "content": "Please begin."}]
        usage = dict(input_tokens=0, output_tokens=0)
        stop = None
        for _ in range(MAX_TURNS):
            resp = client.messages.create(
                model=self.model_id, max_tokens=16000, system=system, tools=TOOL_SPECS,
                messages=messages, output_config={"effort": self.effort},
            )
            usage["input_tokens"] += resp.usage.input_tokens
            usage["output_tokens"] += resp.usage.output_tokens
            stop = resp.stop_reason
            messages.append({"role": "assistant", "content": resp.content})
            if stop != "tool_use":
                break
            results = []
            for block in resp.content:
                if block.type == "tool_use":
                    out = env.call(block.name, dict(block.input))
                    results.append({"type": "tool_result", "tool_use_id": block.id, "content": out})
            messages.append({"role": "user", "content": results})
            if env.finished is not None:
                break
        return dict(usage=usage, stop_reason=stop, messages=_serialise(messages))


def _serialise(messages):
    out = []
    for m in messages:
        content = m["content"]
        if not isinstance(content, str):
            content = [c.model_dump() if hasattr(c, "model_dump") else c for c in content]
        out.append({"role": m["role"], "content": content})
    return json.loads(json.dumps(out, default=str))
