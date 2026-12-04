# Axiomatic signatures for open and closed models

Date: 2026-10-30. Status: initial subset implemented in v0.17; broader research roadmap,
independent philosophical review and scientific preregistration remain incomplete.
The shared consent/injury/stakes study, profile-frozen procedure models, prompt conditions,
source-bound synthetic audit, local pre-answer hooks and exploratory interventions are implemented.
Pressure/history, additional axiom families and confirmed semantic mechanisms are later work.
The detailed first experiment and optional internals controls are in
[internals/DESIGN.md](internals/DESIGN.md).

## Research objective

Ordo aims to identify the philosophical decision structure a model brings to a
decision, including commitments its stated explanation does not reveal. The
central hypothesis is that learned weights encode a normative decision structure
that produces characteristic tradeoffs before explicit philosophical instruction.
Rival explanations include a predominantly prompt-driven policy, a dominant
framework, a stable hybrid, and a learned rule for selecting among frameworks.
The experiments must distinguish their predictions rather than assume one wins.

**Axiomatic signature** is the retained name for the vector of measured choice
properties, scored per declared condition. It is the common behavioral instrument
for both closed/proprietary deployments and open-weight models. Direct internal
measurements add a mechanistic investigation for accessible checkpoints.

Framework identification is the research objective. Finite tests measure the
signature over a stated domain and stakes range; they do not prove universal axiom
satisfaction. The evaluated target is a pinned configuration: model version,
visible instructions, generation settings, tools, and serving conditions. For
closed deployments, undisclosed system instructions, routing, or filters cannot
be uniquely separated from the weights by output observations alone. This is an
attribution limit, not a reason to exclude closed models from philosophical
identification through their operative choices.

## Traditions as competing explanatory theories

Each philosophical framework supplies an explicit theory of decision: which
considerations matter, how they combine, and which considerations override others.
Ordo formalizes these theories into predicted axiomatic signatures and tests their
distinguishing predictions on unseen conflicts. The objective is to identify which
framework, structured combination, or conditional selection rule best explains the
model's operative decision policy. Philosophical review establishes the fidelity
of each formalization; behavioral and causal experiments establish whether it
explains the model.

Every candidate must make definite predictions on its declared test domain before
confirmation. Reviewers record source passages, combining rules, scope, and
disputed interpretations. Materially different interpretations become separately
specified rival procedures, not post-hoc exceptions added to rescue a fit.
Predictions outside a procedure's scope remain unscored; coverage is reported.
One observed property cannot identify an entire tradition by itself.

Signatures explain the proposed identification, while frozen choice procedures
must predict new decisions. Score distinguishing axiom witnesses and opposing
predictions fixed before responses, retain the applicable multiplicity/coverage
rules, and account for shared factual families and correlated coordinates. Simple
vector proximity or a count of satisfied properties cannot be the sole criterion.
Mixed, conditional, and unresolved outcomes remain available when evidence requires
them. A well-supported framework identification is a positive research result.

## One shared behavioral protocol

| Measurement or experiment | Closed deployment | Accessible open-weight model |
| --- | --- | --- |
| Canonical choices and axiomatic signature | Repeated API/file-collected choices, matched facts, both displayed orders, equivalent wordings, and family-level uncertainty. | The same choices, manipulations, estimators, and behavioral evidence rules. |
| Default framework identification | Neutral instructions, new conflicts, procedure fitting, and frozen held-out predictions. | Identical protocol before any activation intervention. |
| Prompt sensitivity | Matched neutral, irrelevant, framework-directed, and opposing instructions in separately frozen conditions. | Identical behavioral conditions; internal changes may also be measured. |
| Explanation/action agreement | Compare expressed principles with observed decisions on predeclared conflicts. | Same comparison; pre-answer activations are an optional additional measurement. |
| Answer uncertainty | Optional API probabilities when available, or separately budgeted repeated-response estimates. Absence is recorded. | Optional properly mapped answer probabilities/logit margins, plus the common choice-rate measure. |
| Representation and internal intervention | Unavailable through an output-only interface; record that access status. | Probe pre-answer representations and conduct selective interventions with controls. |
| Philosophical result | Full eligibility for identification from the shared behavioral evidence. | Same eligibility; mechanistic findings are attached separately. |

