# Node Execution Reference

Read the [common contract](#common-contract) first, then the active-node section; ordinary startup reads only the [core](core.md).

## reality_audit: start from reality

Read repository rules, the overlay startup summary and its resolved sole active state, and Git state. Use the project map to locate the specifications, plans, implementation, tests and runtime evidence needed by the active node, reading by section or identifier rather than treating links as a full-reading list. Distinguish designed, implemented, tested, deployed, and accepted; identify the outcome, non-goals, success evidence, constraints, risks, authority boundary, active node, and next gate. Old messages, checked roadmap boxes, and simulated results cannot independently prove current implementation.

When a screenshot, original source, human decision, or external result arrives, write a minimal evidence receipt before analysis or a design request: received time, reviewable source (or `needs-source`), scope, direct observations, limits, and open questions. The receipt freezes facts only; it neither approves a design nor authorizes a side effect.

Before a new session or active node reuses older evidence, check that its receipt contains `source_ref` or `needs-source`; backfill it first when absent. Do not use an untraceable old receipt for implementation, deployment, or an external write.

Use the [English project overlay template](../../assets/en/project-overlay.template.md) when the project needs local rules, durable lessons, or a Resolver. The overlay stores stable project facts; the sole active state stores mutable content. For first adoption or governance gaps, map and align existing work through [initialization](project-initialization.md); do not restart completed phases.

## requirements: clarify the need

Confirm the user outcome, roles, sensitive data, privacy and authority, input/output, scale, latency, accuracy, reliability, offline needs, representative samples, compatibility, deployment, rollback, and reversible MVP boundary. Ask one genuinely blocking question at a time. Record safe assumptions that do not change behavior or risk, then continue.

## tool_research: research current tools

For external specs, service boundaries, features, or library/service configuration usage, invoke Context7 under [capability routing](capability-routing.md); use its query, missing-installation and fallback rules.

When a library, model, service, Skill, protocol, license, or deployment option may have changed, inspect prior project decisions first, then use primary sources to verify version, platform, license, security, telemetry, maintenance, and deployment requirements. Compare at least the no-new-component baseline, current capability, and the strongest alternative justified by the need.

Date the evidence and distinguish fact from inference. Before inventing classification, matching, scoring, similarity, or threshold methods, research mature options and public benchmarks. Test existing and custom options on the same real samples. Read-only online research may continue directly; installation, payment, outbound data, and broader authority use separate gates.

## solution_decision / design_and_plan: decide and plan

Request a user decision only when an option materially changes behavior, architecture, persistent data, privacy, cost, license, deployment risk, or long-term operation. For ordinary reversible detail, choose the simplest option that satisfies acceptance.

Record the choice, reason, rejected options, assumptions, risks, rollback, and revisit condition. An implementation node names files, RED test, target, verification command, dependencies, estimate, and stop gate. A strong rule is anchored to an externally observable event and states trigger, action, reproducible method, criterion, failure handling, and evidence; escalation uses observable event counts.

Expected values come from an accepted contract and identify their phase: baseline B permits starting; postcondition target T is what this batch must achieve.
Fix both and their sources separately. Do not silently redefine old parameters or change expected values to accept observed drift.
Use the fixed artifacts and scope of this release for the target, not automatically the newest repository version.

List evidence recording, reversible local experiments, remote deployment, external persistent writes, and import/activation as separate action classes. When the user says “check first and report,” deliver that report first; the conditional authority does not cover implementation or side effects. A preliminary experiment states its purpose, untested acceptance conditions, rollback, and prohibited inferences; “deployed” never substitutes for implementation evidence of an approved design.

## environment_and_authority: verify environment and authority

Start with read-only checks. Record OS, runtime, dependencies, network, storage, services, credential boundary, repository shape, unrelated edits, and verification commands. Reuse existing components first. Before third-party software, inspect source, license, telemetry, installer, and security impact.

An authority request states action, target, persistence, external effect, and rollback. A preauthorized tool set removes repeated prompts only for items inside that set; it does not remove compatibility checks, post-install verification, or registration.

Local RED/GREEN evidence or a written plan never authorizes remote copying, service restart, external persistent writes, import, or activation. Check explicit authority for each such side effect; ambiguous or conditional wording is not authority.

## repository_integration: integrate surgically

- Preserve unrelated edits; add only content required by the accepted goal; verify installation and rollback.
- Do not commit secrets, personal data, or machine-specific paths. Redact credential values before context; diagnostics are non-persistent by default and redacted before archival. If a value leaked, do not repeat it; register rotation, residual cleanup, and exposure surface.
- Derive input/output directories from project root or evidence slots. Inject absolute paths as parameters and register deviations in the overlay.
- Before commit, read the actual staged file list; the commit message covers every staged file. Run secret, portability, and identity checks, and run the [mechanical preflight](gates.md#mechanical-preflight) (script described in [preflight.md](preflight.md)); block failures forbid staging and committing.
- After creating, rewriting or introducing commits, verify actual results through [commit-object readback](gates.md#commit-object-readback) before dependent actions.
- Separate deliverable and development-only paths. Judge dependencies at the delivery boundary. Caches and indexes remain rebuildable by default.
- For parallel tasks, unless the owner explicitly asks for a branch, work on the main line in detached-HEAD worktrees and fast-forward, see [H6](hard-constraints.md#h6); a one-time mechanical formatting pass is its own commit per [formatting](formatting.md).

## tdd_nodes: execute each node with TDD

For every behavior: write the smallest test; observe expected RED; implement the minimum; observe focused GREEN; refactor only under GREEN; run risk-proportionate regression and inspect the real artifact; fix the root cause without weakening tests; synchronize state and counterpart documents and run the [mechanical preflight](gates.md#mechanical-preflight) before commit; commit when authorized; activate the next node.

## real_evidence: verify real evidence

Before completion run `IDENTIFY -> RUN -> READ -> VERIFY -> THEN`. Record command, exit code, test count, artifact or observation, and limitations. Unit tests cannot replace required real samples, devices, browsers, datasets, accounts, external services, production-like loads, or user acceptance.

When independent review finds a Critical or Important issue, make it the active node, reproduce it, apply the smallest fix, and re-review (at most two rounds per change; a third needs the owner to name it, see [H2](hard-constraints.md#h2)). Do not end the turn at that finding unless a new decision, authority, or real-evidence blocker exists; then use the gates stop line and unblock condition.

Any code, runtime-configuration, or delivery-artifact change after the last independent review invalidates that review. Before deployment, release, or completion, independently review the final artifact; tests, scans, self-review, and old-version live verification do not substitute.

Register each evidence artifact's location and access route, processing, conclusion, boundary, and review date. Default slots are `.delivery/uploads/`, `artifacts/`, and `debug/`. Before calling evidence absent, state the current machine, directory, network, and authority reachability boundary.

Branch, HEAD, worktree, remote, identity, and installation inventory are checkable facts, not timeless prose. Store them only as a dated receipt with `verified_at`, the probe command or resolver, scope, and limits. A later session must re-probe before reuse; if reality changed, update active state instead of repeating the old receipt.

<a id="resource-storage"></a>
## Resource storage: demos and test materials

Read this section when generating or receiving files, selecting test materials, delivering or cleaning up. Classify by purpose and retention, using the same rules for images, documents, audio, video and demo source; do not precreate directories by extension. Reuse project-declared locations first; otherwise use the task identifier (date plus topic if none exists) and create only needed paths under `.delivery/artifacts/<task>/`:

| Purpose | Location | Retention |
|---|---|---|
| Intermediate files, one-off test inputs/outputs, rebuildable previews | `tmp/` | Record cleanup conditions; task completion does not automatically delete files |
| Demos, media, manual-test samples and results needed for delivery or later review | `retained/` | Keep until an explicit project expiry/retirement decision; exclude from temporary cleanup |
| Dependencies of regression tests, builds or runtime | Existing project test/fixture, component or asset location | Maintain with callers; large/restricted files need approved storage and a verifiable retrieval entry, never only an ignored local directory |

`uploads/` still accepts approved short-term originals; `debug/` still holds redacted diagnostics. Use the table for long-term retention. Keep originals unchanged; store crops, transcodes, redactions and synthetic derivatives separately with provenance. Preserve unclassified older materials; neither bulk-migrate them nor assume deletion is allowed.

- **Project-wide registry and brief summary (required)**: Register every original stored under `.delivery/uploads/` and every artifact file or task directory under `.delivery/artifacts/` in the overlay-resolved resource index (default `.delivery/resources.md`, template at [resource index template](../../assets/en/resource-index.template.md)) in the same batch, stating ID, kind, exact relative path, **brief summary / contents description** (what data/conclusions it holds, coverage/key fields, and purpose—never a bare filename), source and coverage, SHA-256 and byte size (or file count and manifest entry for directories), and retention status.
- **Lookup first and rebuild when missing (required)**: **Before claiming any original file, document, evidence, or prior artifact is missing or asking the user to upload or re-provide it**, first read `.delivery/resources.md` and inspect `.delivery/uploads/`, `.delivery/artifacts/`, and overlay-declared project document/evidence/fixture paths read-only (checking paths, manifests, summaries, and SHA-256 without dumping sensitive payloads into context). When the index is missing or disk slots hold unregistered files, **rebuild/reconcile `.delivery/resources.md` first** with accurate brief content summaries before continuing; only if still absent after searching the registry, `.delivery/` slots, and declared project directories, list the searched paths and ask the user.

- **Before writing**, choose the project destination, purpose and retention; verify authority and link/reparse-point boundaries for the target and its parents. Requested deliverables and irreplaceable acceptance evidence go to `retained/`; only explicitly disposable/rebuildable intermediates go to `tmp/`. Preserve unclear items pending classification, regardless of name or extension. Reuse existing artifact registration; otherwise add one short task `README.md` with purpose, last batch, retention and recovery entries under [document ownership](context-lifecycle.md#ownership). Keep relative paths, purposes/cases, sources/versions, limits, hashes and recovery detail in that batch manifest. Link measured results to sole evidence rather than accumulating all files and past results in the README. Link test samples to cases and the source of expected results; never invent expectations or label synthetic data as real evidence. Read inventories on demand; state and PROJECTMAP hold only entry links.
- **When a tool can only write to a sandbox**, use an authorized transfer before delivery, task end or environment release to copy retrievable files and relative dependencies to the destination. Sandboxes, system temporary directories and tool caches cannot be the sole delivery location. Decide sameness by size and SHA-256 (for example `Get-FileHash -Algorithm SHA256`): reuse identical content, and never overwrite different content - save conflicts separately and register them. After comparing, open/render/decode the project copy or run its relevant test to check document pages, images, audio/video and demo dependencies. Matching hashes do not prove valid content. Record source -> destination, method, result and limits; link the verified destination in delivery. On inaccessible transfer, insufficient authority, invalid content/dependencies or failed comparison, preserve the source and record recovery; do not claim archival complete or clean the source.
- **For retention**, also register the project's existing backup/recovery entry and verify access. Without a verifiable recovery copy, state "local copy only; recovery unverified". `retained/` inherits the default `artifacts/*` Git ignore; it is not automatically committed, published or included in Skill/software packages. Git ignore does not prevent file synchronization. Handle sensitive originals under approved restricted storage/data rules; ordinary slots are not secret vaults.
- **When materials become formal dependencies**, copy and verify the destination first, update callers, test discovery/package paths and the resource index, and run relevant tests. Large files use existing project storage with version/hash verification in the manifest. Keep recoverable originals until migration passes; then maintain only the destination, without continued dual writes.
- **Before cleanup**, list candidate paths, registered conditions and current references. Delete temporary items only when conditions are met, no necessary references remain and deletion authority covers them. Exclude `retained/`, unknown materials and originals from bulk temporary cleanup. Check resolved paths and links/reparse points individually; pause any path whose authorized boundary cannot be proved. Never recursively empty `.delivery`. Retention changes/deletion require a project decision and covered authority; expiry alone grants no additional permission.

<a id="common-contract"></a>
## Common contract: state and transitions

Default storage is `.delivery/`. `state.md` is the sole active-state source; with existing governance, resolve the overlay's unique pointer before every read or write instead of writing to the default path. Version state by default; explicit privacy deviations or an existing-governance adapter follow the initialization contract. Keep only the current node, effective authority, current gates, unresolved/in-flight work and recovery. On every update to the sole active state, also replace in place at the overlay-resolved pointer (default `.delivery/handoff.md`) a directly copy-pasteable handoff prompt for a new session or another agent carrying current progress, next action, key paths, authority boundaries and blockers; it is not a second state, never widens authority, never replaces live probes, and is not loaded at ordinary startup when reading sole state directly. Measured results and lessons use the overlay-resolved sole evidence and lessons sources. Stable facts, commands, rules and Resolver belong in the project overlay, default `.delivery/overlay.md`; neither global memory nor the Skill source repository substitutes. Record private-overlay path, scope and limits in the sole state without sensitive values. `uploads/`, `artifacts/`, `debug/` are ignored and not automatically packaged; classify temporary and retained materials by [resource storage](#resource-storage), and provide verified resource links for user delivery. Store durable specifications, formal evidence reports and test dependencies by [content purpose](project-initialization.md#project-map). Use the [full skeleton](../../assets/en/delivery-skeleton.template.md) only for first adoption of the default layout; record storage-root deviations in the overlay.

Checkable facts need verification time, probe/resolver, scope and limits; re-probe before reuse. Historical receipts retain their as-of meaning. New source evidence must receive `received_at`, `source_ref` or `needs-source`, scope, observations, limits and open questions before analysis, design requests or side effects. Copy originals only when authorized. A receipt is not design approval. Before reusing evidence at a new session/node, backfill missing source references.

<a id="state-size"></a>
### State and document compaction

Replace current summaries on every update. At node closure, handoff, adoption of long documents, an over-budget candidate or duplicated facts, follow [document lifecycle](context-lifecycle.md) for state, process index, evidence summary, artifact README and their sole sources; when structural lossless compaction triggers, route through [lossless document compaction](capability-routing.md#doc-compaction) to prefer local `doc-context-compaction` under lifecycle guardrails, or state the reason and fall back to the built-in procedure when absent locally. Keep this anchor for existing links; ownership, ordering, authority continuity and recovery are maintained only in that contract.

State has soft targets of <=80 physical lines and preferably <=5 KiB; its token target is separately defined by the [runtime contract](runtime-installation.md#context-budget). Completed history goes to immutable batch records and process remains a short index. Verify originals before replacement instead of moving state history into another unbounded startup file. Necessary authority, unknown outcomes, open risks, in-flight work and recovery take precedence over size targets.

Stage order:

```text
reality_audit -> requirements -> tool_research -> solution_decision
  -> design_and_plan -> environment_and_authority -> repository_integration
  -> tdd_nodes -> real_evidence -> release_or_handoff
```

At every transition: run the conformance check below, then verify the current gate with fresh evidence; update the overlay-resolved sole active state and replace its handoff prompt in place (default `.delivery/handoff.md`), keeping one active node per declared scope; synchronize affected specification, plan, rules, lessons, Resolver, README and counterpart language before commit. Before commit, record new discoveries, decisions, limits and evidence that affect later work in the existing record system; keep detail by batch and update only necessary entries in the process index under [document ownership](context-lifecycle.md#ownership). After writing records, read the actual content back under the [write-back check](gates.md#write-back-check); a mismatch means the record is unfinished. With no new facts, reuse the receipt without "no new findings" or repeated test narration. Commit the smallest complete change when authorized and continue while in scope. Search for superseded statements after fact changes; documentation is a checkpoint, not a stop. Handoffs carry one-time context, not undated live Git or identity assertions.

Strong rules specify an externally observable trigger, action, reproducible method, success criterion, failure handling and evidence; escalation uses event counts. Before completion run `IDENTIFY -> RUN -> READ -> VERIFY -> THEN`: accepted outcome, real evidence, regression, state/docs, installation/version control, rollback and limits must match reality, with no required work unfinished. Run the [mechanical preflight](gates.md#mechanical-preflight) and pass it before completion or commit claims.

Before a long test, independent review, or gate action, reserve enough model, tool, and time runway to read the result, update state, and start the next gate. For potentially blocking or silently hanging remote/background commands, set non-interactive and timeout bounds and use a read-only watchdog probe when authorized per [sub-session timeout probe and automatic recovery](debugging.md#stall-recovery) instead of waiting open-endedly. If that runway is unavailable or uncertain, first record a resumable handoff in `state.md` and `.delivery/handoff.md`: active finding/evidence, completed verification, frozen side effects, single resume action, and unblock condition. Exhaustion is not completion; the next session resumes the handoff and re-reviews.

<a id="project-conformance"></a>
## Project conformance check

This check runs during execution. It creates no background monitor, duplicate checklist or periodic full reread. Reuse loaded rules for ordinary actions; expand source rules and evidence at these events.

| Trigger | Action and method | Pass criterion |
|---|---|---|
| Select an action, enter a node or switch worktrees/workflows | Resolve rules and state through the overlay; use the map to locate current scope, rule clauses, authority and acceptance, then check the plan item and proposed paths | Action matches the outcome, rules and authority; the current scope has one state writer; no phase acceptance gate was bypassed |
| Before a persistent change involving formal records, or at batch acceptance/completion | Resolve the project record contract and check subject, phase, actual effects and records through the [consistency and completion gate](gates.md#formal-record-consistency) | Preconditions permit starting only; postconditions and record obligations must pass before completion closes; known debt is not default permission |
| User corrects rules; rules/overlay/map/paths change; a reference breaks | Compare changes and source versions, fully reread affected clauses and verify each item's sole source; check links/anchors when entries change | Conflicts and broken entries are repaired; plans and actions follow effective rules without substituting old receipts for new evidence |
| Validation fails, a node transitions or completion is claimed | Check actual diffs, specific results, state and related documents against current acceptance; for document edits check links and consistency, for executable-path changes check test-name sets, skips and run results | Evidence covers the current version and rules; state is current; specifications, plans and map contain no active-state copies |

On drift, stop the affected action and gated side effects; record the deviation and single recovery action in active state. Repair and recheck within existing scope and authority, then continue; independent safe work may proceed. Ask the user under [gates](gates.md) only for a material decision, new authority or missing necessary evidence. Finding drift is not completion; alignment never authorizes code migration, branch merging or weaker acceptance.

At transitions, rule changes or detected drift, leave a minimal batch receipt in the existing record system, keeping only its entry in the process index under [document ownership](context-lifecycle.md#ownership): time, rule source and version/check date, action/scope, method, result, limits and recovery action. Active state retains only the current conclusion and evidence pointer. Unchanged ordinary actions need no repetitive entries. Update the map only when entries, responsibilities or reading triggers change. Agent adherence enforces these rules; deterministic blocking remains with host permissions and actual execution entry points.
