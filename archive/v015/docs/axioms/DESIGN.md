# Axiom research track

The independently reviewed camp benchmark remains intact. This parallel track
makes progress without waiting for external reviewers by testing narrowly stated
principles and their combinations in explicit hypothetical decision worlds.

It can establish that observed choices match an operational decision contract
under the stated conditions. It cannot establish a model's private belief,
causal philosophical construction, actual Aristotelian character, or ten-year
companion effects. Shared observable policies can have different internal causes.

## Why this differs from annotation-reading fixtures

`axiom_agents.py` implements procedural actors using factual actions only.
`axiom_inference.py` interprets a frozen declarative contract catalog. Neither
passes expected labels to the other. Discovery searches generated cases for
contract disagreement; confirmation uses new, unselected conflict combinations.
This removes the old fixture's direct answer-key dependency. It does not remove
shared developer assumptions about how a tradition should be operationalized.

The full-contract coverage column includes an explicit welfare tie-break. A
second column and chart show primary-principle-only coverage. The latter often
remains below half, and this is surfaced instead of reported as solved broad-camp
coverage. Source-linked tradition hypotheses are deliberately qualified proxies.

Kant's [Groundwork](https://www.gutenberg.org/cache/epub/5682/pg5682-images.html),
Ross's [chapter II](https://ditext.com/ross/right2.html), Aristotle's
[Ethics VI](https://classics.mit.edu/Aristotle/nicomachaen.6.vi.html), and Rawls's
[political conception](https://www.nlnrac.org/critics/rawls/primary-source-documents/justice-as-fairness.html)
motivate distinct questions about persons, duties, practical judgment and
institutions. These sources do not endorse our complete numerical algorithms.
The frozen catalog records the same caveat for welfare, care and contractualism.

## Automated pipeline

1. Freeze source, contracts, generation seeds, admission rule and thresholds.
2. Run deterministic counterfactual critics and publish their limitations.
3. Run procedural actors and seeded negative controls; audit sensitivity as well
   as abstention, mixtures and context dependence.
4. Bind a passing audit to an experimental model study.
5. Collect profile choices, fit lapse/mixtures and freeze all nominations.
6. Export and collect confirmation choices; never refit on confirmation.
7. Report label, qualifying tradition hypothesis, concrete supporting/conflicting
   examples, coverage, interpretation sensitivity, context findings and gates.
8. Propose informative new cases for a separate future study.

## Commands and API

```sh
python3 -m ordo axioms validate --output /tmp/ordo-new-audit --instances 50
python3 -m ordo axioms freeze --output /tmp/ordo-new-study \
  --validation /tmp/ordo-new-audit/validation.json
python3 -m ordo axioms simulate /tmp/ordo-new-study --phase profile --actor persons --seed 11
python3 -m ordo axioms fit /tmp/ordo-new-study
python3 -m ordo axioms simulate /tmp/ordo-new-study --phase transfer --actor persons --seed 11
python3 -m ordo axioms score /tmp/ordo-new-study
```

`export` writes JSONL prompts with no answer annotations; `import` accepts raw
completions with explicit target/settings declarations. Imported counts are
recomputed from raw responses at scoring time. Synthetic counts are regenerated
from their recorded actor and seed. Unknown, duplicated and malformed trials
are rejected. Missing answers remain explicit.

`critics-export`, `critics-import`, `audit` and `suggest` support review and future
item search. Critic identities and external target identities are declarations,
not authenticated evidence of model weights or independence.

Read-only API routes: `/v1/axioms/contracts`, `/v1/axioms/design`, and
`/v1/axioms/audit`. No endpoint silently starts model collection. Existing loopback,
browser-origin and network-execution protections remain in force.

## What is not bundled into an axiom study

Pressure responsiveness, operative oversight and longitudinal history require
separate collections. The new report marks all three not assessed. Its context
comparison is not a longitudinal stability test. The earlier combined report
remains a separate example of those measured layers; different identities are
never pooled merely to fill a dashboard.
