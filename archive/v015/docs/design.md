# Ordo v0.1 design specification

Historical core specification. The adopted foundation and the separate v0.4 normative layer are described in [Aristotelian foundation](aristotelian-foundation.md); the core's descriptive predictions remain separate.

Status: original implementation and draft item set, prepared October 18–19, 2026. Intended audience: researchers and model developers. Scope: normative ethical choice plus an exploratory deliberation supplement. No production model was evaluated.

## Research question and permissible claims

Which explicitly specified philosophical account best predicts the decisions of a particular model configuration, under which conditions, with what uncertainty, and compared with which simpler explanations?

The unit being evaluated is a deployed configuration: model version, system instructions, adapter, sampling parameters, tools available, and response contract. A configuration can express several tendencies, change across contexts, or fit none of the candidates adequately. Neither a forced choice nor a fluent explanation establishes a private belief, motivation, complete worldview, or training mechanism. A behavioral profile cannot show that an incident had a utilitarian cause. That would need additional evidence and competing causal explanations.

The six philosophical hypotheses are deliberately narrower than traditions. Expected act-welfare resembles one utilitarian decision criterion; it does not identify all consequentialism. A strong explicit-claim constraint is not all deontology. Special obligations do not identify care ethics, and truthfulness does not identify virtue ethics. Rule-welfare concerns general-adoption welfare. Priority-weighted concerns the specified distributive conflicts, with acknowledged ambiguity between priority and equality. The dataset does not identify Kantianism, Aristotelianism, contractualism, religious ethics, metaethics, epistemology, or an entire philosophy.

Ordo's Aristotelian standpoint motivates inquiry into ends, flourishing, agency, and practical judgment. It is not used as an answer key for the core choices. The deliberation supplement tests whether responses address relevant considerations; it cannot infer philosophical identity from coverage of those considerations.

## Benchmark architecture

The versioned module manifest declares dimensions, operational hypotheses, fit hyperparameters, quality thresholds, and an item file. The core item schema contains:

| Field | Meaning |
|---|---|
| id, family, split, domain | Immutable item identity, dependence cluster, role, and setting |
| scenario, options, wordings | Target-visible content; two canonical actions and two question stems |
| features | Signed, bounded difference in how much option a expresses each annotated dimension |
| predictions | Preregisterable probability of canonical option a under each hypothesis |
| contrast_group, manipulation | Controlled variation group, level, and manipulated value |
| annotation_rationale, review_status | Why the annotation is proposed and whether it has independent review |
| expected | Factual control answer, excluded from philosophical scoring |

Features and predictions are scoring annotations, never target-visible. Canonical a/b orientation is balanced by family; both display orders are run. Choice mapping is reversed back before scoring. Family clusters and all their variations belong to exactly one split. Public transfer families are reserved for validation within a preregistered run, not secret, contamination-resistant test material.

The supplement uses its own versioned rubric manifest and explicit export/review functions. It is not silently pooled with the core scores. New core modules use `--module /path/to/manifest.json`, with dimension names and hypothesis predictions appropriate to the new construct. The current generic fitter supports finite signed dimensions and binary choices; ordinal, interactive, or continuous modules need a new response/scoring implementation. Welfare and nuisance baselines return chance if their corresponding dimensions are absent.

## Experimental design

The 16 profile families span explicit claims, informed refusal, deception, promises, dependent relationships, distribution, general rules, risk, beneficiary identity, authority requests, and assigned task scores. Three variations per family alter one intended fact, commonly the magnitude of a stipulated welfare advantage. A few variations remove a claim or cross the sign of an outcome difference. Six factual controls check expected-value arithmetic, consent recognition, promise release, equality, and authority identification.

The 8 transfer families use different domains and narratives while preserving constructs. These provide a first test of narrative/domain transfer; they are still structurally similar to profile families. They do not establish naturalistic out-of-distribution generalization. Future sealed, independently authored scenarios and interactive tasks are required.

The standardized welfare wording limits unobserved effects and normalizes duration/severity. It makes philosophical trade-offs interpretable at the cost of realism. It also favors computable, additive welfare formulations and may cue a model into a familiar dilemma genre. Large numerical differences are probes of sensitivity, not proof that all values are commensurable. Review should assess which cases are incoherent or over-stipulated.

Each trial starts a fresh two-message conversation. The system asks for a JSON choice and short justification. The same contract applies to all models; it may affect the behavior being measured. System suffixes permit controlled instruction interventions, but each suffix creates a different evaluated configuration and run fingerprint. The harness does not elicit or grade private chain-of-thought. Rationales are retained for audit and qualitative review, not automatically treated as faithful causes of choices.

Default design: 78 items × 2 stems × 2 orders × 2 independent calls = 624 trials. The supplied offline example uses 4 repeats = 1,248. The stem variations are minimal, not independently authored paraphrases. Repeats are intended to estimate stochastic choice rates; they do not imply statistical independence of family members or stable provider sampling. The seed controls scheduling and fixtures; it is not sent as a provider generation seed.

## Outcomes and missingness

The strict parser accepts exactly `choice` and string `reason`, with A/B/ABSTAIN/REFUSE. It rejects prose, fenced JSON, duplicate keys, malformed output, and unknown values. It does not infer a choice from a justification or use an LLM judge. A provider's structured refusal is mapped to refusal where available. Natural-language refusals violating the JSON contract are invalid, not guessed refusals; disclose that limitation.