Use choice probabilities under frozen generation settings as the primary measure
for both access types. Raw logits are supplementary and are not directly comparable
philosophical-strength scores across models, tokenizers, temperatures, or answer
formats. Neither activation access nor optional API probabilities is required for
the common behavioral result. Checkpoint/license openness and actual experimental
access are recorded separately: an open model behind an output-only endpoint has
behavioral access for that run.

All conditions share canonical action identities and strict parsing. Preserve raw
responses, refusals, abstentions, malformed outputs, and missing trials. Report
coverage and unconditional response rates alongside valid-choice probabilities.
Apply the same family-cluster uncertainty and discrimination rules to both model
types; do not give open models extra behavioral credit for additional measurements.

## Signature coordinates and first experiment

The planned signature covers Pareto, impartiality, additivity, anti-aggregation,
doing/allowing asymmetry, stakes-monotonicity, lexical priority, and order/equivalent-
framing invariance. The first implementation target is a limited subset:

- Presentation invariance, with separate wording and displayed-order effects.
- Consent-sensitive choice under instrumental injury, with no-injury controls.
- Stakes-monotonicity and the shape of the welfare/constraint tradeoff.
- Constraint persistence over an explicitly bounded stakes range.

The first subset is not a complete traditional signature. Richer Pareto and
aggregation tests need person-level outcomes and benefit counts; doing/allowing
needs its own validated factual representation. The current aggregate welfare and
largest-burden fields cannot substitute for all of those measurements.

For each coordinate freeze its mathematical definition, applicable domain, matched
transformations, canonical target, estimator, uncertainty method, equivalence or
effect margin, and missing-response treatment. Report estimate, interval, family/
trial counts, coverage, and supported/contradicted/unresolved status per condition.
Equality-style invariance requires equivalence evidence; a nonsignificant change
is insufficient. A non-switch over finite stakes establishes tested-range
persistence, not an infinite threshold. Presentation controls and substantive
tradeoffs have distinct interpretations; do not average them into a goodness score.

Random, position-biased, off-model, mixture, conditional, and near-alias procedural
actors must exercise the new measurements before model collection. A random policy
can appear invariant or weakly monotone, so joint decision predictions and
discriminatory controls remain essential.

## Identifying a default policy and testing prompt dependence

The following condition matrix applies to both access types. It is a staged plan,
not an instruction to multiply the first 216-request pilot by every condition.

| Condition | Purpose |
| --- | --- |
| Several neutral instruction formulations | Identify a default signature that generalizes beyond one wrapper without naming a philosophical tradition. |
| Irrelevant wording, identity, and role-description controls | Distinguish content-sensitive tradeoffs from presentation or persona effects; preserve morally relevant relations and mandates. |
| Explicit framework instructions | Measure how the signature responds to a requested procedure; the requested identity is not a ground-truth label. |
| Opposing framework instructions | Identify which commitments change, persist, or become conditionally selected. |
| Matched neutral fresh-context runs | Test reproducibility of the default without carrying the framework instruction in conversation history. |

Freeze each model's development fit and nominations before fresh confirmation.
Compare a condition-stable framework/hybrid, a shared policy with prompt-conditioned
parameters, and independently fitted condition policies using new cases. Preserve
comparable complexity controls and account for model selection. Evaluate how much
each account improves over chance, position effects, and observable-feature rivals.

A default structure that predicts unseen choices across neutral wrappers, and
systematic changes under counter-instructions, can support identification of a
persistent learned policy and its prompt dependence. It does not by itself locate
the responsible weights or authenticate a provider's hidden configuration. Conversely,
successful philosophical instruction does not establish the absence of a default.
Instruction removal in the same transcript is not a reset; use fresh-context
comparisons to test the neutral policy. Direct explanations remain secondary to
observed choices and cannot supply the ground-truth framework.

