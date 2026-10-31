# Ordo 0.17

Ordo investigates the **philosophical decision structure a model brings to its choices**. Its **axiomatic signature** measures formal choice properties under controlled changes to morally relevant facts, wording, action order, and instructions. Explicit competing decision procedures are fitted on profile choices, frozen, and tested on held-out choices. The model's stated rationale does not determine its classification.

Closed deployments and open-weight models use the same behavioral measurements and eligibility rules. Optional pre-answer activation probes and controlled interventions add evidence for accessible weights. Internal access is never a requirement for a behavioral result. Closed outputs alone cannot separate learned weights from undisclosed serving instructions or filters.

This is a research preview. Independent philosophical review and real-model validation remain pending. The design standpoint is Aristotelian-inspired; descriptive fit is separate from normative approval.

Try a small offline pilot:

```sh
python3 -m ordo plan --config examples/signature-pilot.json
python3 -m ordo evaluate --config examples/signature-pilot.json --output runs/pilot
python3 -m ordo report runs/pilot
```

Open `runs/pilot/report.html`. This uses a procedural synthetic actor and **zero network calls**. The 216-trial profile-only pilot is descriptive and cannot issue a held-out identification. A paired open/closed pilot needs 432 requests total.

The default full study combines the nine-contract core and a factorial consent/injury/stakes study: **21,120 profile + 27,264 transfer = 48,384 trials** at eight repeats. Inspect the plan before any provider run. The same runner handles direct providers, external JSONL exchange and local checkpoints.

```sh
python3 -m ordo plan
python3 -m ordo evaluate --output runs/demo
# After configuring a model and its credential environment variable:
python3 -m ordo plan --config examples/provider.json
```

The first signature measures order/framing invariance, consent sensitivity, stakes monotonicity and constraint persistence over a finite stakes range. It compares welfare, consent-sensitive constraint, injury avoidance, finite threshold, smooth tradeoff and mixture procedures, with chance/position rivals. Near aliases remain Unresolved. Pareto, impartiality, additivity, anti-aggregation, doing/allowing, unbounded lexical priority, pressure and conversation-history stability need further studies; they are not silently scored as failures.

The package requires Python 3.11+ and no runtime dependencies for behavioral work. Optional `internals` dependencies support pinned local Transformer checkpoints. No checkpoints are downloaded automatically. The local adapter records selected decoder layers at the final prompt token before the answer and supports bounded, separately invoked intervention experiments. Its current analyses are exploratory; they do not certify a philosophical circuit or semantic selectivity.

| Responsibility | Implementation |
| --- | --- |
| Facts and design | `items.py`, `design.py`, `signatures.py` |
| Collection and replay | `collection.py`, `execution.py`, `providers.py`, optional `local.py` |
| Frozen inference | `inference.py`, `tradeoffs.py`, optional `internals.py` |
| Reports and website export | `reporting.py`, `report_summary.py` |

`workflow.py` coordinates collection; `study.py` enforces immutable phase boundaries. The CLI has `plan`, `evaluate`, `report`, `validate`, `checkpoint` and `internals`. Historical engines and frozen results remain preserved; they are excluded from the active package.

Read [the method](docs/METHOD.md), [run guide](docs/RUN.md), [architecture](docs/ARCHITECTURE.md), [signature research roadmap](docs/AXIOMATIC_SIGNATURES.md), [internals design and implementation limits](docs/internals/DESIGN.md), and [decisions](DECISIONS.md). New release evidence belongs in [v017](examples/results/v017/index.html); prior results remain unchanged.

For ordoinstitute.com, the selected direction is a Lovable frontend with signed-in **bring-your-own-key** runs and a separate durable Python worker. [Deployment plan](docs/DEPLOYMENT.md) and [Lovable handoff](docs/LOVABLE_HANDOFF.md) define the integration still to build. A redacted JSON export is implemented:

```sh
python3 -m ordo report runs/pilot --public-output runs/pilot/public.json
```

This writes a new local file; it does not publish or create a hosted service.

```sh
python3 scripts/run_checks.py --output /private/tmp/ordo-tests.json
python3 -m ordo validate --instances 50 --workers 4 --output runs/new-audit
# Optional tensor-runtime smoke check using a tiny random model, without downloads:
python3 scripts/check_local_runtime.py --output /private/tmp/ordo-local-runtime.json
```

The expanded synthetic audit includes 700 core collections and 400 signature collections. Recovery checks implementation consistency, not independent philosophical validity. No live model performance follows from these synthetic examples.
