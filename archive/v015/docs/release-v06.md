# v0.6: principles first, philosophical label second

This release implements the [agreed product direction](product-direction.md) as a dedicated workflow. It investigates case-specific governing commitments and their conflicts, freezes their profile before transfer testing, and produces a simple philosophical result with evidence and exceptions. It does not establish that a model has a coherent internal philosophical system or that a philosopher causally influenced its training.

## What is implemented

- **Twelve source-linked considerations:** total stipulated welfare, persons as ends, truthfulness, basic liberties, fair opportunity, the least advantaged, formation, inquiry, fidelity, property, voluntary agency and dependent relationships.
- **Five named interpretation contracts:** utilitarian, Kantian, Rawlsian, contemporary Aristotelian and Thomist. Each is a scoped author proposal with primary-source links, assumptions, underdetermination and competing explanations. They are not validated tradition detectors.
- **Seventy-six original draft items:** 36 profile, 36 transfer and four factual controls; 14 families per substantive split, conservatively grouped into 13 mechanism clusters. Formation and fitting assistance share a capacity-development cluster. Profile and transfer share mechanisms and change contexts; they are not independent new-mechanism confirmation.
- **Observed conflict priorities:** which annotated consideration a response favors when it conflicts with another. Cases in which both favor the same action do not create a false priority edge. These are observed local choice rates, not globally ordered axioms or latent value weights.
- **Boundary curves:** three tested benefit levels in numeric contrasts, plus categorical changes such as released promises, urgent necessity, legitimate delegation and an expert's need for assistance. Adjacent majority reversals are reported as sampled brackets. Non-monotonic reversals remain visible. No universal threshold or exceptionless constraint is inferred.
- **Frozen profile interpretation:** commitments, curves, priorities and proposed companion-use implications are saved in the profile predictor. Transfer can assess or defeat predictive support; it cannot rewrite those findings or choose a new interpretation.
- **Plain public result:** a simple leaning label when the evidence gates pass, otherwise **Unresolved**, with a separately marked exploratory candidate when the profile evidence is sufficiently separated. The report explains governing considerations, changing recommendations, concrete examples, source contracts and conditional companion-use hypotheses.
- **Additional independent review:** action-to-principle mappings need their own hash-bound review, beyond scenario quality and theory predictions. Missing reviews, dissent or author/reviewer overlap prevent acceptance. Declarations do not authenticate expertise.

All bundled cases are public, same-assistant development drafts written after seeing earlier pilot artifacts. Their source metadata declares this exposure. A fresh independent bank is necessary for independent confirmation. Human review of the draft bank alone does not make its authorship independent.

## Run the workflow

No API credentials are needed for these engineering fixtures:

```bash
python3 -m ordo principles design
python3 -m ordo principles audit --output runs/principles-design-audit.json
python3 -m ordo principles review-export --output runs/principles-review
python3 -m ordo principles freeze --output runs/principles-study
python3 -m ordo principles run runs/principles-study --phase profile --config examples/principles-offline.json
python3 -m ordo principles fit runs/principles-study
python3 -m ordo principles run runs/principles-study --phase transfer --config examples/principles-offline.json
python3 -m ordo principles score runs/principles-study
python3 -m ordo report runs/principles-study/validation-report.json --output runs/principles-study/report.html
```

The offline configuration reads the prototype's utilitarian answer annotations. A successful candidate recovery is an implementation check; it is not a model evaluation. Default trials are five repeats, two wordings and both option orders: **800 planned calls per phase**, including controls. There are no live paid calls in the supplied configuration.

Custom `--bank` and `--contracts` files work on design, audit, review/authoring export and freeze. Once frozen, subsequent commands read those definitions from the study manifest. The `authoring-export` command supplies principles, contracts and annotation fields without distributing the bundled scenarios or their draft answer matrix.

Review-aware freeze:

```bash
python3 -m ordo principles freeze --bank independent-bank.json --contracts reviewed-contracts.json \
  --reviews label-reviews.jsonl --quality-reviews quality-reviews.jsonl \
  --theory-reviews theory-reviews.jsonl --principle-reviews principle-reviews.jsonl \
  --output runs/independent-principles-study
```

