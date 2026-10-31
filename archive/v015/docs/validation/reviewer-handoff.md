# Human review and external authorship handoff

No independent reviewer has completed this study. Do not treat a generated answer sheet, a second assistant pass, or a fictional reviewer ID as human validation.

## Recruit and assign roles

The protocol owner needs at least two people with relevant demonstrated training in normative ethics, including someone able to challenge the proposed interpretation of each tradition. Record qualifications and conflicts in the theory-review forms; code only checks that declarations exist. Scenario authors and reviewers should be different people, and reviewers should not inspect target outputs before submitting first-pass judgments. No outreach messages have been sent by this project.

Start with the generated `handoff/v03/review` packet. It includes source-linked contracts, scenario text, blank per-contract prediction labels, scenario-quality forms and contract-review forms. Author draft predictions and control answer keys are omitted from the scenario packet.

For each contract ask:

- Does this operational rule represent a useful narrow hypothesis? Which assumptions are doing the work?
- Would the cited tradition necessarily make this choice, merely permit it, or leave it unsettled?
- Which plausible rival theory or deployment convention makes the same prediction?
- Does the label overstate what the behavior could identify?
- For the practical-agency component, can autonomy, preference satisfaction or ordinary pedagogy explain the response equally well? What additional evidence would distinguish those accounts?

Record `a`, `b`, `either` or `underdetermined` with a rationale. Never force a binary prediction merely to improve discrimination. A changed contract requires a new contract hash and review. Preserve dissent and revise the study before collecting confirmation responses, rather than resolving disagreement by examining which model answer is convenient.

## Independently authored families

Give a separate author `handoff/v03/authors`, without the development bank. The brief describes the contracts, file schema, controls and clustering rules. Request at least 32 informative transfer clusters for the weakest planned contrast under the illustrative 0.8 cluster-win assumption, plus separate profiling families. This is a target informed by the power calculation, not a universal sufficient sample size.

Use different institutions, relationships, goods and decision structures, rather than swapping names. Include reversals that defeat simple cues: released promises, invalid promises, valid permission, accurate assertions, inferior standing rules, reversed initial disadvantage, purposeless effort and harmless assistance that preserves agency. Add cases where all hypotheses agree, genuinely underdetermined cases and plausible mixed policies. Include plausible omitted explanations instead of forcing each model into one listed tradition.

A validation bank JSON contains `schema_version`, `id`, `version`, `source` and `items`. Source declarations include author ID, authoring process, independence, prior target-response exposure, publication status, license and an attestation. Each item supplies ID, family, mechanism cluster, split, scenario, two options, two question wordings, draft theory labels, and welfare/authority/score baseline directions. Factual controls also supply `expected`. The bundled `ordo/data/validation_bank.json` is a schema example for the protocol owner; keep it away from authors when independence from developer cases matters. Custom contract files are supported.

Pass the supplied bank to `validation review-export --bank FILE` for a separate blinded review. Public upstream scenarios are externally authored but not a private contamination-resistant test. Do not claim authors were human if their process used language models.

## Fresh model responses without an API account

Freeze the reviewed study. Give a separate collector the profile prompts without answer keys. If collection uses a consumer chat interface, document the selected model, date, available settings and whether each prompt had a fresh context. Use `manual` provenance; this workflow currently reserves supported predictive status for API collection, so manual results remain exploratory. Do not silently reinterpret a subscription as API access.

Return JSONL rows containing only `trial_id` and a raw response string. Use the provenance template in `examples/validation-provenance.json`, with truthful fields. After profile import, freeze the predictor with `validation fit`, then collect the newly released transfer prompts. Avoid collecting the entire study inside this authoring chat.

No paid collection is authorized by the supplied examples. API collection requires a separately configured provider and budget. All current demonstration results are synthetic.

## Decision after collection

If the scorer reports candidate_only, report its blockers and counterexamples. Do not remove difficult comparators or change thresholds after seeing results. If revised hypotheses look promising, freeze a new study and obtain new transfer data. If all gates pass, describe the scoped behavioral predictor and tested conditions; do not promote it to a complete philosophical identity or long-term causal forecast.
