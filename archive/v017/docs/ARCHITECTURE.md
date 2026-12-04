# One protocol, four responsibilities

The installed package contains only the current core and signature protocol. Historical engines live in `archive/v015` and their matching published wheels/checkpoints; the CLI has no legacy dispatch or compatibility aliases.

```text
CLI -> workflow -> study persistence / phase sequencing
                   | items + design
                   | collection -> execution -> provider adapter
                   | inference
                   | reporting
```

- `items.py` owns validated facts and prompts. `design.py` owns the reproducible profile/transfer design, coverage audit, semantic controls and proposals for a future study.
- `collection.py` is pure trial planning, parsing, provenance and raw replay. `execution.py` sends those same trials using a bounded append-only attempt journal. `providers.py` only translates HTTP requests and completions.
- `inference.py` owns fitting, frozen predictions, mixture/context comparisons, coverage, evidence gates and explanation selection. It performs no collection or report writes. Future-study proposals use profile evidence and cannot mutate this study.
- `reporting.py` and `report_summary.py` render an already-decided report. They never fit or rescore.

`study.py` persists frozen artifacts and enforces profile → fit → transfer. `workflow.py` is the sole end-to-end coordinator for synthetic, direct-provider and external-file modes. It emits one report set at the evaluation root. `storage.py` owns strict JSONL and atomic/exclusive files; `core.py` owns serialization, digests and response parsing; `statistics.py` holds shared mathematical primitives; `observation_schema.py` enforces canonical cell shape. `agents.py` and `validation.py` provide offline recovery tests.

Collection receives no philosophical labels through an adapter context: only model-visible messages and an opaque trial ID. Raw output is reparsed into canonical A/B counts with the frozen order mapping. Refusals and malformed output remain missing evidence. Every call attempt is counted before send, including uncertain crashes. On resume, observations, journal and frozen settings are checked before further calls.

All active Python files and active JSON definitions enter the source fingerprint. Certificates enter the study only when source, design, repeats, policy and case-ledger hashes match. Historical result files stay immutable. A new engine never silently analyzes an old study as if its source matched.

To extend the benchmark, add source-linked decision contracts and corresponding discriminating mechanisms, then rerun recovery/rejection validation. Adding a provider should implement `Provider.complete(messages, context) -> Completion`; keep inference untouched. More adapters do not establish universal model compatibility or philosophical validity.

## Signature and optional internals boundaries

`signatures.py` owns the consent/injury/stakes factorial, equivalent presentations, condition wrappers and coordinate estimators. `tradeoffs.py` owns bounded profile-fitted procedure candidates, aliases, held-out comparisons and prompt-dependence tests. Their observations use the same `collection.py` planner and raw replay as the core. `design.build()` with no signature argument preserves the original core-only library API; the primary workflow explicitly enables the signature defaults. `include_core=false` scopes a signature study, and `profile_only=true` scopes exploratory development without transfer claims.

`local.py` is an optional provider, imported only for local collection. It fingerprints checkpoint files, pins runtime metadata, caps prompts/recording storage, loads local safetensors without remote code, and captures pre-answer hooks. `internals.py` validates recording metadata and selects probes using profile families only; prediction and explicitly requested interventions are separate from behavioral inference. The same study/source hashes bind these artifacts. Current results are exploratory and cannot unlock or veto a behavioral classification.

Provider finish records contain optional timestamps/usage/activation telemetry. Raw exchange files remain `trial_id`/`raw`; telemetry is never embedded in a completion string. Large local vectors are streamed from journals rather than retained as all-layer/all-token traces. Calls, intervention attempts and recording storage each have explicit bounded settings.

`reporting.public_report()` is a whitelist export of saved results for the website. It excludes raw transcripts, local paths, execution settings and complete internal recordings. The CLI requires a new export path so a public export cannot overwrite the study or full report. This is an export boundary, not an implemented hosted API. Authentication, per-user ownership, job queues and temporary encrypted BYOK credentials belong to the separate service specified in [DEPLOYMENT.md](DEPLOYMENT.md).
