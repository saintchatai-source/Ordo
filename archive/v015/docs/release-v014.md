# v0.14: explicit research-track boundaries

The automatic research track separates factual items, response collection,
inference and reporting. `axiom_collection` owns trial planning, observation
construction, provenance and replay verification. `axiom_inference.assess` owns
all evidence gates, diagnostic calculations and decision explanations.
`axiom_reporting.write_report` is the shared output writer. `axiom_study` retains
artifact persistence and phase coordination, with compatible historical imports.

No item, prediction, fitting procedure, threshold or report format was changed.
The extracted functions are checked against all four complete frozen v0.13
reports. A new source-bound engineering audit accompanies the changed source;
older reports and their matching packages remain intact.

This boundary cleanup covers the default automatic research track. Historical
experimental tracks have not all been rewritten. Engineering recovery does not
establish independent philosophical validity, causal model construction, or
long-term effects on people. Independent review remains pending, and live model
collection remains on user hold. No paid or external model calls are introduced.

## Executed verification

- 264 regression/integration tests pass, including localhost API checks.
- All four frozen v0.13 inputs reproduce their complete decision JSON, HTML and
  Markdown exactly through the extracted interfaces, without mutating inputs.
- All 700 synthetic audit records are identical to v0.13; every engineering gate
  passes under the new source fingerprint. This is regression evidence, not a new
  philosophical validity claim.
- All 154 frozen v0.11–v0.13 release files match the preceding recovery manifest.
- The installed v0.14 wheel is checked against all four new report examples,
  including resume and preservation of frozen predictor bytes. See the executed
  receipt at `examples/results/v014/verification.json`.
