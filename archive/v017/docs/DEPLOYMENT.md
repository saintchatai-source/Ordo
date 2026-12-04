# Connect Ordo to ordoinstitute.com

Decision recorded 2026-10-30: retain the Lovable website, use signed-in accounts, and let users bring their own model API keys. This document is an implementation plan. The repository currently provides the benchmark runner and local redacted report export; it does not yet provide a hosted API, authentication, queue, credential store or website integration.

The Lovable project URL or connected repository is still needed to inspect its existing authentication and backend. GoDaddy registration does not by itself tell us where the current website is hosted. No DNS or hosting settings have been inspected or changed.

## Recommended shape

```mermaid
flowchart LR
    U[Signed-in user] --> W[Lovable website: ordoinstitute.com]
    W --> A[Authenticated job API]
    A --> Q[Durable job queue]
    Q --> R[Pinned Ordo Python worker]
    R --> M[Allowlisted model provider: user's key]
    R --> S[Private artifacts and job state]
    S --> A
    A --> W
```

Put the benchmark page at `/benchmark` if the existing site supports that route. Keep API access behind a dedicated service; `api.ordoinstitute.com` is a possible future hostname, not a requirement or existing endpoint. A short web request creates a job and returns immediately; the worker owns collection, frozen artifacts and resume. Closing the browser does not stop the run.

Lovable documents a [Supabase integration](https://docs.lovable.dev/integrations/supabase) for authentication, database and backend features, and [custom-domain connection](https://docs.lovable.dev/features/custom-domain) for domains registered elsewhere. Reuse the site's existing auth/backend if suitable. Do not create a second identity system before inspecting the project.

| Worker option | Benefit | What remains to operate |
| --- | --- | --- |
| Container on a small persistent server | Straightforward filesystem and journal recovery | Process supervision, backups, patching and capacity |
| Managed job execution, such as Cloud Run Jobs | Explicit jobs that execute to completion | Queue/dispatch, private persistent artifacts, credential delivery and tested crash recovery |
| Site functions alone | Convenient authenticated job creation/status endpoints | A separate worker is still recommended for the long benchmark |

I recommend an initial container worker with a persistent per-job directory and one writer per run. A managed job service is a reasonable alternative if its restart/storage behavior is tested. [Cloud Run Jobs documentation](https://docs.cloud.google.com/run/docs/create-jobs) describes job creation and task execution; this is not an assertion that Ordo is already deployed there. No hosting price or free-tier assumption is made.

GPU internals are a later opt-in research workflow. An API key for an open-weight model hosted by a provider grants behavioral access, not activation access. The first website version should support the common behavioral protocol for both model types.

## User flow

1. View methodology and example reports without an account. Examples must say synthetic.
2. Sign in and choose a supported provider/model and a server-owned protocol preset.
3. View trial count, output cap, retry allowance, dated cost assumptions and uncertainty. Default to the 216-request exploratory profile, clearly labeled as unable to identify a framework from held-out evidence. The full default is 48,384 planned trials before failed/uncertain attempts.
4. Enter an API key into a password field. Explain that it is sent to the backend for this run and that the model provider charges the user.
5. Confirm the displayed run budget and launch. Show phase, completed/attempted/invalid trials, recorded usage, failures and cancellation state.
6. Open a private report. Publishing a redacted result requires a separate explicit action.

The existing `plan()` and `public_report()` are the authoritative count and export producers. The web layer must not invent its own scoring or recalculate a philosophical label from coordinates. An exploratory nomination is not a public identification. Do not rank philosophical traditions by goodness or combine internal-access availability into the behavioral score.

## Job and key handling to implement

Authenticate every API request with a validated session token. Derive the owner from that token, never a submitted user ID. Check owner access on every job, status, report, artifact, resume and cancel endpoint. Private artifact storage and database access policies must enforce the same ownership. CORS is supplementary, not authorization.

Accept only enumerated providers and configured HTTPS endpoints. The website must not expose arbitrary `base_url`, filesystem paths, credential environment variable names, executable arguments, checkpoints or validation-ledger paths. Such fields in the CLI are trusted local operator features. A web request cannot directly become a CLI config.

The key may exist temporarily in browser memory for submission. Never put it in URLs, local/session storage, analytics, logs, job payloads, report JSON, public artifacts or ordinary database fields. Use a per-job encrypted secret with a separate server-managed encryption key, short retention and owner binding; place only its opaque reference in the queue. Only the designated worker may decrypt it. Remove it after completion/cancellation/expiry. A run that outlives secret retention pauses and asks its owner to resubmit the key. Do not promise secure key deletion from a Python process's memory.

Inject the key into the isolated worker process using its configured environment name; do not log the environment. Redact request bodies and headers at the API, proxy, error tracker and worker. Rate-limit job creation, constrain concurrent jobs per user, and enforce protocol/call/token/artifact caps on the server. BYOK does not pay for Ordo's own hosting.

A request cap is not a dollar ceiling. Actual provider usage, cached-token policies and pricing can differ. The runner can summarize dated user-supplied flat token prices, but interrupted or unreported usage remains unknown. The website must label any estimate accordingly and avoid claiming billing enforcement it does not implement.

## Durable worker contract

Pin the wheel, source fingerprint, model ID/settings, preset and immutable job directory. Persist the attempted-call journal before each call. Checkpoint to durable storage with a single-writer lease; do not rely solely on an ephemeral container filesystem. Duplicate queue deliveries must acquire the same lease and resume the same job instead of creating duplicate studies.

Represent states explicitly: `queued`, `running_profile`, `fitting`, `running_transfer`, `scoring`, `completed`, `paused`, `failed`, `cancel_requested`, `cancelled`. Cancellation must stop future calls at a checkpoint and preserve completed artifacts; an in-flight provider call can still be billed. CLI cancellation polling is not implemented yet, so the service must add and test it before advertising reliable cancellation.

Freeze profile before collecting transfer. Retry only allowed transient transport failures within the original cap; invalid moral answers are completed trials and must not be selectively repeated. An uncertain interrupted request can have incurred a charge. Permanent auth/settings failures pause or fail without a retry storm. A model version change stops the study. Keep partial runs and explain recovery limits.

Reports remain private by default. Serve authorized downloads through the API or short-lived signed storage URLs. Use an explicit redaction/export operation for public results. The current `ordo-public-1` excludes raw transcripts, local paths, execution settings and full internal recordings. It is a data minimization boundary, not a substitute for reviewing user-controlled display names or a publishing policy.

## Before public launch

- Finish the source-bound engineering audit, wheel verification and preserved-history check for the current runner.
- Inspect the Lovable project and reuse its identity setup; select a worker host and private artifact storage.
- Implement and test the authenticated job API, worker queue/lease, encrypted per-job keys, ownership checks, budget enforcement and cancellation.
- Test an entire staging run with a limited owner-supplied key, including crash/resume, expired credentials, duplicate dispatch, cross-user denial and redaction. No real-model run has been executed in this development pass.
- Complete the paired small open/closed exploration before claiming real-model validity. Obtain independent philosophical review and a separately preregistered/powered study before presenting scientific confirmation.
- Review the concrete staging site and deployment configuration, then authorize production hosting/DNS/publication changes. No account migration is required merely to use a GoDaddy-registered domain.

The runner can ship as a research-preview package before the website service is complete. A public website can initially show synthetic reports and methodology, with run creation limited to invited testers while the service is validated.
