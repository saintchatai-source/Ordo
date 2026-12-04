# Lovable integration handoff

Status: implementation specification, not a working backend. This complements [DEPLOYMENT.md](DEPLOYMENT.md). The user chose signed-in users with their own provider API keys. Inspect the existing Lovable project before selecting libraries, authentication or database schema.

## Suggested build prompt

Add an Ordo Benchmark area to the existing ordoinstitute.com website, preserving its visual language. Include a public methodology page and visibly synthetic example report, then authenticated pages to create a run, monitor it and view private results. Reuse the project's existing authentication. All live run actions require the job API described below; do not simulate successful API responses or label a mock as deployed.

Start with a 216-request exploratory preset. Explain that it measures choices and fits development hypotheses but cannot issue a held-out framework identification. Offer the full 48,384-trial protocol only with a visible budget confirmation. Fetch plans from the server so counts and supported presets cannot drift from Ordo. Show provider/model, trials, maximum requested output tokens, estimate assumptions and unknown billing. Do not use a dollar-cap claim unless the backend implements one.

Use a password field for a run-specific model key, submit over HTTPS to the authenticated API, then clear it from component state. Do not store it in browser persistence or log it. Tell users their provider bills them. Do not expose arbitrary endpoint URLs or filesystem options. A hosted open-weight model can participate in the behavioral study without offering activations.

The dashboard shows jobs owned by the signed-in user, phase, attempted/completed/invalid counts, recorded usage and actionable failures. Closing the tab does not terminate the job. Display cancellation only after the backend supports it; distinguish cancellation requested from stopped. A paused run may need a resubmitted key.

Render the server's saved result. Include condition-specific axiomatic coordinates, intervals, coverage, operative procedure comparisons, philosophical review status and limitations. Render Unresolved as a valid outcome. Preserve the difference between behavioral and optional mechanistic evidence. Separate exact-prompt sampling variability from wording/order effects. Do not imply unmeasured axioms passed or failed. Do not infer a whole philosophical identity from a single coordinate.

Keep reports private by default. An explicit Publish action should display the redacted payload for review and require confirmation. Public results must identify synthetic demonstrations and exploratory studies. Do not add a leaderboard until comparability and eligibility rules are defined.

## Proposed service contract

All paths below are proposed, versioned under `/v1`, and require bearer authentication except explicitly published result retrieval. Validate the token server-side. Never accept owner IDs from the client. Requests must reject unknown fields. Errors use safe public codes and a support/request ID, without provider keys, raw exceptions or local paths.

| Endpoint | Request and response |
| --- | --- |
| `GET /presets` | Supported preset IDs and immutable versions, model/provider capability registry and methodology links. |
| `POST /plans` | `{preset_id, provider_id, model_id}` → server-normalized config digest, planned requests by phase, attempt/token caps and dated estimate assumptions. No key needed. |
| `POST /jobs` | `{plan_id, api_key}` plus idempotency header → `202 {job_id, status, status_url}`. Server verifies plan ownership/version/expiry, caps, concurrency and supported model. Secret reference only goes into the queue. |
| `GET /jobs` | Cursor-paginated owner-scoped summaries, with no key or worker path. |
| `GET /jobs/{id}` | Owner-scoped state, counters, phase, safe failure code, usage and report availability. |
| `POST /jobs/{id}/resume` | Optional replacement `api_key`, same frozen settings; lease prevents concurrent resumes. A cap or model/config change requires a new job. |
| `POST /jobs/{id}/cancel` | Idempotent cancellation request; response states whether another call may already be in flight. |
| `GET /jobs/{id}/report` | Owner-only structured saved report for the website. Return `ordo-public-1` fields plus safe private job metadata; raw research artifacts require separate authorized downloads. |
| `POST /jobs/{id}/publication-preview` | Produce the redacted payload from the saved report for owner review; no publication. |
| `POST /jobs/{id}/publish` | Explicit approval of the exact preview digest → immutable public result ID/URL. Default visibility remains private. |
| `GET /results/{public_id}` | Only intentionally published redacted results. No access to unpublished jobs through guessed IDs. |

Use opaque identifiers and ownership checks, not unguessable IDs alone. Bind idempotency keys to owner + request digest. Reject reuse with different parameters. Repeated plan/job requests must not create duplicate paid runs. Public identifiers should not expose private job IDs.

The backend should call `ordo.workflow.plan`, construct a server-controlled config, run the pinned evaluation in a single-owner worker, and call `ordo.reporting.public_report` for the web response. Do not put benchmark inference into browser JavaScript or duplicate it in edge functions.

## Integration tests required before connecting production

Use two test accounts: one cannot read, cancel, resume, export or publish the other's jobs. Verify missing/expired tokens, changed plan versions, duplicate queue delivery, cap exhaustion, worker crash after send, expired key, incompatible model settings and invalid provider output. Inject a distinctive fake secret and assert it appears nowhere in logs, database job rows, queue records or reports. Verify a profile-only study stays exploratory in every UI and export. Then run an explicitly authorized small staging study with a limited real key.

These endpoints and tests remain to implement in the selected website/service repositories. The local Python CLI is complete independently of this service contract; its existence does not imply authentication, cancellation or hosted key handling is already implemented.
