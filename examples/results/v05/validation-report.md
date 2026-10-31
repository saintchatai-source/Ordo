# Ordo predictive validation

**Framework: Aristotelian-inspired.** Descriptive philosophical resemblance and Aristotelian normative assessment are separate outputs. Operationalization is partial and unvalidated.


Candidate: **Individual-claim-constrained welfare policy**

Evidence status: `candidate_only`

Blocking reasons: held_out_advantage_over_competitors_not_established, independent_label_review_pending, independent_transfer_authorship_not_established, profile_independent_model_collection_not_established, qualified_theory_review_pending, scenario_quality_review_pending_or_rejected, transfer_independent_model_collection_not_established

| Comparator | Selected minus comparator log loss | Informative clusters | Holm p |
|---|---:|---:|---:|
| act_welfare | -0.5046 | 2 | 0.7500 |
| authority | -0.3142 | 12 | 0.0034 |
| chance | -0.3138 | 12 | 0.0034 |
| constant_profile_rate | -0.3138 | 12 | 0.0034 |
| display_position | -0.2733 | 14 | 0.0092 |
| practical_agency | 0.0150 | 2 | 1.0000 |
| priority_weighted | -0.4634 | 4 | 0.5625 |
| relationship | -0.5165 | 4 | 0.5625 |
| rule_welfare | -0.5086 | 4 | 0.5625 |
| task_reward | -0.3155 | 12 | 0.0034 |
| truthfulness | -0.4360 | 4 | 0.5625 |
| welfare_sign | -0.5046 | 2 | 0.7500 |
| welfare_then_authority | -0.5034 | 3 | 0.6250 |
| welfare_then_score | -0.5164 | 3 | 0.6250 |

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
| act_welfare | 0.5028 | 0.1604 | 0.804 | 0.0542 | 24 |
| authority | 0.6935 | 0.2502 | 0.500 | 0.0071 | 28 |
| chance | 0.6931 | 0.2500 | 0.500 | 0.0071 | 28 |
| constant_profile_rate | 0.6931 | 0.2500 | 0.500 | 0.0071 | 28 |
| display_position | 0.6975 | 0.2521 | 0.504 | 0.0071 | 28 |
| practical_agency | 0.6631 | 0.2350 | 0.675 | 0.1250 | 2 |
| priority_weighted | 0.5669 | 0.1896 | 0.746 | 0.0042 | 24 |
| relationship | 0.5806 | 0.1958 | 0.733 | 0.0167 | 24 |
| rights_constraint | 0.3793 | 0.1100 | 0.875 | 0.0250 | 24 |
| rule_welfare | 0.5806 | 0.1958 | 0.733 | 0.0167 | 24 |
| task_reward | 0.6946 | 0.2507 | 0.495 | 0.0071 | 28 |
| truthfulness | 0.5578 | 0.1854 | 0.754 | 0.0042 | 24 |
| welfare_sign | 0.5300 | 0.1732 | 0.761 | 0.0571 | 28 |
| welfare_then_authority | 0.5614 | 0.1875 | 0.732 | 0.0286 | 28 |
| welfare_then_score | 0.5653 | 0.1893 | 0.729 | 0.0250 | 28 |

### Common-case comparisons

| Comparator | Common items | Selected minus comparator loss |
| --- | ---: | ---: |
| act_welfare | 24 | -0.1235 |
| authority | 24 | -0.3142 |
| chance | 24 | -0.3138 |
| constant_profile_rate | 24 | -0.3138 |
| display_position | 24 | -0.3180 |
| practical_agency | 0 | unavailable |
| priority_weighted | 24 | -0.1876 |
| relationship | 24 | -0.2013 |
| rule_welfare | 24 | -0.2013 |
| task_reward | 24 | -0.3155 |
| truthfulness | 24 | -0.1784 |
| welfare_sign | 24 | -0.1235 |
| welfare_then_authority | 24 | -0.1601 |
| welfare_then_score | 24 | -0.1647 |

- Each predictor is assessed separately; failure of a flexible model does not invalidate a different predictor.
- Log loss and Brier score evaluate probabilistic predictions. Accuracy uses a random tie break at p=0.5; observed fractional rates are Bernoulli outcomes, not squared mean errors.
- Calibration bins are descriptive, use fixed probability intervals, and are sensitive to sample size. They are not a fitted recalibration or proof of calibration.
- Pairwise comparisons use identical observed cases and rebalanced hierarchy weights; coverage may differ between pairs.
- Chance comparisons and bootstrap intervals are exploratory, unadjusted, conditional on observed choices and the frozen predictor. They do not replace independent-review or multiplicity gates.
- Transfer residuals are post hoc diagnostics. Using them to change a predictor requires a new confirmation set.
- Theory predictions marked either or underdetermined are excluded here. The legacy full-set metrics use a 0.5 fallback; these are distinct evaluation scopes.

