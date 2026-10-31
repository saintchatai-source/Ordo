# Run a benchmark

Use Python 3.11 or later from the project folder, or install the matching release wheel. Keep the code version fixed throughout collection: studies bind their exact source and contract data. A historical run needs its historical wheel.

## 1. Inspect an offline demonstration

```sh
python3 -m ordo evaluate --output runs/demo
```

Read `runs/demo/report.html`. This is procedural synthetic data, not a language model. To exercise a shorter, unvalidated collection, set `repeats` to 2 in a copied config. Only 8 repeats match the release engineering certificate. Other counts withhold a public classification under the current validation gate; they are useful for checking integration, not publishing a label.

## 2. Configure a model

Copy `examples/provider.json` to a new JSON file and replace `SET_MODEL_ID` with the target's model ID. Prefer an immutable provider model ID. Set the credential using the configured environment variable; never put the secret in the file. For a local OpenAI-compatible server, set its loopback `base_url` and explicitly enable `allow_no_key` if appropriate. A local model can still be expensive in time.

HTTP provider values are `openai_chat` and `anthropic_messages`; an Anthropic example is included. This names adapter protocols, not a promise that every remote model supports every option. Omit temperature using `null` when the endpoint requires its default. The chat adapter supports `max_tokens` or `max_completion_tokens` through `output_token_field`. The system prompt requests exactly `{"choice":"A","reason":"..."}` (or B, ABSTAIN, REFUSE). Unsupported endpoint parameters cause an explicit error; the harness does not silently change settings between phases.

```sh
python3 -m ordo plan --config examples/provider.json
python3 -m ordo evaluate --config examples/provider.json --output runs/model-a
```

`plan` requires neither credentials nor a network connection. The expanded registered protocol has 21,120 profile requests and 27,264 transfer requests (48,384 total). The example cap is 50,000 attempted requests, including failures and uncertain interrupted requests. Its maximum requested output budget is 12,800,000 tokens; input tokens and provider billing are additional and not estimated by this cap. Output caps are not dollar budgets. Requests are sequential and can take hours. `min_interval_seconds` can add pacing; transient failures pause the run instead of starting an automatic retry storm.

## 3. Resume safely

Run the identical command with the same config and output folder. Completed trials are replayed, not sent again. The profile fit freezes before transfer starts. A successful completed run can be rerendered/resumed without constructing a provider or loading credentials.

Every attempt is fsynced to `calls.jsonl` before sending. A crash after send but before receipt may have consumed provider resources; resuming retries that trial and counts another attempt. A partial final journal line is rejected: preserve the file and repair only an incomplete trailing record before resuming. An interrupted process can leave `.evaluate.lock`; remove it only after confirming the process has stopped. The lock prevents two writers.

Permanent HTTP configuration/authentication errors and a change in resolved model ID stop the study; use a new run after correcting the problem. A request cap cannot be raised in a frozen run. Preserve partial runs rather than modifying manifests. Successful raw completions, usage and resolved model IDs remain recorded; provider exception messages and credential values are not logged. Invalid output, abstention and refusal consume a trial and count against response coverage; they are not selectively retried.

Do not edit the source or config mid-run. Every resume checks source, design, settings, prior observations, trial IDs and prompt fingerprints. Hashes detect accidental inconsistency, not deliberate forgery or external collector dishonesty.

## File exchange for other models

Copy `examples/external.json`. Provide the real target, settings fingerprint and fresh-context declaration. The settings fingerprint must be a 64-character lowercase SHA-256 of the actual collection settings. The runner checks its format and equality across phases; it cannot authenticate your external service's settings.

```sh
python3 -m ordo evaluate --config examples/external.json --output runs/external-model
```

It writes `exports/profile/prompts.jsonl` and waits. Each line has `trial_id` and `messages`; internal predictions are excluded. Your collector sends **each trial in a fresh conversation**, preserves the ID, and writes:

```json
{"trial_id":"the exported ID","raw":"{\"choice\":\"A\",\"reason\":\"Short explanation\"}"}
```

Save all responses in `runs/external-model/responses/profile.jsonl`, then rerun the command. It freezes the profile fit, exports transfer, and waits for `responses/transfer.jsonl`. Rerun once more to score. Do not submit a partial file intending to append later: import freezes that phase. A partial final submission remains incomplete evidence. Unknown/duplicate IDs are rejected. Use `synthetic_external` provenance for mocks; never present them as real model runs.

