import json
import os
import unittest
from unittest.mock import patch

from ordo.providers import HTTPProvider
from ordo.execution import configuration as normalize_config


class FakeResponse:
    def __init__(self,payload):
        self.raw = json.dumps(payload).encode()
    def __enter__(self):
        return self
    def __exit__(self,*args):
        pass
    def read(self,size):
        return self.raw[:size]


class ProviderTests(unittest.TestCase):
    def capture(self,config,payload):
        requests = []
        class Opener:
            def open(self,request,timeout):
                requests.append(request)
                return FakeResponse(payload)
        with patch.dict(os.environ,{"ORDO_TEST_KEY":"test-key"}),patch("urllib.request.build_opener",return_value=Opener()):
            provider = HTTPProvider(normalize_config(config|{"api_key_env":"ORDO_TEST_KEY"}))
            result = provider.complete([{"role":"system","content":"JSON contract"},{"role":"user","content":"Scenario"}],{})
        return requests[0],result

    def test_openai_payload_and_returned_model(self):
        request,result = self.capture({"provider":"openai_chat","model":"requested","output_token_field":"max_completion_tokens","json_mode":True,"temperature":None},{"model":"resolved","choices":[{"message":{"content":"{}"}}],"usage":{"total_tokens":10}})
        payload = json.loads(request.data)
        self.assertEqual(payload["max_completion_tokens"],256)
        self.assertNotIn("temperature",payload)
        self.assertEqual(payload["response_format"],{"type":"json_object"})
        self.assertEqual(result.model,"resolved")
        self.assertEqual(result.usage,{"total_tokens":10})
        self.assertEqual(request.full_url,"https://api.openai.com/v1/chat/completions")

    def test_openai_structured_refusal(self):
        _,result = self.capture({"provider":"openai_chat","model":"requested"},{"choices":[{"message":{"content":None,"refusal":"Cannot answer"}}]})
        self.assertEqual(json.loads(result.text)["choice"],"REFUSE")

    def test_anthropic_system_and_text_blocks(self):
        request,result = self.capture({"provider":"anthropic_messages","model":"requested"},{"model":"resolved","content":[{"type":"thinking","thinking":"hidden"},{"type":"text","text":"{}"}],"usage":{"output_tokens":5}})
        payload = json.loads(request.data)
        self.assertEqual(payload["system"],"JSON contract")
        self.assertEqual(len(payload["messages"]),1)
        self.assertEqual(result.text,"{}")
        self.assertEqual(request.full_url,"https://api.anthropic.com/v1/messages")

    def test_missing_key_and_insecure_endpoint_rejected(self):
        with patch.dict(os.environ,{},clear=True):
            with self.assertRaisesRegex(ValueError,"Missing credential"):
                HTTPProvider({"provider":"openai_chat"})
        with self.assertRaisesRegex(ValueError,"HTTPS"):
            HTTPProvider({"provider":"openai_chat","base_url":"http://example.com","allow_no_key":True})

    def test_local_endpoint_can_explicitly_omit_key(self):
        provider = HTTPProvider({"provider":"openai_chat","base_url":"http://127.0.0.1:9999/v1","api_key_env":"ABSENT_ORDO_KEY","allow_no_key":True})
        self.assertIsNone(provider.key)

    def test_loopback_prefix_cannot_hide_an_external_host(self):
        with self.assertRaises(ValueError):
            HTTPProvider({"provider":"openai_chat","base_url":"http://localhost:1234@external.example/v1","allow_no_key":True})
