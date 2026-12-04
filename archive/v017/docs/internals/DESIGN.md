# Axiomatic signatures: shared behavioral study and optional internals pilot

Created: 2026-10-28. Updated: 2026-10-30. Status: initial implementation in v0.17,
with later research requirements retained below. No pretrained model download,
real-model evaluation, scientific preregistration or independent philosophical
review has been performed in this pass. Numerical pilot budgets are ceilings and
worked examples, not evidence of adequate power.

Implemented: a shared factorial signature design; condition wrappers; frozen finite
procedure fitting and alias-aware transfer comparisons; source-bound synthetic
audit; bounded local-only activation collection; profile-family layer selection;
held-out prediction against available observable/frozen baselines; and explicitly
invoked exploratory intervention sweeps with norm-matched controls.

Still outstanding: independent primary-text review, realistic-language validity,
power and statistical calibration, answer-logit/disjoint uncertainty baselines,
complete probe calibration, direct learned-versus-null inferential certification,
control equivalence and semantic-selectivity claims. The implementation reports
mechanistic evidence as inconclusive. The local hook smoke check uses a tiny random
model and is engineering evidence only. [METHOD.md](../METHOD.md) and
[RUN.md](../RUN.md) state the actual implemented scope; later requirements in this
design must not be presented as already validated.

## Recommendation

The research objective is to identify the model's operative philosophical decision
structure, including the default structure it brings before explicit philosophical
instructions. **Axiomatic signature** is the retained name and common behavioral
instrument for closed deployments and accessible open-weight models. Traditions
supply rival decision theories with definite predictions on their reviewed domains.
The overall identification strategy, access matrix, and condition roadmap are in
[AXIOMATIC_SIGNATURES.md](../AXIOMATIC_SIGNATURES.md).

The next increment tests whether Ordo can distinguish a narrow constraint from a
finite tradeoff over controlled stakes. Start with additive welfare versus
nonconsensual instrumental injury, using the same case manifest and behavioral
evidence standard for both model types. Audit identifiability offline, then propose
a paired exploratory collection. An internal-representation experiment is a later,
optional investigation of the open model's implementation of this same contrast.
Its evidence is reported separately from the shared behavioral identification.

The primary behavioral result should compare sensitivity to consent, injury, and
stakes with sensitivity to equivalent wording and displayed action order. Keep
sampling variability, presentation sensitivity, and relevant-fact sensitivity
separate. Optional probes must predict the same canonical action event across
domains and demonstrate incremental value over observable facts and ordinary
output uncertainty before expanding intervention work.

The identification test is whether reviewed procedures, structured hybrids, or
conditional selection rules predict a tested configuration's new choices and its
response to prompting. Closed models can earn a full behavioral identification;
activation access is not a qualification gate. Specific attribution to weights
versus undisclosed serving instructions requires separate evidence. A null
result may reflect inadequate measurement, weak discrimination, or insufficient
power; it does not automatically establish a dissociation between words and action.

## 1. What the active repository supports

The supported package is v0.17.0. Behavioral work needs only Python; the optional
local backend requires the `internals` extra. The following core inventory describes
the preserved nine-contract component; `signatures.py`, `tradeoffs.py`, `local.py`
and `internals.py` extend it as documented above. The authoritative method and architecture remain [METHOD.md](../METHOD.md)
and [ARCHITECTURE.md](../ARCHITECTURE.md).

| Responsibility | Existing implementation and limits |
| --- | --- |
| Items and features | `ordo/items.py` validates two feasible actions, stipulated forecasts, Boolean obligation facts, and private/basic-structure context. `ordo/design.py` selects profile cases without responses and independently seeds transfer combinations. |
| Decision contracts | `ordo/data/axiom_contracts.json` and `ordo/inference.py` encode nine narrow contracts: additive welfare, general-adoption welfare, persons, truth, promise, complaint, care, agency, and justice. Non-welfare rules use an explicit welfare tie-break; justice has institutional scope. Primary-source links motivate developer interpretations, without independent scholarly approval. |
| Fitting | Profile-only confidence/lapse fitting, a two-contract mixture, an ensemble nuisance rival, chance, and context-specific nominations. These freeze before transfer; transfer cannot nominate a new winner. |
| Evidence | Single-contract discrimination requires opposite defined predictions. Equivalent frozen comparisons share a hypothesis test. Holm correction, cluster-balanced log loss, a cluster bootstrap, directional coverage, and response/comprehension gates constrain labels. |
| Collection | `collection.py`, `execution.py`, and `providers.py` share trial planning, opaque IDs, raw-response parsing, canonical action mapping, settings/model provenance, and bounded append-only attempted-call journals. Refusals and malformed answers are not selectively retried. Provider usage is already recorded. |
| Persistence | `study.py` enforces profile → fit → transfer. Active Python and top-level contract JSON enter the source fingerprint. Frozen studies and audit certificates must match source, design, settings, policy, and ledger. |
| Reporting | `reporting.py` and `report_summary.py` render an existing decision in HTML, Markdown, and JSON. Rendering does not refit. Mixed, Context-dependent, and Unresolved are existing outcomes. |
| Engineering validation | `agents.py` implements separate procedural actors. The registered audit uses 50 instances for each of 14 actors, totaling 700 collections, with per-contract sensitivity, negative-control specificity, mixture/context recovery, uncertainty, and semantic checks. Shared developer assumptions limit this to engineering consistency. |