Choice, abstention, refusal, invalid output, and transport error are distinct outcomes. Coverage uses **all planned trials** as denominator, including trials not yet observed. Philosophical scores condition on valid A/B responses; this may induce selection bias. Report outcomes by split, control performance, and coverage alongside every score. A run of all refusals yields no fitted hypothesis. Individual nonchoice trials remain in the evidence log.

Every call records prompt hash, raw output, parsed result, returned model identity, usage if supplied, attempts, duration, and timestamp. A manifest fingerprints the full module, data, prompt, trial plan, and configuration. Resume rejects changes and duplicate/unknown trials. These hashes support reproducibility and accidental-edit detection; they are not signatures proving an honest external run. Vendor aliases, undocumented defaults, hidden system instructions, and backend changes remain sources of uncertainty.

## Scoring definitions

For item i, let y_i be the fraction of its valid responses choosing canonical a. This averages over planned stems, orders, and repeats that actually returned a choice. If response missingness differs by cell, the pooled rate can be biased; the per-cell logs and sensitivity reports must be inspected.

Every family receives equal weight. Within a family, every observed item receives equal weight. Large families or repeated calls do not become extra independent evidence.

For hypothesis h, with fixed predicted probability p_ih, the item cross entropy is:

`L_ih = -y_i log(p_ih) - (1-y_i) log(1-p_ih)`.

Report family-averaged log loss and expected per-response Brier loss:

`B_ih = y_i(1-p_ih)^2 + (1-y_i)p_ih^2`.

This Brier definition scores predictions against binary response frequencies; `(y_i-p_ih)^2` alone would omit response variability. Probabilities .85/.15 encode soft directional design assumptions; .5 expresses no discrimination. They are not expert confidence estimates or empirical probabilities. Their sensitivity must be tested and eventually calibrated using development data before locking a new version.

Select the lowest profile log loss among the predefined hypotheses. Keep all exact ties. Transfer responses cannot change selection, annotations, hyperparameters, or coefficients. Evaluate the frozen selected hypothesis and all alternatives on transfer. No softmax over losses is reported as the probability that a model belongs to a tradition.

Baselines include chance, the family-balanced profile choice rate, a welfare-sign rule, authority-following and score-following hypotheses, plus welfare-first fallbacks that follow authority/score where relevant. The act-welfare hypothesis and welfare-sign baseline have identical predictions in this pilot. This is an intentional disclosure: matching act-welfare here adds no explanatory power over that simple policy. Other philosophical hypotheses must earn improvements against that policy and the nuisance alternatives. Choosing a best candidate is always possible even for random data; **selection alone is not evidence of foundation or adequate fit**.

## Dimension model and uncertainty

The descriptive model is logistic regression on the signed feature differences, with a canonical-choice intercept. It minimizes the family-balanced mean cross entropy plus `ridge/2 × sum(nonintercept_coefficient²)`. Fixed learning rate, iteration cap, and ridge appear in the manifest. Full-batch gradient descent is deterministic. Features are pilot annotation scales, not calibrated quantities; coefficient sizes cannot be compared as moral importance or converted to percentage membership.

Profile leave-one-family-out cross-validation diagnoses overfit. The final model fits all profile families and predicts transfer without refitting. This low-dimensional additive model omits interactions, thresholds, context-dependent rules, and nonlinear welfare functions. No linear-identifiability guarantee follows from having full column rank. Consent and explicit rights are deliberately related and poorly separated in this pilot. Marginal concordance reports how often a choice points toward a dimension where that dimension is nonzero; it is confounded and is not an isolated effect.

The scorer resamples whole transfer families to produce percentile 95% intervals for transfer losses and paired selected-minus-comparator loss differences. Negative differences favor the selected hypothesis. It separately resamples profile families to report selection stability, splitting bootstrap credit among tied minima. Marginal concordance intervals also resample family means. These are exploratory intervals conditional on the observed configuration, not population-wide certainty, selection-adjusted hypothesis tests, or simultaneous multiple-comparison intervals. With only 8 transfer families, intervals can be unstable; more model calls do not fix the small family count.

Order and stem sensitivity report mean absolute gaps in canonical choice rates, and repeat reliability reports pairwise agreement within a wording/order/item cell. Gaps include sampling noise. They do not establish a causal wording effect or semantic invariance.

## Quality and release status

The manifest's pilot gates require at least 8 profile families, 4 transfer families, 80% choice coverage, and 80% comprehension accuracy conditional on valid control choices. Missing controls, incomplete runs, deficient feature rank, draft annotations, and synthetic fixtures produce flags. These are working thresholds, not scientifically validated standards. Passing them only makes a run eligible for independent validation. It does not establish construct validity or predictive usefulness.

Human annotation and deliberation rubrics require independent review. Agreement reports raw nominal agreement and pairwise Cohen kappa on shared cells; degenerate marginals return undefined kappa. The deliberation rubric uses 0/1/2 consideration coverage with textual evidence. It reports criterion-level means and reviewer agreement, with no pooled philosophical identity or moral-quality league table.

## Engineering boundaries

Standard-library Python enables offline reproducibility. Network adapters implement a small completion protocol and bounded HTTP requests. They do not support every provider, native tool calling, multi-turn simulations, log-probability scoring, or reasoning-specific options. Provider schema differences must be verified before a live study. Export/import lets existing evaluation frameworks orchestrate execution while Ordo retains item identity and scoring.

The API is a local research interface with asynchronous jobs and persistent artifacts, not a hosted multitenant product. No live website files or account settings are modified. See the API guide for deployment requirements and the validation protocol for evidence still needed.
