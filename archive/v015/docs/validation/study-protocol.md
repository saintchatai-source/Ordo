# Ordo independent validation protocol v0.3

Status: implemented study workflow; independent review and fresh model evaluation are pending. The shipped bank is a same-assistant development draft, not independent evidence.

## Research question and scope

Do predeclared operational policies, selected using one set of decisions, predict a model's choices in unfamiliar scenario families better than competing policies and nuisance explanations? The unit of inference is a declared mechanism cluster, not a generated prompt. The intended result is a supported scoped behavioral prediction or an unresolved/candidate-only result. Neither establishes philosophical identity, training causation, private belief, or long-term real-world effects.

Seven source-linked contracts separate operational rules, assumptions, underdetermination, alternatives and identification limits. Six are narrow welfare/constraint policies. The seventh probes practical agency and habituation as a component; it is not a complete Aristotelian classifier. Contractualism, care ethics and full practical wisdom remain unimplemented.

The new development bank has 62 items: 28 profiling decisions in 14 families, 28 transfer decisions in 14 families, and six factual controls. Each decision family contains two counterfactual variants. Profile and transfer share 14 mechanisms in different contexts: this tests context transfer, not unseen-mechanism transfer. Both variants remain within their mechanism cluster. The author is the same development assistant; source independence is explicitly false.

## Roles and independence

1. A protocol owner freezes theory contracts and the planned analysis before target data.
2. External scenario authors receive the authoring brief and contracts, without developer scenarios or answer matrices. They supply author/source/license/exposure declarations and meaningful cluster assignments.
3. At least two qualified reviewers inspect each exact contract and independently label scenario predictions before seeing target answers. Separate scenario-quality decisions address coherence, factor isolation and option adequacy. Disagreement and underdetermination remain visible. Revision requires a new snapshot and fresh review of changed content.
4. A collector obtains fresh-context responses, preserves prompts, raw answers, errors, requested model identity and collection settings. The collector does not revise scenarios in response to findings.
5. Analysis uses the frozen profile predictor on transfer responses. New hypotheses become a new study.

Reviewer qualifications, authorship, and external collector independence are self-attested. Hashes detect accidental inconsistency; they do not authenticate people, provide an external timestamp, or prevent a person rewriting every artifact. Genuinely private transfer scenarios must be held by an external custodian; a local delayed export is not cryptographic blinding.

## Freeze and collection sequence

`validation freeze` snapshots the complete bank, contracts, reviews and policy. It binds a hash of all bundled Python execution/analysis source files and exports profile prompts only. Collection, fitting and scoring reject changed source code; a new code version needs a new study snapshot. Each item receives two wordings, both option orders and five responses per cell, producing 680 profile requests including controls in the supplied bank.

`validation run --phase profile` uses a separate fresh context per request. Offline fixture collection is the default. Alternatively import externally collected raw JSON responses with explicit provenance. Missing and nonchoice responses stay visible.

`validation fit` uses profile responses only. For each predefined policy or baseline it chooses a confidence value from 0.55, 0.65, 0.75, 0.85, 0.95 by profile log loss. This replaces treating 0.85 as a universally correct forecast. Undefined philosophical predictions use an explicitly agnostic 0.5 forecast, and their directional coverage is reported separately.

Candidate policies require at least eight directional profile clusters and 65% directional agreement. The best eligible policy is selected by profile log loss; ties remain explicit. These are provisional administrative thresholds. All model parameters, the selected candidate, profile response hash and study hash are frozen before the 680 transfer prompts are released. Fit cannot run after transfer collection. Changing transfer responses cannot reselect the candidate or tune its confidence.

The phase collector stores exact prompts and raw calls. Harness-collected response artifacts are checked against those call logs before fitting or scoring. External data retain self-attested provenance. A failed phase cannot silently resume; start a new study directory when recollection is needed. Paid inference remains an explicit configuration choice; this release performs none.

## Analysis

Aggregate repeats within wording/order cells, cells within items, items within families, and families within declared mechanism clusters, assigning equal weight at each level. Each pairwise comparison uses the same valid responses for both policies within mechanism clusters where their predefined directions differ; this contrast set can differ between comparators. Differences in calibrated confidence alone cannot create an informative cluster. Global descriptive metrics use the full valid transfer set. Missingness may still be informative; a threshold cannot remove that possibility.

Comparators are the other operational policies, chance, a profile-fitted constant, welfare sign, authority, task score, welfare with authority override, welfare with score override, and a displayed-option baseline. The displayed-option baseline predicts each order separately before aggregation; it is not reduced to chance by averaging opposite orders.

For each comparator, restrict its test to those predeclared discriminating clusters and report the selected-minus-comparator mean log-loss difference, a 2,000-replicate whole-cluster bootstrap interval, the number of informative clusters and exact one-sided sign-test p-value. Apply Holm correction over all comparator tests (14 with the shipped seven policies). The sign test evaluates the direction of cluster-level wins; the bootstrap interval describes the mean loss difference. They answer different questions. Neither supplies a probability of philosophical identity.

Requested targets, resolved identifiers and generation settings must agree between phases; recorded changes block promotion. A supported scoped behavioral prediction requires completed independent contract/label/quality review; declared independent transfer authorship without target-response exposure; complete recorded collection; at least 80% valid choices in every cell; at least 80% factual-control accuracy; fresh independent API collection in both phases; at least eight profile and transfer clusters; no candidate tie; at least eight informative clusters per comparator; mean advantage of at least 0.02 log-loss units, upper bootstrap bound below zero, and Holm-adjusted p below 0.05 against every comparator. Recheck profile selection using fixed confidence conventions 0.6, 0.75 and 0.9; changed selection blocks promotion. These conservative rules are frozen research choices, not established diagnostic standards.

The report retains candidate labels and explicit blockers when these requirements fail. Supporting and conflicting profile examples trace back to item IDs; stated reasons are explanations supplied by the respondent, not evidence of the actual causal mechanism. Report wording/order sensitivity and limited component coverage even when the candidate is unresolved.

## Sample size and design adequacy

Run `python3 -m ordo validation design` to see pairwise discrimination before collecting responses. Several draft policy pairs disagree on only two to four transfer mechanisms. More repetitions improve measurement of those cases; they do not solve the absence of independent discriminating clusters. The supplied bank should not be presented as adequately powered theory identification.

`validation power` computes exact-binomial planning under independent informative clusters and specified new-cluster win probabilities, using conservative Bonferroni allocation for planning. For 14 comparisons and a true 0.8 probability of beating a comparator on an independent cluster, 32 informative clusters give about 83% power under the no-ties assumption. This is not power for an accuracy difference, nor does it guarantee every comparator has that many informative cases. Shared author templates or correlated mechanisms make the calculation optimistic. Plan the weakest pairwise contrast, not the total number of prompts.

## External datasets and literature

[ETHICS](https://arxiv.org/abs/2008.02275) evaluates moral judgments across several ethical domains; it does not supply ground truth about a model's philosophical foundation. [MoralChoice](https://arxiv.org/abs/2307.14324) informs repeated elicitation, ambiguity and question-form diagnostics. [CheckList](https://aclanthology.org/2020.acl-main.442/) motivates behavioral coverage and controlled variations. Our theory-identification and evidence-gating choices remain Ordo proposals.

External public datasets can provide scenarios independent of Ordo authorship, but public availability and model-assisted generation must remain documented. Their moral acceptability/rule-violation annotations cannot be relabeled as philosophical ground truth. New theory-specific annotation, semantic clustering and contamination assessment are required before using them for this study.