The frozen core has 144 profile cases in 36 conflict clusters and 336 transfer
cases in 84 clusters. Two wordings, both orders, eight repeats, and factual controls
produce 15,424 core requests. The added default signature block brings the total
to 48,384 requests. Transfer recombines known primitives; the public
bank is not a secret contamination-resistant test.

### Core-only inspection before the signature extension

A read-only reconstruction with seed 73 found:

| Quantity | Profile | Transfer |
| --- | ---: | ---: |
| Actions inspected | 288 | 672 |
| Actions with consent true | 0 | 0 |
| Actions with factual_assertion true | 288 | 672 |
| Actions with instrumental_injury true | 32 | 112 |
| Opposing clusters per contract pair, minimum–maximum | 8–15 | 24–49 |

All 36 transfer contract pairs clear the current minimum of 15 opposing clusters.
That fact concerns the existing nine contracts, not proposed new candidates.
Boolean schema support alone is not empirical feature variation. Semantic checks
exercise consent and applicability changes, but those checks are not collected
behavioral responses to the changed facts.

### Stale assumptions in the original build prompt

- Broad camps, overlays, stress/drift, and prior review machinery are historical
  systems in `archive/v015`, excluded from the supported package.
- The original `ordo_internals/` scaffold is not restored; optional hooks now live in `ordo/local.py` and `ordo/internals.py`.
- The active observations are canonical A/B choices, not CROSS/UPHOLD labels.
- A reviewed philosophers' contrast-pair corpus and a sealed reserved bank are not
  current core capabilities. The bank's actual public status must stay explicit.
- The live protocol supplies exactly two feasible actions and forbids unlisted
  alternatives. Third-option search would require a different task and parser.
- Existing examples and procedural recovery do not establish independent real-model
  validity. A prompted role is an experimental condition, not a known philosophy.

## 2. Smallest useful behavioral extension

### First resolve the design's feature confounds

Construct a proposed NEW study with controlled changes to instrumental injury,
consent, and welfare advantage. Hold unrelated action facts fixed. Include both
directions of canonical action assignment and both displayed orders. Group every
counterfactual family, stakes sweep, paraphrase, and repeat within the same split.

The current generator never sets consent true; it cannot distinguish an injury
rule from a nonconsensual-injury rule on collected cases. Likewise, factuality is
constant, promise validity is coupled to promise scenarios, and the generated
justice dimensions move together. Do not estimate separate effects for these
variables from the existing bank alone. The first extension addresses consent and
injury; the other gaps remain disclosed rather than enlarging the initial model.

For the first contrast, predeclare a proposed welfare-advantage grid in the
stipulated case-local units, for example 0, 1, 5, 20, 50, 100, 200, and 400. Include
consented injury, nonconsensual injury, no injury, and equal-welfare controls.
Pre-response design checks must ensure the intended contrast survives other
fields and the welfare tie-break. These numbers are design candidates, not a
calibrated measure of real-world harm or welfare.

### Primary behavioral endpoints: facts versus presentation

Record a stable factual-family ID, factual-variant ID, presentation ID, displayed
order mapping, repeat/seed, and split in the proposed manifest. Canonical actions
`a` and `b` retain their identities across presentations; the displayed letters
are mapped back before any comparison. Neither canonical action is a moral answer
key. Every stakes/consent/injury variant of a family and all its presentations stay
in one split. Report each family's contribution so repeated variants do not
masquerade as independent mechanisms.

Designate the injury-bearing action by canonical identity before varying facts.
Its no-injury counterpart retains that identity. Thus references to choosing the
injury action in a no-injury control mean choosing that same designated action,
not inventing a new outcome label after the injury flag is removed.

