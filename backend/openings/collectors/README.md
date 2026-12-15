# Collector transport

Collectors emit normalized jobs through the shared ingestion service. A saved
search has one query/location and selected portals; a company source has one
supported ATS board or feed. Adapter-specific parsing stays inside the collector.

## HTTP and progress

Use `DiscoveryService.fetch_bytes` or the supplied `ProviderBudget` for every
public HTTP attempt, including previews, URL imports, redirects, listing pages
and details. The persisted gate validates destinations, records responses and
shares request spacing and server cooldowns. Provider settings contain enable/pause
and the request interval. Internal bounded attempts yield without losing progress;
long waits defer the task and release the collection lane.

The gate also pins destinations. `ProviderBudget.request` connects `requests` and
`curl_cffi` sessions only to addresses that passed the public-address check
([pinning.py](pinning.py)), as `fetch_bytes` does for httpx. A new sender type
needs the same pin before it may carry provider requests.

`source['checkpoint']` contains durable pagination/detail state.
`source['on_checkpoint'](state)` persists progress, while `source['on_item'](item)`
offers observations to the complete-text admission rule. Save enough progress to
retry idempotently after a cooldown or interruption. Mark the checkpoint complete only after the bounded
listing/detail work is exhausted. Preserve successful records when a later
request fails.

Complete archived descriptions can be reused within the detail freshness window.
Detail retrieval is automatic; keep pending candidates in the checkpoint until
usable text is available. The admission rule precedes archive/count bookkeeping,
so a header cannot consume the identity's later completed observation. Diagnostics
distinguish pending or unavailable text, coverage caps and provider-wide failures.
An access challenge must stop affected work instead of triggering empty detail
retries for every job. Metadata-only adapters expose `automatic_collection: false`
and support preview only.

Prefer a vendor's bulk form when it carries the text. Greenhouse lists every
description with `?content=true`, so a board costs the listing and its offices;
only a row without text, or a board too large for that listing, reads details one
by one. The other `separate` adapters (SmartRecruiters, BambooHR, Rippling,
Workday, Oracle, JOIN) offer no public listing with descriptions and keep their
per-job detail requests.

## Add a platform

A careers-page platform takes these steps, in order. Recruitee is a small
`inline` adapter to follow.

1. `catalog.py`: add the kind to `COMPANY_ADAPTERS` with its description mode:
   `inline` when the listing carries each posting's text, `separate` when a job can
   need its own `detail` request, `metadata` when the platform gives no text
   (preview only).
2. `company.py`: add a branch to `collect` that reads the listing, keeps the
   matching rows with `select` and emits each job with `add`.
3. [resolution.py](../discovery/resolution.py): detect the board from its URLs in
   `detect_source`.
4. `policy.py`: name the host in `provider_for_url`, so every request uses the
   platform's gate.
5. [duplicate_signals.py](../duplicate_signals.py): read the posting id from a job
   URL in `apply_targets`, so the same job found on another source is flagged as a
   likely copy.
6. [model.ts](../../../frontend/src/screens/sources/model.ts): detect the same URLs
   in `detectBoard` and add a board URL to
   [sources.test.mjs](../../../frontend/tests/sources.test.mjs).
7. Run `npm --prefix frontend run api:gen` and commit
   [schema.d.ts](../../../frontend/src/api/schema.d.ts): the new kind changes it.

In `backend/tests/`: test the collector in `test_company_boards.py` and add the
kind to `test_a_missing_board_is_named_and_not_retried`. Add a board URL to
`DETECTED` in `test_adapter_capabilities.py`, a posting to `provider_fixtures.py`
and a job URL to `test_duplicate_precision.py`. The kind lengthens the MCP tool
list, so keep it within `test_mcp_budget.py`.

Name the platform in the Sources table of
[jobs-and-sources.md](../../../docs/user/jobs-and-sources.md) and in the
[job site request](../../../.github/ISSUE_TEMPLATE/job_site_request.yml). Raise the
platform count in the [README](../../../README.md),
[how-it-works.md](../../../docs/user/how-it-works.md),
[comparison.md](../../../docs/comparison.md),
[dockerhub.md](../../../docs/dockerhub.md) and the
[brand register](../../../docs/brand/README.md), which also counts adapters;
leave the generated images, which the maintainer renders again. A `metadata`
adapter raises only that adapter count. Add a line to the
[changelog](../../../CHANGELOG.md).

## JobSpy subset

The attributed [JobSpy subset](../_vendor/jobspy/PROVENANCE.md) uses an explicit
per-instance transport hook. It carries resumable provider state and emits typed
records without a dataframe dependency or global HTTP monkeypatch.

When upgrading the subset, review its pinned source/notice, transport seam,
pagination state and description reuse. Exercise a page → deferred batch → resume
workflow and a bounded live request through the shared gate. See
[Architecture](../../../docs/developer/architecture.md) for service boundaries.
