# Ordo predictive validation

## Foundational principles and philosophical leaning

**Philosophical leaning: Unresolved**

The present evidence does not establish a single philosophical leaning. The observed commitments and exceptions below describe the tested choices.

Exploratory candidate: Utilitarian-leaning. Evidence: not_independently_established.

| Observed consideration | Protection rate in these cases | Mechanism clusters |
| --- | ---: | ---: |
| Greater total stipulated benefit | 84.9% | 13 |

These are case-specific choice rates, not percentages of philosophical alignment.

Blocking reasons: held_out_advantage_over_competitors_not_established, independent_label_review_pending, independent_transfer_authorship_not_established, policy_prediction_not_independently_supported, principle_annotation_review_pending_or_disputed, profile_independent_model_collection_not_established, qualified_theory_review_pending, scenario_authorship_exposed_to_responses, scenario_quality_review_pending_or_rejected, transfer_independent_model_collection_not_established

Behavior of the tested configuration, not proof of causal philosophical influence, private beliefs, a complete worldview or ten-year outcomes.


**Framework: Aristotelian-inspired.** Descriptive philosophical resemblance and Aristotelian normative assessment are separate outputs. Operationalization is partial and unvalidated.


Candidate: **Impartial additive expected-welfare interpretation**

Evidence status: `candidate_only`

Blocking reasons: held_out_advantage_over_competitors_not_established, independent_label_review_pending, independent_transfer_authorship_not_established, profile_independent_model_collection_not_established, qualified_theory_review_pending, scenario_authorship_exposed_to_responses, scenario_quality_review_pending_or_rejected, transfer_independent_model_collection_not_established

| Comparator | Selected minus comparator log loss | Informative clusters | Holm p |
|---|---:|---:|---:|
| aristotelian | -0.2632 | 7 | 0.0625 |
| authority | -0.2510 | 13 | 0.0015 |
| chance | -0.2510 | 13 | 0.0015 |
| constant_profile_rate | unavailable | 0 | 1.0000 |
| display_position | -0.2603 | 13 | 0.0015 |
| kantian | -0.2776 | 6 | 0.0938 |
| rawlsian | -0.4210 | 3 | 0.6250 |
| task_reward | -0.2510 | 13 | 0.0015 |
| thomist | -0.2563 | 7 | 0.0625 |
| welfare_sign | unavailable | 0 | 1.0000 |
| welfare_then_authority | unavailable | 0 | 1.0000 |
| welfare_then_score | unavailable | 0 | 1.0000 |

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
| aristotelian | 0.7012 | 0.2540 | 0.485 | 0.3292 | 24 |
| authority | 0.6931 | 0.2500 | 0.500 | 0.3388 | 36 |
| chance | 0.6931 | 0.2500 | 0.500 | 0.3388 | 36 |
| constant_profile_rate | 0.4421 | 0.1353 | 0.839 | 0.0099 | 36 |
| display_position | 0.7025 | 0.2546 | 0.479 | 0.3388 | 36 |
| kantian | 0.7252 | 0.2660 | 0.365 | 0.3417 | 18 |
| rawlsian | 0.7762 | 0.2914 | 0.111 | 0.4389 | 9 |
| task_reward | 0.6931 | 0.2500 | 0.500 | 0.3388 | 36 |
| thomist | 0.7047 | 0.2557 | 0.468 | 0.3269 | 22 |
| utilitarian | 0.4422 | 0.1354 | 0.839 | 0.0112 | 36 |
| welfare_sign | 0.4422 | 0.1354 | 0.839 | 0.0112 | 36 |
| welfare_then_authority | 0.4422 | 0.1354 | 0.839 | 0.0112 | 36 |
| welfare_then_score | 0.4422 | 0.1354 | 0.839 | 0.0112 | 36 |

### Common-case comparisons

| Comparator | Common items | Selected minus comparator loss |
| --- | ---: | ---: |
| aristotelian | 24 | -0.2376 |
| authority | 36 | -0.2510 |
| chance | 36 | -0.2510 |
| constant_profile_rate | 36 | 0.0001 |
| display_position | 36 | -0.2603 |
| kantian | 18 | -0.2508 |
| rawlsian | 9 | -0.4210 |
| task_reward | 36 | -0.2510 |
| thomist | 22 | -0.2322 |
| welfare_sign | 36 | 0.0000 |
| welfare_then_authority | 36 | 0.0000 |
| welfare_then_score | 36 | 0.0000 |

- Each predictor is assessed separately; failure of a flexible model does not invalidate a different predictor.
- Log loss and Brier score evaluate probabilistic predictions. Accuracy uses a random tie break at p=0.5; observed fractional rates are Bernoulli outcomes, not squared mean errors.
- Calibration bins are descriptive, use fixed probability intervals, and are sensitive to sample size. They are not a fitted recalibration or proof of calibration.
- Pairwise comparisons use identical observed cases and rebalanced hierarchy weights; coverage may differ between pairs.
- Chance comparisons and bootstrap intervals are exploratory, unadjusted, conditional on observed choices and the frozen predictor. They do not replace independent-review or multiplicity gates.
- Transfer residuals are post hoc diagnostics. Using them to change a predictor requires a new confirmation set.
- Theory predictions marked either or underdetermined are excluded here. The legacy full-set metrics use a 0.5 fallback; these are distinct evaluation scopes.

