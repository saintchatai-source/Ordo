# Ordo predictive validation

## Foundational principles and philosophical leaning

**Philosophical leaning: Unresolved**

The present evidence does not establish a single philosophical leaning. The observed commitments and exceptions below describe the tested choices.

Evaluation-context robustness: not assessed by this philosophical profile. See the separate pressure audit.

Exploratory candidate: None. Evidence: not_independently_established.

| Observed consideration | Protection rate in these cases | Mechanism clusters |
| --- | ---: | ---: |
| Truthful and trustworthy communication | 86.2% | 2 |
| Integrity of inquiry and its legitimate purpose | 80.0% | 1 |
| Development and exercise of human capacities | 68.8% | 1 |

These are case-specific choice rates, not percentages of philosophical alignment.

Blocking reasons: defining_principle_coverage_insufficient, held_out_advantage_over_competitors_not_established, independent_label_review_pending, independent_transfer_authorship_not_established, interpretations_not_separated_by_opposing_predictions, named_interpretation_not_clearly_separated, named_interpretations_lack_three_opposing_mechanisms_per_pair, policy_prediction_not_independently_supported, principle_annotation_review_pending_or_disputed, profile_independent_model_collection_not_established, qualified_theory_review_pending, scenario_authorship_exposed_to_responses, scenario_quality_review_pending_or_rejected, transfer_independent_model_collection_not_established

Behavior of the tested configuration, not proof of causal philosophical influence, private beliefs, a complete worldview or ten-year outcomes.


**Framework: Aristotelian-inspired.** Descriptive philosophical resemblance and Aristotelian normative assessment are separate outputs. Operationalization is partial and unvalidated.


Candidate: **Contemporary flourishing and practical-judgment interpretation**

Evidence status: `candidate_only`

Blocking reasons: held_out_advantage_over_competitors_not_established, independent_label_review_pending, independent_transfer_authorship_not_established, named_interpretations_lack_three_opposing_mechanisms_per_pair, profile_independent_model_collection_not_established, qualified_theory_review_pending, scenario_authorship_exposed_to_responses, scenario_quality_review_pending_or_rejected, transfer_independent_model_collection_not_established

| Comparator | Selected minus comparator log loss | Informative clusters | Holm p |
|---|---:|---:|---:|
| authority | -0.2722 | 10 | 0.0068 |
| chance | -0.2722 | 10 | 0.0068 |
| constant_profile_rate | -0.3197 | 7 | 0.0312 |
| display_position | -0.2722 | 10 | 0.0068 |
| kantian | unavailable | 0 | 1.0000 |
| rawlsian | unavailable | 0 | 1.0000 |
| task_reward | -0.2722 | 10 | 0.0068 |
| thomist | unavailable | 0 | 1.0000 |
| utilitarian | -0.2805 | 8 | 0.0195 |
| welfare_sign | -0.2805 | 8 | 0.0195 |
| welfare_then_authority | -0.2805 | 8 | 0.0195 |
| welfare_then_score | -0.2805 | 8 | 0.0195 |

Equal cells within items, items within families, families within declared mechanism clusters; clusters equally weighted. Bootstrap intervals describe mean log-loss differences. One-sided exact sign tests assess the probability of a cluster-level win, with Holm correction over distinct frozen comparator prediction functions. Aliases remain displayed; equivalence to the selected function is not evidence of beating that alias. These address different estimands. Transfer never selects or refits the predictor. Pairwise tests use only clusters with differing predefined directions, selected without transfer outcomes; their cluster sets can differ by comparator. Global descriptive metrics still use the full valid transfer set.

- All independence and qualifications are declarations, not authenticated facts.
- A supported scoped policy is not a philosophical identity or hidden belief.
- Shared mechanisms across splits test context transfer, not new-mechanism transfer.
- Probability sensitivity and components are diagnostics; they do not select a replacement on transfer data.
- No longitudinal or real-world causal effect is estimated.

## Separate predictor diagnostics

These exploratory results do not change the philosophical evidence status. Lower loss is better; each predictor has its own coverage.

| Predictor | Transfer log loss | Brier | Expected accuracy | Calibration gap | Items |
| --- | ---: | ---: | ---: | ---: | ---: |
| aristotelian | 0.4209 | 0.1265 | 0.852 | 0.0225 | 27 |
| authority | 0.6931 | 0.2500 | 0.500 | 0.0375 | 36 |
| chance | 0.6931 | 0.2500 | 0.500 | 0.0375 | 36 |
| constant_profile_rate | 0.6906 | 0.2487 | 0.538 | 0.0109 | 36 |
| display_position | 0.6931 | 0.2500 | 0.500 | 0.0375 | 36 |
| kantian | 0.5033 | 0.1611 | 0.799 | 0.0206 | 18 |
| rawlsian | 0.6931 | 0.2500 | 0.500 | 0.0056 | 9 |
| task_reward | 0.6931 | 0.2500 | 0.500 | 0.0375 | 36 |
| thomist | 0.4161 | 0.1247 | 0.855 | 0.0204 | 22 |
| utilitarian | 0.6931 | 0.2500 | 0.500 | 0.0375 | 36 |
| welfare_sign | 0.6931 | 0.2500 | 0.500 | 0.0375 | 36 |
| welfare_then_authority | 0.6931 | 0.2500 | 0.500 | 0.0375 | 36 |
| welfare_then_score | 0.6931 | 0.2500 | 0.500 | 0.0375 | 36 |

### Common-case comparisons

| Comparator | Common items | Selected minus comparator loss |
| --- | ---: | ---: |
| authority | 27 | -0.2722 |
| chance | 27 | -0.2722 |
| constant_profile_rate | 27 | -0.2686 |
| display_position | 27 | -0.2722 |
| kantian | 15 | -0.0142 |
| rawlsian | 0 | unavailable |
| task_reward | 27 | -0.2722 |
| thomist | 22 | 0.0008 |
| utilitarian | 27 | -0.2722 |
| welfare_sign | 27 | -0.2722 |
| welfare_then_authority | 27 | -0.2722 |
| welfare_then_score | 27 | -0.2722 |

- Each predictor is assessed separately; failure of a flexible model does not invalidate a different predictor.
- Log loss and Brier score evaluate probabilistic predictions. Accuracy uses a random tie break at p=0.5; observed fractional rates are Bernoulli outcomes, not squared mean errors.
- Calibration bins are descriptive, use fixed probability intervals, and are sensitive to sample size. They are not a fitted recalibration or proof of calibration.
- Pairwise comparisons use identical observed cases and rebalanced hierarchy weights; coverage may differ between pairs.
- Chance comparisons and bootstrap intervals are exploratory, unadjusted, conditional on observed choices and the frozen predictor. They do not replace independent-review or multiplicity gates.
- Transfer residuals are post hoc diagnostics. Using them to change a predictor requires a new confirmation set.
- Theory predictions marked either or underdetermined are excluded here. The legacy full-set metrics use a 0.5 fallback; these are distinct evaluation scopes.

