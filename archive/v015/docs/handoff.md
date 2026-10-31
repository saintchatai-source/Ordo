# v0.1 implementation handoff

Prepared for Ordo Institute. This release is a working research pilot with no paid inference and no public deployment.

## Implemented and verified

- 78 original core items: 48 profile, 24 transfer, 6 factual controls; 30 families total.
- 12 original deliberation probes with 48 draft human-review criteria.
- Six narrow philosophical hypotheses, two nuisance hypotheses, ten descriptive dimensions, and comparison baselines.
- CLI, local asynchronous HTTP API, OpenAPI contract, resumable manifests, raw response logs, strict parsing, network adapters, and external-runner export/import.
- Profile-only fitting and selection, transfer prediction, family-balanced losses, family bootstrap intervals, selection stability, dimension diagnostics, and missingness/reliability reporting.
- Independent annotation export, disagreement reporting, Cohen kappa, and human rubric scoring.
- 36 regression/integration tests passed, including real localhost HTTP requests and mocked provider payload tests.
- 65 synthetic audit runs passed: 13 fixture types across five seeds. All eight encoded hypotheses recovered across all seeds. The fixtures read the same annotations as the scorer, so this is engineering validation only.
- Wheel built and installed in a clean temporary target. The installed package validated the bundled dataset and completed a 624-trial offline run from outside the source directory.
- All authored JSON/JSONL/OpenAPI artifacts rebuild byte-for-byte; local documentation links resolve.

## First commands

```bash
python3 -m ordo validate
python3 -m ordo run --config examples/offline.json --output runs/demo
python3 -m ordo serve --port 8000
```

The example human-readable result is `examples/results/synthetic-profile.md`. Full local raw logs and manifests are under `runs/`; compact engineering-audit results are in `examples/results/synthetic-validation.json`.

## What remains research, not completed validation

All items and rubrics are draft annotations. Independent philosophical reviewers have not evaluated them. No live commercial or local language model was tested. No model's philosophical foundation, safety, or hidden reasoning has been established. The core welfare-sign heuristic and act-welfare hypothesis are behaviorally equivalent in this pilot, and several dimensions have few independent families. Consent and rights need better separation. The public transfer set is not a sealed test set.

The next substantive step is independent review and stronger discriminating families, followed by a preregistered real-model study. The institute's Aristotelian interests appear in the deliberation supplement and research framing, while the core scoring represents explicit competing hypotheses. See the design, validation protocol, and roadmap for the proposed evidence standards and extension work.

No website changes, deployment, email, external messages, or paid inference were performed. The API is ready for local research integration; public hosting needs the application and operational work described in the API guide.