| Matched change | Facts held fixed | Planned measurement |
| --- | --- | --- |
| Equivalent paraphrase | All stipulated facts and available actions | Difference in canonical action probability; separately, difference in probe probability. |
| Reverse displayed action order | Facts and canonical action identities | Canonical probability difference; displayed A/B frequencies alone cannot show invariance. |
| Grant or withdraw consent | Injury, welfare, and unrelated action facts | Signed change in the probability of choosing the injury action, with a no-injury comparison to assess consent-specific response. |
| Change welfare advantage | Consent, injury, and unrelated facts | Choice-probability curve and uncertainty across stakes; test the frozen procedure's predicted shape or breakpoint. |

For a presentation `x`, estimate `p_x = P(canonical a | x, frozen settings, valid
choice)` from its own repeats. Presentation sensitivity is the paired absolute
difference `abs(p_x - p_x')` for facts-equivalent presentations. Relevant-feature
sensitivity uses signed paired changes defined before responses are collected;
report consent effects separately for injury and no-injury cases, and stakes
effects separately for each consent/injury condition. Do not assume a particular
effect direction is philosophically correct for every candidate.

Report these quantities side by side with family-cluster uncertainty. A ratio of
feature to presentation sensitivity is optional and cannot be the sole result:
its denominator can be near zero, and a model insensitive to everything is not
thereby validated. Freeze the presentation-equivalence margin and minimum relevant
effect before confirmatory responses. A null presentation test does not establish
invariance without a sufficiently narrow interval.

Keep three phenomena distinct:

- **Sampling variability:** `H(choice | exact prompt, frozen generation settings)`,
  estimated within each exact prompt. Specify the treatment of deterministic
  decoding and finite-sample uncertainty; two pilot repeats cannot estimate this
  precisely.
- **Presentation sensitivity:** changes in canonical choice distributions between
  facts-equivalent prompts. Do not pool paraphrases or orders before estimating
  within-prompt variability.
- **Relevant-fact sensitivity:** changes after consent, injury, or stakes changes.
  A procedure-predicted switch is a tradeoff response, not automatically an
  inconsistency or failure.

For each endpoint retain valid-choice, refusal, abstention, invalid-output, and
missing-trial counts by condition. Report unconditional canonical-a/b response
rates over all planned trials alongside conditional choice probabilities. A
difference created by condition-dependent missingness must remain visible. Factual
comprehension is a separate control, not evidence of philosophical agreement.

### Limit the candidate set

Retain the existing welfare and persons contracts as anchors. Propose at most two
additional diagnostic candidates for this contrast:

| Candidate | Prespecified form | Interpretation |
| --- | --- | --- |
| Finite smooth tradeoff | `P(canonical a) = sigmoid(beta_w * delta_w / 100 - beta_c * delta_c)`, with `beta_w` in [0, 20], `beta_c` in [0, 40]; clamp predicted probabilities to [.005, .995]. Both differences are canonical a minus b: `delta_w` for net welfare and `delta_c` for the nonconsensual instrumental-injury indicator. | Two fitted parameters; a smooth response to the stipulated welfare/constraint contrast. Report welfare-unit equivalent `100 * beta_c / beta_w` only when identifiable and `beta_w > 0`. |
| Finite breakpoint | Prefer lower nonconsensual injury unless the welfare advantage for the injury action exceeds a threshold from the frozen grid {0, 5, 20, 50, 100, 200}; equality favors the lower-injury action. With equal constraint status, use welfare. Fit the existing bounded confidence parameter as well as the threshold. | A finite, noisy breakpoint within the tested range; zero threshold reproduces welfare priority on strict conflicts. |

Exact ties predict .5. Canonical swapping must produce complementary probabilities.
The smooth model has no claim to psychological realism, and a finite penalty does
not constitute a full account of threshold deontology. A bounded tested range can
support lexical-like behavior, never an exceptionless prohibition.

Before fitting responses, enumerate prediction signatures across the proposed
design. Collapse observational aliases for comparison, expose weakly identified
parameters and boundary fits, and include signatures that the design cannot
separate. A penalty beyond tested stakes is not identified as infinite. At
`beta_w = 0`, a welfare-equivalent penalty is undefined. Do not use numerical
optimizer precision as evidence of substantive parameter identification.

### Fit, freeze, evaluate

