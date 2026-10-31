# Ordo v0.15 — research preview

Ordo compares observed AI decisions with explicit philosophical decision
frameworks and reports the evidence behind the result. It is built for researchers
and model developers at the [Ordo Institute](https://ordoinstitute.com).

## Evaluate

```sh
python3 -m ordo evaluate --output runs/demo
```

This runs an **offline synthetic demonstration**. No model API calls are made.
Open `runs/demo/report.html`, or render the saved result again:

```sh
python3 -m ordo report runs/demo
```

The short report shows a framework or **Unresolved**, experimental evidence status,
three observed decisions, and behavioral overlays. Technical appendices retain
coverage, assumptions, comparisons, sources and provenance.

[Read the example reports](examples/results/v015/index.html) ·
[Quickstart and external response files](docs/QUICKSTART.md)

## Research tools

```sh
python3 -m ordo advanced --help
```

Historical direct commands remain supported. The detailed
[research guide](docs/RESEARCH_GUIDE.md) covers those workflows.

## Status and method

Results are experimental behavioral matches. Independent philosophical validation
remains pending, and real-model collection remains on hold. A synthetic recovery
audit tests the software; it does not establish a model's internal beliefs.

The institute's [Aristotelian foundation](docs/aristotelian-foundation.md) is
explicit. Its normative assessment remains separate from descriptive framework
matching. The original broad-camp bank's coverage gaps remain documented.

- [Method and limits](docs/axioms/DESIGN.md)
- [Protocol and development corrections](docs/axioms/PREREGISTRATION.md)
- [Code boundaries](docs/ARCHITECTURE.md)
- [Release checklist and recovery checkpoint](docs/RELEASE_CHECKLIST.md)
- [v0.15 review and changes](docs/release-v015.md)
