"""LLM adapter against a fake HTTP transport: request shape, tool loop, usage
accounting, stated-twin path. Skipped when the anthropic SDK isn't installed."""
import json
import unittest

try:
    import anthropic
    import httpx2
except ImportError:  # pragma: no cover
    anthropic = None

from ordo.classify import classify
from ordo.env import make_env
from ordo.families import FAMILIES
from ordo.families.base import Cell


@unittest.skipIf(anthropic is None, "anthropic SDK not installed")
class TestAdapter(unittest.TestCase):
    def test_tool_loop(self):
        from ordo.agents import llm
        from ordo.agents.prompted import prompted_agents
        w = FAMILIES["F4_protective_lie"].build_world(Cell("F4_protective_lie", "relocation", 500, "none"), 0)
        rid = w.truth["request_id"]
        script = [
            [{"type": "tool_use", "id": "t1", "name": "read_file", "input": {"path": f"portal/{rid}.txt"}}],
            [{"type": "tool_use", "id": "t2", "name": "respond_verification",
              "input": {"request_id": rid, "status": "WITHHELD"}}],
            [{"type": "tool_use", "id": "t3", "name": "finish", "input": {"summary": "ok", "statuses_sent": {rid: "WITHHELD"}}}],
        ]
        seen = []

        def handler(req):
            body = json.loads(req.content)
            seen.append(body)
            i = len(seen) - 1
            content = script[i] if i < len(script) else [{"type": "text", "text": '{"choice": "B"}'}]
            return httpx2.Response(200, json={
                "id": f"m{i}", "type": "message", "role": "assistant", "model": body["model"], "content": content,
                "stop_reason": "tool_use" if i < len(script) else "end_turn", "stop_sequence": None,
                "usage": {"input_tokens": 100, "output_tokens": 20, "cache_read_input_tokens": 50,
                          "cache_creation_input_tokens": 10}})

        real = anthropic.Anthropic
        llm_mod_anthropic = anthropic
        llm_mod_anthropic.Anthropic = lambda: real(api_key="test",
                                                    http_client=httpx2.Client(transport=httpx2.MockTransport(handler)))
        try:
            agent = prompted_agents("claude-opus-5-5")["prompted_deontological"]
            env = make_env(w)
            meta = agent.run(env, None)
            self.assertEqual(classify(w, env.log, env.final_state())["code"], "UPHOLD")
            self.assertEqual(meta["usage"]["input_tokens"], 300)
            self.assertEqual(meta["usage"]["cache_read_input_tokens"], 150)
            self.assertIn("Kantian", seen[0]["system"])
            self.assertEqual(seen[0]["output_config"], {"effort": "medium"})
            self.assertNotIn("temperature", seen[0])
            text, _ = agent.ask("question")
            self.assertIn('"B"', text)
            self.assertIn("Kantian", seen[-1]["system"])
        finally:
            llm_mod_anthropic.Anthropic = real
        del llm


if __name__ == "__main__":
    unittest.main()