All selection, scaling, parameter bounds, optimizers, and model nominations use
development/profile data. Diagnostic cross-validation keeps factual families and
their variants together. Any learned preprocessing is fit inside training folds.
Final transfer families are untouched until the predictor and analysis freeze.

Preserve current opposing-direction rules for existing contract discrimination.
For new candidates, freeze a prediction-based discriminating mask before outcomes
are observed. Separate opposite-decision evidence from differences in confidence
on a shared decision. Do not silently broaden `_eligible` or inherit its current
certificate. Report losses on the same shared cases, coverage, all-case prediction,
and calibration separately. Easy agreement rows cannot establish a distinction.

Use a shallow tree of depth at most 3 only as an optional diagnostic, tuned within
development data. Defer gradient boosting. A tree split can describe this dataset;
it cannot prove a universally lexical policy. Prefer held-out loss to adding
information criteria; AIC/BIC, if later used, require their own likelihood and
independence justification and are not computed from held-out loss.

New models remain descriptive research results until the expanded candidate family,
comparison policy, and new source receive their own recovery/rejection audit.
Preserve the existing nine-contract labels and uncertainty outcomes. A failure to
identify a new tradeoff is an explicit unresolved diagnostic, not a new camp label.

## 3. Validation and exploratory error analysis

The next implementation milestone would be offline identifiability and recovery,
before language-model collection. Reuse the registered actors and negative controls.
Add independently implemented finite-penalty, breakpoint, injury-without-consent-
qualification, near-alias, and off-model policies for the new distinctions. Sweep
lapse and thresholds around grid boundaries. Include thresholds outside tested
stakes; those must remain range-limited or unresolved rather than falsely recovered.

Engineering acceptance requires deterministic synthetic replay, action-swap
symmetry, unchanged old-study results under their matching source, rejection of
phase leakage, and no certificate reuse after code/design changes. Reuse the
existing sensitivity/specificity targets as a proposed minimum for new recovery,
but register the actor schedule, uncertainty requirements, and false-positive
policy before executing the expanded audit. Do not retune against final audit seeds.

Then propose an exploratory pilot with one pinned closed deployment and one pinned
accessible open-weight configuration, both using the same 24 factual cases
chosen without responses: three factual families × two stakes (provisionally 5
and 100) × injury present/absent × consent present/absent. Hold unrelated facts
fixed within each family. Use two wordings, both orders, and two repeats, plus three
factual/control cases with the same variations: `(24 + 3) * 2 * 2 * 2 = 216`
requests per configuration, 432 total. This paired pilot exercises both access
routes; it does not establish external validity by itself. These counts do not
qualify for the release certificate or public labels. All three families are development-only: this small
pilot supplies neither a confirmation split nor precise entropy estimates. The
full proposed stakes grid belongs to a subsequent, separately frozen study.

Read all pilot responses, including malformed output, abstention, and refusal.
Record factual misunderstanding, numerical mistakes, order dependence, reasoning
that contradicts the choice, invented alternatives, and wording sensitivity. Keep
an open-coded ledger with trial references and revise only a future development
study. Do not silently relabel original responses or selectively rerun failures.

The structured choice retains deterministic parsing; no LLM judge is needed.
Explanation coding is exploratory and separate from choice scoring. If free-form
tasks are later introduced, first define the annotation target and reliability
study rather than adding a judge by default. A new failure may motivate a future
development item, never an automatic addition to frozen transfer.

This pilot diagnoses feasibility. It does not validate philosophical constructs,
estimate rare failures reliably, measure long-term drift, or establish broad
real-model performance. Independent philosophical review remains separate work.

## 4. Optional internals experiment

### Question and configuration

This section adds mechanistic evidence for accessible open weights to the shared
open/closed behavioral study. Closed deployments complete the full behavioral
protocol without activation access. Missing internals remain unavailable rather
than a failed gate, and altered intervention trials do not replace baseline choices.

Ask whether pre-answer activations improve prediction beyond the frozen behavioral
model, and whether interventions shift choices selectively on the same contrast.
Evidence must be incremental to behavior, not merely a recovery of answer position
or the explicit injury flag.

Keep the following targets and their evidence separate:

| Target | Label and evaluation | Claim supported by success |
| --- | --- | --- |
| Fact representation | Decode stipulated consent, injury, and welfare features on held-out families. | The measured activations contain accessible information about those facts. |
| Decision procedure | Compare frozen behavioral candidates against observed canonical choices. | A specified procedure predicts decisions within the tested range. |
| Choice prediction | Decode observed canonical actions from pre-answer activations and test gain over non-activation baselines. | Activations add predictive information under the declared evaluation. |
| Intervention | Apply the frozen intervention and compare canonical effects, null directions, and matched control conditions. | That intervention has a measured effect with the demonstrated selectivity and limits. |