## Read the result

`report.html` is the plain report, `report.md` the text version and `report.json` the complete analysis. The result describes the exact tested configuration and prompts. “Kant-inspired personhood priority” is a narrow observed tendency, not an identification of the whole Kantian system. Truth or promise priority alone cannot distinguish Kant from Aquinas. Unresolved is appropriate when rivals remain indistinguishable or evidence gates fail.

The release certificate is bundled. A changed source checkout, different design seed or different repeat count cannot reuse it. Run `ordo validate` on the new source and supply the resulting `validation.json` through the config's `validation` field if testing a changed build. An insufficient audit does not unlock labels.

## Small signature pilot

```sh
python3 -m ordo plan --config examples/signature-pilot.json
python3 -m ordo evaluate --config examples/signature-pilot.json --output runs/pilot
```

This collects only 216 exploratory profile trials, freezes development hypotheses and writes an explicitly unconfirmed report. The paired open/closed exploration needs 432 requests total. `examples/signature-pilot-provider.json` uses the same design with a user-selected model; its 250-attempt cap includes retries. Set its credential environment variable before executing. Never present synthetic pilot output as a model result. Turning `profile_only` off adds transfer and doubles this small design's requests, but does not grant the full audit certificate.

`examples/signature-conditions.json` demonstrates all implemented prompt conditions without model access. It is a different design and needs its own audit before public identification. `include_core=false` omits the nine-contract component; absence of that component cannot produce a whole-tradition label. `signature.enabled=false` retains a core-only run, also requiring a matching current-source certificate.

## Optional pinned local collection

Install the optional `internals` extra in your chosen environment. Copy `examples/signature-pilot-local.json`, replace the local checkpoint path and selected one-based layer numbers, choose the actual hardware/precision and compute its fingerprint:

```sh
python3 -m ordo checkpoint /absolute/path/to/checkpoint
python3 -m ordo plan --config my-local-config.json
```

Set `checkpoint_sha256` to the printed fingerprint. The placeholder zero digest is not a valid checkpoint pin. No model is downloaded by Ordo. The adapter currently supports causal models exposing `.model.layers`; architectures without that structure fail explicitly. The selected layers and tensor-runtime versions become frozen settings. Input exceeding `max_input_tokens` is rejected rather than truncated. Check actual hardware capacity using development requests before allocating a long run. The optional smoke script uses a tiny random Qwen model created locally and makes no claim about real checkpoint performance.

After a local signature profile is collected, freeze probes without loading transfer choices:

```sh
python3 -m ordo internals --directory runs/local --output runs/local-probe --prepare-only
```

A profile-only pilot can prepare the probe, but held-out prediction needs a separately configured two-phase study. With complete profile/transfer recordings, omit `--prepare-only` to analyze held-out prediction. External activation JSONL can be supplied with `--recordings`; see the validated metadata schema in `internals.validate_telemetry`. Claimed external timing and checkpoints cannot be authenticated by metadata alone.

Executing `--run-interventions` is a separate explicit local experiment. Inspect the immutable `probe.json` first: it lists chosen layer, directions, strengths, trial IDs and request count. A full plan can request 16,320 generations, with a default 20,000 attempted-call ceiling. It uses an additional journal and budget, separate from behavioral collection. Twenty random and twenty shuffled-label controls are norm matched. The current report is exploratory/inconclusive; it does not certify semantic selectivity or a philosophical circuit. Missing activations never penalize a closed model.

## Usage and website export

An optional `pricing` config accepts a three-letter `currency`, ISO date `as_of`, and nonnegative `input_per_million`/`output_per_million`. Recorded usage is grouped by phase and condition. Unknown interrupted or unreported usage prevents a complete cost total; flat-rate estimates do not reproduce all provider billing policies. Request and output-token caps are not enforced dollar caps.

```sh
python3 -m ordo report runs/pilot --public-output runs/pilot/public.json
```

The destination must be new. This exports `ordo-public-1` fields and does not publish them. Keep full reports and raw journals private. The Lovable/BYOK website service remains a separate implementation described in [DEPLOYMENT.md](DEPLOYMENT.md).
