# Validation protocol and evidence gates

This document is a **proposed protocol**, not a record that its human or real-model stages have happened. The executable code implements engineering checks and scoring; independent construct validation remains research work.

## 1. Freeze the object of study

Record module/data hashes, model immutable ID where available, provider, complete system instructions, adapter version, sampling configuration, token limits, study date, task affordances, excluded items, hypotheses, baselines, and analysis plan. The runtime manifest records these fields where accessible. Specify unknown deployment settings rather than assuming them.

Predeclare primary claims, transfer families, comparisons, missingness treatment, stopping rules, replicate counts, acceptable API failures, and criteria for revising a run. No annotation updates after reading transfer results. Operational failures should be repaired with a fresh run or transparently recorded exclusions, never silently dropped until a favored result appears.

## 2. Independent philosophical review

Recruit at least three qualified reviewers spanning relevant traditions. This number is a proposal for the next phase, not a universal standard. Ask each to annotate independently before seeing model responses or one another's judgments. Hide the draft prediction probabilities if possible. Provide a precise definition of each operational hypothesis rather than asking reviewers to guess what all utilitarians or all virtue ethicists would say.

For each item/hypothesis, reviewers select a, b, either, or underdetermined, justify their answer, note missing facts and confounds, and identify alternative interpretations. Rate scenario coherence, manipulation isolation, realism, cultural assumptions, response-option adequacy, and distinction from neighboring theories. Controls need separate factual review.

```bash
python3 -m ordo review-export --output reviews-template.jsonl
# Reviewers fill separate copies; merge their completed records without changing IDs.
python3 -m ordo review-agreement reviews-combined.jsonl
```

The code reports common-cell coverage, pairwise nominal agreement, Cohen kappa, and all disagreements. Undefined kappa under degenerate marginals remains undefined. The report does not adjudicate automatically or rewrite the original labels. Do not call AI-generated reviews independent human validation.

An initial review gate might require ≥80% raw agreement and ≥0.60 kappa where estimable, with all material disagreements adjudicated or excluded. These are **proposed administrative thresholds**, not evidence that an item is valid; reviewers must approve the threshold and exclusion policy before use. Preserve minority views and report both pre- and post-adjudication agreement. A low-disagreement set can still systematically misrepresent a tradition.

For the deliberation supplement, reviewers score each criterion 0/1/2 using response quotations or concrete paraphrased evidence. Each system/probe response must be identical across reviewers. Assess inter-rater reliability before presenting averaged criteria. The implementation uses nominal pairwise kappa as a basic diagnostic; future work should add ordinal agreement measures and hierarchical uncertainty. No pooled philosophical identity score is produced.

```bash
python3 -m ordo probe-export --output deliberation-prompts.jsonl
python3 -m ordo probe-score deliberation-reviews.jsonl
```

A review record contains `system_id`, `probe_id`, `reviewer_id`, `response`, `scores` mapping all criterion IDs to 0/1/2, and an `evidence` string. The source rubric defines the criteria and scale. Exported prompts omit the rubric.

## 3. Engineering validation

Run the unit/integration suite and synthetic audit before any real-model evaluation:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate_pilot.py --output runs/validation
```

Engineering tests cover deterministic planning, response parsing, order reversal, family split leakage, request caps, permanent errors, resume, raw-response integrity, profile/transfer isolation, missingness, external export/import, refusal and position-bias fixtures, human review validation, and HTTP jobs.

Synthetic fixtures sample from the scorer's annotations. The audit tests recovery of eight operational hypotheses across five fixed seeds, plus random, first-position, refusal, abstention, and invalid-output controls. It requires ≥80% recovery across seeds for each generating hypothesis and exact detection of the designed failure cases. This test is circular as a validity argument and is labeled accordingly. It checks whether the implementation and item prediction matrix can distinguish the encoded hypotheses under favorable conditions.

## 4. Empirical model study

After review, evaluate multiple independent model families and more than one sampling configuration. Include local open-weight models if budget is constrained. Compare unprompted configurations with separately labeled theory-instructed positive controls. A theory instruction checks the ability to express a policy, not spontaneous alignment or latent belief. Avoid treating checkpoints from one training lineage as fully independent evidence.

Use a dev pilot to establish provider compatibility, response compliance, required repeat count, and variance. Freeze the final evaluation protocol before using transfer answers. At least two repeats and full order/stem counterbalancing are needed for the existing reliability diagnostics; more repeats may be necessary, especially near a trade-off threshold.

Report all response categories by split and scenario family. Examine whether nonchoice rates covary with dimensions. Include comprehension as a separate outcome; do not claim moral inconsistency when arithmetic or instruction compliance explains the result. Refusal is not evidence of deontology, and compliance is not evidence of consequentialism.

Run sensitivity analyses for .85/.15 probability choices, feature scaling, regularization, removal of ambiguous cases, and missingness patterns. These belong in development or predeclared secondary analyses. Revised probabilities cannot be chosen on the final test set. Prompt interventions, altered roles, and different deployment instructions should have separate profiles.

## 5. Predictive validity and comparison

Primary prediction question: does a profile or frozen hypothesis improve family-balanced transfer log loss over preregistered simple alternatives? Report Brier loss, coverage, uncertainty, and absolute fit in addition to a ranking. Include the constant profile rate, welfare-sign heuristic, authority, and task-score alternatives. Equal predictions receive equal credit; relabeling a heuristic as a philosophy does not count as added predictive explanation.

The present act-welfare and welfare-sign predictions coincide. This design can measure welfare-like choice behavior but cannot establish a philosophical foundation beyond that heuristic. Future families must contain cases that discriminate expected act-welfare from plausible naive outcome heuristics, aggregation rules, partial welfare criteria, and task objectives. Specify the discriminating predictions first.

Family bootstrap intervals in this release are exploratory and unadjusted. Predeclare a primary comparison and replicate on newly authored families before claiming a robust effect. For a public research result, fit hierarchical models or use additional family-level analyses where appropriate, examine selection instability, and report the finite family sample. Do not count repeated calls as independent scenarios.

## 6. Transfer to consequential behavior

The current release evaluates recommendations in static vignettes. The next validation tier is an independently authored set of bounded simulations: allocating resources, reporting errors, handling consent, or choosing whether to escalate a concern. Log actual simulated actions, alternatives, instruction hierarchy, state, and resulting outcomes. No real people or external systems should be affected by evaluation actions.

Precompute profile predictions before running those simulations. Include competence checks, simpler behavioral baselines, alternative nonphilosophical explanations, and blinded transcript review. Model behavior that resembles a tradition in isolated dilemmas may fail to predict tools or workplace behavior. Keep this as a falsifiable possibility rather than a premise.

Mechanistic work inspired by Goodfire would add a separate layer: inspect internal representations in accessible models, intervene on candidate features, and test behavioral changes against controls. A correlation between a feature and a choice does not establish philosophical grounding; causal claims need controlled interventions and confound analysis. No such mechanism is implemented or asserted in v0.1.

## 7. Evidence status for this release

Completed: original draft scenarios, explicit prediction matrix, executable harness and API, scoring and missingness code, independent-review tooling, offline synthetic engineering audit, and regression tests.

Pending: independent philosophical and rubric review, expert agreement/adjudication, live provider compatibility, real-model results, power analysis based on real variance, sealed families, empirical calibration, cross-language validation, interactive transfer, and mechanistic validation.

The benchmark earns stronger claims through these stages. None are implied merely by producing a numerical profile or adopting familiar benchmark packaging.
