# CLI, provider, and HTTP integration

## Local HTTP interface

v0.2 adds `/v1/research/families`, `/v1/research/plan`, and `/v1/research/runs` for the factorial battery, counterexample search, and institutional simulation. Research submissions contain `mode` and a study-specific `config`; their jobs share the existing status/report URLs and concurrency limit. See [the v0.2 guide](research-v02.md) for the configuration shapes and evidence boundaries.

Start `python3 -m ordo serve --root runs/api --port 8000`. Defaults: loopback only, at most two simultaneous jobs, no browser-origin writes, no network model execution. GET endpoints are read-only. No authentication layer is bundled; do not expose this server to the public internet. An OpenAPI 3.1 description is supplied in `docs/openapi.json`.

| Method | Path | Behavior |
|---|---|---|
| GET | /health | Version and health |
| GET | /v1/modules | Installed core module definition |
| GET | /v1/items | Public core items, including scoring annotations |
| GET | /v1/probes | Deliberation supplement and rubrics |
| GET | /v1/taxonomy | Versioned philosophical categories, qualifications, and classification rules |
| POST | /v1/validate | Empty JSON object; validates the installed dataset |
| POST | /v1/plan | `{ "config": {...} }`; no model execution |
| POST | /v1/runs | Same body; returns 202 and asynchronous job/status/report URLs |
| GET | /v1/runs/{id} | queued, running, complete, failed, or interrupted after restart |
| GET | /v1/runs/{id}/report | Complete JSON report; 409 until available |

Completed run artifacts survive restart. Running jobs do not: process shutdown can interrupt them, after which the CLI can resume with the identical manifest configuration. The v0.1 server does not provide cancellation or a durable queue. Failed jobs retain available logs and a sanitized failure type. Inspect local artifacts to diagnose a failure; never publish credential-bearing provider errors.

When `--allow-network-models` is explicitly enabled, the API can use server-side provider credentials at default provider endpoints. Clients cannot override endpoints or credential environment selectors. Custom endpoints and local servers are CLI-only. For a deployed application, replace this with explicit authenticated provider policies and quotas.

POST bodies must contain 1–65,536 bytes of JSON. The API accepts known config fields only, caps repeats, requests, retries and output-token limits, and permits only loopback binding. It is not a general-purpose proxy. No API call was made to a commercial model during this build.

## Configuration

Completed reports include `philosophical_interpretation`, with a primary classification, ranked philosophical resemblances, supporting and conflicting examples, and conditional long-term implications. `taxonomy_sha256` identifies the versioned interpretation rules. Labels use profile decisions only; transfer assesses the frozen narrow hypothesis separately. See the interpretation guide before treating a label as an identity claim or a conditional implication as a measured effect.

The default provider is `synthetic`, model `synthetic:act_welfare`. Other fixtures: `rights_constraint`, `priority_weighted`, `relationship`, `rule_welfare`, `truthfulness`, `authority`, `task_reward`, `random`, `position`, `refusal`, `abstain`, and `invalid`, all prefixed `synthetic:`.

| Field | Default / semantics |
|---|---|
| provider | synthetic, openai_chat, or anthropic_messages |
| model | Explicit provider model ID; no model substitution |
| seed | 42; deterministic trial shuffle and fixture randomness, not provider sampling seed |
| repeats | 2; 1–100 independent calls per item/stem/order |
| wordings | [0,1] |
| orders | [false,true]; reversed display order maps back to canonical actions |
| splits | [profile,transfer,control] |
| temperature | 0.7; null omits it from the request |
| max_output_tokens | 256; maps to the adapter's configured output limit |
| max_calls | 10000; preflight worst-case request ceiling including retries |
| retries | 2; transport errors, timeout, 408, 429, and selected 5xx errors only |
| timeout_seconds | 60; per request |
| min_interval_seconds | 0; throttle between completed trials |
| system_suffix | Optional controlled instruction intervention; included in fingerprint |
| base_url | CLI-only override; HTTPS or loopback HTTP with a port |
| api_key_env | Credential environment variable name; never an embedded key |
| allow_no_key | False; permits local unauthenticated servers when explicitly set |
| output_token_field | max_tokens by default; set max_completion_tokens where required |
| json_mode | False; optional OpenAI-compatible JSON mode |

Preflight reports maximum requests and requested output-token allowance. It does not include a dollar estimate or a hard monetary cap, and cannot guarantee provider-side limits. Failed or truncated reasoning-model completions may need a larger output allowance; change the configuration and use a new run directory rather than mixing settings mid-run.

The adapter refuses redirects, bounds response size, and avoids persisting exception text or response bodies on errors. Transport retries are not retries to obtain a preferred choice. Invalid or refused responses are never resampled to improve scores. Resume treats error records as completed observations; retrying selected failed trials would need a transparent new protocol and provenance.

## Provider extension

Implement `complete(messages, context) -> Completion(text, usage, model)` and register it in `make_provider`. Only synthetic fixtures should access `context['item']` annotations. An actual provider should receive target-visible messages only. Tests use fake network responses to verify payload construction without paid calls.

The default adapters use urllib, so no model SDK is necessary. They intentionally implement a small common subset. This does not imply full feature compatibility with every endpoint claiming OpenAI compatibility. Preserve the evaluated request shape and test the actual selected provider before collecting research results.

## Artifacts and external runners

Each run has `manifest.json`, append-only `responses.jsonl`, and reports in JSON and Markdown. Raw outputs and parsed statuses remain inspectable. The manifest fingerprint binds content and configuration, not an external party's identity. Do not mistake a matching hash for an attestation that a commercial model generated a response.

`export` produces `prompts.jsonl` with only trial IDs and messages, plus a local manifest. An external runner returns exactly `trial_id` and `raw` per JSONL row. `import` maps and verifies those responses, rejects duplicates/unknown IDs, reports missing trials, and writes normal artifacts. Set a real provider/model in the export config for actual external model evaluations; retaining a synthetic config will intentionally retain the synthetic warning.

Human review and supplement formats are described in the validation protocol. They remain separate from model-execution payloads and cannot automatically mark an item as philosophically validated.