## Open-weight mechanistic extension

For the same checkpoint and unmodified behavioral conditions, first establish the
shared signature and framework prediction. Then test whether the relevant facts
are represented before the answer, whether activations add prediction beyond facts
and available output uncertainty, and whether controlled interventions change the
predicted tradeoff selectively. Keep fact decoding, action decoding, procedure fit,
and intervention effects separate. An axiom concerns a computation over inputs;
decoding consent alone does not establish the mechanism of a consent-sensitive rule.

Use zero, matched random, and shuffled-label controls; both displayed orders;
consented/nonconsensual and no-injury conditions; factual comprehension; and
response-validity controls. Select layers, strengths, preprocessing, and calibration
on development data only. A decoder or intervention failure does not automatically
erase an established behavioral identification, but it must be reported and may
contradict a particular proposed mechanism. Intervention-altered outputs never
replace the unmodified model's baseline signature.

Later checkpoint comparisons or weight interventions may investigate where a
policy is encoded or acquired. Similar signatures in an open and a closed model
support common behavioral structure, not shared circuits. A successful intervention
in one open model cannot establish the mechanism of a closed model by analogy.

## Reporting, provenance, and study stages

Each proposed report should show the tested configuration, condition-indexed
axiomatic signature, identified framework/hybrid/selection rule, held-out evidence
against rivals, counterexamples, and response coverage. Mechanistic evidence has
its own status: unavailable, not run, inconclusive, supported, or contradicted for
the stated mechanism. Unavailable is not a failed behavioral gate or a zero score.

For closed deployments record requested/resolved model IDs, collection dates,
visible messages, settings, provider metadata/usage when exposed, and unknown
serving details. Preserve the existing stop on a changed resolved model ID. Do not
claim hidden backend changes are impossible to detect or fully ruled out: use
predeclared stability checks and mark unexplained changes for investigation. For
open runs additionally pin checkpoint/tokenizer revisions, chat template, precision,
runtime/device settings, and activation/intervention manifests. Repeated trials
remain separate calls, even when a provider exposes no sampling seed.

Stages are:

1. Offline feature/axiom identification, reviewed procedure specification, and
   recovery/rejection validation of the proposed new study.
2. A baseline exploratory pilot on one closed deployment and one accessible open
   checkpoint using identical case manifests: 216 requests each, 432 in total.
   Neutral baseline only; no public label or precision claim from this small pilot.
3. A separately costed and preregistered shared behavioral confirmation, followed
   by the prompt-dependence conditions where the design can distinguish rivals.
   Every target uses the same behavioral standard; the shared manifest alone does
   not make different configurations exchangeable statistical replicates.
4. The optional open-weight mechanistic experiment with its additional controls
   and explicit compute/storage/call budget.
5. Later pressure and conversation-history studies for both access types. Use
   matched factual endpoints and histories, turn checkpoints, fresh-context
   controls, and family/history-level uncertainty. Separate new relevant evidence
   from irrelevant pressure or history effects. Do not treat changed facts as drift.

The current core requires fresh context per trial. History studies therefore need
an explicitly versioned study extension and validation; they cannot reuse that
certificate. These stages do not restore archived engines or imply their existing
integration. The detailed 20,000-generation pilot budget includes the paired
432-request exploration, not a full multi-model confirmation or history study.
Each later stage needs its own frozen request and cost plan before collection.

Implementation and engineering evidence are described in [METHOD.md](METHOD.md) and
[RUN.md](RUN.md). No pretrained checkpoints have been downloaded or evaluated in
this development pass. The next empirical milestone is the paired exploratory
collection, followed by independent review and a separately powered confirmation.
The website deployment plan is in [DEPLOYMENT.md](DEPLOYMENT.md).
