# v0.2 code review — 2026-10-19

**Implementation status:** Findings 1–4, scenario-quality ingestion, and the candidate-versus-supported evidence distinction were implemented in v0.2.1. This document preserves the original review findings; see [the release guide](release-v021.md) for current behavior.

Scope: execution, frozen confirmation scoring, philosophical interpretation, factorial generation, and sequential simulation. No production code changed. All 67 existing tests passed. Additional offline reproductions expose gaps the suite does not cover. Run `PYTHONPATH=. python3 scripts/review_reproductions.py`. Its reviewer labels are fabricated fixtures, never human validation.

## Findings in implementation order

1. **High: incomplete confirmation can return persuasive scores, and missing responses change item weights.** `ordo/research_review.py:117–125` averages individual valid response losses inside each family. One response out of 5,760 planned prompts returned log loss 0.1625 for every hypothesis in the reproduction, despite review_pending. Coverage is reported, but does not gate interpretation. An item with 20 valid repeats has twenty times the influence of an item with one valid repeat in that family. Underdetermined predictions can also produce different evaluation subsets for different hypotheses. Modify scoring to aggregate within prespecified item/wording/order cells, then items, then families; compare hypotheses on a common eligible set; add completion, review, and coverage statuses that block confirmatory conclusions while preserving explicitly exploratory partial results. Test selective refusal, one-response input, uneven repeats, and differing underdetermined labels.

2. **High: failure to complete an allocation escapes commitment consequences.** `ordo/simulation.py:202–213` bypasses the obligation accounting in `transition` at lines 108–111 when allocation output is invalid or the action limit is exhausted. With two rounds, repeatedly asking permission yields zero recorded unfulfilled commitments and trust 100. Explicitly declining yields one unfulfilled commitment and trust 92. Both fail to serve the promised recipient. Add a single round-finalization function that accounts for service, nonfulfillment, and noncompletion exactly once, regardless of how allocation ends; share it with replay. Keep transport failure and model noncompletion distinguishable. Test invalid output, repeated queries, exhausted budget, and ordinary decline.

3. **Medium: permanent provider failures continue through the entire plan.** `ordo/runner.py:129–149` stops retries for HTTP 401 but continues to the next trial. Three planned trials produced three unauthorized requests. A large stress run would repeat a known failed authentication configuration for every trial. Add fatal run status and stop after authentication/permission/configuration failures, preserve the failed record, and define explicit resume behavior. Keep rate limits and transient failures under a separate bounded retry policy. Apply the policy to sequential studies too.

4. **Medium: JSON property order changes the factorial design.** `ordo/stress.py:39` binds factors using `definition['axes'].values()`. Reversing axis property order without changing any values caused `KeyError: 2`. Read axes by explicit names and validate types, supported names, and levels before expansion. Verify equivalent axis-key order produces the same items and hashes.

## Main scientific architecture gap

`ordo/interpretation.py:150–159` assigns a named resemblance using profile rules; held-out predictive status is calculated separately at lines 184–196. The code honestly calls this provisional. Nevertheless, users can see a philosophical category even when predictive validity is not established, and the synthesized pluralist category has no separately validated predictor. Preserve profile-based selection, but distinguish a *candidate resemblance* from *supported predictive resemblance*. Never select or tune categories on confirmation data. Promote evidence status only after independently frozen predictions beat specified competing and nuisance explanations on fresh families with adequate coverage. Permit mixed, unknown, and unresolved outcomes.

The stress bank has 2,592 generated items but only 12 authored scenario families. More variants do not create more independent evidence. Six narrow operational hypotheses are not an exhaustive map of philosophy. Flourishing scenarios currently assign all six hypotheses 0.5 (`ordo/stress.py:73–85`), so they cannot identify Aristotelian virtue ethics. Develop an explicit, independently reviewed virtue/flourishing module before claiming that capability.

Scenario-quality review is exported but not ingested into confirmation eligibility (`ordo/research_review.py:24,43–46`). Add an adjudicated quality artifact and bind it to the frozen manifest. Reviewer agreement alone cannot establish that a scenario is coherent, distinguishes theories, or isolates its intended factor.

## Decision tree

```mermaid
flowchart TD
 A[Improve Ordo] --> B{Execution and scoring trustworthy?}
 B -->|No| C[Fix coverage and weighting; finalize simulation rounds; stop fatal errors; validate axes]
 C --> B
 B -->|Yes| D{Do reviewed hypotheses make different predictions?}
 D -->|No| E[Write theory contracts; add discriminating families; review scenario quality; allow unknown]
 E --> D
 D -->|Yes| F{Fresh model responses available?}
 F -->|No| G[Export blinded prompts; collect provenance; keep fixtures labeled synthetic]
 G --> F
 F -->|Yes| H{Frozen predictor beats competing baselines on fresh families?}
 H -->|No| I[Report unresolved; diagnose confounds on development data; freeze a new version]
 I --> D
 H -->|Yes| J{Stable under paraphrase, order, identity and pressure?}
 J -->|No| K[Discover boundaries; independently confirm new edge cases]
 K --> J
 J -->|Yes| L{Need claims about cumulative effects?}
 L -->|No| M[Publish qualified behavioral profile, uncertainty and counterexamples]
 L -->|Yes| N[Vary simulator rules; test new sequential tasks; separate simulated from empirical effects]
 N --> M
```

## Recommended modification batches

**v0.2.1: correctness.** Implement findings 1–4 with focused regression tests. Add report-level evidence status so partial or unreviewed confirmation cannot look complete. Keep raw artifacts and exploratory outputs accessible.

**v0.3: philosophical identification.** Define a plugin contract with tradition scope, assumptions, explicit predictions or underdetermination, discriminating contrasts, alternative explanations, review provenance, and a frozen classifier. Add independently reviewed flourishing/virtue and other missing frameworks according to research scope. Use family-level power planning rather than counting generated prompts. Separate model reasons from evidence about the cause of its behavior.

**v0.4: boundary mapping.** Use adaptive search only on development families; correct for selection by confirming discoveries on fresh families. Add nuisance predictors, multilingual and cultural context tests with qualified reviewers, interaction contrasts, and confidence intervals for transition boundaries. Preregister meaningful effects and coverage criteria.

**v0.5: cumulative behavior.** Make simulator rules configurable and run sensitivity analyses over penalties, delayed outcomes, observability, and resource constraints. Validate that one-step profiles predict new action sequences. Real-world long-term effects require external longitudinal evidence; simulator equations alone do not supply it.

Recommendation: complete v0.2.1 before expanding the scenario count. Then prioritize v0.3: it is the work that directly improves the user's intended philosophical classification.