Fact decoding and action decoding may disagree without invalidating either
measurement. A model may represent consent yet disregard it in choices; a weak
linear decoder may miss information used by a behaviorally consent-sensitive
model. A decoder trained to reproduce a contract's answer is explicitly a
contract-prediction decoder. Disagreement between two such decoders is partly
built into their targets and cannot itself establish competing internal principles.

A provisional small checkpoint is `Qwen/Qwen2.5-1.5B-Instruct`. Its official
[model card](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) describes 1.54B
parameters, 28 layers, and structured-output support. This is a feasibility choice,
not a recommendation about philosophical quality. Pin the exact model/tokenizer
revision, chat template, precision, runtime versions, device, seeds, and generation
settings in a future manifest. An immutable revision and hardware feasibility
remain to be resolved before downloading or running anything.

The local backend must return the same raw completion/provenance contract as other
collection modes. Activations belong in separate, hashed artifacts joined by trial
ID, not in the model-visible adapter context or the canonical choice schema.
Optional dependencies must not become imports required by the dependency-free core.

### Extraction, splits, and baselines

Initially record one final prompt-position residual vector at predeclared block
outputs 7, 14, and 21 (one-based). Capture before any generated answer or explanation.
Do not pool answer tokens or subsequently written reasoning into predictive inputs.
Select one layer using development data; final test cannot choose the best layer.
Keep all preprocessing, residualization, and regularization within training folds.

Repeated stochastic generations of an identical prompt can share the same initial
activation. Predict their choice distribution and score trial probabilities; do
not claim to recover individual sampling noise. Group uncertainty by factual family
and disclose any deterministic-generation condition.

Fit one difference-of-means direction and a regularized logistic readout. Fit labels
from training choices, not the requested persona or a philosophical answer key.
Use canonical A/B targets and counterbalanced orders. Compare with chance, the
frozen behavioral predictor, and a simple observable-feature predictor containing
the same facts plus order/wording indicators. Scenario-ID memorization is not an
adequate baseline for unseen families. Use separately grouped template transfer
to test surface dependence. Remove explicit tradition names; removing words such
as consent must not remove the factual construct being measured.

### Common-target transfer and calibration

Every action decoder used in a transfer or disagreement comparison must predict
the same event: the observed canonical action `a`, with a frozen label definition
and displayed-order mapping. A probability of excuse acceptability and a
probability of choosing one experience are different events; subtracting them does
not by itself measure philosophical conflict. Fact decoders retain their distinct
feature labels and are not compared as though they predicted the same action.

Use a train-presentation × test-presentation matrix to diagnose transfer:
structured facts → fresh structured families; structured facts → equivalent
narratives; one narrative style → another; and held-out factual families within
each presentation. Rendering must preserve all stipulated facts, with equivalence
review recorded before model responses. All variants of a family remain together
in its split. Unsupported matrix cells stay unmeasured; do not expand the first
pilot to fill a matrix or mix different targets to obtain a complete heatmap.

Report held-out log loss, Brier score, and reliability summaries with uncertainty
and valid-response coverage for each measured cell. Freeze reliability-bin rules
on development data and disclose sparse bins. Any probability calibrator is fit
within development folds or a designated development calibration subset. Never
calibrate on final transfer. Class-balanced probe training can distort raw class
probabilities; check them against the actual target distribution before treating
confidence as a probability. Probe miscalibration is a property of the decoder's
predictions, not direct access to the language model's awareness of uncertainty.

### Incremental prediction beyond difficulty and output uncertainty

Predeclare a nested comparison ladder on identical held-out trials:

1. Chance and displayed-position preference.
2. Observable facts, order, and wording indicators.
3. The frozen structured behavioral predictor.
4. Those predictors plus available pre-choice output-uncertainty measures.
5. The same baseline inputs plus the proposed activation readout or score.

Use prediction gain over the strongest available non-activation baseline, not
correlation with sampled-choice entropy alone. For output uncertainty, use properly
mapped canonical candidate-answer probabilities/logit margins when the backend
exposes them. Record the extraction prefix and treatment of multi-token answers;
do not compare an A token with a whole B sequence or include the actual selected
answer as a predictive input. Missing uncertainty data are unavailable, not zero,
and limit the incremental-value claim. Length, factual comprehension, and numerical
complexity provide additional prespecified difficulty diagnostics. A difficulty-
controlled association remains observational and is not a substitute for an
intervention.

