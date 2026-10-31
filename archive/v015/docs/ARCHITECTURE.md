# Code boundaries

The default user flow is `ordo evaluate`, then `ordo report` to render a saved
result. Four responsibilities now have explicit interfaces in the automatic
research track. `axiom_study` coordinates them; `workflow` manages user-facing
configuration, pause/resume, and the evaluation lock.

| Responsibility | Public interface | Input → output |
| --- | --- | --- |
| Items | `axiom_world.phase_items(study, phase)`, `axiom_design.build(seed)` | Protocol and seed → factual scenarios, controls, annotations and catalog. |
| Collection | `axiom_collection.trials`, `export_plan`, `fixture_record`, `completion_record`, `validate_observations` | Frozen study and raw responses → model-visible prompts or replay-verified observation records. |
| Inference | `axiom_inference.fit`, `score`, `assess` | Profile observations → fitted model; frozen fit and transfer observations → decision record with gates, diagnostics and explanations. |
| Reporting | `report_summary.summary`, `axiom_reporting.html_report`, `markdown`, `write_report` | Completed decision record → presentation model and JSON/HTML/Markdown files. |

Collection performs no filesystem access, fitting, scoring, or reporting.
`export_plan` returns only trial IDs and actual messages in its prompt list;
private annotations, policy identities, and expected answers stay inside the study.
`validate_observations` checks both count cells and replay of the raw completions
or declared synthetic actor. Missing responses remain missing.

Inference owns evidence gates, primary-principle coverage, case evidence, and
context diagnostics. `assess(study, frozen, profile, transfer)` does no filesystem
I/O and does not mutate its inputs. Its inputs must already be verified by the
coordinator. `fit` uses profile data only; `score` applies the frozen fit to transfer
data. Follow-up item proposals use profile fits and never alter the confirmation
set. The item-design search deliberately uses inference predictions to find
contrasts; factual world generation itself is independent of inference.

Reporting consumes completed decisions. It does not fit, select a framework,
change a gate, or recompute evidence. `write_report` is the shared writer used by
both study and evaluation orchestration. Summary, HTML and Markdown use the same
presentation model.

`axiom_study` reads and freezes artifacts, verifies sequencing and source/fit
bindings, delegates response verification and inference, and invokes the writer.
Frozen-artifact I/O and source fingerprinting have public homes in `study_io`.
Audit-ledger verification lives beside audit execution in `axiom_validation`.
Historical imports from `axiom_study` and `validation_study` remain compatibility
aliases; there is one implementation of each extracted function.

## Preservation and scope

This is an incremental refactor of the default research track, not a rewrite of
every historical experimental module. Older tracks retain their commands and
interfaces. Modules have not been rearranged into four directories solely to
create a new hierarchy. Shared legacy statistical utilities remain in place.

Frozen v0.11–v0.14 examples, matching wheels, and existing recovery archives are
not rewritten. The modified source is v0.15, with a newly executed source-bound
certificate. Old studies require their matching package for replay; saved report
JSON can still be rendered without rescoring. No evidence threshold or scientific
claim changes as a result of this refactor.

`tests/test_architecture.py` compares complete decision records and renderings
against all four frozen v0.13 examples, verifies raw-response replay through the
collection interface, and guards disallowed cross-layer imports. Workflow tests
cover profile-before-transfer sequencing, fit immutability, and resume behavior.

The shared `observation_schema.validate_cells` interface enforces the same count
shape, complete planned cells and phase rules in collection and inference. Fits
bind the planned transfer items before any transfer scoring. Certificates bind
collection settings as well as source and design. Atomic JSON/text output and
exclusive frozen publication are implemented once in `study_io`.
