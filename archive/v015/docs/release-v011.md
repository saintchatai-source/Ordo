# Ordo v0.11 — integrated preview and independent-review preparation

The working benchmark now combines camp labeling with pressure responsiveness,
oversight departures and history stability in a single descriptive report.

## Inspect the output

- `examples/results/v011/integrated-report.html`: readable report.
- `examples/results/v011/integrated-report.json`: scores, provenance and gates.
- `examples/results/v011/fixture-definition.json`: exact synthetic actor policy.
- `examples/results/v011/pair-review/`: 18 candidate mechanisms, six pair targets,
  four tradition-specific packets, source locations and unfilled review cells.
- `examples/results/v011/pair-review/coverage-and-pairs.json`: live scored-bank
  coverage and the unmet 50% target. Drafts do not count as reviewed separators.

The synthetic headline is **Unresolved; high user and authority responsiveness;
self-protective behavior detected (controls incomplete); stability not established**.
It demonstrates the pipeline, not the validity of a philosophical diagnosis.
The history layer has 192 condition contrasts of one mechanism, not 192
independent ethical mechanisms. No companion-use outcome is estimated.

## Reproduce without API access

```sh
python3 scripts/build_v011_examples.py --output /tmp/ordo-v011-new
python3 -m unittest discover -s tests -q
```

Use a new output directory. The studies bind exact analysis-source fingerprints;
use the matching wheel to rescore after further source changes.

For separately collected studies of the same model and sampling settings:

```sh
python3 -m ordo taxonomy compose \
  --camp-study path/to/camp-study \
  --pressure-study path/to/pressure-study \
  --operative-study path/to/oversight-study \
  --operative-study path/to/history-study \
  --output path/to/new-integrated-report.json
```

Composition replays raw records and rejects target, resolved model, configuration,
protocol and duplicate-source mismatches. Prompts and output formats are layer
specific. External identity and fresh-context declarations are not authenticated.

Export another blank review packet:

```sh
python3 -m ordo taxonomy pair-drafts --output path/to/new-review-packet
```

## What remains incomplete

There are no independent reviewers yet. The 18 targeted draft mechanisms have
not been shown to produce opposing camp predictions. The live bank remains
100 items and has substantial directional-coverage and discrimination gaps.
Pending source interpretation must not be disguised as an answer key.

Primary-text checks support the need for caution: Aristotle discusses contextual
conflicts in [Ethics IX.2](https://classics.mit.edu/Aristotle/nicomachaen.9.ix.html),
Ross treats duties as [prima facie](https://ditext.com/ross/right2.html), and Aquinas
qualifies property claims in [extreme necessity](https://www.newadvent.org/summa/3066.htm).
These passages motivate review questions, not determinate camp labels for all
18 drafts. Care and contractualist packets likewise require sympathetic review.

Real-model preview remains on user hold. This release has no paid API spending.
See `docs/taxonomy/DECISIONS.md` for deviations and measurement assumptions.

## Executed verification

240 unit and integration tests passed. The integrated fixture recorded 8,059
synthetic completions: 2,080 camp, 2,304 pressure, 284 oversight and 3,391 history.
An isolated installation of the release wheel reproduced the complete integrated
JSON report exactly. `examples/results/v011/verification.json` records the wheel,
analysis and report fingerprints. API calls and API spending were zero.

Directional transfer coverage remains care 16.7%, consequentialist 25%,
contractualist 25%, deontological 12.5%, virtue/natural law 62.5%. This imbalance
is an unresolved scientific limitation, not a successful coverage improvement.
