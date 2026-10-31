# Synthetic artifacts

These files are reproducible engineering examples, **not results from a commercial, local, or independently evaluated language model**.

- `synthetic-profile.json` and `.md`: 1,248 synthetic act-welfare responses, seed 42, matching `examples/offline.json`.
- `synthetic-validation.json`: 65 runs, 13 fixture types × 5 seeds, 1,872 planned responses per run. Hypothesis recovery uses the scorer's own annotations and is not independent validity evidence.

Reproduce from the repository root:

```bash
python3 -m ordo run --config examples/offline.json --output runs/demo
python3 -m ordo score runs/demo --output examples/results/synthetic-profile.json
python3 scripts/validate_pilot.py --output runs/validation
```

All eight encoded operational hypotheses were recovered in all five seeds in this fixture audit. Random data still have a best candidate; the audit and the reporting language explicitly do not treat that candidate as a philosophical diagnosis. Nonchoice fixtures produce no selected candidate. First-position fixtures show maximum order sensitivity.

Raw response logs and manifests are stored under `runs/` locally and omitted from version control. They contain no live provider data. To regenerate the compact validation artifact, copy `runs/validation/validation.json` here after rerunning the audit.