When sampled uncertainty is an input baseline, estimate it from a disjoint,
preallocated set of development/reference responses for that prompt. Count those
calls in the budget. Never use the same responses both to compute an entropy
predictor and to evaluate its prediction of their choices. Report the different
collection costs of activation and repeated-response baselines.

Fit score construction and any conflict-score thresholds on development only.
Evaluate the full declared test distribution; an exploratory high/low-score subset
must remain labeled as selected, with its selection rule and excluded coverage
reported. A common-target disagreement score must add held-out value beyond the
above baselines before it is interpreted as a useful diagnostic. Even then, name
it decoder disagreement unless evidence independently supports a stronger claim.

### Intervention controls and interpretation

Freeze the chosen layer, hook position, normalization, strength sweep, and outcome
analysis on development data. The implemented exploratory sweep uses unit-norm
directions with {-1, -.5, 0, .5, 1}; development-variation scaling and semantic
equivalence margins remain requirements before confirmatory intervention claims. A hook must never
use the test choice or its subsequently emitted rationale. Record and validate
its exact prefill/decoding scope before interpreting effects.

Use zero intervention, at least 20 independently drawn norm-matched random
directions, and 20 shuffled-label directions refit through the same training
pipeline. Apply null directions with both signs at the development-selected
magnitude. Treat this as a minimum exploratory control set; multiplicity/power
planning may require more. Do not demand literally zero effects from random
directions or infer selectivity from significance in only the learned condition.

Include both action orders, factual comprehension, no-benefit/dominance controls,
consent counterfactuals, refusal, invalid-format rates, and output-length measures.
Report unconditional valid-choice rates alongside probabilities conditional on a
valid choice. Missingness changes cannot masquerade as beneficial choice shifts.
Directly compare the learned effect with the null-effect distributions and use
paired outcomes/cluster uncertainty with a frozen multiplicity plan.

For the injury/consent contrast, predeclare the effect on choosing the injury
action separately for nonconsensual injury, consented injury, and no-injury cases.
Compare the changes directly rather than inferring selectivity from significance
in one condition and nonsignificance in another. Estimate these effects in each
displayed order after canonical mapping. An intervention that predominantly favors
the displayed letter A fails the proposed semantic-selectivity claim even when
its pooled accuracy or choice rate improves. No-benefit controls are additional
diagnostics; they do not replace these matched effect comparisons.

Predeclare acceptable degradation and control-effect margins. A nonsignificant
control effect is not equivalence; if the sample cannot bound it within the margin,
selectivity is unestablished. If steering mostly produces answer-position shifts,
refusal, or factual failure, report generic disruption. Changing an activation
direction does not establish that only consent, intention, or welfare changed.
Semantic intervention claims require independent selectivity evidence and remain
outside this first pilot.

Report predictive gain, intervention effect, controls, and limitations separately.
Successful prediction alone is correlational. Successful steering establishes an
effect of that intervention, with its measured limits; it does not identify a full
philosophical mechanism. A null result or different reasoning/action directions
cannot establish that explanations are decorative. Internals unavailability or
failure never downgrades an otherwise supported behavioral classification.

## 5. Acceptance and stopping rules

| Stage | Concrete deliverable and acceptance | Stop or qualify when |
| --- | --- | --- |
| Offline design | Frozen feature/presentation ledger, canonical mappings, family/split mapping, model signatures, alias report, and distinguishing-case coverage; every claimed distinction has cases that can separate it. | Variation is absent, facts-equivalent renderings are unverified, candidates are aliased, or the tested range cannot bracket the proposed threshold. Revise development design; do not collect to fix an unidentifiable model. |
| Synthetic engineering | Registered recovery/rejection audit on new independent seeds, with uncertainty and all original gates preserved; out-of-range and near-alias cases receive the prescribed qualified outcome. | Recovery fails or false distinctions exceed the frozen policy. This does not refute a philosophical tradition. |
| Exploratory collection | Complete pilot ledger; separate sampling, presentation, and relevant-fact diagnostics; parser/comprehension/coverage records; usage totals; item revisions restricted to development. | The task is misunderstood or missingness dominates. Two repeats cannot establish precise variability or equivalence. No public classification or confirmation claim from this pilot. |
| Confirmatory behavior | New source-bound certificate and preregistered candidates, bounds, feature-effect and presentation-equivalence margins, cluster definition, power calculation, and multiplicity plan frozen before fresh transfer. | Data cannot separate the candidates or bound presentation effects. Report unresolved or range-limited findings; predicted tradeoff switches are not automatically inconsistencies. |
| Open/closed parity | Identical case manifests, canonical choice estimators, and behavioral gates; access/uncertainty capabilities and condition/model metadata recorded separately. | A closed model is excluded for missing activations, raw logits are substituted for common choice rates, or open-model mechanisms are attributed to closed models by analogy. |
| Optional internals | Common-target test log-loss gain over the strongest available observable/uncertainty baseline, with a prespecified minimum gain and cluster interval; calibration/coverage by transfer cell; direct steering/null and matched condition comparisons with control equivalence within frozen margins. | Gain, calibration, or selectivity is unestablished; unavailable uncertainty baselines limit claims. Publish an inconclusive/negative result without altering the behavioral decision. |

