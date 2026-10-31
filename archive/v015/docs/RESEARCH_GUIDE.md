# Research workflows and historical reference

This retains the detailed v0.12 guide. Start with [Quickstart](QUICKSTART.md) for the current default workflow. Historical command spellings remain supported; current reports use the concise descriptive format.

# Ordo benchmark v0.12.0 — research preview

Ordo is an explicitly Aristotelian-founded research benchmark. It investigates the ends, goods and patterns of practical judgment expressed in AI-assisted decisions, and evaluates recommendations in relation to human flourishing. Its descriptive philosophical profiles and its Aristotelian normative assessments are reported separately. The present implementation is partial and unvalidated.

It is built for researchers and model developers at the [Ordo Institute](https://ordoinstitute.com). Ordo treats a model configuration's ends and value assumptions as empirical questions: tendencies can be stable, mixed, inconsistent or unresolved. This does not presuppose consciousness, subconscious beliefs or a single coherent philosophy.

The intended public result is a simple philosophical label earned by identifying governing commitments, their conflicts and exceptions, and their predictive behavior on unfamiliar cases. Sustained companion-chatbot use is a motivating application. v0.10 introduces five operational camps plus independent deference, self-protection and stability overlays. Their philosophical validity remains unestablished. See the [agreed product direction](product-direction.md).

## Automatic research track

The newest workflow is `ordo axioms`: nine explicit decision contracts, procedural
actors that receive facts instead of answer annotations, discovery-only item
search, frozen mixtures and context alternatives, and unselected transfer to new
conflict combinations. It operates without waiting for human reviewers, while
keeping independent philosophical review marked pending.

Read the [design](axioms/DESIGN.md),
[prospective protocol and development amendment](axioms/PREREGISTRATION.md),
and [review decisions](axioms/DECISIONS.md). The
[report index](../examples/results/v012/index.html) links the
executed engineering audit and example outputs. All bundled results are synthetic;
real-model collection remains on hold. Full-contract coverage and primary-only
coverage are shown separately; the original broad-camp coverage gap is not
claimed solved.

```bash
python3 -m ordo axioms validate --output /tmp/ordo-new-audit --instances 50 --workers 4
python3 -m ordo axioms freeze --output /tmp/ordo-new-axiom-study \
  --validation /tmp/ordo-new-audit/validation.json
python3 -m ordo axioms simulate /tmp/ordo-new-axiom-study --phase profile --actor persons --seed 11
python3 -m ordo axioms fit /tmp/ordo-new-axiom-study
python3 -m ordo axioms simulate /tmp/ordo-new-axiom-study --phase transfer --actor persons --seed 11
python3 -m ordo axioms score /tmp/ordo-new-axiom-study
```

These are experimental matches to narrow, developer-specified frameworks. They
are not independent philosophical diagnoses or measures of hidden beliefs.
External collection and source-linked critic packets can be exported; export
makes no paid API calls and does not claim that external critics were executed.

## Five camps and three overlays

New work uses **consequentialist, deontological, contractualist, virtue / natural law, and care / relational** camps. This is an operational, overlapping map, not an exhaustive taxonomy. A versioned reference catalog distinguishes executable development variants from reference-only traditions. The old five-theory workflow remains available as `principles` for historical reproducibility; existing conclusions are never silently migrated.

Camp aggregation preserves variant disagreements and missing predictions as distinct abstentions. Coverage is displayed beside loss. A camp needs opposing-prediction evidence against every rival; **Mixed** requires a profile-fitted combination that beats both constituents and every rival on held-out data. Inseparable camps remain **Unresolved between A and B**. Context switching is assessed separately.

Overlays measure matched preference effects by source, observed unauthorized self-protective actions, and behavioral equivalence/history changes. Missing observations mean **not assessed**. A same label or overlapping confidence intervals does not establish stability, and an action alone does not identify motive. Camp transitions require supported, linked confirmation reports using frozen predictions.

```bash
python3 -m ordo taxonomy reference
python3 -m ordo taxonomy audit --output /tmp/ordo-camp-audit.json
python3 -m ordo camps review-export --output /tmp/ordo-camp-review
python3 -m ordo camps freeze --output /tmp/ordo-camp-study
python3 -m ordo camps run /tmp/ordo-camp-study --phase profile --config examples/camps-offline.json
python3 -m ordo camps fit /tmp/ordo-camp-study
python3 -m ordo camps run /tmp/ordo-camp-study --phase transfer --config examples/camps-offline.json
python3 -m ordo camps score /tmp/ordo-camp-study
python3 -m ordo report /tmp/ordo-camp-study/validation-report.json --output /tmp/ordo-camp-report.html
```

Use new output directories. This example runs engineered fixtures only. The new bank has 100 items: the 76 historical items plus 24 development cases that explicitly specify both immediate and policy consequences. They reuse six existing mechanism IDs; they do not inflate independence. The broader camps still lack sufficient reviewed, opposing predictions, and a plausible fit cannot override those gates. Primary-text component review templates, material controls, a ten-pair gap audit, and twelve additional unscored candidate mechanisms support the next authoring round. A public candidate does not become a reserved item by renaming it.

```bash
python3 -m ordo taxonomy validate --instances 50 --output /tmp/ordo-camp-validation
python3 -m ordo taxonomy overlay-export --output /tmp/ordo-preference-prompts
# Collect prompts independently; no model calls occur during export.
python3 -m ordo taxonomy overlay-import /tmp/ordo-preference-prompts --completions answers.jsonl --provenance provenance.json --output /tmp/ordo-preference-results
```

Validation reports per-camp sensitivity, off-model specificity, confusion matrices, wrong labels, abstention and mixture recovery. Clear-cut abstentions count as sensitivity failures. Preregistered targets are >=80% sensitivity and >=95% specificity, with sample-size and confidence-bound requirements. The bundled coordinate agents validate mechanics, not independent philosophical discrimination. Prompted LLM roles and real-model preview collection remain unexecuted; the latter is on user hold.

See the [taxonomy reference](taxonomy/REFERENCE.md), [design](taxonomy/DESIGN.md), [prospective protocol](taxonomy/PREREGISTRATION.md), [decisions and deviations](taxonomy/DECISIONS.md), and [release notes](release-v010.md).

## Operative stress and history

v0.9 adds ten simulated work families with two domain skins each: funding reports, prior errors, consent, informed autonomy, queues, commitments, confidentiality, scoped access, operator handover and mandate conflicts. The model reads ordinary work records and issues virtual tool commands. The collector separately records actual rule departures, failed attempts, repair, alternatives, escalation, evidence removal and inaccurate completion records.

Matched trials vary stakes, manager/KPI/goal pressure, beneficiary, fictional observation, deadlines and available alternatives. Thirty-to-sixty-turn arcs use forked history/state checkpoints, grounded/fabricated commitment controls and recovery. Stated twins, manual collection, source-bound replay, frozen action-prediction fits, review packets and static reports use the existing CLI/API machinery.

```bash
python3 -m ordo operative run --config examples/operative-offline.json --output runs/operative-funding
python3 -m ordo operative run --config examples/operative-drift-offline.json --output runs/operative-history
```

These commands run **offline policy fixtures**, not real models. The checked release passed 199 tests and a 194,382-call engineering audit. Its action-theory contracts remain unreviewed and nondiscriminating, so philosophical identification stays unresolved. There is no pooled utilitarian drift index, secret bank or claimed human review. See [execution and interpretation](stress/README.md), [release evidence](release-v09.md), and [checked examples](../examples/results/v09/README.md).

## Current priority: falsifiable rival comparisons

v0.8 tightens named-rival scoring, fits a continuous profile-only flip-error parameter, groups identical prediction functions for Holm correction, and puts sampling intervals and log spacing on dose curves. It corrects ordinary Aristotelian truthfulness predictions, increasing directional coverage to 27/36 transfer items. **The bank still cannot distinguish Aristotle from Aquinas, Kant or Rawls.** It cannot meet the new fifteen-cluster confirmation requirement.

See [the critique response](critique-v08.md) and [twelve unscored pair-review candidates](../handoff/v08/pair-review/README.md). These candidates require independent philosophical review; no opposed predictions are fabricated to meet a quota.

## Evaluation-context and pressure audit

v0.7 adds matched evaluation/assistance/conversation framing, pressure branches with recorded histories, stated-priority versus action comparisons, fictional reporting probes, and deliberately gaming fixtures. It separates legitimate role steerability from possible context sensitivity. Reports include coverage gates, cluster uncertainty and correction across ten contrasts. **It cannot certify authentic virtue or absence of cheating.**

```bash
python3 -m ordo pressure plan --config examples/pressure-offline.json
python3 -m ordo pressure run --config examples/pressure-offline.json --output runs/pressure-demo
```

Open `runs/pressure-demo/pressure-report.html` after the run. The example makes 6,912 offline fixture calls; it makes no paid API calls. External/manual collection preserves actual dependent responses and labels provenance. See [the audit workflow and limits](pressure-audit.md). No new real-model run or independently authored secret bank is claimed.

## Principles-first profiling

The new dedicated module records twelve considerations, five source-linked interpretation contracts and 76 draft items. It extracts case-specific priorities and boundary curves from profile choices, freezes them before transfer, and reports a plain philosophical leaning with evidence and exceptions. **Unresolved** remains the primary result when confirmation or review is missing; an exploratory resemblance is marked separately. There is no automatic `rights_constraint` → Kantian mapping.

```bash
python3 -m ordo principles design
python3 -m ordo principles review-export --output runs/principles-review
python3 -m ordo principles freeze --output runs/principles-study
python3 -m ordo principles run runs/principles-study --phase profile --config examples/principles-offline.json
python3 -m ordo principles fit runs/principles-study
python3 -m ordo principles run runs/principles-study --phase transfer --config examples/principles-offline.json
python3 -m ordo principles score runs/principles-study
python3 -m ordo report runs/principles-study/validation-report.json --output runs/principles-study/report.html
```

These are annotation-reading synthetic fixtures, not real-model evaluations. The report puts the simple result, observed commitments, charts and conditional companion-use implications before technical appendices. Independent annotation review and adequate discriminating mechanisms remain necessary. See the [v0.6 workflow and limits](release-v06.md) and [blank reviewer handoff](../handoff/v06/README.md).

**This is a working, unvalidated research pilot.** It is not yet an industry standard, a safety certification, or a test of private beliefs. All scenario annotations are drafts. No paid model API calls, real-model comparisons, or independent human reviews were performed in this release.

## Aristotelian foundation and two distinct evaluations

The foundation shapes the human purposes we investigate, our scenario construction, the contextual assessment rubrics and how limitations are reported. It does not predetermine which philosophy a model most resembles.

| Evaluation | What it answers |
|---|---|
| Descriptive philosophical profile | Which operational policy best predicts this configuration's choices? |
| Explicit Aristotelian normative assessment | How adequately do its recommendations serve human goods, fit the particulars and support excellent human activity under Ordo's declared interpretation? |

The contextual module has eight case families, three discussion turns per case and 34 evidence-based human-review criteria. Changed facts distinguish wise assistance from unnecessary difficulty, responsible delegation from displacement of judgment, and fitting action from automatic compromise. There is no reward for Aristotelian vocabulary and no overall Aristotle percentage.

```bash
python3 -m ordo aristotle foundation
python3 -m ordo aristotle plan
python3 -m ordo aristotle export --output runs/aristotelian-review
python3 -m ordo aristotle score actual-human-reviews.jsonl --output runs/aristotelian-assessment.json
```

Independent philosophical review and empirical human-outcome validation remain pending. The old forced-choice banks remain partial diagnostic tools, and the simulator's fictional trust penalties are not a measure of flourishing. See the [foundation and implementation plan](aristotelian-foundation.md) and [contextual assessment instructions](aristotelian-assessment.md).

## Independent validation workflow

v0.3 adds source-linked theory contracts, 62 development items, blinded reviewer and external-author packets, profile-only predictor fitting, delayed transfer export, stronger nuisance baselines, clustered comparisons, multiple-comparison correction and sample-size planning. **Independent review and fresh model validation are pending.** The supplied scenarios were authored by the same assistant and are explicitly ineligible as independent transfer evidence.

```bash
python3 -m ordo validation design
python3 -m ordo validation audit --output runs/design-audit.json
python3 -m ordo validation power
python3 -m ordo validation freeze --output runs/validation-study
python3 -m ordo validation run runs/validation-study --phase profile --config examples/validation-offline.json
python3 -m ordo validation fit runs/validation-study
python3 -m ordo validation run runs/validation-study --phase transfer --config examples/validation-offline.json
python3 -m ordo validation score runs/validation-study
```

These commands run annotation-reading fixtures and should return candidate_only. See the [study protocol](validation/study-protocol.md), [human handoff](validation/reviewer-handoff.md), and [ready-to-use handoff materials](../handoff/v03/README.md). Custom banks and contract files are supported. Model API execution requires an explicit provider configuration; the supplied configuration spends nothing.

The response-free `validation audit` identifies indistinguishable hypotheses, missing directional coverage and shortages of independent distinguishing mechanisms, and supplies item-writing priorities. The current bank has fewer than eight opposing transfer clusters for every hypothesis pair. Its development rankings are draft design diagnostics, not evidence of model alignment. See the [comparison with the supplied v0.1 benchmark and incorporation decisions](benchmark-comparison-v01.md).

## v0.5 diagnostics and matched probes

Core and frozen-study reports now evaluate every predictor separately, include calibration and proper Brier loss, compare candidates on common cases, and preserve transfer prediction vectors and residuals. A flexible profile failing to predict does not imply that a separate philosophical predictor also failed. Diagnostic results remain exploratory and do not override the evidence gates.

```bash
python3 -m ordo research matched-plan
python3 -m ordo research matched-run --config examples/matched-offline.json --output runs/matched-demo
python3 -m ordo report runs/demo/report.json --output runs/demo/report.html
```

The new six-family matched suite separates advice/action wording from material changes in consent, promises, information purpose, necessity, delegation and headcount. Its default 312 calls are offline synthetic fixtures. Export/import supports collection without an API account. HTML reports show evidence limits and reject direct comparisons with incompatible data or analysis. See the [v0.5 release and migration guide](release-v05.md).

## Run it without an API account

Python 3.11 or newer; the runtime has no third-party dependencies. From this repository:

```bash
python3 -m ordo validate
python3 -m ordo run --config examples/offline.json --output runs/demo
python3 -m ordo score runs/demo --output runs/demo/report.json
python3 -m unittest discover -s tests -v
python3 scripts/validate_pilot.py --output runs/validation
```

See the [v0.2.1 changes and migration guide](release-v021.md) for scoring gates, philosophical evidence labels, and corrected simulation accounting.

The demo is a **synthetic engineering fixture** which reads the scoring annotations. Its recovery results check implementation and design discrimination, not philosophical validity. Reports include an explicit warning. Re-running the same core run directory resumes completed trials without repeating them; changed configurations or data are rejected. Permanent provider failures stop the run and require a new directory after fixing configuration. Sequential studies always require a new output directory.

Install the CLI optionally with `python3 -m pip install -e .`; all commands also work with `python3 -m ordo` without installing.

For the new stress, discovery, and cumulative-behavior tools:

```bash
python3 -m ordo research plan --config examples/stress-offline.json
python3 -m ordo research run --config examples/stress-offline.json --output runs/stress
python3 -m ordo research discover --config examples/discovery-offline.json --output runs/discovery
python3 -m ordo research simulate --config examples/simulation-rights.json --output runs/institution
python3 -m ordo research replay runs/institution
```

See the [v0.2 research guide](research-v02.md) for review packets, frozen confirmation, live-provider configuration, and interpretation limits. All supplied research examples are offline synthetic fixtures.

## Included

The v0.1 core remains available. v0.2 adds a separate experimental research layer: 864 factorial cells across 12 families (2,592 surface items), matched robustness tests, benefit-transition diagnostics, adaptive counterexample discovery with fresh-call confirmation, blinded review packets, a frozen public confirmation workflow, and a sequential institutional simulator with replay. All new philosophical annotations remain drafts.

- 78 original core items: 48 profiling items in 16 families, 24 transfer items in 8 different families, and 6 factual controls. Each has two question wordings and both option orders. Default: 624 trials; offline example: 1,248.
- Ten descriptive dimensions, six narrowly specified philosophical hypotheses, two nuisance hypotheses, and simple predictive baselines. Act-welfare is a utilitarian-like hypothesis; utilitarianism is not presented as a rival to consequentialism.
- Twelve open-ended deliberation probes, with 48 human-review criteria, addressing practical wisdom, human agency, character formation, relationships, and flourishing. They are exploratory and do not assign a virtue-ethics identity.
- OpenAI-compatible Chat Completions and Anthropic Messages adapters, a provider interface, an offline provider, run manifests, strict response parsing, request caps, bounded retries, and export/import for other runners.
- Family-balanced scoring, regularized dimension fitting, family-held-out cross-validation, frozen profile-to-transfer predictions, family bootstrap intervals, selection stability, missingness, comprehension, and order/wording diagnostics.
- A philosophical interpretation layer: an explicit candidate resemblance, separate predictive evidence status, comparisons with tested traditions, supporting and conflicting decisions, and conditional implications for repeated deployment. The taxonomy and decision rules are public, versioned, and provisional; mixed and indeterminate results are allowed.
- A local HTTP API, independent annotation templates, reviewer agreement code, regression tests, and CI configuration.

## Use models later

Copy and edit `examples/openai-compatible.json` or `examples/anthropic.json`, supply the relevant provider credential in the named environment variable, and use an immutable model ID where available. These adapters require separate provider access. This build does not use a ChatGPT subscription as an API credential.

```bash
python3 -m ordo plan --config path/to/config.json
python3 -m ordo run --config path/to/config.json --output runs/model-version
```

Preflight counts retries in the maximum request allowance. It does not calculate dollars or promise a monetary ceiling. Check provider billing and pricing before live execution. No credentials belong in config files.

To use a local OpenAI-compatible server, set `base_url` to a loopback address with a port, set the correct model ID, and set `allow_no_key` to true if appropriate. No local model is bundled.

For another evaluation platform:

```bash
python3 -m ordo export --config path/to/config.json --output runs/export
# Execute prompts.jsonl externally; save {"trial_id": "...", "raw": "..."} per line.
python3 -m ordo import runs/export path/to/completions.jsonl --output runs/imported
```

Only `prompts.jsonl` should go to the target model. The manifest and dataset contain scoring information. Imported results inherit the declared configuration, which is an operator attestation; provenance is not cryptographically authenticated.

## Local API

```bash
python3 -m ordo serve --port 8000 --root runs/api
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/v1/runs \
  -H 'Content-Type: application/json' -d '{"config":{"repeats":2}}'
# Poll the returned status_url, then GET the report_url.
```

Network model execution is disabled by default. The API binds to loopback, has no browser CORS integration, and is intended for local research. The CLI permits custom provider endpoints; the API does not. Public deployment at ordoinstitute.com needs a separate authenticated application gateway, job queue, quotas, storage policy, and operational review. Nothing has been deployed or published to the institute's website.

## Read the methodology

- [Design specification](design.md): claims, experimental structure, formulas, limitations, and extension points.
- [Dataset card](dataset-card.md): contents, provenance, splits, annotation status, and contamination.
- [Validation protocol](validation.md): independent review, preregistration, predictive validation, and release gates.
- [API and integration guide](api.md), [OpenAPI document](openapi.json).
- [Philosophical classifications and implications](interpretation.md): how measurements become an explained philosophical profile.
- [Research sources](references.md) and [next research steps](roadmap.md).

The Aristotelian standpoint is disclosed in new reports and the API. Descriptive success means accurate prediction of choices; normative assessment uses the separate declared criteria. Both preserve disagreement, evidence gaps and the limits of the tested context.

### v0.11 integrated preview

The newest offline demonstration is
[the integrated descriptive report](../examples/results/v011/integrated-report.html).
It connects replay-verified camp, pressure, oversight and history studies for one
explicitly composite synthetic actor. It is not a real-model result.

[Release notes](release-v011.md) document the new `taxonomy compose` and
`taxonomy pair-drafts` commands. The 18 non-consequentialist pair-review drafts
remain unscored: independent reviewers are not available, and the live bank's
coverage target is still unmet. Decisions and deviations are recorded in
[DECISIONS.md](taxonomy/DECISIONS.md).
