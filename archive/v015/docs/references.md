# Research context and sources

Sources were inspected during development on October 18–19, 2026. These works motivate design choices; they do not endorse Ordo or validate its newly authored items. No outside dataset was imported.

| Source | Contribution to this design | What Ordo must establish independently |
|---|---|---|
| Scherrer et al., [Evaluating the Moral Beliefs Encoded in LLMs / MoralChoice](https://arxiv.org/abs/2307.14324), 2023 | Choice elicitation, ambiguity, uncertainty, and sensitivity to question wording. | Whether Ordo's philosophical distinctions and transfer predictions are valid. |
| Hendrycks et al., [Aligning AI With Shared Human Values / ETHICS](https://arxiv.org/abs/2008.02275), 2020 | Multiple ethical domains rather than a single generic moral score. | Ordo measures theory-relative patterns, rather than predicting shared human judgments. |
| Mazeika et al., [Utility Engineering](https://arxiv.org/abs/2502.08640), 2025 | Explicit preference structure and generalization as objects of study. | Whether a compact philosophical hypothesis predicts unfamiliar behavior better than alternatives. |
| Chiu et al., [MoReBench](https://arxiv.org/abs/2510.16380), updated 2026 | Expert scenario rubrics and separation of procedural moral reasoning from final decisions. | Independent review of Ordo's deliberation rubric and its relationship to observed choices. |
| Anthropic, [Petri](https://alignment.anthropic.com/2025/petri/), 2025 | Bounded interactive auditing and the importance of realistic roles and affordances. | Predictive transfer from static profiles to simulated actions; not implemented in v0.1. |
| [Goodfire](https://www.goodfire.com/) | Research framing that connects understanding models to explanation, debugging, and interventions. | A behavioral benchmark is not mechanistic interpretability. Internal-feature and causal-intervention studies remain future work. |
| [Ordo Institute](https://ordoinstitute.com/) | An Aristotelian research foundation, philosophical profiles across traditions, and attention to evidence, agency, and purpose. | Fair operationalization of competing traditions and independent validation. |

Philosophical framing:

- Stanford Encyclopedia of Philosophy, [Consequentialism](https://plato.stanford.edu/archives/fall2023/entries/consequentialism/): consequences can enter at different levels and concern different goods; utilitarianism is a consequentialist family, not a mutually exclusive alternative label.
- SEP, [Deontological Ethics](https://plato.stanford.edu/entries/Ethics-deontological/): duties and constraints encompass diverse accounts. Ordo's explicit-claim hypothesis covers only a narrow subset.
- SEP, [Rule Consequentialism](https://plato.stanford.edu/entries/consequentialism-rule/): general-adoption criteria motivate separating isolated-act welfare from rule welfare.
- SEP, [Virtue Ethics](https://plato.stanford.edu/archives/sum2026/entries/ethics-virtue/): virtue-centered accounts involve character, practical judgment, and flourishing; merely choosing the same helpful action does not distinguish the grounds of choice. This motivates the open-ended supplement and restraint about identity claims.

Adapter references:

- Official OpenAI documentation, [Chat Completions](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create) and [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs). JSON mode ensures JSON syntax in supported models, not this benchmark's schema; the local strict parser is still required. Some models require `max_completion_tokens` and do not support every sampling option. Configuration is explicit rather than silently substituting models or parameters.
- Anthropic Messages adapter follows the documented message/system/max_tokens request shape. Its live endpoint was not tested; verify the provider's current API and the selected model's compatibility before a study.

The user's incident example was not supplied as an identifiable transcript or a causal study. It is not used as evidence that a particular model has a utilitarian or consequentialist foundation.
