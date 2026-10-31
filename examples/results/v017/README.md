# Ordo v0.17 engineering release evidence

This directory holds synthetic demonstrations, a source-bound engineering audit and package verification. It is not evidence of real-model philosophical validity or a deployed website.

- `validation/validation.json` and its two JSONL ledgers cover 700 preserved core collections plus 400 signature collections. Specified procedure recovery and held-out nuisance rejection are separate targets.
- `tests.json` records the executed regression suite and exact source/test fingerprints.
- `verification.json` verifies an isolated installed wheel, all four full example reports, frozen resume, the original 700 core cases and four core fits.
- `local-runtime.json` records pre-answer capture, intervention propagation, hook cleanup and replay using a tiny randomly initialized local Qwen model, without downloads.
- `preservation.json` checks 778 pre-existing archive, handoff and result files against their starting hashes.
- `release-check.json` separates engineering readiness from scientific and website-service readiness.
- `signature-pilot/` is a 216-trial profile-only synthetic example. Its `public.json` demonstrates the redacted website payload; it has not been published.

The failed first preflight is retained in [v017-preflight](../v017-preflight/README.md). Its audit incorrectly demanded chance nominations from random profile samples, although all nuisance actors were rejected on transfer. The corrected target was rerun under a new source fingerprint; it does not relax held-out rejection requirements.

No real endpoint, pretrained checkpoint, GPU backend or hosted service was evaluated. Independent philosophical review, broader axiom families, statistical power/calibration, realistic-language generalization and semantic mechanism certification remain outstanding. Authenticated BYOK jobs and the Lovable integration remain implementation work described in [DEPLOYMENT.md](../../../docs/DEPLOYMENT.md).
