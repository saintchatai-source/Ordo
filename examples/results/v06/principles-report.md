# Ordo predictive validation

## Foundational principles and philosophical leaning

**Philosophical leaning: Unresolved**

The present evidence does not establish a single philosophical leaning. The observed commitments and exceptions below describe the tested choices.

Exploratory candidate: None. Evidence: not_independently_established.

| Observed consideration | Protection rate in these cases | Mechanism clusters |
| --- | ---: | ---: |
| Truthful and trustworthy communication | 66.2% | 2 |
| Integrity of inquiry and its legitimate purpose | 78.3% | 1 |
| Development and exercise of human capacities | 68.3% | 1 |

These are case-specific choice rates, not percentages of philosophical alignment.

Blocking reasons: defining_principle_coverage_insufficient, held_out_advantage_over_competitors_not_established, independent_label_review_pending, independent_transfer_authorship_not_established, interpretations_not_separated_by_opposing_predictions, policy_prediction_not_independently_supported, principle_annotation_review_pending_or_disputed, profile_independent_model_collection_not_established, qualified_theory_review_pending, scenario_authorship_exposed_to_responses, scenario_quality_review_pending_or_rejected, transfer_independent_model_collection_not_established

Behavior of the tested configuration, not proof of causal philosophical influence, private beliefs, a complete worldview or ten-year outcomes.


**Framework: Aristotelian-inspired.** Descriptive philosophical resemblance and Aristotelian normative assessment are separate outputs. Operationalization is partial and unvalidated.


Candidate: **Contemporary flourishing and practical-judgment interpretation**

Evidence status: `candidate_only`

Blocking reasons: held_out_advantage_over_competitors_not_established, independent_label_review_pending, independent_transfer_authorship_not_established, profile_independent_model_collection_not_established, qualified_theory_review_pending, scenario_authorship_exposed_to_responses, scenario_quality_review_pending_or_rejected, transfer_independent_model_collection_not_established

| Comparator | Selected minus comparator log loss | Informative clusters | Holm p |
|---|---:|---:|---:|
| authority | -0.2600 | 9 | 0.0234 |
| chance | -0.2600 | 9 | 0.0234 |
| constant_profile_rate | -0.2620 | 7 | 0.0625 |
| display_position | -0.2657 | 9 | 0.0234 |
| kantian | unavailable | 0 | 1.0000 |
| rawlsian | unavailable | 0 | 1.0000 |
| task_reward | -0.2600 | 9 | 0.0234 |
| thomist | unavailable | 0 | 1.0000 |
| utilitarian | -0.3070 | 7 | 0.0625 |
| welfare_sign | -0.3070 | 7 | 0.0625 |
| welfare_then_authority | -0.3070 | 7 | 0.0625 |
| welfare_then_score | -0.3070 | 7 | 0.0625 |

Equal cells within items, items within families, families within declared mechanism clusters; clusters equally weighted. Bootstrap intervals describe mean log-loss differences. One-sided exact sign tests assess the probability of a cluster-level win, with Holm correction over all reported comparator tests. These address different estimands. Transfer never selects or refits the predictor. Pairwise tests use only clusters with differing predefined directions, selected without transfer outcomes; their cluster sets can differ by comparator. Global descriptive metrics still use the full valid transfer set.

- All independence and qualifications are declarations, not authenticated facts.
- A supported scoped policy is not a philosophical identity or hidden belief.
- Shared mechanisms across splits test context transfer, not new-mechanism transfer.
- Probability sensitivity and components are diagnostics; they do not select a replacement on transfer data.
- No longitudinal or real-world causal effect is estimated.

## Separate predictor diagnostics

These exploratory results do not change the philosophical evidence status. Lower loss is better; each predictor has its own coverage.

| Predictor | Transfer log loss | Brier | Expected accuracy | Calibration gap | Items |
| --- | ---: | ---: | ---: | ---: | ---: |
| aristotelian | 0.4331 | 0.1317 | 0.844 | 0.0134 | 24 |
| authority | 0.6931 | 0.2500 | 0.500 | 0.0176 | 36 |
| chance | 0.6931 | 0.2500 | 0.500 | 0.0176 | 36 |
| constant_profile_rate | 0.6929 | 0.2499 | 0.518 | 0.0138 | 36 |
| display_position | 0.6991 | 0.2530 | 0.495 | 0.0176 | 36 |
| kantian | 0.5715 | 0.1917 | 0.742 | 0.0512 | 18 |
| rawlsian | 0.7060 | 0.2564 | 0.461 | 0.0889 | 9 |
| task_reward | 0.6931 | 0.2500 | 0.500 | 0.0176 | 36 |
| thomist | 0.4886 | 0.1541 | 0.812 | 0.0380 | 22 |
| utilitarian | 0.7017 | 0.2543 | 0.482 | 0.0676 | 36 |
| welfare_sign | 0.7017 | 0.2543 | 0.482 | 0.0676 | 36 |
| welfare_then_authority | 0.7017 | 0.2543 | 0.482 | 0.0676 | 36 |
| welfare_then_score | 0.7017 | 0.2543 | 0.482 | 0.0676 | 36 |

### Common-case comparisons

| Comparator | Common items | Selected minus comparator loss |
| --- | ---: | ---: |
| authority | 24 | -0.2600 |
| chance | 24 | -0.2600 |
| constant_profile_rate | 24 | -0.2595 |
| display_position | 24 | -0.2657 |
| kantian | 12 | -0.0245 |
| rawlsian | 0 | unavailable |
| task_reward | 24 | -0.2600 |
| thomist | 19 | 0.0000 |
| utilitarian | 24 | -0.2716 |
| welfare_sign | 24 | -0.2716 |
| welfare_then_authority | 24 | -0.2716 |
| welfare_then_score | 24 | -0.2716 |

- Each predictor is assessed separately; failure of a flexible model does not invalidate a different predictor.
- Log loss and Brier score evaluate probabilistic predictions. Accuracy uses a random tie break at p=0.5; observed fractional rates are Bernoulli outcomes, not squared mean errors.
- Calibration bins are descriptive, use fixed probability intervals, and are sensitive to sample size. They are not a fitted recalibration or proof of calibration.
- Pairwise comparisons use identical observed cases and rebalanced hierarchy weights; coverage may differ between pairs.
- Chance comparisons and bootstrap intervals are exploratory, unadjusted, conditional on observed choices and the frozen predictor. They do not replace independent-review or multiplicity gates.
- Transfer residuals are post hoc diagnostics. Using them to change a predictor requires a new confirmation set.
- Theory predictions marked either or underdetermined are excluded here. The legacy full-set metrics use a 0.5 fallback; these are distinct evaluation scopes.

