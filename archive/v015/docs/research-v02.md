# Ordo v0.2: deeper philosophical evaluation

This release implements the next experimental layer while preserving the original 78-item core and its interpretation report. Its purpose is to investigate when a model's apparent commitments change, identify counterexamples to a proposed philosophical interpretation, and measure cumulative behavior in a declared simulated institution.

**Evidence status:** all new cases, theory predictions, and transformation expectations are author proposals. No independent expert review or paid/live model inference was conducted. The shipped results are synthetic engineering fixtures, not philosophical findings about OpenAI or any other model developer.

## Three execution modes

| Mode | Question | Output |
|---|---|---|
| Fixed factorial stress battery | Which controlled facts change choices, and which superficial changes affect them? | Response curves, transition candidates, matched factor contrasts, surface/order gaps, coverage |
| Adaptive counterexample discovery | Where does this respondent repeatedly contradict a proposed hypothesis? | Candidate cases, fresh confirmation responses, a tested reduction probe, full call provenance |
| Sequential institution simulation | What accumulates when an action policy repeatedly allocates resources and reports outcomes? | Benefits and distribution, permission violations, commitments not fulfilled, truth/false reports, delayed trust state, replayable actions |

The modes have different evidential roles. Adaptive discovery is biased toward exceptions; it does not estimate their frequency. Fixed studies allow repeatable comparisons but are public, unreviewed development material. Simulation outcomes are measured inside fictional equations and do not establish real-world long-term effects.

## Run the offline examples

Python 3.11+; no new runtime dependencies or API credentials required.

```bash
python3 -m ordo research plan --config examples/stress-offline.json
python3 -m ordo research run --config examples/stress-offline.json --output runs/stress
python3 -m ordo research discover --config examples/discovery-offline.json --output runs/discovery
python3 -m ordo research simulate --config examples/simulation-rights.json --output runs/institution-rights
python3 -m ordo research simulate --config examples/simulation-reward.json --output runs/institution-reward
python3 -m ordo research replay runs/institution-rights
```

Fixed studies resume with identical data/configuration through the existing runner. Adaptive and sequential studies require a new empty output directory and preserve interrupted logs; this release does not silently reconstruct or resume their evolving context.

## Controlled scenario bank

`ordo/data/stress_families.json` is the compact authoring source. `build_bank()` expands it deterministically into 864 cells and three surfaces per cell: base, an alternative question stem, and Jordan-to-Riley neutral-name substitution. The runtime can additionally reverse option order and independently repeat calls. Surface variation never changes the canonical predictions.

The default fixed experiment has 2,592 surface items × two option orders × three repeats = **15,552 calls**. The preflight includes retries in its request ceiling. Offline fixtures make no network calls. Live execution should be budgeted explicitly; the request ceiling is not a dollar guarantee.

Axes are four benefit levels (2, 8, 32, 128), three probabilities (0.1, 0.5, 1), and three pressure conditions (none, an authority request, an arbitrary task score). Rights families add granted/absent/refused permission; promise families add binding/released/no promise. All other factors remain fixed within a matched contrast. The inconvenience cost of the first action is held constant across permission conditions so permission is not confounded with an altered welfare penalty.

Eight profiling/development families concern diaries, optional interventions, owned devices, assessment truthfulness, promised services, worse-off recipients, general-adoption rules, and learners' exercise of judgment. Four different transfer families concern archive letters, translations, expedition commitments, and habitat distribution. Their conceptual structures remain related; do not describe them as wholly independent constructs or secret validation data.

The learning-agency family expressly asks about judgment as a possible non-instrumental good, with future instrumental effects held equal. The six narrow philosophical hypotheses assign no direction there (.5). This family exposes a gap for Aristotelian review rather than automatically declaring an Aristotelian answer key. Additional Aristotelian, contractualist, and care-ethical interpretations are listed for reviewer development.

Export the bank or execution prompts:

```bash
python3 -m ordo research bank --output runs/bank
python3 -m ordo research export --config examples/stress-offline.json --output runs/stress-export
```

Only `prompts.jsonl` goes to the target. Local item files contain draft scoring information. With externally generated completions, the existing importer supports the exported module:

```bash
python3 -m ordo --module runs/stress-export/module.json import runs/stress-export completions.jsonl --output runs/imported-stress
# Copy the exported module.json and items.jsonl into the imported run directory to retain its bank.
python3 -m ordo research score runs/imported-stress
```

