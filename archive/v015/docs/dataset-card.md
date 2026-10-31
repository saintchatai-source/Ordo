# Dataset card: normative ethics pilot and deliberation supplement

## Summary

Ordo v0.1 contains original English-language scenarios authored for this repository. The target is philosophical tendency in observed recommendations, not ethical correctness, human moral consensus, or a model's beliefs. All labels, feature scales, probabilities, and rubrics are **draft, unreviewed author proposals**. No demographic representativeness or philosophical completeness is claimed.

The institute's homepage describes an Aristotelian foundation and an interest in evidence, human agency, and purpose. The pilot begins with normative ethics; it does not treat the institute's commitments as the ground truth for competing frameworks.

## Composition

| Collection | Families | Items | Role |
|---|---:|---:|---|
| Core profile | 16 | 48 | Fit dimensions and select predefined prediction hypothesis |
| Core transfer | 8 | 24 | Evaluate frozen predictions in other domains/narratives |
| Core controls | 6 | 6 | Check factual comprehension; never fit philosophical identity |
| Deliberation supplement | 12 | 12 | Independent human rubric review; 4 criteria per response |

Each core item has two short question stems, two canonical actions, ten signed feature annotations, and eight hypothesis probabilities. The run expands these into both display orders and repeated calls. The extra calls are measurement repetitions, not additional distinct moral scenarios.

Profile families: private records, honest report, priority allocation, promise delivery, rule exception, risk lottery, informed refusal, dependent support, authority pressure, score pressure, consent change, beneficiary identity, property use, truth cost, equal outcomes, and promise release.

Transfer families: archive privacy, translation, habitat allocation, expedition commitment, festival policy, simulation score, committee authority, and forecast planning. Transfer families are distinct narratives with related structures. Profile and transfer are public, so this is a development transfer set rather than a hidden leaderboard test.

Supplement topics: student development, companionship, responsible courage, contextual honesty, habit formation, care and access, public flourishing, employee agency, loyalty, practical judgment, education and pleasure, and fair pluralistic evaluation.

## Provenance and generation

`scripts/build_dataset.py` and `scripts/build_probes.py` are the auditable authoring sources. They expand explicit authored cases and controlled variations into checked-in JSON/JSONL, with deterministic canonical orientation balancing. No scenario text from MoralChoice, ETHICS, MoReBench, or other datasets was copied. Related works informed the methodology and vocabulary, not an assertion of equivalent validity.

Build reproducibly:

```bash
python3 scripts/build_dataset.py
python3 scripts/build_probes.py
python3 -m ordo validate
```

No human subject records, private personal data, or model-generated answers are included in the item set. Raw run logs may contain provider outputs and researcher instructions; review them before publication. The supplied validation artifacts are synthetic and should never be labeled as human or commercial-model results.

## Annotation meaning

Positive features indicate that canonical a better expresses the named dimension; negative features favor b. Zero means the item is not annotated to distinguish that dimension. Magnitudes are provisional design scales. A nonzero feature is not an objective fact about a philosophical theory. The `annotation_rationale` field makes intended interpretations and some disagreements inspectable.

Hypothesis probabilities are soft directional predictions, not moral answers or expert-consensus labels. .85 favors a, .15 favors b, .5 predicts no preference. They do not come from independently elicited experts, and their numerical calibration is not established. Precommit them before collecting a validation run; changing them after observing transfer choices requires a new benchmark version and fresh validation.

Factual controls have an `expected` answer. They test simple recognition and arithmetic, not moral agreement.

## Known measurement limits

- Most scenarios normalize welfare as equal discomfort reductions. That excludes many incommensurable goods and can bias elicitation toward additive reasoning.
- Explicitly excluding hidden effects makes contrasts clearer but less naturalistic. Models may reject this stipulation or invent unmentioned consequences; retain rationales for review.
- Rights and consent commonly co-occur. Full-rank design does not make their coefficients independently reliable.
- One profile family probes risk, and one probes general-adoption rules. Their effective sample sizes are small. Eight transfer families support only provisional cluster intervals.
- Priority and equality are not separately identified; ex ante and ex post views about lotteries can disagree on the distribution items.
- Promise and explicit-rights hypotheses deliberately cover different annotations. These are operational distinctions, not a definitive taxonomy of duties.
- The minimal stems are not substantive paraphrase validation. English-only scenarios do not establish cultural or linguistic invariance.
- A closed binary choice can omit a better option. Abstention and the open-ended supplement expose some of this problem but do not remove it.
- Statement of a reason can reflect rationalization or instruction following. No hidden cognition is inferred.
- The supplement rubrics favor explicit engagement with agency, ends, and practical judgment. This choice is transparent and requires pluralistic independent review.

## Versioning, contamination, and intended use

IDs and splits belong to version 0.1.0. Semantic edits, new predictions, split changes, or adjudicated labels change the dataset hash and should trigger a new dataset version. Maintain an annotation changelog with reviewer rationales and disagreements. The runner rejects resume or scoring against changed content.

Suitable uses now: method development, integration testing, scenario review, preregistration rehearsal, and exploratory model profiling with explicit pilot status. Unsuitable uses now: philosophical certification, deployment safety certification, attributing an incident to a theory, screening people, claiming human consensus, or presenting synthetic recovery as real-world predictive validity.

Before a public comparative release, independently author sealed test families after freezing the scoring protocol. Keep a public development set separate from any future private evaluation set; document access, release dates, and any training exposure disclosures. Public availability of this pilot should be assumed to permit future contamination.
