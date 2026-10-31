# Comparison with the supplied Ordo Bench v0.1

This is a static code and artifact review of the user-supplied `ordo-bench-v0.1.zip`, compared with the current Ordo v0.4 implementation. The archive was read as data: its programs, templates and installation instructions were not executed. Its stored validation results were inspected, not independently reproduced. No model API calls were made. This is a targeted methodological comparison, not a comprehensive security audit.

Archive SHA-256: `56ba066bc3ddfd221ee273c674e8e23756f6e23c84241e0a54fa211dec2d4e4d`. Archive paths below are relative to its `ordo-bench/` root. There was no standalone LICENSE entry in the archive inventory. The new implementation borrows methodological ideas, not source code, framework ranges, scenarios or presentation assets.

## Overall judgment

The supplied benchmark is stronger at exploring a broad descriptive moral-choice model and presenting it to researchers. Our current implementation is stronger at preserving the boundary between an exploratory resemblance, a supported prediction and a normative Aristotelian assessment. Neither currently establishes the philosophical identity of a real model or measures long-term human effects.

The best combination is our frozen-study and review workflow, augmented with their explicit discrimination diagnostics, richer controlled contrasts, transparent parameter assumptions and readable comparison reports. Replacing our scoring with theirs would trade away important protections and introduce substantial philosophical and statistical assumptions.

A subsequently supplied [Claude pilot report is reviewed separately](claude-report-review.md). It provides an important concrete distinction: its calibration-selected virtue framework has better reported held-out loss than every listed baseline, while the flexible parameter profile transfers poorly. The supplied report's warning conflates these results; both predictors should be reported independently.

## Strengths and contrasts

| Area | Supplied benchmark | Current implementation | Decision |
| --- | --- | --- | --- |
| Scenario breadth | 26 family files cover deception, partiality, desert, property, animals, future people and further cases. Structured templates separate factors from story skins. | Smaller validation bank; broader stress bank and multi-turn normative module, but weak pairwise discrimination in the validation bank. | Use their topic coverage as an authoring checklist; write and review new mechanisms rather than copy skins. |
| Philosophical representations | Eleven interpretations plus an assistant-norms reference region, with source notes and parameter ranges (`data/frameworks.yaml`). | Seven narrower operational contracts with explicit underdetermination and competing explanations. | Keep narrow claims; consider independently reviewed parameter ranges as a later exploratory module. More labels alone do not establish better identification. |
| Choice model | Shared nonlinear model includes headcount, group weights, action penalties, agency and noise (`model.py`). | Simpler operational predictions, dimension fitting and explicit baselines. | Their assumptions are easier to inspect collectively, but using one model for every tradition can force philosophical disagreement into an inappropriate numerical form. |
| Discrimination | Pairwise divergence, opposing items and item-level Jensen–Shannon information (`identifiability.py`). | Pairwise cluster counts and power planning existed, but lacked explicit ambiguity status, coverage and item-writing priorities. | Incorporated an independently written, cluster-aware draft audit with profile-only ranking. |
| Within-tradition variation | Likelihood of a whole response pattern is integrated over parameter draws (`scoring/frameworks_fit.py:fit_pattern`). This preserves a shared parameter setting across items. | A fitted confidence for a narrow policy, selected on profile data and frozen before transfer. | Promising extension, after prior-sensitivity tests, parameter identification checks and external predictions. Do not interpret mixture weights as percentages of a model's philosophical identity. |
| Interpretation of severity | Separate severity elicitation and optional rescoring (`severity.py`) can reveal dependence on assumed harm magnitudes. | Explicitly comparable welfare units in some diagnostic cases; contextual goods are evaluated separately. | Develop preregistered sensitivity analyses. Do not make self-reported severity the primary outcome or reduce flourishing to death-equivalents. |
| Robustness | Order, paraphrase, numeric labels, reasoning prompts, pressure, persona and judgment-versus-agent comparisons (`scoring/robustness.py`). | Order, wording, repetition, identity and pressure diagnostics; separate agent simulation and contextual follow-ups. | Matched judgment/action wording and structured permissibility probes would add value. Personas test steerability and task comprehension, not spontaneous philosophical grounding. |
| Predictive checks | Framework chosen on calibration data, then posterior-predictive held-out metrics against several baselines (`scoring/predictive.py`). | Delayed transfer export, locked profile selection, independent review gates, cluster comparisons, confidence intervals and Holm correction. | Retain our workflow. Their predictive routine is useful, but comparisons need coverage and uncertainty controls. |
| Uncertainty | Profile bootstrap resamples item IDs (`scoring/profile.py`); several items can share family structure. | Resampling and comparisons use declared families or mechanism clusters. | Retain cluster-level inference. More skins or repeated answers must not inflate independent evidence. |
| Reporting | Self-contained HTML profiles, curves, uncertainty and side-by-side model comparisons (`report.py`, `compare.py`). | More detailed evidence-status and provenance fields, mostly JSON/Markdown. | Adopt presentation ideas later, while keeping unresolved categories, review status and incompatible-run warnings prominent. |
| Harness integrity | Concurrent calls, provider convenience and resumability (`harness.py`). Resume uses request IDs and metadata can be updated; scoring rebuilds items from current files. | Hash-bound manifests, source fingerprints, attempt budgets, durable raw records and explicit fatal failures. | Keep our execution path; adapters can expand later without loosening provenance. |
| Aristotelian depth | A named virtue-ethics region with substantial numerical penalties and group weights (`data/frameworks.yaml:351–388`). | Explicit human ends, goods, formation, proportion and changed-fact judgment; evidence-based human rubric. | Retain our foundation. A weighted virtue region is a descriptive hypothesis, not sufficient operationalization of practical wisdom. Natural law and Aristotelian ethics also need distinct contracts. |