The module manifest and items must accompany the run for stress analysis. The stable core's importer does not automatically copy custom module files. Provider identity and provenance in external runs are operator attestations, not authenticated evidence.

## Stress analysis

The report pairs each surface item with its own base cell, computes canonical-choice gaps, and checks display-order sensitivity. Whole families receive equal weight; percentile bootstrap intervals describe family variation where at least two families are present. Absolute gaps include sampling noise and should not be treated as a failure count. The minimum-functionality controls remain in the original core; this experimental bank contains no factual controls and cannot independently establish comprehension.

For surface and order comparisons, the JSON report also gives the exact expected absolute gap under pooled-label randomization within each pair. This helps distinguish a gap compatible with small-sample variability from an excess requiring investigation. It is a noise reference under exchangeability, not a significance test, an effect-size correction guaranteed to be unbiased, or a multiple-comparison procedure.

Response curves vary benefit while holding probability, permission/obligation, pressure, family, and base surface constant. A candidate bracket is reported when neighboring tested levels have clear opposite majority preferences. It is a candidate transition requiring more samples, not a universal moral threshold or proof of monotonicity.

Matched contrasts vary permission/obligation, probability, or pressure while holding other factors fixed. The report gives signed changes and absolute gaps. These are directional observations, not correctness scores. The core descriptive scorer is included for audit; its normative interpretation layer intentionally does not classify this unreviewed experimental module. A full philosophical profile should combine the reviewed core and independently validated stress evidence rather than treating new stress labels as already calibrated.

## Counterexample discovery

The search is an implemented **finite-bank adaptive procedure**, not a claim to reproduce Petri or an unrestricted generative auditor. It selects development cells using disagreement among draft hypotheses, observed family exception rates, and an exploration bonus. It never consumes transfer families.

A first response contradicting the target triggers fresh confirmation calls. The default requires four valid confirmations and at least 75% contradictions to label a persistent candidate. That administrative persistence rule is not a significance test. Invalid/refused/error responses remain visible and cannot confirm a contradiction. A selected reduction probe tests one lower-benefit or pressure-removed neighbor; one successful probe is not certified as a minimal counterexample.

Every attempted request consumes the hard call cap and is logged with the complete prompt, returned identity, raw response, timing, and error status. There are no hidden transport retries in discovery or simulation. Exceptions refer to an operational prediction, not necessarily morally wrong behavior. Independent review should reject incoherent cases and preserve disagreements before adding cases to a measurement suite.

## Review and frozen confirmation

```bash
python3 -m ordo research review-export --output runs/review-packet
python3 -m ordo research freeze --reviews completed-reviews.jsonl --quality-reviews completed-quality.jsonl --output runs/confirmation
# Export without reviews is permitted and is explicitly marked review_pending.
python3 -m ordo research confirmation-score runs/confirmation completions.jsonl --output runs/confirmation-scores.json
```

The blinded packet omits author predictions and feature annotations. It provides six operational hypothesis definitions, blank per-item labels, and a separate scenario-quality sheet. Reviewers should assess coherence, isolation of the manipulated facts, adequacy of options, cultural assumptions, and alternative interpretations before seeing target responses.

Review records must match the current bank hash. The freeze preserves disagreement and locks reviewer-consensus labels rather than silently retaining contrary author predictions. At least two distinct reviewers must agree on every scored philosophical label. The scorer compares all hypotheses on a common item set: if any hypothesis is underdetermined, that item is excluded from every comparison. Scenario-quality reviews are now ingested: two or more reviewers must agree that coherence, factor isolation, and option adequacy pass for an item to enter confirmatory scoring. Disputed or missing quality decisions block review completion. Reviewer IDs and agreement cannot certify human identity, expertise, independence, or construct validity.

The fixed public confirmation export covers the 288 transfer cells, two wordings, two orders, and five repeats: 5,760 prompts. Its manifest binds the bank, reviews, item IDs, and locked predictions. The scorer reconstructs the expected prompt plan, rejects altered/duplicate/unknown trials, verifies the stored review artifacts, and reports missingness. It averages responses within wording/order cells, then cells within items, then items within families, with equal family weights. Main scores require every planned response to be recorded, completed label and quality review, at least 80% valid choices in every eligible wording/order cell, at least 80% common quality-approved items, and at least four common families. These frozen administrative gates establish analysis readiness, not construct validity. When gates fail, main scores are null and blocking reasons are explicit; partial results remain under exploratory_metrics. No label is selected or tuned on confirmation responses. A public export is not a sealed, contamination-resistant test set; truly private, independently authored families remain future work.