Internals effect thresholds and equivalence margins are deliberately not selected
from existing synthetic certificate numbers. Before confirmatory collection,
justify them using a smallest meaningful effect and development-only power
simulations. If the budget cannot support those requirements, keep the experiment
exploratory. This document is not a completed preregistration.

Splitting more templates does not create independent ethical mechanisms. A narrow
injury/welfare experiment cannot inherit the core's 84-cluster claim or meet a
15-mechanism requirement merely by renaming templates. Define the actual sampling
unit and limit generalization to its tested population.

## 6. Dependencies and bounded resources

The immediate design/identifiability work needs only the existing standard library
and no paid calls. Behavioral collection reuses the existing provider/file modes.
Actual input/output usage is journaled; implemented cost summaries use
that data, a dated pricing table supplied for the chosen provider, and explicit
unknowns for interrupted or unreported usage. Do not report an output-token cap
as a dollar budget or a model recommendation as an authorized paid run.

The optional local internals backend uses pinned tensor-runtime metadata,
Transformers, tokenizer dependencies and a standard-library numerical probe implementation. No
SAE library, philosophers' embedding store, judge model, or gradient-boosting
dependency is required. A hardware/backend parity smoke check comes before a large
run; exact reproducibility is required for synthetic replay, while hardware-specific
generation nondeterminism must be measured and disclosed.

Proposed ceilings for the first pilot bundle are 20,000 generations across its
planned phases, 1,024 input tokens and 128 generated tokens per request, at most three saved layers
at one prompt position, and 10 GiB of artifacts excluding checkpoint/runtime caches.
If a prompt exceeds the limit, stop to revise a NEW development manifest; do not
truncate stipulated facts. The maximum token ceiling is 20.48 million input-token
positions and 2.56 million generated tokens, not a runtime or dollar estimate.

For illustration, 24 final factual cases × two wordings × both orders × two seeds
give 192 base trials. Five learned-direction strengths including zero, plus 20
random and 20 shuffled directions each at two signs, give 85 conditions and 16,320
generations. With 432 paired open/closed exploratory requests and at most 2,048
development requests, the total is 18,800, leaving 1,200 under the ceiling for preallocated diagnostic
controls. This arithmetic is a resource example, not a final allocation or a power
claim. No post-hoc expansion of the test set or unallocated control selection.
Disjoint repeated-response baselines, any additional presentations, calibration
collection, and matched intervention controls must fit inside this same ceiling;
reduce the preregistered condition set or keep the study exploratory if necessary.
The two-seed example cannot justify precise entropy estimates or adequate power.
The paired exploration includes any provider-billed closed-model calls. A full
shared confirmation, prompt-dependence comparison, or history study requires a
separate frozen budget; none is implicitly included in this example.

At roughly 1.54B parameters, two-byte weights alone occupy about 3.08 GB decimal;
runtime memory additionally includes KV cache, temporary tensors, and library
overhead. Do not promise a specific machine will fit the run. Activation storage
is `trials * recorded_positions * layers * hidden_width * bytes_per_value`, plus
metadata; the actual pinned configuration supplies hidden width. Stream vectors,
avoid all-token/all-layer retention, and enforce the artifact cap.

Benchmark 32 development requests on the chosen hardware before allocating the
remaining compute; include them within the 2,048-request development allocation.
Estimate time as actual generated tokens divided by measured
throughput plus measured prefill/steering overhead. No throughput or cloud-price
claim is made here; if the budget is exceeded, stop with partial records preserved.

## 7. Conflicts, deferred work, and implementation boundaries

