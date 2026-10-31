# Ordo v0.2.1

This release implements the v0.2 review's correctness changes and makes the distinction between philosophical resemblance and predictive evidence visible in JSON and Markdown. It adds no paid model evaluations or completed human reviews.

## Changes

- Confirmation scores use equal item weights inside each equally weighted family. Repeats are averaged within wording/order cells before cells are averaged within items. All hypotheses use a common eligible item set, including exclusions for underdetermination.
- A frozen coverage policy gates main confirmation metrics: all planned prompts must have a recorded response; label and scenario-quality review must be complete; each eligible cell needs at least 80% valid choices; at least 80% of planned items and four families must remain in the common quality-approved set. These are transparent provisional analysis requirements, not validated scientific cutoffs. Main log loss is null when requirements fail; exploratory results and blocking reasons remain visible.
- `research freeze --quality-reviews FILE` ingests scenario-quality annotations. Two or more distinct reviewers must agree on the three quality decisions. Accepted scenarios can enter main scoring; rejected scenarios cannot. Disputed or missing decisions remain pending. Raw label and quality review artifacts are stored and hash-bound.
- Reports expose `candidate_resemblance`, `supported_predictive_resemblance`, `evidence_status`, and `evidence_requirements`. The existing `primary_classification` field remains a compatibility alias for the candidate, with its evidence role explicitly marked. Profile data selects the candidate; transfer responses assess its predictor without changing the candidate.
- Supported predictive resemblance requires adequate coverage, comprehension and review, independently reviewed/frozen interpretation rules, a predictor for the reported candidate, no unresolved profile tie, and held-out paired family-bootstrap intervals favoring that predictor over the required predefined competing hypotheses and baselines. The fitted dimension model is reported separately, outside this predefined-comparator gate. Current draft rules, mixed labels without a frozen predictor, synthetic fixtures, and in-chat demonstrations cannot pass this gate. This does not establish private belief, philosophical identity, or real-world long-term effects.
- Every allocation ending accounts for unfulfilled commitments exactly once, including invalid output and repeated queries until the action limit. The same finalization function is used by execution and replay. Original raw error records distinguish transport errors from invalid model outputs.
- Permanent HTTP configuration failures (400, 401, 402, 403, 404, 405, 413, 415, 422) stop execution after the failed call is persisted. Errors are sanitized. An execution-status artifact records the abort; the CLI exits with an error, and the API returns aborted job status without a completed report. Transient failures retain bounded retries in the fixed runner.
- Factorial axes are read by name. Equivalent JSON key ordering produces identical items and hashes. Missing/extra axes, empty or duplicate levels, nonfinite numbers, booleans in numeric levels, invalid probabilities, and unknown pressure levels fail before generation.

## Migration

Core and stress bank contents retain their existing versions; engine/scoring version is 0.2.1. Historical example reports remain historical artifacts.

Re-freeze confirmation exports to include scoring version 2, the frozen policy, and quality-review artifacts. The old scorer's partial-response metrics should not be treated as comparable confirmatory results. Existing annotation files remain usable if the bank hash matches.

Simulation manifests now specify allocation accounting version 2. Replay rejects historical v0.2 accounting explicitly rather than silently interpreting it with new rules. Rerun simulations in a new output directory for comparisons under the corrected engine.

After a fatal provider failure, fix configuration and use a new output directory. The old run remains preserved and cannot silently resume past a failed trial. Ordinary interrupted core runs can still resume with identical configuration. Sequential studies remain new-directory-only.

## Verification

Run the complete offline suite:

```bash
python3 -m unittest discover -s tests -v
```

Run the review reproductions against the corrected implementation:

```bash
PYTHONPATH=. python3 scripts/review_reproductions.py
```

The expected reproduction outcomes are: one unauthorized request followed by abort; identical commitment costs for repeated-query noncompletion and decline; successful axis-key reordering; and null main confirmation metrics for a one-response run, with exploratory metrics separated. All annotation rows in this script are fabricated fixtures.

Further philosophical modules, independent expert review, independently authored transfer families, rule sensitivity studies, and empirical longitudinal validation remain research work. This patch does not label those tasks complete.
