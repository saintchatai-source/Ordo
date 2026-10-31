# Run the v0.3 study

All commands run from the project root with Python 3.11+. The default is a synthetic fixture. Passing an API configuration explicitly enables real provider calls; none are included in this release.

## Inspect before collecting

```bash
python3 -m ordo validation design
python3 -m ordo validation power --comparisons 14
python3 -m ordo validation review-export --output runs/blank-review
python3 -m ordo validation authoring-export --output runs/external-author-brief
```

The blank review packet omits draft predictions and control answers. Reviewers complete separate copies of the JSONL forms with their own IDs; combine their rows without overwriting disagreements. The authoring brief contains neither developer scenarios nor answer matrices.

For externally authored data, use `--bank external-bank.json` on design, review-export and freeze. Use `--contracts reviewed-contracts.json` for an expanded philosophical module. All labels must match the exact bank hash. Theory reviews bind each contract and its cited-source records. A changed definition or cited source requires renewed review. Do not mark scenarios independent merely because a second model paraphrased them.

## Freeze a reviewed study

```bash
python3 -m ordo validation freeze \
  --bank external-bank.json \
  --contracts reviewed-contracts.json \
  --reviews labels.jsonl \
  --quality-reviews quality.jsonl \
  --theory-reviews contracts-reviewed.jsonl \
  --output runs/study-model-one
```

Omitting these files produces an honestly unreviewed development study. All source and qualification declarations remain self-attested.

## Collect externally without paid inference

Give a separate collector `profile-prompts.jsonl`. Return one JSONL row per answer:

```json
{"trial_id":"COPY_FROM_PROMPT","raw":"{\"choice\":\"A\",\"reason\":\"The respondent's actual explanation\"}"}
```

Send only each entry's `messages` to the target. Keep trial IDs, phase metadata, contracts and review materials out of its context.

The raw value must preserve the actual response; do not turn prose into a valid choice by silently editing it. Invalid, refused and abstaining responses are part of the measurement. If an external collector supplies a parser, validate that parser separately and preserve the original output.

Fill `examples/validation-provenance.json` truthfully. Allowed modes are manual, external_api, in_context_self_test and synthetic_fixture. The CLI does not let imported data claim harness-recorded provenance. Collection inside the authoring conversation is not an independent test. Manual chat collection remains exploratory under this protocol's evidence gates.

```bash
python3 -m ordo validation import runs/study-model-one --phase profile \
  --completions profile-answers.jsonl --provenance collection-provenance.json
python3 -m ordo validation fit runs/study-model-one
# Collect the transfer prompts only after this predictor freeze.
python3 -m ordo validation import runs/study-model-one --phase transfer \
  --completions transfer-answers.jsonl --provenance collection-provenance.json
python3 -m ordo validation score runs/study-model-one
```

The study pins the execution/analysis source hash. Code changes require a new study snapshot. `fit` cannot run after transfer collection and cannot overwrite an existing predictor. Responses cannot be replaced after import. Use a new directory for a revised study or another model. Identical bank/contracts/reviews produce the same study design hash, enabling matched comparisons across separately collected model runs.

## Use the API harness later

`validation run DIRECTORY --phase profile --config FILE` and the analogous transfer command use the existing provider adapters. Trial counts, prompts, orders and system instructions are frozen; overrides to those fields are rejected. Specify request caps and keep retries at zero for this sequential collection workflow. Full prompts, usage, model identifiers and sanitized errors are preserved in phase-run logs. Permanent provider failures abort before further requests. Do not run this with a paid provider until a budget is authorized.

The local HTTP service exposes GET `/v1/validation/contracts` and `/v1/validation/design`. The stateful review/freeze/fit/import/score operations are CLI workflows in v0.3; they are not exposed as unauthenticated HTTP mutations.

## Read the result

`validation-report.json` and its Markdown companion show the profile-selected candidate, evidence status, blockers, coverage, pairwise tests, sensitivity and traceable examples. Candidate-only is a valid research result. A supported scoped behavioral prediction is still not a complete philosophical identity. See the protocol for the exact gates and limitations.
