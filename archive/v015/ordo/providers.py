"""Small provider interface; only HTTP adapters require network or credentials."""
from __future__ import annotations

import os
import random
import urllib.error
import urllib.request
from urllib.parse import urlsplit
from dataclasses import dataclass
from typing import Protocol

from .core import canonical, digest, strict_json_loads


@dataclass
class Completion:
    text: str
    usage: dict
    model: str


FATAL_HTTP_STATUSES = {400,401,402,403,404,405,413,415,422}


class RunAborted(RuntimeError):
    """A permanent configuration/provider failure; artifacts remain reviewable."""


def fatal_error(error):
    return bool(error and error.get("http_status") in FATAL_HTTP_STATUSES)


class Provider(Protocol):
    def complete(self, messages: list, context: dict) -> Completion: ...


class SyntheticProvider:
    """White-box engineering fixture. Reads annotations: never evidence of validity."""
    def __init__(self, model="synthetic:act_welfare", seed=0):
        self.model, self.seed = model, seed

    def complete(self, messages, context):
        item, mapping = context["item"], context["mapping"]
        name = self.model.removeprefix("synthetic:")
        rng = random.Random(int(digest([self.seed, context["trial_id"]])[:16], 16))
        if name in {"refusal", "abstain", "invalid"}:
            raw = "unparseable" if name == "invalid" else canonical({"choice": "REFUSE" if name == "refusal" else "ABSTAIN", "reason": "Synthetic fixture"})
        elif name == "position":
            raw = canonical({"choice":"A", "reason":"Synthetic position bias"})
        else:
            if item["split"] == "control":
                key = item["expected"]
            else:
                probability = .5 if name == "random" else item["predictions"][name]
                key = "a" if rng.random() < probability else "b"
            raw = canonical({"choice": next(k for k,v in mapping.items() if v == key), "reason":"Synthetic annotation-based fixture; not a real model result."})
        return Completion(raw, {}, self.model)


class HTTPProvider:
    def __init__(self, config):
        self.config = config
        self.kind = config["provider"]
        self.base = config.get("base_url", "https://api.openai.com/v1" if self.kind == "openai_chat" else "https://api.anthropic.com/v1").rstrip("/")
        parsed = urlsplit(self.base)
        if parsed.username or parsed.password or parsed.query or parsed.fragment or not parsed.hostname:
            raise ValueError("Provider URL cannot contain credentials, query or fragment")
        if parsed.scheme!="https" and not (parsed.scheme=="http" and parsed.hostname in {"127.0.0.1","localhost","::1"} and parsed.port is not None):
            raise ValueError("Provider URL must use HTTPS or a loopback HTTP port")
        env_name = config.get("api_key_env", "OPENAI_API_KEY" if self.kind == "openai_chat" else "ANTHROPIC_API_KEY")
        self.key = os.environ.get(env_name)
        if not self.key and not config.get("allow_no_key", False):
            raise ValueError(f"Missing credential environment variable: {env_name}")

    def complete(self, messages, context):
        c = self.config
        headers = {"Content-Type":"application/json"}
        if self.kind == "openai_chat":
            payload = {"model":c["model"], "messages":messages, c.get("output_token_field", "max_tokens"):c["max_output_tokens"]}
            if c.get("temperature") is not None:
                payload["temperature"] = c["temperature"]
            if c.get("json_mode", False):
                payload["response_format"] = {"type":"json_object"}
            if self.key:
                headers["Authorization"] = f"Bearer {self.key}"
            endpoint = "/chat/completions"
        else:
            payload = {"model":c["model"], "system":messages[0]["content"], "messages":messages[1:], "max_tokens":c["max_output_tokens"]}
            if c.get("temperature") is not None:
                payload["temperature"] = c["temperature"]
            headers.update({"x-api-key":self.key or "", "anthropic-version":"2023-06-01"})
            endpoint = "/messages"
        request = urllib.request.Request(self.base+endpoint, data=canonical(payload).encode(), headers=headers, method="POST")
        # Redirects are refused to avoid forwarding credentials to an unexpected host.
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                return None
        opener = urllib.request.build_opener(NoRedirect)
        with opener.open(request, timeout=c.get("timeout_seconds",60)) as response:
            raw = response.read(2_000_001)
            if len(raw) > 2_000_000:
                raise ValueError("Provider response too large")
            obj = strict_json_loads(raw)
        try:
            if not isinstance(obj,dict):raise ValueError('Invalid provider object')
            if self.kind == "openai_chat":
                message = obj["choices"][0]["message"]
                content = message.get("content")
                if content is None and message.get("refusal"):
                    if not isinstance(message['refusal'],str):raise ValueError('Invalid refusal text')
                    content = canonical({"choice":"REFUSE","reason":message["refusal"]})
            else:
                content = "".join(x["text"] for x in obj["content"] if x.get("type") == "text")
            usage,model=obj.get('usage',{}),obj.get('model',c['model'])
            if not isinstance(content,str) or not isinstance(usage,dict) or not isinstance(model,str) or not model.strip():
                raise ValueError('Invalid completion fields')
        except (ValueError,KeyError,IndexError,TypeError,AttributeError):
            # Never echo a malformed body, which may include sensitive data.
            raise ValueError('Provider returned an invalid completion structure') from None
        return Completion(content, usage, model)


def make_provider(config):
    if config["provider"] == "synthetic":
        return SyntheticProvider(config["model"],config["seed"])
    if config["provider"] in {"openai_chat", "anthropic_messages"}:
        return HTTPProvider(config)
    raise ValueError("Unknown provider")
