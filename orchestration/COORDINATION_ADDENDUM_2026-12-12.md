# Coordination priority — 12 December 2026

This addendum supersedes dated workstream ownership and availability statements in COORDINATION.md. It is an operating agreement, **not** an authorization to merge PR #19, change the canonical master, publish research-only evidence, use paid providers or bypass production approval.

## Ownership and interfaces

| Owner/workstream | May write | Must not write |
| --- | --- | --- |
| VinMerge enrichment worker / queue coordinator | Reservation records on the authoritative research branch; additive evidence; cumulative research ledgers after review | DDS application, main, LFS master, production |
| Gemini | Task-scoped research output on assigned branch or an additive inbox | Cumulative ledgers, other agents' tasks, DDS or production |
| Secondary ChatGPT / Kiro / other verified zero-cost researchers | Disjoint reserved model/slice evidence and isolated proposals | Shared ledger, task ownership, production, other agents' evidence |
| DDS consolidated release worker | DDS implementation branches, reviewed pinned integration, authorized restricted release after all gates | VinMerge research payloads, AI credentials, unapproved production |
| DDS independent validation | Read-only evidence and reports pinned to exact SHA | Code, branches, shared ledgers, deployments, live transactions |
| DDS AI staging validation | Zero-cost staging probes and isolated test proposals | Release branches, production toggles, credentials, customer serials |
| DDS deployment access watch | Read-only permission and workflow status evidence | Deploy, merge, approve, secrets or configuration |
| Human reviewers | Explicit review of conflicts, fitment, evidence and protected release approvals | Automatically approve unverified records |

No claim of external session liveness or quota availability follows from a registry entry. On inspection, VinMerge PR #14 was merged, PR #19 was open/draft, and the existing Gemini task remained queued. DDS PR #39 was merged; actual deployment capability and environment approval must still be checked. Credit-gated or unverified agents receive no automatic new assignments.

## Reservation and commit protocol

1. On the authoritative research branch, read the current HEAD, task queue, ledger schema, pending evidence files and active PRs. All work touching an existing model must reconcile previously gathered evidence before assigning a new scope.
2. Allocate a distinct canonical model + ledger slice pair. The 20 model IDs in task-gemini-20261210T063739Z-ffe45f are reserved across **all** slices until explicitly released by a reviewed policy change. Quota exhaustion, archive or cancellation does not release them. The task's original status and records are not changed by this addendum.
3. Only the queue coordinator commits reservations. Publish an assignment against the latest accepted HEAD using a non-force fast-forward or checked expected blob/branch SHA. Re-read the committed task and run the deterministic validator before dispatch. Do not rely on a local file lock across independent clones.
4. Workers write only isolated per-task evidence files/branches, not shared ledgers. Include canonical IDs, exact data slices, original source references, market/configuration and immutable evidence commit. Keep production_eligible false until approved. Identical replays must preserve reviewed provenance and status; source conflicts remain flagged until reviewed.
5. One coordinator imports reviewed proposals, preserving source identifiers and existing records. Read current head before each shared ledger write, use expected blob SHA, and retry by re-reading and reconciling, not by force-pushing or blind overwrite. Keep schema slice names distinct from field matrix names (for example maintenance_intervals belongs to the maintenance_regional slice).
6. Queue preflight and deterministic CI reject overlapping active pairs, reserved Gemini model conflicts, duplicate IDs, unknown model/slice keys and invalid queue records. CI is a detection gate, not a distributed lock: all uncoordinated remote clients still must follow steps 1–3. Invalid/missing evidence or unresolved review blocks only the affected scope; work on disjoint eligible scopes continues.
7. DDS consumes only an independently reviewed immutable integration manifest. No research-only configurations, fitment, images or OEM substitutions are approved by an assignment or CI pass.

## DDS dependency and overlap checkpoint

Read-only PR changed-file comparison on 12 December 2026: DDS #53 (14 files) and older #33 (136 files) are both draft. #53 overlaps #21 at resources/views/home.blade.php. #33 overlaps the stacked scope of #32 (1 file), #31 (22), #30 (9), #29 (71), and #26 (27). These are path overlaps, not proof of conflicting lines or authorization to merge. Treat the stack and consolidated PR as dependency/semantic review work, not independent merge candidates. Do not merge #21 into #53 or merge older stack PRs independently without exact-head reconciliation against current main. Keep #53 HOLD until actual eight photographic assets, rights, rendering and regression checks are independently verified.

Only one DDS release owner may coordinate a merge/deployment, after exact-head independent review, required CI, staging, backup/rollback and protected human approval. Do not deploy a research branch. An updated head invalidates older review evidence. The access monitor and staging checker never dispatch production. Keep unrelated supplier/admin/backend and payment policies unchanged unless separately authorized.

## Operational boundaries

All five hourly workers have separate responsibilities; schedules and existing research assignments are retained. Conflicts are quarantined, not hidden, and reports should distinguish a proposed result, a committed artifact, green CI and a verified production release. Continue unblocked work without routine founder prompts.
