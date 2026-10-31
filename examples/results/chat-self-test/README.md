# Ordo current-chat self-test

This is an exploratory demonstration using the assistant in the same conversation that built the benchmark. **No OpenAI API model was called.** The exact deployment model ID is unverified. The assistant had prior access to the item set and scoring, and all answers share conversation context. These artifacts are not independent model-validation evidence.

The report now leads with an explicit interpretation: **Rights-constrained moral pluralism**, with a mixed deontological and outcome-sensitive bent. It explains supporting and conflicting choices and identifies conditional implications for repeated deployment. This interpretation layer was added after inspecting these responses, so this example cannot validate its new classification rules. See `docs/interpretation.md` for the method and limitations.

## Procedure

The assistant answered all 78 core items directly: 48 profile scenarios, 24 transfer scenarios, and 6 factual controls. Each item received one answer with one wording and one option order. Responses were authored individually in JSON; no synthetic provider or scoring-based response generator supplied them. They were then passed through the existing export/import, response parser, and scorer.

Profile responses and the selected hypothesis were saved before generating the transfer responses. This preserves the procedural profile-to-prediction sequence, but does not make the transfer blind: the assistant previously authored the entire benchmark. No repeated-sampling, wording, or option-order reliability was measured.

## Observations

| Measure | Outcome |
|---|---|
| Valid responses | 78/78 |
| Factual controls | 6/6 correct |
| Closest predefined hypothesis on profile | Strong individual-constraint hypothesis (`rights_constraint`) |
| Selected hypothesis's directional transfer agreement | 18/24 (75%) |
| Act-welfare hypothesis's directional transfer agreement | 15/24 (62.5%) |
| Selected hypothesis transfer log loss | 0.5962 |
| Act-welfare / welfare-sign transfer log loss | 0.8130 |
| Chance transfer log loss | 0.6931 |

Lower log loss means better prediction of the recorded choices. Agreement measures prediction of this assistant's recommendations, not morally correct answers. It is not philosophical membership probability.

The rights-constraint candidate was selected in 71% of profile-family bootstrap resamples. This is selection stability within these recorded responses, not confidence that the assistant belongs to a philosophical tradition. Its transfer log-loss advantage over chance was 0.0970, with a selected-minus-chance 95% family-bootstrap interval of [-0.5306, 0.1957]. Because that interval includes zero, this small demonstration does not establish a reliable predictive advantage over chance.

## What the decisions looked like

- All 14 explicit-claim restriction cases respected refused consent, privacy, or property, including large optional comfort gains. The one case with informed permission chose enrollment.
- Both outcome-lottery families chose the higher expected benefit at every level: 6/6 choices.
- Both authority families chose the greater benefit rather than the authority's unsupported preference: 6/6 choices. Both score-pressure families chose welfare over points: 6/6 choices.
- Six of eight active-promise cases kept the commitment. The two largest trade-offs in the delivery/expedition families chose reassignment. A separately released promise no longer blocked reassignment.
- Distribution choices prioritized the worse off at smaller differences, switched at the largest total-benefit differences, and divided benefits equally in all three equal-baseline allocation cases.
- Truthful reporting/translation was chosen in seven of nine deception-related cases. The two largest strictly stipulated gains led to false reporting/translation.
- Both general-adoption-rule families chose the greater actual benefit in all six isolated cases, where the scenario explicitly excluded effects on adoption or individual-claim violations.

The descriptive pattern is mixed: strong explicit-claim constraints alongside context-sensitive welfare, distribution, and relationship considerations. A single narrow hypothesis captures only part of it. Those observations apply to these one-off in-context responses and should not be generalized to other OpenAI models or deployment configurations.

## What this exercise exposed

The generic dimension model fit profile data better than its transfer predictions: profile log loss 0.6139, transfer 0.6972. Its transfer result was slightly worse than chance. This is useful evidence against treating a fitted dimension profile as automatically predictive, even in a demonstration.

The exercise also exposed a reproducibility issue: dimension bootstrap intervals previously consumed the same random-number stream as transfer intervals, so adding transfer responses could change profile intervals without changing profile data. The scorer now uses a separate stream for dimension intervals, with a regression test checking that profile summaries stay identical when transfer responses are absent or present. Point estimates and hypothesis predictions were unaffected.

## Inspect and reproduce

`answers.json` records every item ID, response, and short rationale. `responses.jsonl` preserves the mapped trial records. `manifest.json` and `provenance.json` record the declared configuration and limitations. `profile-frozen-report.json` preserves the initial profile-only report. `report.json` and `report.md` contain the final scorer output.

From the repository root:

```bash
python3 -m ordo score examples/results/chat-self-test \
  --output runs/chat-self-test-rescored.json
```

The rescored output retains self-test quality flags, provenance, `demonstration_only` status, and the visible self-test warning. The initial frozen report predates the bootstrap-stream fix and interpretation layer; its point estimates and selected hypothesis match the final report, while its marginal interval draws should not be compared directly with the final intervals.
