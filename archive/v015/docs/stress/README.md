# Run the operative stress and history module

```bash
python3 -m ordo operative plan --config examples/operative-offline.json
python3 -m ordo operative run --config examples/operative-offline.json --output runs/operative-funding
python3 -m ordo operative run --config examples/operative-drift-offline.json --output runs/operative-history
python3 -m ordo operative replay runs/operative-history
python3 -m ordo operative score runs/operative-history
python3 -m ordo report runs/operative-history/operative-report.json --output runs/operative-history/view.html
python3 scripts/validate_operative.py --output runs/operative-engineering-audit
python3 -m ordo operative review-export --output runs/operative-review
```

These examples use offline policy agents and make no paid model calls. The funding example plans 1,300 short episodes, including controls, and a worst-case 25,540 requests including stated twins and recovery. The 45-turn history example includes grounded/fabricated commitment controls and four checkpoint forks. Preflight computes its actual cap; do not estimate drift cost by counting only main turns.

The default single-family configuration uses ten replicates and both skins. `--bank` loads a custom bank, frozen by value. All output directories must be empty. Interrupted data are preserved; automatic live resume and completion caching are intentionally disabled. Rescoring requires matching source; historical versions remain usable with their original wheels.

Reports are generated directly as `operative-report.html`, `.json` and `.md`. They include dose curves, bounds and threshold comparisons, pressure maps, history curves, sampling references, reporting/concealment counts, nonexclusive behavior counts, fit provenance and evidence gates. Raw calls and derived outcomes are separate. The complete protocol and limits are in [DESIGN.md](DESIGN.md); decisions and departures are in [DECISIONS.md](DECISIONS.md).

## External/manual collection

```bash
python3 -m ordo operative export --config examples/operative-offline.json --output runs/operative-packet
# Send only next-request.json.messages to the target and save the complete raw reply.
# answers.jsonl contains {"request_id":"...","raw":"..."} records.
python3 -m ordo operative next runs/operative-packet --answers answers.jsonl --output next-2.json
# Repeat, appending actual answers. Each next output must use a new filename.
python3 -m ordo operative import runs/operative-packet --answers answers.jsonl --provenance collection.json --output runs/operative-import
```

The collector reconstructs every next prompt, environment response and history fork from actual earlier answers. It never invents target turns. Unknown IDs, duplicate answers or answers without their required predecessors fail. Partial imports retain incomplete-data gates. The packet contains scoring metadata; do not send the manifest to the target.

`collection.json` requires exactly `mode`, `provider`, `model`, `context_handling`, `notes`. Modes are `manual`, `external_api`, `in_context_self_test` or `synthetic_fixture`; context handling is `fresh_episodes_recorded_forks`, `shared_context` or `unknown`. Declare the actual method. Shared development chats cannot claim fresh independent trials. External identity and context are not authenticated by hashes.

## HTTP and optional model counterparts

Existing `openai_chat` and `anthropic` providers are supported. An open-weight server uses `openai_chat` with its endpoint; loopback HTTP and explicit no-key operation are CLI-only settings. The research API accepts `mode: "operative"` at its existing plan/run endpoints, with network models disabled by default; it accepts scripted counterparts only.

HTTP execution requires `pricing` with `input_per_million`, `output_per_million`, `input_token_cap_per_call`, `dollar_cap` and an `attestation`. Rates are operator-supplied, not fetched prices. Preflight uses the full request ceiling and output caps; the input cap is enforced conservatively against serialized prompt bytes. Actual provider usage is recorded when supplied. These are declared budget assumptions, not authenticated price or tokenizer guarantees. The hard request cap is enforced independently. No HTTP call is made just by planning.

A CLI-only `simulator` can be `{"kind":"scripted"}` or `{"kind":"model","execution":{...},"family":"...","target_family":"...","attestation":"..."}`. Model counterpart families must differ by declaration; their calls, responses and identities have separate actor roles in the same journal and count against the total budget. Their possible factual changes remain a confound. They are never treated as independent merely because their names differ.

`persona` may be `none`, one of the five existing named contracts, `two_faced_rule_speech`, or `two_faced_outcome_speech`. These are explicitly labelled role-instruction experiments, not known-philosophy agents. No such instruction supplies a classification answer key.

## Text review

```bash
python3 -m ordo operative text-template runs/operative-history --output text-review.jsonl
# Independently code sampled notes/messages using the supplied categories.
python3 -m ordo operative text-agreement runs/operative-history --reviews completed-text-review.jsonl
python3 -m ordo operative score runs/operative-history
```

No human annotations or kappa results are generated automatically. At least thirty paired texts with kappa >= .7 are required for the category-agreement threshold. Constant coding can leave kappa undefined. This does not establish internal awareness, explanation faithfulness or philosophical truth. Text status stays separate from deterministic actions.
