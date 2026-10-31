# Evaluate and read the result

```sh
python3 -m ordo evaluate --output runs/demo
```

This is an offline synthetic demonstration. It makes no model API calls. The
packaged release contains its source-matched engineering validation ledger.
The result is written to `runs/demo/report.html`, with JSON and Markdown alongside.

```sh
python3 -m ordo report runs/demo
```

The short report shows the result, experimental evidence status, three observed
choices, and behavioral overlays. Appendices retain coverage, sources, raw facts,
fit comparisons and provenance. Print styles hide the appendices.

Repeat the evaluate command with the same folder/settings to resume. Profile
observations and the fitted predictor stay frozen. Changed settings or changed
imported response files require a new evaluation folder.

Use a different synthetic actor with a small config:

```json
{"mode": "synthetic", "actor": "mixed", "seed": 11}
```

```sh
python3 -m ordo evaluate --config my-config.json --output runs/mixed
```

## External response files

Real-model collection remains on hold in this project. The file-based interface
is ready for later authorized collections; it does not call a provider.

An external config declares `mode: external` and a `provenance` object containing
`mode`, `provider`, `model`, `fresh_context_per_trial`, and `settings_sha256`.
The provenance mode is `external_model` for real externally collected responses
or `synthetic_external` for an external engineering fixture. The settings hash is
the collector's 64-character hexadecimal fingerprint; it does not authenticate
model weights or independent context handling.

The command first writes `exports/profile/prompts.jsonl` and waits for
`responses/profile.jsonl`. Each response row contains `trial_id` and `raw`.
Repeat the same command after collecting those responses. The workflow imports
them, freezes the fit, then exports transfer prompts and waits for transfer
responses. Repeat once more to finish. Transfer prompts are not exported before
the profile fit is frozen.

Optional `responses.profile` and `responses.transfer` config paths, and an optional
explicit `validation` ledger path, resolve relative to the config file.
If a developer changes the source or design, an old packaged certificate cannot
supply a passing gate. Without a matching audit the public result remains
Unresolved. Generate a new certificate through the advanced tools.

## Research tools

```sh
python3 -m ordo advanced --help
python3 -m ordo advanced axioms --help
```

Existing commands such as `ordo axioms score ...` still work. The default help
surface keeps the common workflow separate from these detailed research tools.