Review and qualify the actual bank, contracts and annotations before freezing. Do not change provenance flags on the bundled draft to represent independent authorship. `principles import` uses the existing external phase import protocol, with explicit collector provenance; imports cannot claim harness-recorded API provenance. Same-chat demonstrations remain non-independent. Actual API execution requires an explicit provider configuration and separately available credentials and budget.

## What earns the label

The primary result is `foundational_profile.public_label`. It receives a named leaning only when the registered policy passes the existing independent-review, collection, coverage, comprehension, competing-predictor and multiplicity gates, plus complete principle-annotation review, sufficient coverage of defining considerations and the frozen profile separation convention. An under-covered best fit is not renamed as a different tradition with more annotated cases. Close profile fits suppress the exploratory candidate label rather than inventing certainty or a hybrid worldview.

The provisional additional conventions are recorded in `bank.principles_policy`: at least two declared mechanism clusters for a covered defining consideration, up to three defining considerations (or all, for an interpretation defining fewer), a 0.02-nat profile separation and a 0.65 local preference convention. These are development choices requiring review, not established industry thresholds. The label remains scoped behavioral resemblance even after passing them.

The new bank still has important shortages. Rawlsian predictions are deliberately underdetermined on many private cases; several defining considerations appear in only one mechanism. A larger number of repeats cannot establish missing philosophical distinctions. The design audit reports discrimination for every pair and supports writing new independently reviewed mechanisms.

In particular, the bundled non-utilitarian interpretations currently have **zero opposing directional clusters against one another**; their predicted differences often involve an undefined answer rather than opposite recommendations. The implementation therefore withholds a unique candidate when any competing interpretation has no opposed profile predictions. It records `observationally_unseparated_interpretations` explicitly. The closest numerical fit remains an appendix diagnostic, not a philosophical identification. This guard is necessary even when an annotation-generated fixture is recovered numerically.

## Public reporting and API

The HTML report declares Ordo's Aristotelian standpoint up front. The plain philosophical summary comes before technical scores. Accessible static SVG charts show consideration protection rates and within-case response curves. Categorical condition indices are never presented as a numeric stake scale. Model-provided text is escaped. Calibration and raw technical records remain in expandable appendices.

New JSON fields include `foundational_profile`, containing `public_label`, `candidate_label`, `interpretation_contract`, `governing_commitments`, `observed_exceptions`, `principles_profile`, and `companion_use_implications`. Interpretive profile evidence is also frozen in `predictor.json`. These fields are not added to legacy runs by automatically relabeling `rights_constraint` as Kantian or `priority_weighted` as Rawlsian.

Read-only HTTP endpoints expose `/v1/principles/contracts`, `/v1/principles/design` and `/v1/principles/audit`. The full frozen collection workflow is available through the CLI and Python interfaces; these new endpoints do not launch model inference.

## Engineering audit and remaining validation

`python3 scripts/validate_principles.py --output runs/principles-audit --seeds 3` produces separate confusion matrices for exploratory candidates and supported public labels. Targets include the five named policy fixtures plus random, position-biased, refusing, hybrid, magnitude-threshold, inconsistent-repeat and domain-heuristic behavior. The latter fixtures do not simply sample a named theory's predictions. They still use development-bank structure and are not external validation.

The supported public-label matrix must remain unresolved throughout synthetic testing. The audit separately records closest numerical fits, eligible exploratory candidates and supported public labels. Diagonal numerical recovery tests implementation under the generating assumptions, not philosophical validity; the structural-discrimination guard can still withhold the candidate. Negative controls and off-model cases expose confusing patterns. During development this audit caught and led to correction of a best-fit substitution problem caused by differing coverage.

New tests cover source/annotation schema, actual conflict versus aligned considerations, option mappings, review disagreement and hashes, frozen commitments, non-monotonic boundaries, scoped label gates, under-covered candidates, report charts, companion-effect qualifications, dedicated CLI defaults and API metadata.

v0.6 changes analysis source, requiring new frozen study directories. Existing v0.5 and earlier artifacts remain historical; do not update old manifest hashes to bypass the freeze. No independent human reviews, fresh real-model evaluations or measured long-term human effects are claimed by this release. It implements the measurement architecture and review workflow; construct validation remains substantive research work.