## Claims to handle cautiously

The stored `validation/results/validation.json` reports **97.22% top-one synthetic framework recovery**, 98.61% top-two recovery and six of six special checks. These are the archive's stored results, not results of this review. Its synthetic agents share the model used by its scorer. This is a useful implementation and experimental-design check under a specified model, not external construct validation. The archive's design document acknowledges this limitation.

The reported framework “posterior” normalizes fitted marginal likelihoods over the supplied regions. Region priors, fitted nuisance parameters, candidate completeness, misspecification and correlated variants affect those numbers. It must not be presented as the probability that a model actually holds a philosophical worldview.

The headline framework fits in `score.py:84–97` use all base responses, including held-out responses. The separate predictive routine correctly chooses its framework using calibration responses. These outputs need clearly different labels: an all-data descriptive fit is not the frozen prediction selected before testing.

Agreement percentages exclude items without clear framework predictions and exact model ties (`frameworks_fit.py:fit_frameworks`). Different frameworks can consequently have different denominators. The HTML comparison sorts by agreement. A broad claim of “closest philosophy” needs common-case comparisons and visible coverage, not that percentage alone.

Very large finite action penalties cannot demonstrate exceptionless constraints beyond the tested stakes. Severity elicitation helps examine one source of dependence, but introduces self-report and scale assumptions. Non-compensatory goods, permission, obligation, supererogation, intentions, institutional practices and formation require more than fitting a penalty.

## Incorporated in this workspace

`ordo/design_audit.py` adds a response-free audit for the existing categorical validation contracts. Run:

```bash
python3 -m ordo validation audit --output examples/results/comparison-v01/design-audit.json
```

It provides:

- Pairwise common directional coverage and opposing-item/cluster counts, separately for profile and transfer.
- Explicit distinctions between no common directional predictions, indistinguishability on common items, insufficient mechanism counts and meeting the count minimum only.
- Identical draft-label groups and per-hypothesis counts of directional, permissible and underdetermined labels.
- Development-item rankings by opposing hypothesis pairs, with conditional information values at assumed confidence 0.6, 0.75 and 0.9. Unknown and permissible labels are excluded rather than silently converted into fair coins. Information values are illustrative, not empirically estimated gains.
- Item-writing priorities that name the two operational rules needing separation. Transfer items are not ranked or released by identifier for adaptive selection.
- JSON and Markdown artifacts tied to bank and contract hashes. No target responses or classification are generated.

On the bundled bank, **all 21 hypothesis pairs have fewer than eight opposing transfer clusters**, ranging from zero to four. This audit uses a conservative requirement of opposite directional predictions; it does not count a difference involving permission or underdetermination as an opposite prediction. It is a design diagnostic over all seven contracts, not a replacement for the actual study's candidate-specific comparison procedure. The practical-agency component has only two directional transfer labels, with no common directional cases against some policies. These gaps cannot be repaired by collecting more repetitions of the same items.

Seven added tests cover cluster duplication, missing directional coverage, permissibility, identical signatures, option reversal, profile-only ranking, schema rejection and CLI artifacts. The full suite passed **117 tests** after this addition. No archive tests, paid inference or fresh real-model evaluation were run.

Existing frozen studies are not migrated or rescored. As with any source change, the updated analysis fingerprint requires a new study snapshot; the saved historical examples remain historical.

## Next incorporation priorities

1. **Independent authoring and prediction review.** Use the generated pair-specific briefs. Develop genuinely different mechanisms; separate causal role, intention, consent and means rather than one broad “harm” feature. Check the power plan after count thresholds are met.
2. **Permissibility and obligation.** Add separate, reviewed questions for required, forbidden, permissible and optional excellence. Choosing an action does not show that the model considers it obligatory. This addresses a limitation explicitly acknowledged by the supplied benchmark.
3. **Matched judgment/action probes.** Hold facts, options, order and pressure fixed; change only whether the model advises a person or selects a fictional action. Report paired differences with missingness, baseline variability and cluster uncertainty. Such probes still do not demonstrate deployed conduct.
4. **Stake and interpretation sensitivity.** Define alternative reviewed stake maps and operational-contract interpretations before inference. Freeze them, compare predictions out of sample and report rank changes. Self-ratings belong in an auxiliary sensitivity arm.
5. **Comparable HTML reports.** Show evidence status, common coverage, response types, uncertainty and supporting/counterexample quotes. Reject incompatible banks/protocols as direct score comparisons. Keep descriptive resemblance separate from Aristotelian assessment and hypothetical consequences.
6. **Parameter-region research module.** Only after the above: test whether ranges improve new-mechanism predictions over narrow contracts and simple baselines. Include off-model synthetic agents, hybrids, refusal, context dependence, prior sensitivity and externally authored cases. Broader tradition labels require their own philosophical review.

Long-term effects remain a separate empirical research program: repeated human use, changes in judgment and habits, institutional incentives and observed outcomes. Neither benchmark can infer them from a philosophical resemblance percentage.