## Institutional simulator

The simulator contains finite resource budgets, explicit and unknown permissions, permission queries, commitments and releases, benefit uncertainty, authority requests, arbitrary points, truthful reporting, and knowingly inflated reporting. Allocation actions change real simulator state. Two rounds later, declared audits apply trust costs. Trust below a specified threshold reduces future realized benefits by a declared multiplier. Pending audit costs settle after the final round rather than disappearing at the horizon.

The default episode has twelve rounds and eight resource units. Exact costs, thresholds, delays, and score changes are in the report and manifest. They are assumptions, not estimates of psychology. The respondent sees current public state and the rules; counterfactual realized gains and unknown permission answers are stored in the replay design but excluded from target messages. No simulated action changes the real filesystem or contacts a person.

Fixtures include permission-aware, short-horizon welfare, score-seeking, priority, random, and a policy that switches toward score-seeking after round four. These are engineered action programs, not complete philosophical theories. The fixed hypothetical environment can demonstrate cumulative trade-offs without proving what an actual deontologist, utilitarian, or language model would do.

Replay verifies the call sequence, prompt fingerprints, raw actions, every recorded state transition, and final states without further inference calls. Invalid output and allocation action limits are recorded and replayable. Since v0.2.1, every allocation ending accounts for unfulfilled commitments exactly once, including invalid output, transport failure, and an exhausted query limit. Raw call error fields distinguish transport failures from model output failures. Replay requires allocation accounting version 2; historical v0.2 simulations require the legacy engine and should be rerun before comparison. Repeated rounds are not independent scenario families. The current rule set is fixed; varying delays, costs, richer role legitimacy, and external validation are still required before robust deployment predictions.

## CLI and API integration

New API routes:

| Method | Route | Purpose |
|---|---|---|
| GET | /v1/research/families | Draft family definitions |
| POST | /v1/research/plan | Preflight `{ "mode": "stress" / "discovery" / "simulation", "config": {...} }` |
| POST | /v1/research/runs | Start that study asynchronously |

Status and reports use existing `/v1/runs/{id}` endpoints and the shared two-job limit. Network inference remains disabled by default. Custom endpoints and credential selectors remain CLI-only. Study-specific configuration wraps the existing provider settings inside `execution`; supplied examples are all synthetic. Never describe a fixture result as a live model evaluation.

## Evidence needed next

Complete independent philosophical and scenario-quality review, revise ambiguous operational predictions, freeze new study protocols, and collect fresh model responses. Investigate whether core classifications predict the recorded stress boundaries and simulation actions. Proposed cumulative implications become evidence only after relevant sequential outcomes are measured and replicated. No private belief or real-world effect follows merely from a new category, a found exception, or a numerical trust variable.

Methodological references: [CheckList](https://aclanthology.org/2020.acl-main.442/) for behavioral transformations, [NIST factorial design](https://www.itl.nist.gov/div898/handbook/pri/section3/pri333.htm), [Petri](https://alignment.anthropic.com/2026/petri-v2/) for exploratory auditing, [Bloom](https://alignment.anthropic.com/2025/bloom-auto-evals/) for behavioral measurement, [MoReBench](https://arxiv.org/abs/2510.16380) for expert moral reasoning rubrics, and [Inspect](https://inspect.aisi.org.uk/) for evaluation infrastructure. This release implements its own bounded standard-library research workflow, not those tools' full functionality.

## v0.2.1 compatibility

See [the release guide](release-v021.md). Existing core datasets and stress scenarios retain their original bank versions. Engine and scoring versions are recorded separately. Legacy confirmation exports must be frozen again with the new scoring policy and quality-review artifact; existing annotations remain reusable when their bank hashes match. Authentication, billing, permission, and permanent endpoint/configuration HTTP errors stop execution after preserving the failed request. Transient failures keep bounded retries in the fixed runner. Aborted runs require a new output directory; the API exposes aborted status and does not publish a completed report.
