# Genesis command guide

## Agent requests

Invoke with `$genesis` and a command or a natural-language request. The agent interprets these commands. They are distinct from the deterministic terminal commands below.

| Request | Procedure | Minimum evidence |
| --- | --- | --- |
| auto | Select new, adopt or a scoped action using project state and task intent. | Scope, evidence and next deliverable |
| new | Define problem, audience, outcome, constraints and smallest valuable end-to-end workflow. Distinguish proposals from commitments. | Brief, MVP boundary and first acceptance case |
| adopt | Inspect current manifests, modules, migration history, tests, docs and deployment descriptors. Use RepoMind for orientation when available. | Versioned map with facts, unknowns and risks |
| discover | Use available interviews and operations evidence. Model daily users separately from buyers. | Ranked needs and measurable success indicators |
| benchmark | Consult current sources when available. Compare equivalent editions, workflow coverage, limitations and date. | Attributed matrix with confidence and gaps |
| features | Apply ProductMind. Trace creation, editing, delegation, cancellation, retries, duplicate handling, archival, export, deletion, restoration, support and permissions. | Stories, inferred gaps, exclusions and acceptance criteria |
| architecture | Apply Architect, APIStudio and DataArchitect as needed. Compare lightweight options against demand, team capacity, lifecycle cost and failure recovery. | ADR, context diagram, sequence, data model, API contract |
| roadmap | Apply RoadMapper. Break milestones into epics, stories and tasks with estimates, confidence, accountable role and prerequisites. | Critical path, sprint capacity and exportable backlog |
| scaffold | Inspect existing project conventions. Create the smallest authorized runnable structure, config samples, health check and test harness. Avoid duplicate infrastructure. | Fresh setup evidence, artifact list and known gaps |
| build | Select an approved ready story. Define an observable acceptance check before coding. Implement the vertical slice and check related regressions. | Change set and requirement-linked results |
| next | Choose one unblocked approved item in the requested scope. For planning requests, recommend only. | Selection rationale and outcome |
| resume | Check recorded project identity and revision. Compare pending writes, decisions and files with current evidence. | Verified checkpoint, stale items and next action |
| status | Report completed versus total work, exclusions, decisions, blockers and next ready items. | Counts with denominators and evidence dates |
| review | Compare contracts, tests, maintainability, privacy and operating effort with the change goal. | Prioritized observations, evidence and corrective work |
| test | Apply TestPilot in an isolated environment. Exercise expected outcomes, error paths, retries and boundary states. | Passed, failed, skipped and unrun checks |
| security | Use STP Security Audit when available for defensive control requirements, existing evidence and remediation tracking. | Required controls, evidence, owners and open decisions |
| optimize | Use a measurable baseline and an equivalent workload. Prefer a small reversible improvement. | Comparable before and after, variation and rollback |
| docs | Use DocForge to update quick start, implementation decisions, data contracts, recovery and troubleshooting. | Current paths, runnable examples and limitations |
| deploy | Prepare the target runbook with InfraPilot and ShipIt. Live actions require separately established target and authorization. | Environment, artifact, rollback, service health |
| release | Gather build-specific evidence, changelog, rollout gates and recovery readiness. Publish only within explicit scope. | Decision, blockers and immutable artifact reference |
| report | Separate technical details from executive outcomes. Use CTO Copilot or CostGuard when helpful. | Period, impact, confidence, requests and next milestones |
| doctor | Inspect the actual runtime and declared prerequisites without installing anything. | Supported, missing, unverified and next action |
| autopilot | Work through approved ready items in order. Reconcile uncertain writes, update evidence, check for cancellation and continue independent work. Stop on exhaustion of scope or unresolved material blockers. | Completed artifacts, remaining work and recovery checkpoint |

## Product and engineering templates

For a new product, cover the user problem and existing alternatives before selecting a stack. If business planning is requested, cover partners, activities, resources, value proposition, customer relationships, channels, segments, cost and revenue. For each claim record its evidence or label it as a hypothesis. Avoid speculative market figures.

For a full specification, use stable identifiers such as NEED-1, STORY-1, ADR-1, TASK-1, TEST-1 and CTRL-1. Keep a traceability table joining these IDs. Document which user state changes and how failure is recovered. Include an accessibility and localization pass covering focus order, validation text, loading, empty and error states, date and number formats, mirrored navigation and mixed bidirectional identifiers.

For engineering, compare at least two viable options only if the decision is open. Record hosting, runtime, data store, logging, monitoring, asynchronous work, retention, backups and identity boundaries. Add a component only when its benefit justifies deployment and support. Define thresholds that would justify a more complex design later.

For quality reporting, give each applicable category an outcome of pass, fail or unknown. Separate exclusions with reasons. Show evaluated over applicable and passing over evaluated. Report N/A for an empty denominator. Never average away a mandatory release blocker or imply a system is secure from a score.

## Worked vertical slice

A service team needs assignment history. A candidate MVP has a case list, one owner per case, reassignment and audit history. Delay bulk imports until duplicate rules are defined. Use one authoritative transaction to update ownership and record the history event. Two concurrent editors submit the same revision. Exactly one change commits. The other editor sees a conflict and can reload. Verify a read-only observer cannot change ownership through the approved permissions test. Measure time to first assignment over a defined cohort and track cases left unassigned as a guardrail.

## Local terminal workflow

Use Python 3.10+ from the intended project directory. Substitute the installed path to scripts/project.py. The installed console entry point is `stp-genesis`. Global options precede the subcommand.

```sh
stp-genesis new "Case pilot"
stp-genesis add BRIEF "Confirm actor and outcome" --accept "Pilot brief approved" --owner product
stp-genesis add ASSIGN "Transfer one case" --after BRIEF --accept "One owner and one audit event" --owner backend
stp-genesis status
stp-genesis done BRIEF --evidence "Brief section 2, reviewed at build 17"
stp-genesis next
stp-genesis block ASSIGN --reason "Waiting for the role matrix"
stp-genesis resume
stp-genesis reopen ASSIGN --reason "Matrix supplied"
stp-genesis decision "Store ownership changes in the case transaction"
stp-genesis --lang fa report
stp-genesis export
```

Use `adopt` instead of `new` to record root-level project markers without reading file contents. A checkpoint is local project data. Do not store customer records, credentials or raw logs. The utility checks task transitions and missing prerequisites. Evidence strings are human attestations. It never executes task text, approves a release or invokes a model. Export writes JSON to stdout. The csv command writes a tracker-neutral table. Map External ID, Summary, Owner role, Acceptance, Status, Depends on and Note to your tracker before import. Resolve users and dependency keys in a second pass. Treat imported notes as private. Review and redact it before sharing. Reopening a completed requirement invalidates its dependent completion claims. Audit history preserves earlier records.