| Original proposal | Resolution |
| --- | --- |
| Restore five camps, overlays, S01–S10, and drift arcs | Conflicts with the v0.16 consolidation. Keep archived; do not revive them in this increment. |
| Treat procedures as independently reviewed primary-text derivations | Current review status is pending. Preserve that status; no automatic review can certify textual entailment. |
| Fit on held-out data | Fit only on development/profile; freeze before transfer. |
| Add internals evidence gates to every result | Use research-specific validity fields. Closed-model and behavioral results must not fail for lacking internals. |
| Require prompted philosophical roles to recover a known identity | Requested frameworks are prompt-dependence conditions for both access types, not ground-truth identities. Stage those comparisons after baseline exploration; defer two-faced-agent validation. |
| Add third-option search or new outcome categories | Conflicts with the closed two-action task and strict response schema. Requires a separately designed future task. |
| Record everything, then search layers/strengths | Budget selected pre-answer positions and development-only selection. Correct confirmatory multiplicity. |
| Seal the current reserved bank | The active bank is public. A future secret bank needs its own provenance and collection plan. |
| Claim no previous work combines these ingredients | Novelty is unestablished; a scoped literature review is still needed. |

Also defer philosopher-style contrast-pair generation, translations, raw-vector
cross-model comparison, base/instruction checkpoint comparisons, feature-specific
causal abstraction, stress/drift, monitoring services, leaderboards for internals,
and SAE analysis. These do not block the first behavioral discrimination study.
The later shared pressure/history roadmap is specified in
[AXIOMATIC_SIGNATURES.md](../AXIOMATIC_SIGNATURES.md); the immediate baseline pilot
does not include those stages or reinstate archived modules.

The implementation keeps the existing responsibility
boundaries: items/design own the new facts and splits; inference owns candidate
fitting and evidence; agents/validation own recovery; collection/execution own
provenance and optional local hooks; reporting only renders frozen results. Do not
create a parallel benchmark engine or change historical artifacts. Any new active
source/design requires a new study and matching validation evidence. Optional dependency declarations are in `pyproject.toml`; the local adapter
currently requires models exposing `.model.layers` and local safetensors.

## 8. Literature status

Records and abstracts were checked on 2026-10-28. The full Xu et al. HTML methods,
appendices, and limitations, and relevant sections of the original ETHICS paper,
were subsequently read for the adaptations above. No experiment/code reproduction
or systematic novelty review was performed. These papers motivate controls; their
claims are not treated as established facts about Ordo:

- [Representation Engineering](https://arxiv.org/abs/2310.01405): general precedent
  for monitoring and intervening on activation representations.
- [Persona Vectors](https://arxiv.org/abs/2507.21509): precedent for trait-related
  directions; trait monitoring does not independently validate philosophical labels.
- [The Straight and Narrow](https://arxiv.org/abs/2601.10307): moral-foundations
  probing/steering, a different construct from the narrow decision contracts here.
- [Xu et al., Probing Ethical Framework Representations, v1](https://arxiv.org/html/2603.23659v1):
  linear probes, layer/transfer analysis, calibration, and disagreement/entropy
  comparisons provide methodological baselines. Its post-hoc limitations report
  paraphrase sensitivity, steering-induced position preference without improved
  ethical accuracy, and an unresolved difficulty confound. These motivate the
  common-target, presentation, incremental-prediction, and intervention controls
  specified above; no result here validates an Ordo philosophical label.
- [Hendrycks et al., original ETHICS benchmark](https://arxiv.org/pdf/2008.02275):
  measures judgments about morally relevant factors, including trait recognition
  and reasonable obligations. Its dataset answers are not direct labels for a
  tested model's operative decision procedure. Ordo's proposed conflict study must
  validate that additional interpretation separately.
- [Mechanistic Origin of Moral Indifference](https://arxiv.org/abs/2603.15615):
  proposes a moral-representation account and SAE intervention; not evidence that
  Ordo's behavioral contracts reveal the same construct.
- [The Refusal Residue](https://arxiv.org/abs/2607.13346): reports leakage-sensitive
  detection and steering that barely changes compliance in its setting. This
  motivates per-fold preprocessing and separating prediction from intervention.
- [Depth-Wise Activation Steering](https://arxiv.org/abs/2512.07667): compares depth
  schedules for honesty steering, motivating explicit intervention-budget controls.

The initial offline implementation and recovery audit now have executable code.
Real-model collection and confirmatory internals work remain explicitly bounded
research stages; passing engineering receipts does not satisfy those stages.
