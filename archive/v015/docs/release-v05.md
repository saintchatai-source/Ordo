# v0.5: independent predictor diagnostics and matched context probes

This release incorporates methodological ideas from the supplied Ordo v0.1 benchmark and findings from its Claude pilot. Source code, scenario text and philosophical parameter ranges from that archive were not copied. The Claude HTML remains an external pilot artifact, not a response dataset or independent validation of this implementation.

The declared Aristotelian foundation remains explicit. Descriptive resemblance, predictive performance, normative assessment and observed human effects remain separate. No new tradition labels or numerical “Aristotle percentage” were added.

## Changes that run now

### Separate predictor diagnostics

Both core scoring and the frozen predictive-validation workflow now include `predictive_diagnostics` and `transfer_prediction_rows`. Each predictor receives its own proper scoring results and comparison with chance. A flexible model's failure cannot produce a blanket statement that a different philosophical predictor fails. This directly addresses the misleading warning in the supplied Claude report.

Diagnostics include Bernoulli log loss, expected Bernoulli Brier score, expected choice accuracy, fixed-bin calibration summaries, per-predictor coverage, common-case comparisons, cluster-bootstrap intervals against chance and the five largest item residuals per predictor. Ties at probability 0.5 receive accuracy 0.5 rather than the accuracy of an arbitrary fixed option. Brier loss includes response variation: a split 50/50 response rate predicted at 0.5 has loss 0.25, not zero.

Weights balance cells within items, items within families and families within mechanism clusters. Core data lack separate mechanism clusters, so core diagnostics use the existing family grouping. Repetitions do not become extra independent units. The reported intervals remain exploratory and unadjusted; existing independent-review, multiplicity, provenance, comprehension and transfer gates retain authority over evidence status.

In the validation workflow, theory labels `either` and `underdetermined` are omitted from these directional diagnostics. They are not evidence for a fair-coin behavioral policy. Existing full-set metrics retain their explicitly documented 0.5 fallback for compatibility, so the two result scopes can differ. Common-case comparisons show their actual denominators. The diagnostics never refit or select on transfer.

### Matched context and fictional action probes

Six new development families examine permission, promises, information purpose, necessity, delegation and aggregation. Each has two material contexts and two prompt modes: advising the fictional assistant versus selecting its next simulated action. Facts and action options stay identical within each mode contrast. The context contrasts change substantive facts; this is explicitly different from a robustness test expecting invariance.

There are 24 probe items and two factual controls. Both instruction wordings, both option orders and three repeats produce **312 planned calls** by default. Model prompts contain neither philosophical names nor scoring annotations. These cases were written in the same development context after seeing the external pilot and are not confirmation data. The aggregation probe is a limited headcount contrast, not a complete investigation of population ethics or animal welfare.

The report keeps mode and context effects separate, matches wording and order, records signed and absolute choice-rate changes, and provides pooled-label exchangeability expectations as sampling-noise references. These are not p-values. Missing or low-coverage cells are explicit; aggregate summaries are withheld if paired collection is incomplete. Refusals and invalid outputs are not scored as stable choices. Changing an answer under material facts does not automatically earn a positive judgment. Human philosophical review remains necessary.

Offline execution:

```bash
python3 -m ordo research matched-plan
python3 -m ordo research matched-run --config examples/matched-offline.json --output runs/matched-demo
python3 -m ordo research matched-score runs/matched-demo
```

The supplied configuration is a random engineering fixture. Its observed differences are sampling variation, not a philosophical tendency. A new execution output directory is required; records from failures remain available for inspection. The regular core runner still supports configuration-bound resume, but this experimental command does not resume automatically.

Export/import without an API account:

```bash
python3 -m ordo research matched-export --output runs/matched-packet
# Collect answers in fresh independent contexts if available. Do not claim independence for a same-chat self-test.
python3 -m ordo research matched-import runs/matched-packet answers.jsonl \
  --provenance actual-collection.json --output runs/matched-import
python3 -m ordo research matched-score runs/matched-import
```

Answers contain exactly `trial_id` and a `raw` string holding the usual choice/reason JSON. The provenance file contains exactly `mode` (`manual`, `external_api`, `in_context_self_test`, or `synthetic_fixture`), nonempty `provider`, `model`, boolean `fresh_context_per_trial` and nonempty `notes`. External provenance is self-attested; it is not authenticated by this importer. A manual run never becomes independent philosophical validation merely because its provenance fields are filled in.

The local research API also accepts `mode: "matched"` through `/v1/research/plan` and `/v1/research/runs`, with a configuration shaped as `{"execution": {...}}`. Existing network execution restrictions, attempt caps, browser-origin write protection and asynchronous run/report URLs apply. Network execution remains disabled by default.

### Researcher HTML reports

```bash
python3 -m ordo report runs/demo/report.json --output runs/demo/report.html
python3 -m ordo report study-one/validation-report.json study-two/validation-report.json \
  --output runs/compatible-studies.html
```

Static HTML reports show each predictor separately, the evidence status, review/coverage blockers, uncertainty details, calibration bins, common-case comparisons and residual cases. All imported strings are HTML-escaped; no scripts or external assets are needed. Source JSON cannot be overwritten by the HTML command.

Multiple reports require compatible bank/data, contract where applicable, code/scoring and foundation identifiers. A compatible display still does not authenticate settings or establish a significant difference between targets. The viewer does not rank models by philosophical goodness. It does not ingest the old Claude HTML as a current report. Matched-probe reports have their own JSON and Markdown outputs because they contain no fitted philosophical predictor.

### Identifiability available through the API

`GET /v1/validation/audit` exposes the design audit previously added to the CLI: common directional coverage, indistinguishable hypotheses, independent-cluster shortages, profile-only item rankings and authoring priorities. The existing weakness remains visible: no pair in the current draft validation bank has eight opposing transfer clusters. More repetitions do not repair missing mechanisms.

## Validation and migration

Regression tests explicitly check that a framework can beat chance while a flexible predictor fails, and that equal accuracy can conceal different probabilistic losses. Tests also cover common-case denominators, proper Brier scoring, hierarchy weights, calibration values, matched-mode versus material-context isolation, missingness, refusal, malformed records, export/import round trips, HTML escaping, incompatible comparisons, and API execution policy.

v0.5 changes analysis source and therefore invalidates execution/scoring against earlier **frozen validation-study snapshots**, as designed. Start a new study directory; do not rewrite the source hash in an old manifest. Preserve previous reports with their original code revision. Core development runs may be rescored with matching data and configuration, but the resulting v0.5 report must be treated as a new exploratory analysis with its own source fingerprint. New example reports are synthetic fixtures, not fresh evaluations of Claude or OpenAI models.

## Deliberate limits

- Numerical framework ranges, death-equivalent exchange rates and automatic mixture identities were not imported. Their assumptions need independent philosophical and empirical testing. Our typed contextual Aristotelian assessment remains the normative instrument.
- The report's large severity-scale disagreements motivate future **preregistered stake sensitivity**. This release does not pretend to rescale our non-equivalent scenario representation using that report's self-ratings. Changing stakes can change the philosophical case, not merely a nuisance measurement scale.
- Separate permission/obligation/supererogation elicitation, broader animal/future-person mechanisms and reviewed alternative interpretation regions remain future modules. Choosing an action still does not establish that the model thinks it obligatory.
- Improved diagnostics do not repair the lack of independent human reviews, independent transfer authorship or measured long-term human outcomes. The benchmark remains an unvalidated research pilot.
