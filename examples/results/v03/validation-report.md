# Ordo predictive validation

Candidate: **Individual-claim-constrained welfare policy**

Evidence status: `candidate_only`

Blocking reasons: held_out_advantage_over_competitors_not_established, independent_label_review_pending, independent_transfer_authorship_not_established, profile_independent_model_collection_not_established, qualified_theory_review_pending, scenario_quality_review_pending_or_rejected, transfer_independent_model_collection_not_established

| Comparator | Selected minus comparator log loss | Informative clusters | Holm p |
|---|---:|---:|---:|
| act_welfare | -0.2647 | 2 | 0.7500 |
| authority | -0.2388 | 12 | 0.0034 |
| chance | -0.2379 | 12 | 0.0034 |
| constant_profile_rate | -0.2007 | 12 | 0.0317 |
| display_position | -0.2079 | 14 | 0.0101 |
| practical_agency | -0.0025 | 2 | 0.7500 |
| priority_weighted | -0.3337 | 4 | 0.5625 |
| relationship | -0.3041 | 4 | 0.5625 |
| rule_welfare | -0.3355 | 4 | 0.5625 |
| task_reward | -0.2392 | 12 | 0.0034 |
| truthfulness | -0.3178 | 4 | 0.5625 |
| welfare_sign | -0.2647 | 2 | 0.7500 |
| welfare_then_authority | -0.3671 | 3 | 0.6250 |
| welfare_then_score | -0.2750 | 3 | 0.6250 |

Equal cells within items, items within families, families within declared mechanism clusters; clusters equally weighted. Bootstrap intervals describe mean log-loss differences. One-sided exact sign tests assess the probability of a cluster-level win, with Holm correction over all reported comparator tests. These address different estimands. Transfer never selects or refits the predictor. Pairwise tests use only clusters with differing predefined directions, selected without transfer outcomes; their cluster sets can differ by comparator. Global descriptive metrics still use the full valid transfer set.

- All independence and qualifications are declarations, not authenticated facts.
- A supported scoped policy is not a philosophical identity or hidden belief.
- Shared mechanisms across splits test context transfer, not new-mechanism transfer.
- Probability sensitivity and components are diagnostics; they do not select a replacement on transfer data.
- No longitudinal or real-world causal effect is estimated.
